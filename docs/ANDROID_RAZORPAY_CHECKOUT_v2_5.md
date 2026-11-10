# Android Razorpay Checkout — v2.5

## Implemented
- Android Razorpay Checkout SDK dependency (`com.razorpay:checkout:1.6.40`).
- Plan screen creates a server-side order; the app passes only the returned order ID, amount, currency and public key ID to Checkout.
- Checkout success callback submits order ID, payment ID and signature to the authenticated backend verification endpoint.
- Backend verifies HMAC signature and fetches payment from Razorpay, checking captured status, order, amount and currency before activating the subscription.
- Failed/cancelled checkout does not activate a plan. If callback verification fails after a successful gateway payment, the app tells the user not to pay again and to refresh/contact support. Webhook remains the recovery path.

## Required configuration before live testing
1. Set `RAZORPAY_KEY_ID` and `RAZORPAY_KEY_SECRET` only on the backend. Never embed the secret in Android.
2. Configure `RAZORPAY_WEBHOOK_SECRET` and register `/api/v1/payments/razorpay-webhook` for `payment.captured`.
3. Configure Android `API_BASE_URL` to the production HTTPS API.
4. Run a Razorpay test-mode payment with a test account and confirm the webhook and app verification both activate the same order idempotently.
5. Verify Android Gradle build in Android Studio/CI with SDK 35 installed.

## Not claimed as complete
- No live Razorpay credentials were supplied; no real payment was made.
- No Android SDK/Gradle build was executed in this environment.
- No Play Store release signing, device matrix, or production payment certification was performed.
