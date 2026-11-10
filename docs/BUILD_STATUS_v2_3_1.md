# Build Status v2.3.1

- Corrected history access: plan validity only.
- Corrected new-chat access: valid plan AND positive credits.
- Structured 402 errors: `CREDITS_EXHAUSTED` and `PLAN_EXPIRED_OR_MISSING`.
- Entitlement endpoint now exposes separate history/chat access reasons.
- Android checks entitlement before send and prompts to view plans when blocked.
- Backend automated tests: 79 passed.
- Android Gradle build and device testing not run.
- Active offer CMS and native Razorpay checkout not implemented yet.
