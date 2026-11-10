# Astrology Engine Adapter — v1.0

## What is implemented
- Optional Swiss Ephemeris Python adapter behind `ASTROLOGY_ENGINE=swisseph`.
- Configurable sidereal mode selection for Lahiri, Raman and KP.
- UTC Julian Day conversion from validated UTC timestamp.
- Geocentric sidereal longitude, latitude, distance, longitude speed and retrograde flag for Sun, Moon and classical/outer planets.
- Rahu selection supports TRUE or MEAN node; Ketu is calculated as the opposite node.
- Provider/version/data-version metadata is returned.
- Adapter is disabled by default and fails closed unless the deployment explicitly sets `ASTROLOGY_LICENSE_ACKNOWLEDGED=true`.

## Critical licensing note
Astrodienst requires a choice between AGPL and its Professional License before distributing software containing Swiss Ephemeris or activating a public service using it. The Professional License requires purchase and signed contract. Official license information:
https://www.astro.com/swisseph/swephinfo_e.htm

Do not assume the Python wrapper has the same license as the underlying Swiss Ephemeris. The commonly used `pyswisseph` PyPI package declares AGPLv3:
https://pypi.org/project/pyswisseph/

A newer `pysweph` distribution says Swiss Ephemeris licensing conditions must be fulfilled; it also requires separate review of its wrapper terms:
https://pypi.org/project/pysweph/

Therefore:
- No Swiss Ephemeris package is bundled or installed by this project.
- No professional license has been purchased or verified.
- The adapter is a technical integration scaffold only.
- Before production, legal review must cover the core library, wrapper/binding, ephemeris data files, server-side hosted service, Android distribution and any redistribution.
- If wrapper terms do not permit the selected commercial model, implement a thin native C interface against the licensed official library or choose a permissively licensed alternative after benchmark.

## Not yet implemented
- Ascendant and house cusp calculation.
- Bhava chart and divisional charts.
- Nakshatra/pada and tithi/yoga/karana classification.
- Vimshottari dasha and balance at birth.
- Complete chart snapshot persistence and versioned rule registry.
- Reference benchmark against 100 verified cases.
- Real ephemeris test against installed licensed data files.

## Verification
Automated backend tests: 29 passed. Adapter tests use a fake Swiss Ephemeris interface; this proves mapping/guard behavior only, not astronomical accuracy.
