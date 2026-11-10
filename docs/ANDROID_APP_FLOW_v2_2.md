# Android app flow v2.2

## Implemented in this milestone
- OTP request and verification screens using the backend's six-digit OTP contract.
- Access and refresh tokens stored with AndroidX EncryptedSharedPreferences (AES-256-GCM value encryption; AES-256-SIV key encryption).
- Retrofit authorization interceptor attaches the access token to authenticated calls.
- Consultant catalogue is fetched from the backend; selecting a consultant opens a basic chat screen.
- Birth profile read/update form, entitlement/credit summary, and logout action.
- Chat requests use the existing entitlement-gated backend endpoint.

## Configuration required
- Replace `https://api.example.com/` in `android/app/build.gradle.kts` with the deployed HTTPS API base URL.
- Configure a real SMS provider on the backend. The Android client does not generate or bypass OTPs.
- The backend's development OTP response must remain disabled in production.
- Set up Android SDK/Gradle in Android Studio and run a real Gradle build and device tests. No Gradle executable or wrapper is included in this environment, so an APK has not been built or verified here.

## Known limitations
- No refresh-token rotation flow is wired into the Android client yet; an expired access token currently requires a new login.
- Birth-place coordinates and timezone are not yet selected from a geocoding/place picker; optional coordinates remain unset.
- Chat history list, report screens, subscription checkout, Razorpay SDK flow, and profile image upload remain future work.
- Token storage uses EncryptedSharedPreferences, which is deprecated in newer AndroidX Security releases; plan migration to a maintained secure-storage approach before long-term production support.
- This is a development integration, not a production-ready release.
