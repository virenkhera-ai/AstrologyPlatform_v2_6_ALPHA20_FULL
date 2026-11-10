from __future__ import annotations

RASHIS = ("Mesha", "Vrishabha", "Mithuna", "Karka", "Simha", "Kanya",
          "Tula", "Vrischika", "Dhanu", "Makara", "Kumbha", "Meena")
NAKSHATRAS = (
    "Ashwini","Bharani","Krittika","Rohini","Mrigashira","Ardra","Punarvasu",
    "Pushya","Ashlesha","Magha","Purva Phalguni","Uttara Phalguni","Hasta",
    "Chitra","Swati","Vishakha","Anuradha","Jyeshtha","Mula","Purva Ashadha",
    "Uttara Ashadha","Shravana","Dhanishta","Shatabhisha","Purva Bhadrapada",
    "Uttara Bhadrapada","Revati")

def classify_sidereal_longitude(longitude: float) -> dict:
    lon = float(longitude) % 360.0
    rashi_index = int(lon // 30)
    nak_span = 360.0 / 27.0
    nak_index = min(26, int(lon // nak_span))
    within = lon - nak_index * nak_span
    pada = min(4, int(within / (nak_span / 4.0)) + 1)
    return {
        "longitude": lon,
        "rashi_index": rashi_index,
        "rashi": RASHIS[rashi_index],
        "rashi_degree": lon - rashi_index * 30.0,
        "nakshatra_index": nak_index,
        "nakshatra": NAKSHATRAS[nak_index],
        "pada": pada,
    }

def classify_planets(positions) -> list[dict]:
    return [{"body": p.body, **classify_sidereal_longitude(p.longitude_degrees),
             "latitude": p.latitude_degrees, "distance_au": p.distance_au,
             "speed_longitude_deg_per_day": p.speed_longitude_deg_per_day,
             "is_retrograde": p.is_retrograde} for p in positions]
