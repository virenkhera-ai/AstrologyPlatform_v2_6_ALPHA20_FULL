# v2.6 Alpha 19 — CI, PostgreSQL Migration & Android Build Gate

## Added
- GitHub Actions workflow at `.github/workflows/alpha19-ci.yml`.
- Backend regression and Python compilation job.
- Ephemeral PostgreSQL 16 service job that runs the staging preflight and full Alembic migration chain.
- Android debug APK build job using JDK 17, Android SDK 35, and Gradle 8.9 (compatible with Android Gradle Plugin 8.7.3).
- Debug APK artifact upload from CI.

## How to use
Push this source to a GitHub repository on `main`/`master`, or run the workflow manually from Actions. The PostgreSQL job uses disposable CI-only credentials and an ephemeral database. Do not replace these with production secrets.

The Android job is the first reproducible remote build gate. It does not claim a local APK was built in this environment. The build result and APK artifact will exist only after GitHub Actions actually executes successfully.

## Local verification performed for Alpha 19
- Extracted Alpha 18 FULL ZIP and preserved its source tree.
- Backend pytest suite: 129 passed.
- Python compilation: passed.
- Admin Panel inline JavaScript extracted and syntax-checked with Node.js.
- Workflow YAML parsed and checked for the expected three jobs.
- ZIP archive integrity checked after packaging.

## Not claimed
- GitHub Actions has not been executed from this chat; no CI green badge is claimed.
- PostgreSQL 16 was not available as a live server in this execution environment. The workflow provides the real staging migration test when run.
- No Android SDK or Gradle installation was available locally. No APK build is claimed; CI will build and upload it when executed.
- No physical-device, Play Store signing, live Razorpay, or provider E2E test was performed.
