# Astrology Platform v2.6 Alpha 17

## Scope
- Continues the v2.6 Alpha 16 source tree; no replacement scaffold was introduced.
- Closes the anonymous consultant-directory access gap: `GET /api/v1/consultants` now requires a valid, active, non-revoked customer session.
- Keeps public health/readiness semantics separate from authenticated product data.
- Adds regression coverage for anonymous denial and authenticated consultant discovery.
- Updates API version metadata to `2.6.0-alpha.17`.

## Verification
- Backend regression suite: 125 tests passed.
- Python compilation: checked for all backend Python files.
- Admin Panel inline JavaScript syntax: checked with Node.js.
- Admin API no-cache response headers: regression-tested.
- Fresh SQLite Alembic migration: checked with the packaged migration chain.
- Admin HTML JavaScript syntax: checked where applicable.
- ZIP integrity: checked after packaging.

## Security notes
- Consultant list now requires the same customer bearer-session validation used by other signed-in app routes.
- Revoked, expired, missing, or inactive user sessions are rejected by the existing `current_user` dependency.
- This change does not certify the full application as production-ready.

## Remaining production gates
- PostgreSQL staging migration, concurrency, and backup/restore drill.
- Android Gradle build and device-level end-to-end tests.
- Browser E2E for every Admin Panel module and every role/permission combination.
- MFA, login rate limiting, password reset, and independent penetration test.
- Real Razorpay test-mode checkout/refund/reconciliation and live-provider event delivery.
- TLS reverse-proxy, CSP review, secret rotation, encrypted off-host backups, monitoring and restore drill.
