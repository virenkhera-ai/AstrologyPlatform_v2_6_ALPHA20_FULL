# Astrology Platform v2.6 Alpha 13

This increment continues from Alpha 12 and adds an Admin Panel Customer Support workspace.

- API version: `2.6.0-alpha.13`
- New Support navigation item in the dark premium Admin Panel.
- Ticket list, ticket detail, customer reply, status and priority controls.
- Uses the existing authenticated admin support APIs and `customers.support` permission enforcement.
- Existing support APIs retain customer ownership checks and admin audit logging.

## Verification

- Backend regression suite: 111 passed.
- Python compilation: verified.
- Admin Panel JavaScript syntax: verified separately.
- Fresh SQLite migration: verified.

## Remaining limitations

This is an Alpha build. Worker process supervision/heartbeat, production PostgreSQL load tests, MFA, full browser end-to-end tests, backup/restore drills and live payment/provider verification remain outstanding.
