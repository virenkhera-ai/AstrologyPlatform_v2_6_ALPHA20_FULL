# Build Status — v2.5

## Implemented
- Razorpay Android Standard Checkout SDK dependency updated to 1.6.41.
- Android plan purchase now requests an order from the authenticated backend and opens Razorpay Checkout with server-returned order metadata.
- Payment success callback posts the order ID, payment ID and signature to the authenticated backend verification endpoint.
- Existing backend verification checks signature, fetches payment from Razorpay, and checks order ID, amount, currency and captured status before activating the subscription.
- Failed/cancelled checkout does not activate a plan. Existing plan replacement still occurs only after verified payment.
- Payment verification uncertainty is surfaced without telling the customer to pay again; webhook remains the recovery route.

## Validation performed
- Backend regression suite: 81 passed.
- Python compilation: passed.
- ZIP archive integrity: passed.

## Not validated / external dependencies
- Android Gradle build was not run because Gradle/Android SDK are not installed in this environment.
- No Razorpay credentials were supplied; no live or test payment was made.
- Device lifecycle tests, Play Store signing, and production webhook delivery remain pending.
- Admin offer graphical management UI remains pending; v2.4 exposes authenticated offer create/update APIs and Android customer-facing offer display.

## Required before payment testing
- Configure `RAZORPAY_KEY_ID`, `RAZORPAY_KEY_SECRET`, and `RAZORPAY_WEBHOOK_SECRET` on the backend only.
- Set the Android `API_BASE_URL` to the HTTPS backend endpoint.
- Register the Razorpay `payment.captured` webhook to `/api/v1/payments/razorpay-webhook`.
- Test the payment callback and webhook together; verify repeated notifications do not create duplicate subscriptions/credit grants.
