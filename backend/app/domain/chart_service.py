from __future__ import annotations
import os
from datetime import date, time
from .astrology_policy import AstrologyPolicy, resolve_birth_datetime, validate_coordinates
from .ephemeris import UnconfiguredEphemeris
from .vedic_chart import classify_planets, classify_sidereal_longitude

def calculate_chart(*, birth_date: date, birth_time: time | None, timezone_name: str | None,
                    accuracy: str, latitude: float | None, longitude: float | None,
                    policy: AstrologyPolicy | None = None):
    policy = policy or AstrologyPolicy()
    policy.validate()
    instant = resolve_birth_datetime(birth_date, birth_time, timezone_name, accuracy)
    validate_coordinates(latitude, longitude)
    engine = os.getenv("ASTROLOGY_ENGINE", "unconfigured").lower()
    if engine == "swisseph":
        from .swisseph_provider import SwissEphemerisProvider
        provider = SwissEphemerisProvider(policy)
    elif engine == "unconfigured":
        provider = UnconfiguredEphemeris()
    else:
        raise RuntimeError("Unsupported astrology engine configured")
    result = provider.calculate_geocentric_positions(
        instant, latitude, longitude,
        ("SUN", "MOON", "MERCURY", "VENUS", "MARS", "JUPITER", "SATURN", "URANUS", "NEPTUNE", "PLUTO", "RAHU", "KETU"))
    houses = provider.calculate_houses(instant, latitude, longitude) if hasattr(provider, "calculate_houses") else None
    return {
        "calculation_status": "calculated",
        "timestamp_utc": instant.isoformat(),
        "ayanamsha": policy.ayanamsha,
        "node_type": policy.node_type,
        "rule_set_version": policy.rule_set_version,
        "provider": result.provider,
        "provider_version": result.provider_version,
        "ephemeris_data_version": result.ephemeris_data_version,
        "ascendant": classify_sidereal_longitude(houses["ascendant_longitude"]) if houses else None,
        "midheaven_longitude": houses["midheaven_longitude"] if houses else None,
        "house_system": policy.house_system,
        "house_cusps": houses["house_cusps"] if houses else None,
        "planets": classify_planets(result.positions),
    }
