# v2.6 Alpha 2 — Secure Admin Identity Foundation

## Added
- Individual admin accounts (`admin_users`) with email identity and active/inactive state.
- Password hashing using PBKDF2-HMAC-SHA256 (310,000 iterations) with a random 16-byte salt.
- Revocable admin sessions (`admin_sessions`); only a SHA-256 hash of the bearer token is stored.
- Eight-hour admin session expiry and server-side logout/revocation.
- Role catalogue seeded for Super Admin, Operations, Finance, Marketing and Support.
- Permission dependency helper for endpoint-level RBAC enforcement.
- Admin account creation endpoint restricted to `admins.manage`.
- Login success and denied-attempt audit events.
- Corrected Alpha 1 migration dependency to point to the merge revision (`20261110_merge_heads`).

## Bootstrap
Set `ADMIN_BOOTSTRAP_EMAIL` and a strong `ADMIN_BOOTSTRAP_PASSWORD` before the first startup. Both values are optional; without them no initial admin user is created. After the first administrator has been provisioned, remove these variables from the deployment environment and rotate any deployment secrets.

## Endpoints
- `POST /api/v1/admin/auth/login`
- `GET /api/v1/admin/auth/me`
- `POST /api/v1/admin/auth/logout`
- `POST /api/v1/admin/auth/users` (requires `admins.manage`)

Use `Authorization: Bearer <access_token>` for authenticated admin endpoints.

## Important limitations
- Alpha 2 establishes admin identity/session primitives and a permission dependency. Existing legacy admin endpoints still use the legacy `ADMIN_API_KEY` guard until each endpoint is migrated to explicit permissions.
- The roles are seeded with initial permission sets; a full role/permission editor UI is not included.
- No password reset, MFA, email verification, brute-force throttling, IP allowlisting, or admin invitation workflow yet.
- Do not expose the admin API publicly until production hardening and endpoint-by-endpoint permission migration are complete.
- Production should use Alembic migrations; do not rely on `AUTO_CREATE_SCHEMA`.

## Verification performed
- Python syntax compilation: all backend Python files passed.
- Existing backend suite: 81 passed.
- Admin auth smoke test: login 200, identity 200, admin creation 201, logout 200, revoked session rejected with 401.
- Android Gradle build and live payment testing are not part of this increment.
