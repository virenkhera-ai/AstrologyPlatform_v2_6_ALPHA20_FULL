from __future__ import annotations
from dataclasses import dataclass
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError
from datetime import date, time, datetime, timezone
from fastapi import HTTPException

SUPPORTED_AYANAMSHAS = {"LAHIRI", "RAMAN", "KP"}
SUPPORTED_NODES = {"TRUE", "MEAN"}
SUPPORTED_HOUSES = {"WHOLE_SIGN", "SRIPATI", "PLACIDUS"}

@dataclass(frozen=True)
class AstrologyPolicy:
    ayanamsha: str = "LAHIRI"
    node_type: str = "TRUE"
    house_system: str = "WHOLE_SIGN"
    rule_set_version: str = "vedic-v1"

    def validate(self):
        if self.ayanamsha not in SUPPORTED_AYANAMSHAS:
            raise ValueError("Unsupported ayanamsha")
        if self.node_type not in SUPPORTED_NODES:
            raise ValueError("Unsupported node type")
        if self.house_system not in SUPPORTED_HOUSES:
            raise ValueError("Unsupported house system")
        if not self.rule_set_version:
            raise ValueError("Rule-set version is required")

def resolve_birth_datetime(birth_date: date, birth_time: time | None,
                           timezone_name: str | None, accuracy: str) -> datetime:
    if accuracy == "unknown" or birth_time is None:
        raise HTTPException(status_code=422, detail="Exact birth time and timezone are required for time-sensitive chart calculations")
    if not timezone_name:
        raise HTTPException(status_code=422, detail="IANA timezone is required")
    try:
        tz = ZoneInfo(timezone_name)
    except ZoneInfoNotFoundError:
        raise HTTPException(status_code=422, detail="Unknown IANA timezone")
    local = datetime.combine(birth_date, birth_time)
    aware = local.replace(tzinfo=tz)
    # Detect nonexistent local wall-clock times (DST forward jumps).
    roundtrip = aware.astimezone(timezone.utc).astimezone(tz).replace(tzinfo=None)
    if roundtrip != local:
        raise HTTPException(status_code=422, detail="Birth time does not exist in the supplied timezone")
    return aware.astimezone(timezone.utc)

def validate_coordinates(latitude: float | None, longitude: float | None):
    if latitude is None or longitude is None:
        raise HTTPException(status_code=422, detail="Birth place coordinates are required for chart calculation")
    if not (-90 <= latitude <= 90 and -180 <= longitude <= 180):
        raise HTTPException(status_code=422, detail="Invalid birth coordinates")
