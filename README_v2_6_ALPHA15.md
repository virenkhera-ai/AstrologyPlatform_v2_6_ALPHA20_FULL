# Astrology Platform v2.6 Alpha 15

## Changes
- Adds a Role Permissions page to the Admin Panel.
- Supports creating and editing custom admin roles through the existing backend role APIs.
- Exposes only the backend permission allowlist in the UI; the backend remains authoritative for validation.
- System roles remain read-only and cannot be edited.
- Adds a Worker Monitor page backed by `/api/v1/admin/operations/workers`.
- Displays heartbeat freshness, last batch timestamp, processed count, and last error code.
- Explicitly states that a fresh heartbeat does not prove provider connectivity.

## Verification
- Backend test suite: 119 tests passed (116 existing + 3 Alpha 15 UI integration checks).
- Admin Panel JavaScript syntax check: passed with Node.js `--check`.
- No new schema changes in this increment; Alpha 14 migration chain retained.

## Limitations
- MFA and self-service password reset are not implemented.
- Worker process supervision still must be configured on the deployment host.
- Browser-based end-to-end testing and PostgreSQL staging validation remain required.
- This is an Alpha increment, not production certification.
