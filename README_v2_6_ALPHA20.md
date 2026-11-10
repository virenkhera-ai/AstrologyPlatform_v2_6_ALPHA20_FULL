# Astrology Platform v2.6 Alpha 20

Alpha 20 continues the Alpha 19 source tree.

## Delivered
- Playwright Chromium browser E2E suite for Admin Console login/logout and primary navigation.
- CI workflow with four jobs: backend regression, PostgreSQL 16 migrations, Android debug APK build, and Admin Panel browser E2E.
- Backend API version `2.6.0-alpha.20`.
- Android app `versionName` `0.2.6`.

## Local verification
- Backend automated tests: **131 passed**.
- Python compilation: passed.
- Admin Panel inline JavaScript syntax: passed.
- Playwright E2E script JavaScript syntax: passed.
- CI workflow YAML parsing and four-job structure: passed.
- ZIP integrity: verified.

## Pending external execution
GitHub Actions has not been executed from this chat environment. PostgreSQL CI migration, Android APK artifact generation, and actual Chromium browser E2E remain pending the first workflow run. No live payment, production deployment, or device test is claimed.

See `backend/README_v2_6_ALPHA20.md` and `backend/docs_ADMIN_E2E_ALPHA20.md`.
