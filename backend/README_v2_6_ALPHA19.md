# Astrology Platform v2.6 Alpha 19

## Scope
Continues the exact Alpha 18 source tree. Adds CI build infrastructure rather than claiming unavailable local infrastructure tests:
- Backend regression and Python compilation job.
- PostgreSQL 16 service-backed Alembic migration job.
- Android debug APK CI build using JDK 17, Android SDK 35 and Gradle 8.9.
- Debug APK artifact upload from GitHub Actions.

## Verification
- Backend tests: **129 passed**.
- Python compilation: passed.
- Admin Panel JavaScript syntax: passed.
- CI workflow: YAML parsed; expected jobs verified.
- ZIP integrity: verified.

## Important status
The workflow is authored but has not been run from GitHub in this environment. Therefore PostgreSQL staging migration and Android APK build remain **pending external CI execution**. No APK or live deployment is claimed.

See `docs_CI_POSTGRES_ANDROID_ALPHA19.md`.
