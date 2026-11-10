# Astrology Platform v2.6 Alpha 3

This increment is based on `AstrologyPlatform_v2_6_ALPHA2_FULL.zip` and adds initial admin-management APIs for customer, plan and promotional-offer operations.

## New admin-management API routes

All routes below require an authenticated admin bearer session. The authenticated role must have the named permission.

- `GET /api/v1/admin/management/customers` — paginated customer list with filters and wallet/subscription summary (`customers.read`).
- `GET /api/v1/admin/management/customers/{user_id}` — customer profile, wallet, subscription records, credit ledger and payment metadata (`customers.read`). It deliberately excludes birth-profile details and chat message contents.
- `POST /api/v1/admin/management/customers/{user_id}/status` — activate/deactivate customer (`customers.support`). Body: `{"is_active": true|false}`.
- `GET /api/v1/admin/management/plans` — all plans including inactive (`plans.read`).
- `POST /api/v1/admin/management/plans` and `PUT /api/v1/admin/management/plans/{plan_id}` — create/update price, paid credits, bonus credits, validity and activation (`plans.manage`).
- `GET /api/v1/admin/management/offers` — all offers including inactive/expired (`offers.read`).
- `POST /api/v1/admin/management/offers` and `PUT /api/v1/admin/management/offers/{offer_id}` — create/update discount, bonus credits, date window, plan eligibility and activation (`offers.manage`).

Mutating customer status, plans and offers creates admin audit records. The role seed catalogue now grants Operations plan management, Marketing offer management, and Support customer support/read permissions. System role permissions are refreshed from the code defaults during startup seeding.

## Important compatibility/security status

- Existing legacy admin endpoints in `main.py` (including some consultant/knowledge/dashboard/role/audit routes and legacy plan/offer routes) have not all been migrated to bearer-session permission enforcement in this increment. They still use the prior `ADMIN_API_KEY` dependency where configured. Do not expose these legacy endpoints publicly; full migration is a follow-up security milestone.
- No visual web Admin Panel is included yet.
- Customer profile API intentionally omits birth profile and chat content to reduce exposure of sensitive consultation data.
- This is an alpha development increment, not production-ready. Run Alembic migrations against a backed-up database before deployment; do not rely on `AUTO_CREATE_SCHEMA` in production.

## Verification

- Backend test suite: 84 passed.
- Python source compilation: verified during packaging.
- Live database/PostgreSQL, browser UI, production authentication hardening, MFA, and payment-provider end-to-end tests are not part of this increment.
