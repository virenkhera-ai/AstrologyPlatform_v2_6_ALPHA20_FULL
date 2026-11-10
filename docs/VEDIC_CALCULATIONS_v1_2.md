# Vedic calculation components — v1.2

## Scope
This milestone adds deterministic, provider-agnostic calculation functions. It does not certify a complete Kundli, nor does it provide interpretive predictions.

## Vimshottari Dasha
- Input: Moon sidereal longitude in degrees `[0, 360)` and timezone-aware birth instant.
- Nakshatra span: `360 / 27` degrees; Janma Nakshatra lord is selected by Nakshatra index modulo nine.
- Sequence and durations: Ketu 7, Venus 20, Sun 6, Moon 10, Mars 7, Rahu 18, Jupiter 16, Saturn 19, Mercury 17 years (120-year cycle).
- Birth balance is proportional to the untraversed fraction of the Janma Nakshatra.
- Antardasha durations are derived from the full Mahadasha duration; the birth Mahadasha's elapsed portion is clipped so the returned timeline begins at birth.
- Year convention: 365.2425 days. This is an explicit software convention, not a claim that every Jyotisha tradition uses the same civil-date convention.
- Output timestamps are UTC. Local display conversion belongs in the API/presentation layer.

## Divisional charts
Implemented sign mapping only for:
- D2 Hora
- D3 Drekkana
- D9 Navamsa
- D10 Dasamsa

The mappings are encoded as deterministic traditional rules. They require practitioner/reference-case validation before being used for customer-facing interpretation. D4-D60 are not implemented in this version.

## Panchanga
Calculated from sidereal longitudes:
- Tithi: Moon-Sun elongation divided into 30 sectors of 12 degrees.
- Karana: elongation divided into 60 half-tithi sectors of 6 degrees.
- Yoga: sum of sidereal Sun and Moon longitudes divided into 27 sectors of 13 degrees 20 minutes.

Not calculated: Vara, sunrise, sunset, local Panchanga day, and event transition timestamps. Those require location, timezone, date-specific solar-event calculation and explicit day-boundary policy.

## Accuracy and activation boundaries
- Unit tests use synthetic longitudes and datetimes.
- No live Swiss Ephemeris execution or independent astronomical reference fixture is included.
- Swiss Ephemeris remains disabled by default pending commercial licensing review for both the core and Python binding.
- Do not label the current output as a fully validated Kundli or publish predictive interpretations as verified facts.
