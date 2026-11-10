# v2.6 Alpha 12 — Production Readiness Foundation

## Changes
- API version advanced to `2.6.0-alpha.12`.
- `/health` remains a liveness endpoint and does not depend on database availability.
- `/ready` performs `SELECT 1` and returns HTTP 503 when the database cannot be reached.
- Automatic SQLAlchemy `create_all` is disabled by default when `APP_ENV=production` or `APP_ENV=prod`.
- Local development retains the convenience default; `AUTO_CREATE_SCHEMA` remains an explicit override.

## Production deployment rules
1. Set `APP_ENV=production`.
2. Keep `AUTO_CREATE_SCHEMA` unset or set it to `false`.
3. Run Alembic migrations as a separate deployment step: `alembic upgrade head`.
4. Configure PostgreSQL, secrets, HTTPS, backups, monitoring and a supervised worker process.
5. Verify `/health` and `/ready` after deployment.

## Important limitations
This increment does not certify the application as production-ready. It does not perform live PostgreSQL, Razorpay, Meta, Google, TikTok, SMS or AI-provider tests. Refund-to-credit reversal remains intentionally undefined pending an explicit business/refund policy; no automatic wallet or subscription reversal is introduced here.
