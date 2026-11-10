# Astrology Platform v2.6 Alpha 18

## Scope
- Continues the v2.6 Alpha 17 source tree; no replacement scaffold was introduced.
- Adds a redacted staging/production environment preflight.
- Requires PostgreSQL for staging/production, rejects `AUTO_CREATE_SCHEMA=true`, and checks that JWT, OTP HMAC, and Admin API secrets are non-placeholder values of at least 32 characters.
- Requires `MARKETING_CREDENTIAL_ENCRYPTION_KEY` when live marketing provider credentials are configured.
- Adds a staging-only Alembic migration wrapper and an operational runbook.
- Updates API version metadata to `2.6.0-alpha.18`.

## Verification completed
- Backend automated suite: **129 tests passed** (125 existing + 4 Alpha 18 tests).
- Python compilation: passed.
- Fresh SQLite Alembic migration chain: passed; head `20261110_worker_heartbeat`.
- Admin Panel inline JavaScript syntax: passed with Node.js.
- Staging preflight positive smoke test: 6/6 checks passed using synthetic, non-production values.
- ZIP integrity: verified after packaging.

## Important limitations
- No PostgreSQL server was available in this environment. The preflight validates configuration only; it does not prove PostgreSQL connectivity or a real PostgreSQL migration. PostgreSQL staging migration, concurrency, backup/restore, and load tests remain release gates.
- The Android project currently has Gradle build files but no Gradle Wrapper (`gradlew`, `gradlew.bat`, or `gradle/wrapper/*`) and no Android SDK configured here. No APK build is claimed. A pinned wrapper and Android SDK/device are required for reproducible build and device testing.
- Browser-based E2E was not run. JavaScript syntax checking is not browser interaction testing.
- No live Razorpay, Meta, Google, TikTok, or AI provider transaction was performed.

## Staging usage
From `backend/`, configure secrets through a deployment secret manager and run:

```sh
python -m ops.staging_preflight
APP_ENV=staging sh ops/run_staging_migrations.sh
```

Take a verified backup before migration. Do not use the staging wrapper against production. See `backend/docs_STAGING_RUNBOOK_ALPHA18.md` for details.
