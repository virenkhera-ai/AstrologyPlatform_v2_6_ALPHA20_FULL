# Astrology Platform v2.6 Alpha 11

This increment extends the Alpha 10 baseline with customer support ticket APIs, admin ticket handling with audit logging, and provider-returned AI token usage telemetry.

- Backend API version: `2.6.0-alpha.11`
- New migration: `20261110_alpha11`
- New tables: `support_tickets`, `support_ticket_messages`, `ai_provider_usage`
- Automated backend tests: 106 passed in the supplied local test run.
- Fresh SQLite Alembic migration: passed.

See `docs/ADMIN_SUPPORT_AI_USAGE_V2_6_ALPHA11.md` for endpoints, behavior and limitations.

This remains an Alpha build. The visual support UI, production PostgreSQL verification, live provider checks, refund reconciliation and supervised background worker deployment remain outstanding.
