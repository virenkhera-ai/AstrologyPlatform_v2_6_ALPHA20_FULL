# Astrology Platform v2.6 Alpha 8 — Marketing Delivery & Verified Purchase Events

This increment continues the Alpha 7 source tree.

## Implemented
- Marketing delivery outbox with unique `(event_id, platform)` constraint, attempt counters, provider response code and sanitized error code.
- Purchase event creation from the server-verified Razorpay checkout verification and `payment.captured` webhook paths only.
- Purchase event is emitted only when the customer has a previously recorded marketing-consented touchpoint. It inherits campaign identifiers from that consented touchpoint; it does not export phone, email, birth data, Kundli or consultation content.
- Idempotent Purchase event key `purchase:<razorpay_payment_id>` prevents duplicate purchase conversion creation on repeated callbacks/webhooks.
- Meta Conversions API, GA4 Measurement Protocol and TikTok Events API delivery adapters, configured through backend environment secrets.
- ChatGPT is explicitly UTM/attribution-only. No unsupported public conversion API is invented or called.
- Admin delivery queue, status inspection and manual batch processing endpoints.
- Admin Marketing screen shows delivery queue and verified Purchase event mapping.
- Live dispatch is blocked while Test Mode is enabled. Missing credentials are marked BLOCKED; transient network errors are RETRY. Retry processing is capped at 8 attempts.
- Delivery payloads contain only event ID/name/time, pseudonymous anonymous ID, currency and value.

## New API
- `GET /api/v1/admin/marketing/deliveries` — `marketing.manage`
- `POST /api/v1/admin/marketing/deliveries/process` — `marketing.manage`, processes up to 100 queued deliveries per call.
- Existing platform config endpoint now controls `PURCHASE` mapping.

## Environment secrets
Set these only on the backend server:
- `META_PIXEL_ID`, `META_CAPI_ACCESS_TOKEN`, optional `META_TEST_EVENT_CODE`
- `GA4_MEASUREMENT_ID`, `GA4_API_SECRET`
- `TIKTOK_PIXEL_CODE`, `TIKTOK_ACCESS_TOKEN`

Do not put credentials in Android, frontend JavaScript, source control, or admin API responses. This Alpha uses environment variables, not yet an encrypted Admin credential vault.

## Important limitations
- Provider adapters have unit-level validation and missing-credential tests; no real Meta/Google/TikTok account credentials or live delivery have been supplied, so real provider acceptance is NOT verified.
- Test Mode deliberately blocks dispatch; provider-specific test routing and end-to-end validation remain future work.
- ChatGPT conversion API integration is not implemented; only UTM campaign attribution is retained.
- No ad-spend APIs, ROAS reconciliation, automated background worker, exponential backoff scheduler, credential vault, or webhook delivery receipts yet. Admin-triggered batch processing is provided for Alpha.
- Google/TikTok/Meta API versions and event requirements must be revalidated against each provider's current official documentation before production enablement.
- PostgreSQL production tests and full browser/device E2E remain outstanding.

## Verification
From `backend/`:
```bash
PYTHONPATH=. pytest -q
python -m compileall -q app tests
DATABASE_URL=sqlite:////absolute/path/alpha8.db alembic upgrade head
```
Build verification: 96 tests passed; Python compilation passed; fresh SQLite migration reached `20261110_mkt_delivery`; Admin Panel JavaScript syntax passed.
