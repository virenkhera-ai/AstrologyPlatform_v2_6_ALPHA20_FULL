# v2.6 Alpha 11 — Support Ticketing & AI Usage Telemetry

## Included
- Authenticated customer support ticket creation, listing and ticket detail. A customer can access only their own tickets.
- Admin support queue, ticket detail, replies, status and priority updates, guarded by `customers.support` permission.
- Admin actions for ticket replies/status changes are written to the existing admin audit log.
- Provider token telemetry is captured from successful OpenAI Chat Completions `usage` and Gemini `usageMetadata` responses during consultations.
- Token telemetry stores provider, returned model, input/output/total token counts, consultant and conversation references. It does not store prompts, birth profile data, Kundli details or chat content.
- Admin-only aggregate endpoint: `GET /api/v1/admin/analytics/ai-provider-usage?days=30`.
- Alembic migration `20261110_alpha11` creates support ticket, ticket message and provider usage tables.

## API endpoints
- `POST /api/v1/me/support/tickets`
- `GET /api/v1/me/support/tickets`
- `GET /api/v1/me/support/tickets/{ticket_id}`
- `GET /api/v1/admin/support/tickets`
- `GET /api/v1/admin/support/tickets/{ticket_id}`
- `POST /api/v1/admin/support/tickets/{ticket_id}/reply`
- `PATCH /api/v1/admin/support/tickets/{ticket_id}`
- `GET /api/v1/admin/analytics/ai-provider-usage`

## Limitations / next work
- There is no graphical ticketing screen yet; the endpoints are ready for Admin Panel integration.
- AI cost is deliberately `null` unless provider-specific rate configuration is added. Token counts are actual response metadata when returned by the provider; they are not estimated from message length.
- Token telemetry is written after a successful provider response and successful chat transaction. Failed calls are not charged or counted here.
- No automatic refund reconciliation or background worker supervisor is included in this increment.
- PostgreSQL production and live-provider usage tests remain outstanding.
