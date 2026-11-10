# Astrology Engine Evaluation — v0.8 (10 Nov 2026)

## Executive decision

**Preferred production candidate: Swiss Ephemeris, conditional on obtaining and reviewing the Professional License contract for the exact app + hosted API deployment. Do not ship Swiss Ephemeris under an assumed permissive/free license.**

**Independent validation reference: JPL DE440/DE441 via NAIF SPICE/Horizons.** Use this to cross-check astronomical planetary positions and time-scale handling, not as a substitute for Vedic chart rules.

**Fallback research candidate: Astronomy Engine (MIT).** It is attractive for a proprietary commercial product, but its stated accuracy is about ±1 arcminute and it does not by itself provide the complete Vedic astrology feature set (sidereal ayanamsha policies, house conventions, divisional charts, dasha, panchanga, etc.). It must pass our domain-specific benchmark before any selection.

No production ephemeris library has been integrated in v0.8. This is a decision/research milestone, not a working Kundli engine.

## Candidate comparison

| Candidate | What it provides | Licensing / commercial implications | Suitability |
|---|---|---|---|
| Swiss Ephemeris | Astrology-oriented ephemeris toolkit; sidereal calculations and many ayanamsha options; houses and related astrology functions | Dual license: AGPL or Swiss Ephemeris Professional License. AGPL can impose source-sharing obligations on the covered application/service. Professional license contract and purchase are required before distributing/activating a public service under that route. | Best fit for a Vedic astrology product if commercial license terms are acceptable and formally secured. |
| Astronomy Engine | Sun, Moon, planets, coordinate transforms and event calculations; supports Python and Kotlin/JVM; project states about ±1 arcminute accuracy | MIT license; preserve copyright/license notice. | Strong low-friction astronomy component / possible fallback, but not a ready-made Vedic astrology engine. Must validate Moon/Ascendant sensitivity and required historical dates. |
| NASA/JPL DE440 / DE441 + NAIF SPICE | High-grade planetary/lunar ephemeris kernels and toolkit; excellent independent astronomical reference | NAIF states SPICE software and data are globally available and commercial use is allowed without fees or licensing, subject to its rules and disclaimers. | Excellent independent validation source. Integration, time scales, coordinate frames and kernel operations add engineering complexity; not a Vedic astrology rules engine. |

## Evidence reviewed

1. Swiss Ephemeris official licensing page and repository LICENSE: dual licensing is AGPL or Professional; the choice must be made before distribution or public service activation. The official repository README was updated 14 Apr 2026 and says its planetary/asteroid data files were rebuilt using JPL DE441.
2. Swiss Ephemeris documentation explains sidereal positions as tropical longitude minus ayanamsha and documents many ayanamsha choices. It also warns that differing ayanamsha definitions/precession models can produce different values.
3. Astronomy Engine official GitHub repository identifies the MIT license, supported Python and Kotlin/JVM implementations, and its stated approximate ±1 arcminute accuracy / VSOP87 and NOVAS basis.
4. JPL's DE440/DE441 documentation explains their fitted data and coverage trade-off: DE440 covers 1550–2650; DE441 spans approximately -13,200 to +17,191 and is less accurate than DE440 for the current century.
5. NAIF's official rules say commercial use of SPICE components is allowed without fees or licensing, with stated restrictions/disclaimers.

## Proposed architecture

Keep a provider-neutral internal contract:

- `EphemerisProvider`: geocentric/ecliptic planetary positions, speed, retrograde flag, distance, and source metadata.
- `TimeAndLocationResolver`: validated local birth time + IANA timezone + geocoding result -> UTC instant and coordinates. Never silently assume unknown birth time.
- `SiderealPolicy`: named ayanamsha, precession/nutation flags, true/mean node choice, and versioned policy.
- `VedicChartRules`: ascendant, house system, rashi, nakshatra/pada, divisional charts, panchanga, dasha and rounding conventions.
- `CalculationSnapshot`: immutable inputs, engine/version, ephemeris data version, rule-set version, output and audit metadata.
- `AI interpretation layer`: receives only CalculationSnapshot facts. It may explain; it may not invent missing planetary positions or silently recompute chart values.

## Required Vedic rule decisions (must be configurable and versioned)

1. Ayanamsha: Lahiri/Chitrapaksha as proposed default; retain option to compare Raman and KP.
2. Nodes: true Rahu/Ketu vs mean Rahu/Ketu.
3. House calculation: whole-sign vs Sripati / other supported bhava method. Rashi chart and bhava chart must not be conflated.
4. Dasha: Vimshottari starting balance and nakshatra boundary handling.
5. Divisional charts: D2, D3, D4, D7, D9, D10, D12, D16, D20, D24, D27, D30, D40, D45, D60 formula and sign mapping.
6. Panchanga: tithi, karana, yoga, vara and nakshatra boundaries, sunrise convention and location.
7. Birth time: unknown/approximate must be represented explicitly; do not output false precision.
8. Coordinate/time handling: IANA timezone database, historical DST/timezone changes, UTC conversion, latitude/longitude provenance.

## Benchmark gate before integration

Build at least 100 reproducible test vectors:
- 25 contemporary birth dates across India (different latitudes/longitudes/time zones where applicable).
- 25 dates around sign, nakshatra, tithi and ascendant boundaries.
- 20 historical dates spanning the supported product range.
- 15 daylight/timezone edge cases and midnight crossings.
- 15 reference cases independently checked against trusted ephemeris outputs and reviewed Vedic chart examples.

For each vector compare:
- Tropical and sidereal longitudes for Sun, Moon and planets.
- Ayanamsha value and selected policy.
- Ascendant, house cusps/bhavas, Rahu/Ketu.
- Nakshatra/pada, tithi, yoga, karana.
- Dasha balance and divisional chart placements.

Acceptance criteria:
- No unexplained mismatch; define angular tolerances per output before running the benchmark.
- Boundary tests must be exact enough to avoid wrong sign/nakshatra/tithi classification.
- All outputs must carry engine, ephemeris and rule-set versions.
- Repeated identical inputs and versions must return identical results.

## v0.8 conclusion

1. Continue toward Swiss Ephemeris as the likely production candidate **only after legal review and written Professional License confirmation for both the mobile app and hosted backend usage**.
2. Use JPL DE440/DE441 + SPICE/Horizons as independent verification reference.
3. Keep Astronomy Engine as the MIT-licensed alternative candidate, but do not mistake astronomical accuracy claims for complete Vedic astrology coverage.
4. No live Kundli calculation has been claimed or enabled in this release.

## Primary sources

- Swiss Ephemeris licensing: https://www.astro.com/swisseph/swephinfo_e.htm
- Swiss Ephemeris official repository/license: https://github.com/aloistr/swisseph
- Swiss Ephemeris sidereal documentation: https://www.astro.com/swisseph/swisseph.htm
- Astronomy Engine official repository: https://github.com/cosinekitty/astronomy
- JPL DE440/DE441: https://ssd.jpl.nasa.gov/doc/de440_de441.html
- NAIF SPICE public access: https://naif.jpl.nasa.gov/naif/public.html
- NAIF SPICE use rules: https://naif.jpl.nasa.gov/naif/rules.html
