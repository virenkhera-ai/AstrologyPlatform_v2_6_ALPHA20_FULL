# Astrology Platform v2.6 Alpha 20

Continues the exact Alpha 19 source tree.

## New in Alpha 20
- Admin Panel browser E2E smoke test with Playwright Chromium:
  - Admin page loads and login screen appears.
  - Invalid credentials are rejected.
  - Bootstrap Super Admin can sign in.
  - Dashboard renders.
  - Customers and Plans navigation works.
  - Logout returns to the login screen.
  - Browser page errors are checked.
- CI workflow upgraded to Alpha 20 and includes the browser E2E job.
- Backend API release version updated to `2.6.0-alpha.20`.
- Android app versionName updated to `0.2.6`.

## Local checks
- Backend regression suite: 129 passed.
- Python compilation: passed.
- Admin Panel JavaScript syntax: passed.
- CI YAML validation: passed.
- ZIP integrity: passed.

## External CI status
The workflow is configured but has not been run on GitHub from this environment. Therefore:
- PostgreSQL 16 migration CI result: pending external workflow run.
- Android debug APK build/artifact: pending external workflow run.
- Playwright browser E2E: test script is included; actual Chromium execution is pending external workflow run.

No live payment, production deployment, or physical-device test is claimed.
