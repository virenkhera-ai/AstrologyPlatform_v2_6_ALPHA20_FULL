# Alpha 20 Admin Panel Browser E2E

The Playwright smoke suite is `e2e/admin-panel.spec.cjs` at repository root.
GitHub Actions starts an isolated SQLite-backed FastAPI server with a CI-only
bootstrap administrator, installs Chromium, and runs the suite.

Covered user journey:
1. Open `/admin` and verify login screen.
2. Submit an incorrect password and verify rejection.
3. Sign in with the CI-only bootstrap Super Admin.
4. Verify Overview dashboard loads.
5. Navigate to Customers and Plans.
6. Sign out and verify the app shell is hidden.

The CI credentials are disposable test-only values. Do not reuse them outside CI.
The test does not use production customer data or payment credentials.
