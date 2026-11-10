# v2.6 Alpha 18 — Staging & Build Verification Runbook

## What this increment adds
- A redacted staging/production environment preflight (`python -m ops.staging_preflight`).
- A staging-only Alembic migration wrapper (`ops/run_staging_migrations.sh`).
- Regression tests for PostgreSQL URL enforcement, disabled automatic schema creation,
  minimum secret strength, and marketing-vault key requirements.

## Staging preflight
From `backend/`, configure `APP_ENV=staging`, a PostgreSQL `DATABASE_URL`,
`AUTO_CREATE_SCHEMA=false`, and unique random secrets of at least 32 characters for
`JWT_SECRET`, `OTP_HMAC_SECRET`, and `ADMIN_API_KEY`.

If any live marketing delivery credential is configured, also configure
`MARKETING_CREDENTIAL_ENCRYPTION_KEY`. Keep all secrets in the deployment secret
manager; never commit `.env` files or paste secrets into support chats.

Run:

```sh
python -m ops.staging_preflight
```

The command reports only pass/fail and redacted explanations. It never prints secret values.

## Apply migrations to staging only

```sh
APP_ENV=staging python -m ops.staging_preflight
APP_ENV=staging sh ops/run_staging_migrations.sh
```

Take a database backup before migration. Verify `/ready` after migration and run the
backend test suite against a dedicated staging database. Do not point this command at
production; production migration approval and backup/restore verification remain a
separate operator-controlled release step.

## Android build gate

The current source tree contains Gradle Kotlin build files but does not include the
Gradle Wrapper (`gradlew`, `gradlew.bat`, `gradle/wrapper/*`) and no Android SDK
configuration is bundled. A reproducible Android build therefore cannot be certified
from this archive alone. On a machine with Android Studio/SDK and a pinned Gradle
Wrapper, run `./gradlew :app:assembleDebug` and record the Gradle, JDK, SDK, and build
result. Device-level login, chat, and Razorpay test-mode checks are still required.

## Verification completed for Alpha 18
- Backend automated suite: see README Alpha 18.
- Python compilation: see README Alpha 18.
- Admin Panel JavaScript syntax: see README Alpha 18.
- ZIP integrity: verified after packaging.

## Not certified by this increment
- No live PostgreSQL staging server was available in this environment; actual DB
  connectivity, migration, concurrency, and backup/restore drills remain pending.
- No Android Gradle Wrapper/SDK was available; no APK build is claimed.
- No browser E2E browser binary was available; JavaScript syntax is not browser E2E.
- No live Razorpay or marketing provider transaction was performed.
