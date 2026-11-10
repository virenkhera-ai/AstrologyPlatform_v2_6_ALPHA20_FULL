# v2.6 Alpha 6 — Admin account controls

## Included
- Admin Users screen in `/admin`, protected by `admins.manage`.
- List admin accounts with assigned role, active status and last login.
- Create admin accounts with a system role and a password of at least 12 characters.
- Activate/deactivate admin accounts.
- Deactivation revokes all active sessions for the target account.
- Prevent self-deactivation and prevent deactivation of the last active Super Admin.
- Role catalogue is viewable to administrators with `admins.manage`; system roles remain fixed in this increment.
- All account creation/status changes create admin audit records.
- Existing customer support status endpoint remains permission-protected by `customers.support`.

## API
- `GET /api/v1/admin/auth/users`
- `GET /api/v1/admin/auth/roles`
- `POST /api/v1/admin/auth/users`
- `PATCH /api/v1/admin/auth/users/{admin_user_id}/status`

## Security notes
- Only a Super Admin (the only default role with `*`) can access account management.
- Passwords are hashed using PBKDF2-HMAC-SHA256 with per-password random salt.
- Admin access tokens are stored hashed server-side; deactivation revokes existing sessions.
- Temporary passwords must be shared through a secure channel. Self-service password reset, forced password rotation, MFA, rate limiting and device/session management are not yet implemented.
- Role definitions are system-managed and not editable from the UI in Alpha 6.
- Use HTTPS, a production database, secret management, backups and rate limiting before deployment.

## Not included
- No Meta/Google/TikTok/OpenAI Ads event dispatch or attribution engine is claimed in Alpha 6.
- No ad platform spend/ROAS reporting.
- PostgreSQL production and browser E2E tests remain pending.
