# Build Status v1.8

- Added provider-neutral AI benchmark case schema and adapter runner.
- Added automatic checks for required concepts, forbidden claims, and unavailable-calculation acknowledgement.
- Added latency, token usage, and optional cost estimation using operator-supplied current rates.
- Added human review placeholders; no automatic quality score or provider winner is fabricated.
- Added benchmark corpus guidance for 50–100 reviewed cases across six supported languages and safety categories.
- Automated backend tests: 66 passed.
- No live OpenAI/Gemini calls were made; live provider latency, cost, quality, and model selection remain unverified.
- Astrology engine licensing/reference validation, native Android app completion, production moderation, PostgreSQL live testing, and deployment remain outstanding.
