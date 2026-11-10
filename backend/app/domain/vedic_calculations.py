"""Deterministic Vedic astrology calculations; rule-set versioned and provider-agnostic.

Convention: one Vimshottari year = 365.2425 days (mean Gregorian year).
Longitudes are sidereal degrees in [0, 360). Divisional chart mappings are
implemented as explicit Parashari-style sign mappings; interpretation is out of scope.
"""
from __future__ import annotations
from datetime import datetime, timedelta, timezone
from math import floor
from typing import Iterable

RULE_SET_VERSION = "vedic-core-1.2.0"
DASHA_YEAR_DAYS = 365.2425
NAKSHATRA_SPAN = 360.0 / 27.0
DASHA_SEQUENCE = (
    ("Ketu", 7), ("Venus", 20), ("Sun", 6), ("Moon", 10),
    ("Mars", 7), ("Rahu", 18), ("Jupiter", 16), ("Saturn", 19),
    ("Mercury", 17),
)
DASHA_TOTAL = 120
RASHIS = ("Mesha", "Vrishabha", "Mithuna", "Karka", "Simha", "Kanya",
          "Tula", "Vrischika", "Dhanu", "Makara", "Kumbha", "Meena")


def _utc(dt: datetime) -> datetime:
    if dt.tzinfo is None:
        raise ValueError("datetime must be timezone-aware")
    return dt.astimezone(timezone.utc)


def _add_days(dt: datetime, days: float) -> datetime:
    return dt + timedelta(days=days)


def vimshottari_dasha(moon_sidereal_longitude: float, birth_instant: datetime,
                      *, include_antardasha: bool = True) -> dict:
    """Return birth balance and first 120-year mahadasha cycle with subperiods."""
    if not 0 <= float(moon_sidereal_longitude) < 360:
        raise ValueError("Moon longitude must be in [0, 360)")
    birth = _utc(birth_instant)
    lon = float(moon_sidereal_longitude)
    nak_index = min(26, floor(lon / NAKSHATRA_SPAN))
    fraction_elapsed = (lon - nak_index * NAKSHATRA_SPAN) / NAKSHATRA_SPAN
    fraction_remaining = 1.0 - fraction_elapsed
    lord_index = nak_index % 9
    ordered = [DASHA_SEQUENCE[(lord_index + i) % 9] for i in range(9)]
    first_lord, first_years = ordered[0]
    first_balance_years = first_years * fraction_remaining
    cursor = birth
    periods = []
    for idx, (lord, years) in enumerate(ordered):
        duration_years = first_balance_years if idx == 0 else float(years)
        end = _add_days(cursor, duration_years * DASHA_YEAR_DAYS)
        item = {"lord": lord, "duration_years": duration_years,
                "start_utc": cursor.isoformat(), "end_utc": end.isoformat(),
                "is_birth_balance": idx == 0}
        if include_antardasha:
            subperiods = []
            # Antardashas are calculated against the FULL Mahadasha duration.
            # For the birth Mahadasha, clip the already elapsed portion so the
            # first returned subperiod is the one active at the birth instant.
            full_years = float(years)
            elapsed_years = full_years - duration_years if idx == 0 else 0.0
            md_full_start = _add_days(cursor, -elapsed_years * DASHA_YEAR_DAYS)
            sub_cursor = md_full_start
            sub_start_index = next(i for i, pair in enumerate(DASHA_SEQUENCE) if pair[0] == lord)
            for j in range(9):
                sub_lord, sub_years = DASHA_SEQUENCE[(sub_start_index + j) % 9]
                sub_duration = full_years * sub_years / DASHA_TOTAL
                sub_end = _add_days(sub_cursor, sub_duration * DASHA_YEAR_DAYS)
                clipped_start = max(sub_cursor, cursor)
                clipped_end = min(sub_end, end)
                if clipped_end > clipped_start:
                    subperiods.append({"lord": sub_lord,
                                       "duration_years": (clipped_end - clipped_start).total_seconds() / (DASHA_YEAR_DAYS * 86400),
                                       "start_utc": clipped_start.isoformat(),
                                       "end_utc": clipped_end.isoformat(),
                                       "is_birth_balance": idx == 0 and sub_cursor < cursor})
                sub_cursor = sub_end
            if subperiods:
                subperiods[-1]["end_utc"] = end.isoformat()
            item["antardashas"] = subperiods
        periods.append(item)
        cursor = end
    return {"rule_set_version": RULE_SET_VERSION, "system": "Vimshottari",
            "year_convention_days": DASHA_YEAR_DAYS, "birth_utc": birth.isoformat(),
            "moon_sidereal_longitude": lon, "janma_nakshatra_index": nak_index,
            "janma_nakshatra_lord": first_lord,
            "nakshatra_elapsed_fraction": fraction_elapsed,
            "birth_balance_years": first_balance_years,
            "mahadashas": periods}


def _sign_index(longitude: float) -> tuple[int, float]:
    lon = float(longitude) % 360.0
    sign = int(lon // 30)
    return sign, lon - sign * 30.0


def divisional_sign(longitude: float, division: int) -> int:
    """Return zero-based D-chart sign for D2, D3, D9 or D10."""
    if division not in (2, 3, 9, 10):
        raise ValueError("Supported divisional charts: D2, D3, D9, D10")
    sign, degree = _sign_index(longitude)
    part = min(division - 1, int(degree / (30.0 / division)))
    odd_sign = sign % 2 == 0  # Mesha is the first/odd sign.
    if division == 2:
        # Hora: odd signs Leo then Cancer; even signs Cancer then Leo.
        return (4 if (part == 0) == odd_sign else 3)
    if division == 3:
        return (sign + (0, 4, 8)[part]) % 12
    if division == 9:
        # Movable: same sign; fixed: 9th from it; dual: 5th from it.
        start = sign if sign % 3 == 0 else (sign + (8 if sign % 3 == 1 else 4)) % 12
        return (start + part) % 12
    if division == 10:
        # Odd signs start from themselves; even signs start from 9th.
        start = sign if odd_sign else (sign + 8) % 12
        return (start + part) % 12
    raise AssertionError("unreachable")


def calculate_divisional_chart(positions: Iterable, division: int) -> dict:
    if division not in (2, 3, 9, 10):
        raise ValueError("Supported divisional charts: D2, D3, D9, D10")
    planets = []
    for p in positions:
        body = p["body"] if isinstance(p, dict) else p.body
        longitude = p["longitude_degrees"] if isinstance(p, dict) else p.longitude_degrees
        sign = divisional_sign(longitude, division)
        planets.append({"body": body, "sign_index": sign, "sign": RASHIS[sign]})
    return {"chart": f"D{division}", "rule_set_version": RULE_SET_VERSION,
            "planets": planets}


def calculate_panchanga(sun_sidereal_longitude: float, moon_sidereal_longitude: float) -> dict:
    """Calculate tithi, yoga and karana only; sunrise/vara are location-time dependent."""
    sun = float(sun_sidereal_longitude) % 360.0
    moon = float(moon_sidereal_longitude) % 360.0
    elongation = (moon - sun) % 360.0
    tithi_number = min(30, int(elongation / 12.0) + 1)
    yoga_arc = (sun + moon) % 360.0
    yoga_number = min(27, int(yoga_arc / NAKSHATRA_SPAN) + 1)
    karana_number = min(60, int(elongation / 6.0) + 1)
    yoga_names = ("Vishkambha", "Priti", "Ayushman", "Saubhagya", "Shobhana", "Atiganda",
                  "Sukarma", "Dhriti", "Shoola", "Ganda", "Vriddhi", "Dhruva", "Vyaghata",
                  "Harshana", "Vajra", "Siddhi", "Vyatipata", "Variyana", "Parigha",
                  "Shiva", "Siddha", "Sadhya", "Shubha", "Shukla", "Brahma", "Indra", "Vaidhriti")
    if karana_number == 1:
        karana = "Kimstughna"
    elif karana_number >= 58:
        karana = ("Shakuni", "Chatushpada", "Naga")[karana_number - 58]
    else:
        karana = ("Bava", "Balava", "Kaulava", "Taitila", "Garaja", "Vanija", "Vishti")[(karana_number - 2) % 7]
    paksha = "Shukla" if tithi_number <= 15 else "Krishna"
    paksha_tithi = tithi_number if tithi_number <= 15 else tithi_number - 15
    return {"rule_set_version": RULE_SET_VERSION,
            "tithi": {"number": tithi_number, "paksha": paksha, "paksha_tithi": paksha_tithi},
            "yoga": {"number": yoga_number, "name": yoga_names[yoga_number - 1]},
            "karana": {"number": karana_number, "name": karana},
            "sun_moon_elongation_degrees": elongation,
            "yoga_sum_degrees": yoga_arc,
            "not_calculated": ["vara", "sunrise", "sunset", "local_panchanga_day"]}
