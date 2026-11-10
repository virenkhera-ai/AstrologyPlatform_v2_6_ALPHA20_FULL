# Numerology Engine v1.5

## Scope

This release adds deterministic Chaldean and Pythagorean Latin-letter name calculations, DOB-based Lo Shu grid construction, calendar-year Personal Year calculation, and bounded candidate-name comparison.

## Calculation conventions

- Chaldean mapping: A/I/J/Q/Y=1; B/K/R=2; C/G/L/S=3; D/M/T=4; E/H/N/X=5; U/V/W=6; O/Z=7; F/P=8. No letter is assigned 9.
- Pythagorean mapping: A through I map 1 through 9 and the sequence repeats for J through Z.
- Name input currently counts ASCII A-Z letters only. Spaces, punctuation and digits are ignored. Non-Latin scripts are not transliterated; names with no ASCII letters are rejected rather than silently miscalculated.
- Compound totals are retained; root values are reduced to a single digit. Master-number preservation is not applied in this version.
- Birth Day is the calendar day of month. Life Path is the sum of all digits in DDMMYYYY, then reduced to one digit for the root.
- Lo Shu uses the conventional layout `4 9 2 / 3 5 7 / 8 1 6`. DOB digits are counted; zero is excluded. The API reports counts, missing/repeated numbers and complete rows/columns/diagonals, not interpretive claims.
- Personal Year uses day + month + digits of the supplied calendar year (or current server date year if not supplied), reduced to one digit. This is explicitly the calendar-year convention, not a birthday-to-birthday convention.

## API additions

- `GET /api/v1/me/numerology/name`: signed-in user's saved profile name under both systems.
- `POST /api/v1/me/numerology/compare-names`: authenticated JSON body `{"names":["Name One","Name Two"]}`; accepts 1–20 candidates and returns both systems for each.
- `GET /api/v1/me/numerology`: retains prior birth-number fields and adds Personal Year, full Lo Shu structure and engine version.

## Validation

Unit tests cover mapping, deterministic reductions, Lo Shu layout and zero handling, stable existing Chaldean result, input validation and bounded comparison. These tests establish implementation consistency, not scientific validity or proof that numerology predicts real-world outcomes. Interpretations remain tradition-based and must be clearly presented as such.

## Not yet implemented

- Unicode transliteration for Hindi/Tamil/Telugu/Kannada names.
- Vowel/consonant subnumbers, soul urge/personality/expression variants under a separately documented convention.
- Master-number preservation profiles and alternative Personal Year conventions.
- Interpretation library, name-correction recommendations and AI narrative layer.
- Independent tradition/reference review for every numerology convention.
