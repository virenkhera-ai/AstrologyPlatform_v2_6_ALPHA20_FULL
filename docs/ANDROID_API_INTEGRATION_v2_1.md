# Android API Integration — v2.1

## Implemented
- Retrofit + Gson API client with OkHttp transport.
- HTTPS-only API base URL supplied through Android `BuildConfig` (`API_BASE_URL`).
- Consultant catalogue screen now loads active consultants from `GET /api/v1/consultants` rather than relying on hard-coded sample entries.
- Loading, empty and network/configuration error states.
- Android INTERNET permission and release-safe BASIC/NONE HTTP logging policy.

## Configure before running
Set `API_BASE_URL` in `android/app/build.gradle.kts` to the deployed HTTPS API origin, retaining the trailing slash. The placeholder `https://api.example.com/` is intentionally nonfunctional. Do not ship admin keys, AI keys, Razorpay secrets, or SMS credentials in the Android app.

For local emulator development, expose the backend through a trusted HTTPS development tunnel. Cleartext HTTP is intentionally not enabled in the manifest.

## Not yet implemented
OTP screens and token persistence/refresh, authenticated profile and chat APIs, payment checkout, push notifications, image/voice upload, deep links, and full UI navigation. Android SDK/Gradle build and device testing were not available in this build environment; compile and runtime verification must be performed in Android Studio before release.
