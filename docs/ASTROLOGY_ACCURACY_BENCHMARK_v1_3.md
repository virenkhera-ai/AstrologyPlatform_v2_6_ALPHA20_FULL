# Astrology Accuracy Benchmark — v1.3

## Purpose
Separate software correctness (unit tests) from astronomical/astrological accuracy (independent reference comparisons). Passing unit tests is not evidence that a chart is accurate.

## Fixture requirements
Each validated fixture must record: unique case ID; exact local birth datetime and IANA timezone; latitude/longitude and coordinate source; ayanamsha and version; true/mean node policy; house system; ephemeris engine and data-file version; reference source/version; reviewer and verification date; expected outputs and field-specific tolerances. Preserve source evidence for each reference case.

## Comparison modes
- `exact`: categorical fields such as sign, nakshatra, lord or house assignment.
- `numeric`: absolute numeric tolerance.
- `angular_degrees`: circular angular distance, including wraparound at 0/360 degrees.

Missing fields, unsupported comparison types, calculation exceptions and empty check sets do not pass. Draft/unverified fixtures are excluded from the accuracy denominator.

## 100-case acceptance plan
Build a minimum 100-case independently reviewed set spanning all 12 signs, nakshatra/pada boundaries, retrograde/direct motion, node policy, house systems, timezone offsets/DST, leap days, high latitudes, and birth times near sign/house transitions. Include edge cases rather than only evenly distributed ordinary charts. Use at least two independent references where feasible; record disagreements rather than silently selecting one.

## Current status
The framework and fixture template are implemented, but no independent validated reference cases have been populated. Therefore the benchmark intentionally reports `insufficient_reference_data` and no accuracy percentage. No claim of 100-case accuracy is made.

## Running
Use `run_benchmark(fixtures_path, calculator)` from the backend. The calculator must accept one fixture `input` object and return a dictionary with the paths declared in `checks`.

## v1.4 hardening

The benchmark runner now excludes a case from the accuracy denominator unless all of the following are present: a unique non-empty case ID, an input object, at least one check, and provenance containing source, reference version, reviewer, and verification date. A calculator must return a mapping/object; malformed calculator output is recorded as an error rather than silently compared. A 100% score on a single fixture is a fixture pass rate, not a claim of general astrological accuracy. Reference fixtures must be independently verified and must never be fabricated to inflate the score.
