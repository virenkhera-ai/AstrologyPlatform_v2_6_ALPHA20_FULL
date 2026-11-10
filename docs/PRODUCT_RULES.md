# Product Rules — Confirmed

- AI-only consultants in V1; no real human marketplace.
- Consultant profiles are configurable: display name, photo, role label, specialization, languages, system instructions and knowledge configuration.
- Consultant profile role labels use terms such as `Astrologist` and `Numerologist`; chat history rows show consultant name only.
- Logged-in users can browse consultants even without an active plan.
- While plan validity is active, chat history remains visible even when credits reach zero.
- When credits reach zero, block new messages immediately; show available plans/offers when the user tries to send.
- When plan validity expires, lock old chat history and block new consultations regardless of remaining credits.
- Unused paid and bonus credits expire at plan expiry; a verified new purchase restores access.
- If a new plan is purchased before the current plan expires, replace the old plan immediately after payment verification; expire remaining old credits.
- Plan duration is 30 days (one-month commercial plan); unused paid and bonus credits expire at expiry.
- When a new plan is purchased while an old plan is active, the new plan replaces it immediately; remaining old credits expire.
- New plan activation and old-plan replacement must occur only after payment is verified.
- Previous messages are retained in storage but access is entitlement-gated.
- Plans are configurable; initial reference examples: ₹199/200 credits, ₹499/600+100 bonus, ₹799/1000+200 bonus.
- Credit ledger must retain transaction type, timestamp, amount, consultant/context and references.
- Astro99 screenshots are the primary UI/UX and workflow reference; do not add unnecessary UI labels or redesign elements.
