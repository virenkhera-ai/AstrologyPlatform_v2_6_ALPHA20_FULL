# Astrology + Numerology Platform v2.3

This source release extends v2.2 with Android chat history, plan catalogue, credit ledger views, and deterministic subscription-expiry enforcement.

## Run backend tests

```bash
cd backend
PYTHONPATH=. DATABASE_URL=sqlite:////tmp/astro_platform_test.db AUTO_CREATE_SCHEMA=false pytest -q
```

## Android

Open `android/` in Android Studio. Configure `API_BASE_URL` in `android/app/build.gradle.kts` to your HTTPS backend. Build and device verification are still required; no APK is included.

## Payment safety

The Android Plans screen creates a Razorpay order through the backend. It does not mark a plan active. The backend only activates credits after checkout signature verification plus a gateway status/amount/currency check, or a verified captured-payment webhook. Native Android checkout UI is a pending integration.

See `docs/BUILD_STATUS_v2_3.md` for scope and limitations.
