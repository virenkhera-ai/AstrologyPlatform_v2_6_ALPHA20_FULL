# Admin Panel v2.6 Alpha 5

## Delivered
- Responsive dark/gold web console at `GET /admin`.
- Admin sign-in through the existing individual admin session endpoint; bearer token is kept in `sessionStorage` and logout revokes the server session.
- Dashboard cards: total users, active subscriptions, total consultations, verified paid revenue, today's verified revenue and new users today.
- Customers: read-only customer list with public account, language, wallet totals and subscription status. Birth profile and consultation message content are intentionally excluded.
- Plans: create/edit price, paid credits, bonus credits, validity and active status.
- Offers: create/edit promo code, discount, bonus credits, eligible plan and start/end dates.
- Consultants: create/edit profile, role, specialization, languages, system instructions, knowledge configuration, model policy and activation.
- Payments and refund records: read-only operational lists. Refund initiation is deliberately not exposed in this first UI increment.
- Audit log viewer for admins with `audit.read` permission.
- Dashboard and audit APIs are protected by the existing permission dependency. Revenue aggregates only payment orders whose status is `PAID`.

## Routes
- `GET /admin`
- `GET /api/v1/admin/operations/dashboard`
- `GET /api/v1/admin/operations/audit-logs`
- Existing admin management and operations routes power the remaining screens.

## Setup
1. Configure `DATABASE_URL` and a strong `ADMIN_BOOTSTRAP_EMAIL` / `ADMIN_BOOTSTRAP_PASSWORD` in the backend environment before first startup.
2. Apply Alembic migrations for the target database.
3. Start the API with `uvicorn app.main:app --host 0.0.0.0 --port 8000` from the backend directory.
4. Open `/admin` and sign in with the bootstrap admin credentials.
5. Use HTTPS in every non-local environment. Do not expose the API publicly without TLS, rate limiting, secure secret management and a production database backup policy.

## Known limitations
- This is an Alpha admin console, not a production security certification.
- MFA, password reset, admin account/role editor, rate limiting and session-device management are not implemented.
- Dashboard consultations are currently total conversation records, not a time-windowed count of paid sessions.
- Dashboard revenue is gross verified PAID order value; refunds, taxes, gateway fees and chargebacks are not netted out.
- Marketing attribution, ad-platform integrations and spend/ROAS reporting are not included in Alpha 5.
- Customer screen is read-only; no support actions or chat transcript access are provided.
- Payment/refund screens are read-only; refund initiation/reconciliation still needs a separately tested workflow.
- Admin UI uses the existing API endpoints; full browser end-to-end testing against a configured production-like PostgreSQL/Razorpay environment remains pending.
