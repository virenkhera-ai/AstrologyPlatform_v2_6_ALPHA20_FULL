# Admin Panel v2.6 Alpha 4 — Consultant & Payment Operations

## Implemented backend routes

All routes require an individual Admin Bearer session. Permissions are checked server-side.

### Consultants
- `GET /api/v1/admin/operations/consultants` — list/search/filter by activation state (`consultants.read`).
- `POST /api/v1/admin/operations/consultants` — create (`consultants.manage`).
- `PUT /api/v1/admin/operations/consultants/{id}` — update consultant profile, role label, specialization, instructions, model policy and knowledge config (`consultants.manage`).
- `POST /api/v1/admin/operations/consultants/{id}/activation` — activate/deactivate (`consultants.manage`).
- Existing consultant knowledge upload/review endpoints now require consultant permissions and the same individual Admin session.

### Payments and refunds
- `GET /api/v1/admin/operations/payments` — filter by status and user, paginated (`payments.read`).
- `GET /api/v1/admin/operations/refunds` — list recorded refunds (`payments.read`).
- `POST /api/v1/admin/operations/payments/{payment_order_id}/refund` — request a Razorpay refund (`payments.refund`).

Refund requests are restricted to locally verified `PAID` orders with a gateway payment ID. Amount must be positive and cannot exceed the captured order amount. The Razorpay response is checked for refund ID, payment ID and amount before a local record and audit event are committed.

## Security and audit
- Legacy consultant, knowledge, plan, offer, dashboard, role and audit routes were moved from the static `X-Admin-Key` check to individual Admin Bearer sessions with permission enforcement.
- Consultant create/update/activation and refund requests create Admin Audit Log records.
- Default role permissions were expanded for consultant read and finance payment access.

## Important limitations before production
- Refund creation is sent to Razorpay. If a network timeout occurs after Razorpay accepted the refund but before the API receives its response, reconcile the refund in Razorpay before retrying. Gateway idempotency/reconciliation worker is not yet implemented.
- Refund record creation does not yet reverse subscription entitlements or credits automatically. This needs a separately approved refund policy and tested partial/full-refund rules.
- Refund status synchronization/webhook handling is not yet implemented; the stored status reflects the initial Razorpay response.
- This increment contains backend APIs, not the completed visual Admin Panel.
- No live Razorpay refund has been executed; tests mock the gateway response.
- MFA, password reset, PostgreSQL production migration testing, frontend UI and end-to-end deployment remain outstanding.

## Verification
- Backend automated tests: 87 passed.
- Python compileall: passed.
- Alembic migration upgrade to `20261110_admin_refunds`: passed on a fresh temporary SQLite database.
- ZIP archive integrity: verified when packaging.
