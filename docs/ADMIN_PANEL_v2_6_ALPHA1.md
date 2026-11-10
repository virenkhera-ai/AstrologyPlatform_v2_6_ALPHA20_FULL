# v2.6 Alpha 1 — Admin Control Foundation

## Included in this increment
- Admin dashboard summary API: users, verified-payment revenue, active subscriptions, consultations.
- System role catalogue seeded on first read: Super Admin, Operations, Finance, Marketing, Support.
- Admin audit-log storage and read API.
- Alembic migration for role and audit tables.
- Product entitlement rule corrected: chat-history visibility follows plan validity, not remaining credits.

## API
All current admin endpoints are gated by the existing `ADMIN_API_KEY` header:
- `GET /api/v1/admin/dashboard`
- `GET /api/v1/admin/roles`
- `GET /api/v1/admin/audit-logs?limit=100`

## Important security limitation
This is an alpha foundation, not production-ready RBAC. The existing single `ADMIN_API_KEY` still acts as the admin gate; role records are a catalogue and are not yet enforced per individual administrator. Admin identity/login, granular permission enforcement, secret vault, IP/session controls and complete mutation audit instrumentation remain required before internet-facing production deployment. Do not expose this admin API publicly without network restrictions.

## Verification
Backend regression suite and new API-level tests are recorded in the release notes. Android build and live payment-provider verification are separate gates.
