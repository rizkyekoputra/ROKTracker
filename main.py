import logging
import json
import os
import sys
from threading import Event, Thread
import threading
from typing import List, cast, Union
from pydantic import TypeAdapter, BaseModel
import dummy_root
import webview
from bottle import static_file, Bottle

from roktracker.alliance.scanner import AllianceScanner
from roktracker.honor.scanner import HonorScanner
from roktracker.seed.scanner import SeedScanner
from roktracker.kingdom.scanner import KingdomScanner

from roktracker.utils.types.batch_scanner.batch_type import BatchStatus, BatchType
from roktracker.utils.types.batch_scanner.governor_data import GovernorData as BatchData
from roktracker.utils.types.batch_scanner.additional_data import AdditionalData as BatchAdditionalData
from roktracker.alliance.governor_data import GovernorData as BatchGovernorData
from roktracker.alliance.additional_data import AdditionalData as BatchAdditionalData
from roktracker.kingdom.types.governor_data import GovernorData as KingdomGovernorData
from roktracker.kingdom.types.additional_data import AdditionalData as KingdomAdditionalData

from roktracker.utils.types.scan_preset import ScanPreset, ScanItems
from roktracker.utils.types.full_config import FullConfig, FormatsConfig, ScanConfig, TimingsConfig, BluestacksConfig, GeneralConfig
from roktracker.kingdom.scanner import scan_preset_to_scan_options

from roktracker.utils.output_formats import OutputFormats

from roktracker.utils.exception_handling import ConsoleExceptionHander
from roktracker.utils.file_manager import load_config, load_kingdom_presets, save_kingdom_presets
from roktracker.utils.types.env_parser import Environment
from roktracker.utils.exceptions import ConfigError
from roktracker.utils.analytics import KingdomAnalytics
from roktracker.utils.database import HistoricalDatabase
import json
from datetime import datetime, timedelta

from roktracker.utils.database import HistoricalDatabase

db = HistoricalDatabase()

logging.basicConfig(
    filename=str(dummy_root.get_app_root() / "main-scanner-web.log"),
    encoding="utf-8",
    format="%(asctime)s %(module)s %(levelname)s %(message)s",
    level=logging.INFO,
    datefmt="%Y-%m-%d %H:%M:%S",
)

logger = logging.getLogger(__name__)
ex_handler = ConsoleExceptionHander(logger)


sys.excepthook = ex_handler.handle_exception
threading.excepthook = ex_handler.handle_thread_exception

MAIN_DIR = dummy_root.get_web_root()

environmentVars = Environment()

print(MAIN_DIR)

if not environmentVars.development:
    global app
    app = Bottle()

    @app.get("/")  # type: ignore
    def index():
        return static_file("index.html", root=MAIN_DIR)

    @app.get("/<filename:path>")  # type: ignore
    def get_static_files(filename):
        """Get Static files"""
        response = static_file(filename, root=MAIN_DIR)
        if response.status_code == 404:
            return static_file("index.html", root=MAIN_DIR)
        return response


kingdom_confirm_result = False
kingdomResponse = Event()

alliance_confirm_result = False
allianceResponse = Event()


def formats_config_to_output_formats(formats: FormatsConfig) -> OutputFormats:
    """Convert FormatsConfig to OutputFormats"""
    output_formats = OutputFormats()
    output_formats.xlsx = formats.xlsx
    output_formats.csv = formats.csv
    output_formats.jsonl = formats.jsonl
    return output_formats

def batch_data_converter(data: List[BatchGovernorData]) -> List[BatchData]:
    """Convert various GovernorData types to BatchData"""
    return [BatchData(img_path=str(gov.img_path), 
                     name=str(gov.name), 
                     score=gov.score) for gov in data]

def batch_callback_wrapper(callback, data_type):
    """Create a type-compatible callback wrapper"""
    def wrapper(batch_data, extra_data):
        converted_data = batch_data_converter(batch_data)
        callback(converted_data, cast(BatchAdditionalData, extra_data))
    return wrapper

class ScanCallbackHandler:
    def CallJavascript(self, js):
        window.evaluate_js(js)
        return ""

    def notify(self, title: str, message: str, type: str = "info"):
        window.evaluate_js(f"""
            $q.notify({{
                type: '{type}',
                message: '{message}',
                timeout: 3000
            }})
        """)

    def kingdom_governor_callback(
        self, gov_data: KingdomGovernorData, extra_data: KingdomAdditionalData
    ) -> None:
        window.evaluate_js(
            f"window.kingdom.governorUpdate('{gov_data.model_dump_json()}', '{extra_data.model_dump_json()}')"
        )
        progress = int((extra_data.current_governor / extra_data.target_governor) * 100)
        if progress in [25, 50, 75, 100]:
            self.notify("Scan Progress", f"Kingdom scan is {progress}% complete")

    def kingdom_state_callback(self, state: str) -> None:
        window.evaluate_js(f"window.kingdom.stateUpdate('{state}')")
        if state == "Scan finished":
            self.notify("Scan Complete", "Kingdom scan has finished successfully", "positive")
        elif "Error" in state or "Failed" in state:
            self.notify("Scan Error", state, "negative")

    def ask_confirm(self, message: str) -> bool:
        kingdomResponse.clear()
        window.evaluate_js("window.kingdom.askConfirm('Do you want to continue?')")
        kingdomResponse.wait()
        return kingdom_confirm_result

    def kingdom_scan_finished(self):
        window.evaluate_js("window.kingdom.scanFinished()")
        self.notify("Scan Complete", "Kingdom scan has finished successfully", "positive")

    def set_kingdom_scan_id(self, scan_id: str):
        window.evaluate_js(f"window.kingdom.setScanID('{scan_id}')")

    def batch_update(
        self,
        batch_data: List[BatchData],
        extra_data: BatchAdditionalData,
        batch_type: BatchType,
    ):
        batch_data_encoded = TypeAdapter(list[BatchData]).dump_json(batch_data).decode()
        batch_data_encoded = json.dumps(batch_data_encoded)
        window.evaluate_js(
            f"window.batch.batchUpdate({batch_data_encoded}, '{extra_data.model_dump_json()}', '{BatchStatus(type=batch_type).model_dump_json()}')"
        )
        progress = int((extra_data.current_page / ((extra_data.target_governor // extra_data.govs_per_page) + 1)) * 100)
        if progress in [25, 50, 75, 100]:
            scan_type = batch_type.value.capitalize()
            self.notify("Scan Progress", f"{scan_type} scan is {progress}% complete")

    def alliance_scan_batch_callback(
        self, batch_data: List[BatchData], extra_data: BatchAdditionalData
    ):
        self.batch_update(batch_data, extra_data, BatchType.ALLIANCE)

    def honor_scan_batch_callback(
        self, batch_data: List[BatchData], extra_data: BatchAdditionalData
    ):
        self.batch_update(batch_data, extra_data, BatchType.HONOR)

    def seed_scan_batch_callback(
        self, batch_data: List[BatchData], extra_data: BatchAdditionalData
    ):
        self.batch_update(batch_data, extra_data, BatchType.SEED)

    def batch_state_update(self, msg: str, batch_type: BatchType):
        window.evaluate_js(
            f"window.batch.stateUpdate('{msg}', '{BatchStatus(type=batch_type).model_dump_json()}')"
        )
        if "finished" in msg.lower():
            scan_type = batch_type.value.capitalize()
            self.notify("Scan Complete", f"{scan_type} scan has finished successfully", "positive")
        elif "error" in msg.lower() or "failed" in msg.lower():
            scan_type = batch_type.value.capitalize()
            self.notify("Scan Error", f"{scan_type} scan error: {msg}", "negative")

    def alliance_state_callback(self, msg: str):
        self.batch_state_update(msg, BatchType.ALLIANCE)

    def honor_state_callback(self, msg: str):
        self.batch_state_update(msg, BatchType.HONOR)

    def seed_state_callback(self, msg: str):
        self.batch_state_update(msg, BatchType.SEED)

    def set_batch_id(self, batch_type: BatchType, id: str):
        window.evaluate_js(
            f"window.batch.setScanID('{id}', '{BatchStatus(type=batch_type).model_dump_json()}')"
        )

    def batch_scan_finished(self, batch_type: BatchType):
        window.evaluate_js(
            f"window.batch.scanFinished('{BatchStatus(type=batch_type).model_dump_json()}')"
        )
        scan_type = batch_type.value.capitalize()
        self.notify("Scan Complete", f"{scan_type} scan has finished successfully", "positive")

    def alliance_scan_finished(self):
        self.batch_scan_finished(BatchType.ALLIANCE)

    def honor_scan_finished(self):
        self.batch_scan_finished(BatchType.HONOR)

    def seed_scan_finished(self):
        self.batch_scan_finished(BatchType.SEED)

    def ask_confirm_alliance(self, message: str) -> bool:
        allianceResponse.clear()
        window.evaluate_js(
            f"window.batch.askConfirm('Do you want to continue?', {BatchStatus(type=BatchType.ALLIANCE).model_dump_json()})"
        )
        allianceResponse.wait()
        return alliance_confirm_result


scanCbHandler = ScanCallbackHandler()


def start_kingdom_scanner(full_config: str, scan_preset: str):
    global kingdom_scanner
    config = FullConfig.model_validate_json(full_config)
    preset = ScanPreset.model_validate_json(scan_preset)
    
    kingdom_scanner = KingdomScanner(
        config, 
        scan_preset_to_scan_options(preset), 
        config.general.adb_port
    )
    kingdom_scanner.set_governor_callback(scanCbHandler.kingdom_governor_callback)
    kingdom_scanner.set_state_callback(scanCbHandler.kingdom_state_callback)
    kingdom_scanner.set_continue_handler(scanCbHandler.ask_confirm)

    scanCbHandler.set_kingdom_scan_id(kingdom_scanner.run_id)

    kingdom_scanner.start_scan(
        config.scan.kingdom_name,
        config.scan.people_to_scan,
        config.scan.resume,
        config.scan.track_inactives,
        config.scan.validate_kills,
        config.scan.reconstruct_kills,
        config.scan.validate_power,
        config.scan.power_threshold,
        config.scan.formats
    )

    scanCbHandler.kingdom_scan_finished()


def start_alliance_scanner(full_config: str):
    global alliance_scanner
    config = FullConfig.model_validate_json(full_config)

    alliance_scanner = AllianceScanner(config.general.adb_port, config)
    alliance_scanner.set_batch_callback(
        batch_callback_wrapper(scanCbHandler.alliance_scan_batch_callback, BatchGovernorData)
    )
    alliance_scanner.set_state_callback(scanCbHandler.alliance_state_callback)

    scanCbHandler.set_batch_id(BatchType.ALLIANCE, alliance_scanner.run_id)

    alliance_scanner.start_scan(
        config.scan.kingdom_name,
        config.scan.people_to_scan,
        formats_config_to_output_formats(config.scan.formats)
    )

    scanCbHandler.alliance_scan_finished()


def start_honor_scanner(full_config: str):
    global honor_scanner
    config = FullConfig.model_validate_json(full_config)

    honor_scanner = HonorScanner(config.general.adb_port, config)
    honor_scanner.set_batch_callback(
        batch_callback_wrapper(scanCbHandler.honor_scan_batch_callback, BatchGovernorData)
    )
    honor_scanner.set_state_callback(scanCbHandler.honor_state_callback)

    scanCbHandler.set_batch_id(BatchType.HONOR, honor_scanner.run_id)

    honor_scanner.start_scan(
        config.scan.kingdom_name,
        config.scan.people_to_scan,
        formats_config_to_output_formats(config.scan.formats)
    )

    scanCbHandler.honor_scan_finished()


def start_seed_scanner(full_config: str):
    global seed_scanner
    config = FullConfig.model_validate_json(full_config)

    seed_scanner = SeedScanner(config.general.adb_port, config)
    seed_scanner.set_batch_callback(
        batch_callback_wrapper(scanCbHandler.seed_scan_batch_callback, BatchGovernorData)
    )
    seed_scanner.set_state_callback(scanCbHandler.seed_state_callback)

    scanCbHandler.set_batch_id(BatchType.SEED, seed_scanner.run_id)

    seed_scanner.start_scan(
        config.scan.kingdom_name,
        config.scan.people_to_scan,
        formats_config_to_output_formats(config.scan.formats)
    )

    scanCbHandler.seed_scan_finished()


class API:
    def WindowReady(self):
        if getattr(sys, "frozen", False):
            import pyi_splash  # type: ignore

            pyi_splash.close()
        return ""

    def TestPython(self):
        print(scanCbHandler.ask_confirm("Do you want to continue?"))
        window.evaluate_js("console.log('Hello from python')")
        return ""

    def ConfirmCallback(self, confirmed: bool):
        global kingdom_confirm_result, kingdomResponse
        kingdom_confirm_result = confirmed
        kingdomResponse.set()
        return ""

    def StartKingdomScan(self, full_config: str, scan_preset: str):
        Thread(target=start_kingdom_scanner, args=(full_config, scan_preset)).start()
        return ""

    def StopKingdomScan(self):
        kingdom_scanner.end_scan()
        return ""

    def LoadFullConfig(self):
        try:
            config = load_config()
            if not config:
                logger.warning("No config found, using defaults")
                config = FullConfig(
                    scan=ScanConfig(
                        timings=TimingsConfig(),
                        formats=FormatsConfig()
                    ),
                    general=GeneralConfig(
                        bluestacks=BluestacksConfig()
                    )
                )
            return config.model_dump_json()
        except ConfigError as e:
            logger.error(f"Config error: {str(e)}")
            return FullConfig(
                scan=ScanConfig(
                    timings=TimingsConfig(),
                    formats=FormatsConfig()
                ),
                general=GeneralConfig(
                    bluestacks=BluestacksConfig()
                )
            ).model_dump_json()
        except Exception as e:
            logger.error(f"Unexpected error loading config: {str(e)}")
            return FullConfig(
                scan=ScanConfig(
                    timings=TimingsConfig(),
                    formats=FormatsConfig()
                ),
                general=GeneralConfig(
                    bluestacks=BluestacksConfig()
                )
            ).model_dump_json()

    def LoadScanPresets(self):
        try:
            presets = load_kingdom_presets()
            if not presets:  # If empty list is returned
                logger.info("No presets found, using defaults")
                presets = [
                    ScanPreset(
                        name="Full",
                        selections=[
                            ScanItems.ID, ScanItems.NAME, ScanItems.POWER, ScanItems.KILLPOINTS, ScanItems.ALLIANCE,
                            ScanItems.T1_KILLS, ScanItems.T2_KILLS, ScanItems.T3_KILLS, ScanItems.T4_KILLS, ScanItems.T5_KILLS,
                            ScanItems.RANGED, ScanItems.DEATHS, ScanItems.ASSISTANCE, ScanItems.GATHERED, ScanItems.HELPS
                        ]
                    ),
                    ScanPreset(
                        name="Seed",
                        selections=[ScanItems.ID, ScanItems.NAME, ScanItems.POWER, ScanItems.KILLPOINTS, ScanItems.ALLIANCE]
                    )
                ]
            return TypeAdapter(list[ScanPreset]).dump_json(presets).decode()
        except Exception as e:
            logger.error(f"Error loading presets: {str(e)}")
            return json.dumps([
                {
                    "name": "Full",
                    "selections": [
                        "ID", "Name", "Power", "Killpoints", "Alliance",
                        "T1 Kills", "T2 Kills", "T3 Kills", "T4 Kills", "T5 Kills",
                        "Ranged", "Deaths", "Assistance", "Gathered", "Helps"
                    ]
                },
                {
                    "name": "Seed",
                    "selections": ["ID", "Name", "Power", "Killpoints", "Alliance"]
                }
            ])

    def SaveFullConfig(self, config_json: str):
        """Save the configuration to config.json"""
        config = FullConfig.model_validate_json(config_json)
        with open(dummy_root.get_app_root() / "config.json", "w") as f:
            json.dump(json.loads(config.model_dump_json()), f, indent=2)
        return ""

    def SaveScanPresets(self, presets: str):
        save_kingdom_presets(TypeAdapter(list[ScanPreset]).validate_json(presets))
        return ""

    def StartBatchScan(self, full_config: str, batchType: str):
        realBatchType = BatchStatus(**json.loads(batchType)).type
        match realBatchType:
            case BatchType.ALLIANCE:
                start_alliance_scanner(full_config)
            case BatchType.HONOR:
                start_honor_scanner(full_config)
                pass
            case BatchType.SEED:
                start_seed_scanner(full_config)
                pass
        return ""

    def StopBatchScan(self, batchType: str):
        realBatchType = BatchStatus(**json.loads(batchType)).type
        match realBatchType:
            case BatchType.ALLIANCE:
                alliance_scanner.end_scan()
            case BatchType.HONOR:
                honor_scanner.end_scan()
                pass
            case BatchType.SEED:
                seed_scanner.end_scan()
                pass
        return ""

    # Currently not used
    def ConfirmCallbackBatch(self, confirmed: bool, batchType: str):
        realBatchType = BatchStatus(**json.loads(batchType)).type
        match realBatchType:
            case BatchType.ALLIANCE:
                global alliance_confirm_result, allianceResponse
                alliance_confirm_result = confirmed
                allianceResponse.set()
            case BatchType.HONOR:
                pass
            case BatchType.SEED:
                pass
        return ""

    def GetKingdomSummary(self):
        try:
            db = HistoricalDatabase()
            analytics = KingdomAnalytics(db)
            summary = analytics.get_kingdom_summary()
            return json.dumps(summary)
        except Exception as e:
            print(f"Error getting kingdom summary: {str(e)}")
            return json.dumps({
                "activeGovernors": 0,
                "totalAlliances": 0,
                "avgPower": 0,
                "powerChange": "0%",
                "avgKillpoints": 0,
                "kpChange": "0%",
                "totalT4T5": 0
            })

    def GetGovernorRankings(self, metric, limit):
        try:
            db = HistoricalDatabase()
            rankings = db.get_top_governors(metric=metric, limit=limit)
            return rankings.to_json(orient='records')
        except Exception as e:
            print(f"Error getting governor rankings: {str(e)}")
            return json.dumps([])

    def GetAllianceStats(self):
        try:
            db = HistoricalDatabase()
            stats = db.get_alliance_statistics()
            return stats.to_json(orient='records')
        except Exception as e:
            print(f"Error getting alliance stats: {str(e)}")
            return json.dumps([])

    def GetKingdomTrends(self, days=30):
        try:
            db = HistoricalDatabase()
            trends = db.get_kingdom_trends(days=days)
            trends_dict = {
                'dates': trends['scan_date'].tolist(),
                'avgPower': trends['avg_power'].tolist(),
                'avgKillpoints': trends['avg_killpoints'].tolist(),
                'activeGovernors': trends['active_governors'].tolist(),
                'totalT4T5Kills': trends['total_t4t5_kills'].tolist()
            }
            return json.dumps(trends_dict)
        except Exception as e:
            print(f"Error getting kingdom trends: {str(e)}")
            return json.dumps({
                'dates': [],
                'avgPower': [],
                'avgKillpoints': [],
                'activeGovernors': [],
                'totalT4T5Kills': []
            })

    def GenerateGovernorPrediction(self, governor_id, days):
        try:
            db = HistoricalDatabase()
            analytics = KingdomAnalytics(db)
            prediction = analytics.predict_governor_growth(governor_id, days)
            if prediction:
                return json.dumps({
                    'dates': [d.strftime('%Y-%m-%d') for d in prediction['dates']],
                    'historical_power': prediction['historical_power'].tolist(),
                    'predicted_power': prediction['power_predictions'].tolist(),
                    'historical_kp': prediction['historical_kp'].tolist(),
                    'predicted_kp': prediction['kp_predictions'].tolist(),
                    'daily_power_growth': prediction['daily_power_growth'],
                    'daily_kp_growth': prediction['daily_kp_growth'],
                    'power_r2': prediction['power_r2'],
                    'kp_r2': prediction['kp_r2']
                })
            return json.dumps(None)
        except Exception as e:
            print(f"Error generating prediction: {str(e)}")
            return json.dumps(None)

    def GetGovernorActivityScores(self, timeframe_days: int = 30):
        try:
            db = HistoricalDatabase()
            analytics = KingdomAnalytics(db)
            activity_scores = analytics.get_activity_scores(days=timeframe_days)
            
            if activity_scores is not None:
                return activity_scores.to_json(orient='records')
            return json.dumps([])
        except Exception as e:
            logger.error(f"Error getting activity scores: {str(e)}")
            return json.dumps([])


def WebViewApp():
    api = API()
    global window

    if environmentVars.development:
        window = webview.create_window(
            "Rok Scanner - Dev",
            f"http://localhost:{environmentVars.dev_server_port}",
            js_api=api,
            width=1285 + 20,
            height=740 + 40,
        )
    else:
        window = webview.create_window(
            "Rok Scanner",
            app,  # type: ignore
            js_api=api,
            width=1285 + 20,
            height=740 + 40,
        )

    webview.start(debug=True, http_server=False)


if __name__ == "__main__":
    WebViewApp()
