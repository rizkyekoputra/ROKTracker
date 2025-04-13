import logging
import time
from os import PathLike
from typing import Any, List
import pandas as pd
import pathlib

from roktracker.kingdom.types.governor_data import GovernorData
from roktracker.utils.output_formats import OutputFormats
from datetime import date

from roktracker.utils.types.full_config import FormatsConfig

logger = logging.getLogger(__name__)

class PandasHandler:
    def __init__(
        self,
        path: str | PathLike[Any],
        filename: str,
        formats: FormatsConfig,
        title: str = str(date.today()),
    ):
        self.title = title
        self.path = pathlib.Path(path)
        self.name = filename
        self.formats = formats
        self.data_list = []

    def write_governor(self, gov_data: GovernorData) -> None:
        def format_value(value: int | str) -> str | int:
            if isinstance(value, str):
                return value
            # Convert special codes back to readable values
            if value == -1:
                return "Unknown"
            elif value == -2:
                return "Skipped"
            elif value == -3:
                return "Invalid"
            return value

        # Auto set city hall level to 25 if power threshold is met
        power = GovernorData.intify_value(gov_data.power)
        if isinstance(power, int) and power >= 25000000:
            gov_data.city_hall_level = 25

        self.data_list.append(
            {
                "ID": format_value(GovernorData.intify_value(gov_data.id)),
                "Name": gov_data.name,
                "Alliance": gov_data.alliance.rstrip(),
                "Power": format_value(GovernorData.intify_value(gov_data.power)),
                "T1 Kills": format_value(GovernorData.intify_value(gov_data.t1_kills)),
                "T2 Kills": format_value(GovernorData.intify_value(gov_data.t2_kills)),
                "T3 Kills": format_value(GovernorData.intify_value(gov_data.t3_kills)),
                "T4 Kills": format_value(GovernorData.intify_value(gov_data.t4_kills)),
                "T5 Kills": format_value(GovernorData.intify_value(gov_data.t5_kills)),
                "Total Kills": format_value(GovernorData.intify_value(gov_data.total_kills)),
                "T45 Kills": format_value(GovernorData.intify_value(gov_data.t45_kills)),
                "Killpoints": format_value(GovernorData.intify_value(gov_data.killpoints)),
                "Deads": format_value(GovernorData.intify_value(gov_data.dead)),
                "Ranged": format_value(GovernorData.intify_value(gov_data.ranged_points)),
                "Rss Gathered": format_value(GovernorData.intify_value(gov_data.rss_gathered)),
                "Rss Assistance": format_value(GovernorData.intify_value(gov_data.rss_assistance)),
                "Helps": format_value(GovernorData.intify_value(gov_data.helps)),
                "City Hall Level": format_value(gov_data.city_hall_level)
            }
        )

    def is_duplicate(self, gov_id: int) -> bool:
        if len(self.data_list) == 0:
            return False
        elif self.data_list[-1]["ID"] == gov_id:
            return True
        else:
            return False

    def get_governors_needing_ch(self, min_power: int = 25000000) -> List[GovernorData]:
        """Get a list of governors that need city hall verification"""
        governors_needing_ch = []
        
        for gov_data in self.data_list:
            # Convert the dictionary data back to GovernorData model
            governor = GovernorData(
                id=gov_data["ID"],
                name=gov_data["Name"],
                power=gov_data["Power"],
                killpoints=gov_data.get("Killpoints", "Skipped"),
                alliance=gov_data.get("Alliance", "Skipped"),
                t1_kills=gov_data.get("T1 Kills", "Skipped"),
                t1_kp=gov_data.get("T1 KP", "Skipped"),
                t2_kills=gov_data.get("T2 Kills", "Skipped"),
                t2_kp=gov_data.get("T2 KP", "Skipped"),
                t3_kills=gov_data.get("T3 Kills", "Skipped"),
                t3_kp=gov_data.get("T3 KP", "Skipped"),
                t4_kills=gov_data.get("T4 Kills", "Skipped"),
                t4_kp=gov_data.get("T4 KP", "Skipped"),
                t5_kills=gov_data.get("T5 Kills", "Skipped"),
                t5_kp=gov_data.get("T5 KP", "Skipped"),
                ranged_points=gov_data.get("Ranged", "Skipped"),
                dead=gov_data.get("Deads", "Skipped"),
                rss_assistance=gov_data.get("Rss Assistance", "Skipped"),
                rss_gathered=gov_data.get("Rss Gathered", "Skipped"),
                helps=gov_data.get("Helps", "Skipped"),
                city_hall_level=gov_data.get("City Hall Level", 0)
            )
            
            # Skip CH verification for governors above power threshold
            if isinstance(governor.power, int) and governor.power >= min_power:
                governor.city_hall_level = 25
                continue
                
            if governor.should_verify_ch(min_power):
                governors_needing_ch.append(governor)
                logger.info(f"Governor {governor.name} (ID: {governor.id}) needs CH verification (Power: {governor.power})")
        
        return governors_needing_ch

    def update_governor(self, gov_data: GovernorData) -> None:
        """Update an existing governor's data"""
        # Find the governor by ID
        for i, gov in enumerate(self.data_list):
            if gov["ID"] == GovernorData.intify_value(gov_data.id):
                # Update the city hall level
                self.data_list[i]["City Hall Level"] = gov_data.city_hall_level
                break

    def save(self):
        frame = pd.DataFrame(self.data_list)
        # Drop cols that contain skipped values
        frame = frame.loc[:, ~(frame == -2).any()]

        max_retries = 3
        retry_delay = 1  # seconds

        for attempt in range(max_retries):
            try:
                if self.formats.csv:
                    frame.to_csv(self.path / (self.name + ".csv"), index=False)

                if self.formats.jsonl:
                    frame.to_json(
                        self.path / (self.name + ".jsonl"),
                        index=False,
                        lines=True,
                        orient="records",
                        force_ascii=False,
                    )

                if self.formats.xlsx:
                    excel_path = self.path / (self.name + ".xlsx")
                    with pd.ExcelWriter(excel_path, engine="xlsxwriter", mode="w") as writer:
                        frame.to_excel(writer, index=False, sheet_name=self.title)
                break  # If successful, break the retry loop
                
            except PermissionError as e:
                if attempt < max_retries - 1:  # If not the last attempt
                    logger.warning(f"Permission error saving files (attempt {attempt + 1}/{max_retries}): {str(e)}")
                    time.sleep(retry_delay)  # Wait before retrying
                    continue
                else:  # Last attempt failed
                    logger.error(f"Failed to save files after {max_retries} attempts: {str(e)}")
                    # Try with a different filename as fallback
                    try:
                        new_name = self.name + "_backup"
                        if self.formats.xlsx:
                            with pd.ExcelWriter(self.path / (new_name + ".xlsx"), engine="xlsxwriter", mode="w") as writer:
                                frame.to_excel(writer, index=False, sheet_name=self.title)
                        if self.formats.csv:
                            frame.to_csv(self.path / (new_name + ".csv"), index=False)
                        if self.formats.jsonl:
                            frame.to_json(
                                self.path / (new_name + ".jsonl"),
                                index=False,
                                lines=True,
                                orient="records",
                                force_ascii=False,
                            )
                        logger.info(f"Successfully saved files with backup name: {new_name}")
                    except Exception as backup_error:
                        logger.error(f"Failed to save backup files: {str(backup_error)}")
                        raise
