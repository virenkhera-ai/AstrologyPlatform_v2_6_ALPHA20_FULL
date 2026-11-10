# Astrology Platform v2.2

This package continues the v2.1 full source tree. See `AstrologyPlatform_v1_9/docs/BUILD_STATUS_v2_2.md` and `ANDROID_APP_FLOW_v2_2.md` for implementation and verification boundaries.

Backend regression command:

```bash
cd AstrologyPlatform_v1_9/backend
DATABASE_URL=sqlite:////tmp/astro_v22_test.db AUTO_CREATE_SCHEMA=false PYTHONPATH=. pytest -q
```

Configure the Android HTTPS API base URL before building in Android Studio. This package does not contain a verified APK.
