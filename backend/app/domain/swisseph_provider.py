from __future__ import annotations
import os
from datetime import datetime, timezone
from .ephemeris import EphemerisResult, PlanetPosition
from .astrology_policy import AstrologyPolicy

_BODY_IDS = {
    "SUN": "SUN", "MOON": "MOON", "MERCURY": "MERCURY", "VENUS": "VENUS",
    "MARS": "MARS", "JUPITER": "JUPITER", "SATURN": "SATURN",
    "URANUS": "URANUS", "NEPTUNE": "NEPTUNE", "PLUTO": "PLUTO",
    "RAHU": "MEAN_NODE", "KETU": "MEAN_NODE",
}

class SwissEphemerisProvider:
    """Optional adapter. Deployment must separately satisfy Astrodienst licensing."""
    provider_name = "swisseph"

    def __init__(self, policy: AstrologyPolicy, swe_module=None):
        if os.getenv("ASTROLOGY_LICENSE_ACKNOWLEDGED", "false").lower() != "true":
            raise RuntimeError("Swiss Ephemeris disabled: confirm the applicable Astrodienst license before activation")
        if swe_module is None:
            try:
                import swisseph as swe_module
            except ImportError as exc:
                raise RuntimeError("Swiss Ephemeris Python binding is not installed") from exc
        self.swe = swe_module
        self.policy = policy
        self._configure()

    def _configure(self):
        modes = {
            "LAHIRI": self.swe.SIDM_LAHIRI,
            "RAMAN": self.swe.SIDM_RAMAN,
            "KP": self.swe.SIDM_KRISHNAMURTI,
        }
        self.swe.set_sid_mode(modes[self.policy.ayanamsha], 0, 0)
        ephe_path = os.getenv("SWISSEPH_DATA_PATH")
        if ephe_path:
            self.swe.set_ephe_path(ephe_path)

    def calculate_geocentric_positions(self, timestamp_utc: datetime,
            latitude: float, longitude: float, bodies: tuple[str, ...]) -> EphemerisResult:
        if timestamp_utc.tzinfo is None:
            raise ValueError("Timestamp must be timezone-aware")
        utc = timestamp_utc.astimezone(timezone.utc)
        hour = utc.hour + utc.minute / 60 + (utc.second + utc.microsecond / 1e6) / 3600
        jd_ut = self.swe.julday(utc.year, utc.month, utc.day, hour, self.swe.GREG_CAL)
        flags = self.swe.FLG_SWIEPH | self.swe.FLG_SPEED | self.swe.FLG_SIDEREAL
        result = []
        for body in bodies:
            if body == "KETU":
                continue
            key = _BODY_IDS.get(body)
            if key is None:
                continue
            if body == "RAHU" and self.policy.node_type == "TRUE":
                body_id = self.swe.TRUE_NODE
            else:
                body_id = getattr(self.swe, key)
            values, retflags = self.swe.calc_ut(jd_ut, body_id, flags)
            lon = float(values[0]) % 360
            speed = float(values[3])
            result.append(PlanetPosition(
                body=body, longitude_degrees=lon,
                latitude_degrees=float(values[1]),
                distance_au=float(values[2]),
                speed_longitude_deg_per_day=speed,
                is_retrograde=speed < 0))
        # Ketu is exactly opposite Rahu for the selected node policy.
        if "KETU" in bodies:
            rahu = next((x for x in result if x.body == "RAHU"), None)
            if rahu:
                result.append(PlanetPosition(
                    body="KETU", longitude_degrees=(rahu.longitude_degrees + 180) % 360,
                    latitude_degrees=-rahu.latitude_degrees,
                    distance_au=None,
                    speed_longitude_deg_per_day=rahu.speed_longitude_deg_per_day,
                    is_retrograde=rahu.is_retrograde))
        return EphemerisResult(
            provider=self.provider_name,
            provider_version=str(getattr(self.swe, "version", "unknown")),
            ephemeris_data_version=os.getenv("SWISSEPH_DATA_VERSION", "deployment-managed"),
            timestamp_utc=utc, positions=tuple(result))


    def calculate_houses(self, timestamp_utc: datetime, latitude: float,
                         longitude: float) -> dict:
        if timestamp_utc.tzinfo is None:
            raise ValueError("Timestamp must be timezone-aware")
        utc = timestamp_utc.astimezone(timezone.utc)
        hour = utc.hour + utc.minute / 60 + (utc.second + utc.microsecond / 1e6) / 3600
        jd_ut = self.swe.julday(utc.year, utc.month, utc.day, hour, self.swe.GREG_CAL)
        house_codes = {"WHOLE_SIGN": b"W", "SRIPATI": b"S", "PLACIDUS": b"P"}
        cusps, ascmc = self.swe.houses_ex(
            jd_ut, self.swe.FLG_SIDEREAL, latitude, longitude,
            house_codes[self.policy.house_system])
        # pyswisseph exposes 12 cusps for Python indexing; ascmc[0] is Ascendant.
        return {
            "ascendant_longitude": float(ascmc[0]) % 360,
            "midheaven_longitude": float(ascmc[1]) % 360,
            "house_system": self.policy.house_system,
            "house_cusps": [float(x) % 360 for x in cusps],
        }
