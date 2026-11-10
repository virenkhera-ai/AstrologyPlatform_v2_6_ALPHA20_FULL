# Astrology Platform v2.6 Alpha 12

This increment adds a production-readiness foundation on top of Alpha 11.

- API version: `2.6.0-alpha.12`
- Production defaults to `AUTO_CREATE_SCHEMA=false`; use Alembic migrations.
- `/health` is a liveness check.
- `/ready` checks database connectivity.
- New tests cover production schema defaults and readiness behavior.

This is still an Alpha build. Live PostgreSQL/provider/payment tests, full security review, supervised worker deployment and production operations validation remain outstanding. Refund-to-credit reversal is not automated because the governing refund policy has not been approved.
