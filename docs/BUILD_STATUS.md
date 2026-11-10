# Build Status — v1.4

## Current milestone
Astrology accuracy benchmark hardening.

## Completed in v1.4
- Tightened benchmark eligibility: unique case ID, input object, non-empty checks, and complete provenance (source, reference version, reviewer, verification date) are mandatory.
- Invalid calculator return types are recorded as errors.
- Added regression tests for provenance gating and malformed calculator output.
- Full backend automated test suite: 45 passed.

## Important limitations
- No independently validated 100-case reference dataset has been supplied; no general accuracy percentage is claimed.
- Swiss Ephemeris adapter remains opt-in and has not been validated against a live licensed ephemeris installation.
- No commercial Swiss Ephemeris or Python binding license has been purchased/verified.
- PostgreSQL, live SMS, Razorpay, live AI provider, Android build/APK, and production deployment remain unverified/not completed.
