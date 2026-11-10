# Authentication Design — v0.3

## OTP request
- E.164 phone number validation.
- Six-digit cryptographically random OTP.
- OTP HMAC-SHA256 stored; raw code never stored.
- Five-minute validity, single-use challenge.
- Five verification attempts.
- One request per 60 seconds; maximum five requests per phone per hour.
- SMS adapter fails closed until provider implementation is configured.
- Development OTP echo exists only when `AUTH_DEV_OTP=true` and `APP_ENV != production`.

## Session
- HS256 access JWT, 30-minute default lifetime.
- `sub` contains the user ID; token type is checked.
- `/api/v1/me` and `/api/v1/me/consultants` require Bearer authentication.

## Required production hardening
- Integrate an approved Indian SMS/OTP provider and template/DLT compliance where applicable.
- Add IP/device-level throttling and abuse monitoring.
- Add refresh-token rotation, revocation and device/session management.
- Move secrets to a managed secret store.
- Remove or protect the legacy unauthenticated consultant listing route.
- Add full admin RBAC and audit logs.


## v0.4 session model
Access JWTs contain a session ID (`sid`) and are checked against `user_sessions` on every authenticated request. Refresh tokens are high-entropy opaque values; only SHA-256 hashes are persisted. Refresh rotates the stored hash, so the previous token cannot be replayed. Logout revokes the server-side session. Refresh tokens are not returned in logs. SMS delivery uses a provider interface and fails closed until a configured adapter is installed.
