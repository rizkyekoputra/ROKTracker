from dataclasses import dataclass
from pydantic import BaseModel
from typing import List, Optional
from enum import StrEnum


class ScanItems(StrEnum):
    ID = "ID"
    NAME = "Name"
    POWER = "Power"
    KILLPOINTS = "Killpoints"
    ALLIANCE = "Alliance"
    T1_KILLS = "T1 Kills"
    T2_KILLS = "T2 Kills"
    T3_KILLS = "T3 Kills"
    T4_KILLS = "T4 Kills"
    T5_KILLS = "T5 Kills"
    RANGED = "Ranged"
    DEATHS = "Deaths"
    ASSISTANCE = "Assistance"
    GATHERED = "Gathered"
    HELPS = "Helps"


class ScanPreset(BaseModel):
    name: str
    selections: List[ScanItems]


@dataclass
class ScanOptions:
    id: bool = True
    name: bool = True
    power: bool = True
    killpoints: bool = True
    alliance: bool = True
    t1_kills: bool = True
    t2_kills: bool = True
    t3_kills: bool = True
    t4_kills: bool = True
    t5_kills: bool = True
    ranged: bool = True
    deaths: bool = True
    assistance: bool = True
    gathered: bool = True
    helps: bool = True


def scan_preset_to_scan_options(preset: ScanPreset) -> dict:
    """Convert a ScanPreset to a dictionary of scan options"""
    options = {
        "ID": False,
        "Name": False,
        "Power": False,
        "Killpoints": False,
        "Alliance": False,
        "T1 Kills": False,
        "T2 Kills": False,
        "T3 Kills": False,
        "T4 Kills": False,
        "T5 Kills": False,
        "Ranged": False,
        "Deads": False,
        "Rss Assistance": False,
        "Rss Gathered": False,
        "Helps": False,
    }
    
    for selection in preset.selections:
        if selection == ScanItems.ID:
            options["ID"] = True
        elif selection == ScanItems.NAME:
            options["Name"] = True
        elif selection == ScanItems.POWER:
            options["Power"] = True
        elif selection == ScanItems.KILLPOINTS:
            options["Killpoints"] = True
        elif selection == ScanItems.ALLIANCE:
            options["Alliance"] = True
        elif selection == ScanItems.T1_KILLS:
            options["T1 Kills"] = True
        elif selection == ScanItems.T2_KILLS:
            options["T2 Kills"] = True
        elif selection == ScanItems.T3_KILLS:
            options["T3 Kills"] = True
        elif selection == ScanItems.T4_KILLS:
            options["T4 Kills"] = True
        elif selection == ScanItems.T5_KILLS:
            options["T5 Kills"] = True
        elif selection == ScanItems.RANGED:
            options["Ranged"] = True
        elif selection == ScanItems.DEATHS:
            options["Deads"] = True  # Note: UI uses Deaths but scanner expects Deads
        elif selection == ScanItems.ASSISTANCE:
            options["Rss Assistance"] = True  # Note: UI uses Assistance but scanner expects Rss Assistance
        elif selection == ScanItems.GATHERED:
            options["Rss Gathered"] = True  # Note: UI uses Gathered but scanner expects Rss Gathered
        elif selection == ScanItems.HELPS:
            options["Helps"] = True
    
    return options
