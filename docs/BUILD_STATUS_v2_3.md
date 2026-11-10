# Build Status v2.3

## Scope delivered
- Android chat-history screen connected to the authenticated conversation-list API.
- History rows show consultant display name only (no role/specialization subtitle), matching the product rule.
- Selecting a history row loads that conversation's stored messages and continues the same conversation ID.
- Android plans screen loads active plan catalogue and current entitlement.
- Android can request a server-side Razorpay order. This does **not** activate credits; activation still requires verified captured payment.
- Credit transaction screen displays paid/bonus deltas, event type, description and timestamp.
- Backend now materializes due subscription expiry and writes expiry ledger entries before denying history/chat access.
- API history response includes consultant display name only as the history identity field.

## Verification
- Backend automated tests: 78 passed.
- Python compilation: passed.
- ZIP archive CRC/integrity: passed.
- Android Gradle build: not run (Gradle/Android SDK are not available in this build environment).

## Explicit limitations
- Razorpay Android native checkout SDK and payment callback UI are not integrated yet. The Plans screen only creates an order; the app must not represent an order as a successful purchase.
- Refund UI/workflow and reconciliation remain pending.
- Live PostgreSQL, SMS, Razorpay, AI-provider and physical-device end-to-end tests have not been run.
- No APK is included; this is a source ZIP development build.
