# Backend API — Foundation v0.3

## Local development
```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
# Configure JWT_SECRET, OTP_HMAC_SECRET and DATABASE_URL
uvicorn app.main:app --reload
```

For local OTP flow only, set `AUTH_DEV_OTP=true` and keep `APP_ENV=development`.
The response then includes `development_otp` for local testing. Never enable this in production.
Production OTP delivery is intentionally fail-closed until an approved SMS provider is configured.

## Database
PostgreSQL is supported via `DATABASE_URL`. Run migrations:
```bash
alembic upgrade head
```
Do not use `AUTO_CREATE_SCHEMA=true` in production.

## Authentication endpoints
- `POST /api/v1/auth/request-otp` — E.164 phone number; 60-second resend cooldown and 5 requests/hour per phone.
- `POST /api/v1/auth/verify-otp` — verifies single-use 6-digit OTP; 5-minute expiry and 5 attempts.
- `GET /api/v1/me` — requires Bearer access token.
- `GET /api/v1/me/consultants` — authenticated browsing; does not require a paid plan.

Access tokens are short-lived JWTs. Refresh-token rotation and SMS-provider integration remain future work.
The admin API key remains a bootstrap-only mechanism and must not be exposed to the Android client.

## Tests
```bash
python -m pytest -q
```

## Not production-ready
No production SMS provider, refresh-token flow, Razorpay integration, subscription purchase flow,
chat entitlement enforcement, AI provider, astrology/numerology calculation engines, or deployment
hardening is included yet. Do not accept real payments or deploy this milestone as production.


## Admin Panel (v2.6 Alpha 5)

After configuring the bootstrap admin environment variables and applying migrations, open `/admin` in the browser. See `../docs/ADMIN_PANEL_v2_6_ALPHA5.md` for scope and limitations.
