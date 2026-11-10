# Astrology Platform v2.6 Alpha 4

This increment extends the v2.6 Alpha 3 source baseline with secured Consultant Management and Payment/Refund Operations APIs.

See `docs/ADMIN_PANEL_v2_6_ALPHA4.md` for endpoint permissions, verification results and production limitations.

## Run backend tests

```bash
cd backend
python -m pip install -r requirements.txt
PYTHONPATH=. pytest -q
```

## Admin authentication

Configure a bootstrap account using `ADMIN_BOOTSTRAP_EMAIL` and a strong `ADMIN_BOOTSTRAP_PASSWORD`, start the backend, then log in through `POST /api/v1/admin/auth/login`. Use the returned Bearer token for Admin API calls. Do not expose bootstrap credentials or Razorpay secrets in the Android app.

## Migration

Run `alembic upgrade head` using the configured `DATABASE_URL` before production startup. Production should set `AUTO_CREATE_SCHEMA=false`.

## Production status

Alpha 4 is not production-ready. Refund reconciliation, entitlement reversal policy, frontend Admin UI, MFA/password reset, live Razorpay verification and PostgreSQL deployment testing remain open.
