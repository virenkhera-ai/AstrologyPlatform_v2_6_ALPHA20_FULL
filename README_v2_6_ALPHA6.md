# Astrology Platform v2.6 Alpha 6

Incremental continuation of the uploaded v2.6 Alpha 5 baseline.

- Admin UI: `/admin`
- Admin Users screen: Super Admin account creation, listing, activation/deactivation and role catalogue.
- Deactivation revokes all active sessions for that admin.
- Backend API documentation: `/docs`

Run backend tests with `pytest -q` from `backend/`. See `docs/ADMIN_SECURITY_V2_6_ALPHA6.md` for scope and limitations.

This is Alpha software, not production-ready. MFA, password reset, rate limiting, editable roles, marketing attribution integrations, PostgreSQL production testing and browser E2E remain pending.
