# Vedic Chart Components — v1.1

## Implemented calculation components
1. Sidereal planetary positions from the optional Swiss Ephemeris adapter (subject to license and binding activation).
2. Sidereal Ascendant and Midheaven via the extended house calculation API.
3. House cusp output for configured Whole Sign, Sripati or Placidus system.
4. Rashi classification from sidereal longitude (12 signs, 30 degrees each).
5. Nakshatra and Pada classification from 360° / 27 equal nakshatra segments and four equal padas per nakshatra.
6. Planet output includes longitude, rashi, rashi degree, nakshatra, pada, latitude, distance, longitude speed and retrograde status.

## Important calculation details
- Swiss Ephemeris `houses_ex()` accepts `FLG_SIDEREAL`; sidereal mode must be set with `set_sid_mode()` first.
- `ascmc[0]` is Ascendant and `ascmc[1]` is MC.
- House-system identifiers used: W = Whole Sign, S = Sripati, P = Placidus.
- Swiss Ephemeris documentation lists Whole Sign and Sripati house systems, and warns that house function behavior differs by system. For quadrant systems, cusp 1 and Ascendant normally coincide; for whole-sign they may not.
- The 27-nakshatra and 108-pada classification is implemented as equal angular divisions. Boundary convention is half-open intervals [start, end), with 0° included in Ashwini pada 1 and 360° normalized to 0°.

## Not implemented / not claimed
- Vimshottari dasha and balance at birth.
- Divisional charts (D2-D60).
- Panchanga (tithi, yoga, karana, sunrise/vara).
- Bhava-chalit and Sripati rule-specific interpretive details beyond the underlying Swiss Ephemeris cusp output.
- High-latitude fallback policy / alternative house substitution handling.
- Production reference benchmark and live licensed ephemeris integration.

## Verification
- 33 automated tests passed.
- New house adapter tests use a fake Swiss Ephemeris module. They validate adapter wiring and output transformations, not astronomical accuracy.
- Actual output accuracy still requires installed licensed library/data files and comparison against independent reference vectors.
