from __future__ import annotations
from dataclasses import dataclass
from typing import Protocol
from datetime import datetime

@dataclass(frozen=True)
class PlanetPosition:
    body: str
    longitude_degrees: float
    latitude_degrees: float
    distance_au: float | None
    speed_longitude_deg_per_day: float | None
    is_retrograde: bool | None

@dataclass(frozen=True)
class EphemerisResult:
    provider: str
    provider_version: str
    ephemeris_data_version: str
    timestamp_utc: datetime
    positions: tuple[PlanetPosition, ...]

class EphemerisProvider(Protocol):
    def calculate_geocentric_positions(self, timestamp_utc: datetime,
            latitude: float, longitude: float, bodies: tuple[str, ...]) -> EphemerisResult: ...

class UnconfiguredEphemeris:
    provider_name = "unconfigured"
    def calculate_geocentric_positions(self, timestamp_utc, latitude, longitude, bodies):
        raise RuntimeError("No licensed ephemeris provider is configured; chart calculation is disabled")
