# Promotional Offers & Payment Order Rules — v2.4

## Active offer catalogue
- `GET /api/v1/offers` returns only active offers whose start/end window contains server UTC time.
- Optional `plan_id` limits results to global offers or offers assigned to that plan.
- Admin creates/updates offers with `X-Admin-Key` through `/api/v1/admin/offers`.
- Offers may provide one percentage discount OR one fixed discount, plus optional bonus credits.
- Start/end timestamps are evaluated by the backend; client clocks do not decide eligibility.

## Payment integrity
- `POST /api/v1/payments/orders` accepts `plan_id` and optional `offer_id`.
- Backend validates offer status, date window, and plan scope; it calculates the payable amount itself.
- The order stores the offer reference and bonus-credit snapshot. Later admin edits do not change an already-created order.
- Plan activation remains restricted to verified Razorpay captured payment and server-side signature/order/amount/currency checks.
- Existing immediate-replacement semantics remain: only after verified payment does the new plan replace the old one.

## Mobile app
- Plans screen fetches currently active offers and displays discount, extra credits and offer end timestamp.
- The selected offer ID is sent with order creation. No client-calculated amount is trusted.
- Native Razorpay Android Checkout UI/callback is not included yet; app currently creates a secure order only. Complete native checkout requires adding the verified SDK version, implementing `PaymentResultListener`, passing the server order ID/key/amount, and posting callback fields to `/api/v1/payments/verify`.

## Limitations
- Offer CRUD is API-only; a graphical Admin offer editor is pending.
- No coupon stacking, per-user redemption caps, campaign usage limits, or targeted cohorts yet.
- Razorpay live credentials/webhook configuration and real-money test are pending.
