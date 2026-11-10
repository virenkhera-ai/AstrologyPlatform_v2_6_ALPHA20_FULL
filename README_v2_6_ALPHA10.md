# Astrology Platform v2.6 Alpha 10 — Business Analytics & System Health

Continues the v2.6 Alpha 9 source tree. Adds an integrated Analytics screen to the existing Admin Panel and read-only, permission-protected reporting APIs.

## Added Admin Panel screen
- Business Analytics: verified revenue, net revenue after recorded refunds, paid orders, daily revenue, plan performance.
- AI Usage: message counts and credits consumed by usage type and consultant.
- Marketing Analytics: campaign-level event counts and attributed verified purchase value.
- System Health: operational counters and explicit dependency-check status.

## Added APIs
- `GET /api/v1/admin/analytics/business?days=30` — `dashboard.read`
- `GET /api/v1/admin/analytics/marketing?days=30` — `marketing.manage`
- `GET /api/v1/admin/analytics/system-health` — `dashboard.read`

## Reporting definitions and limitations
- Revenue counts only `PAID` payment orders with verified payment status.
- Net revenue subtracts refund records currently marked `PROCESSED` or `COMPLETED`; gateway reconciliation is not implemented.
- AI usage currently reports messages and credits. Token counts/provider cost are not persisted by the current AI gateway, so no fabricated AI cost estimate is shown.
- Marketing reports show attributed event and verified purchase values. ROAS is intentionally not calculated until ad-spend APIs are connected.
- System health does not claim provider connectivity or worker health; these are explicitly marked `not_checked` / `not_verified`.
- No birth profile, Kundli or consultation content is included in analytics responses.
- No schema change in this increment; no new Alembic migration is required.

## Verification
- Backend automated tests: 102 passed.
- Python compilation: passed.
- Admin Panel JavaScript syntax: passed with Node.js `--check`.
- Fresh SQLite Alembic migration: run separately during packaging verification.

## Production limitations
This is still Alpha software. PostgreSQL production load testing, real provider connectivity, background worker supervision, gateway refund reconciliation, AI token-cost telemetry and full browser/device end-to-end tests remain outstanding.
