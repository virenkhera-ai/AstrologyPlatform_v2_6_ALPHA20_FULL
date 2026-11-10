# Numerology Engine v1.6

## Scope
Adds a configurable interpretation layer and candidate-name scoring on top of the v1.5 deterministic Chaldean/Pythagorean calculations.

## Deterministic behavior
- Master-number preservation is explicit and configurable (`preserve_master_numbers`); default is reduction to a single digit.
- Compound number is retained independently of the reduced root.
- Interpretation records expose keywords, balanced-use guidance, watch-outs and a status marker that the content is tradition-based, not scientifically validated.
- Candidate-name analysis evaluates only the target system and target root/compound criteria supplied by the caller. It does not claim a name is objectively lucky or predict outcomes.
- Candidate list is limited to 1–50 entries.

## Indic-language name handling
The current scoring map is Latin A–Z only. Hindi, Tamil, Telugu and Kannada names must retain their original spelling and be paired with a user-confirmed Latin transliteration before scoring. This release intentionally does not guess transliteration: phonetic spelling variants can change the resulting numerology. A vetted transliteration library plus native-speaker validation is a later integration task.

## API additions
- `POST /api/v1/me/numerology/name-analysis`
- `POST /api/v1/me/numerology/name-recommendations`
- `POST /api/v1/me/numerology/confirm-transliteration`

All routes require an authenticated session. Request/response schemas are validated by domain functions; errors return HTTP 422.

## Interpretation governance
Descriptions are illustrative summaries of selected numerology traditions. Traditions differ, and there is no scientific evidence that name numbers determine personality, compatibility, wealth, health or life outcomes. Do not present the interpretations as medical, financial, legal or other professional advice.
