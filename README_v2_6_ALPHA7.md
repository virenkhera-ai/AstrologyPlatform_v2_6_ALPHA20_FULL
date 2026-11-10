# Astrology Platform v2.6 Alpha 7 — Marketing Attribution Foundation

This release continues the supplied v2.6 Alpha 6 source tree.

## Included
- Marketing event ingestion for non-revenue app lifecycle and engagement events.
- Unique `event_id` deduplication; repeated event IDs are ignored.
- First-touch, last-touch and assisted-touch journey retrieval by pseudonymous `anonymous_id`.
- Admin-controlled platform enable/test flags and event mapping for Meta, Google, TikTok and ChatGPT attribution.
- Admin marketing summary and event-count screen.
- New Alembic migration: `20261110_marketing`.
- Client ingestion rejects `PURCHASE`, `SUBSCRIBE`, `RENEWAL` and `REFUND`; these must originate from verified server-side payment workflows.
- Strict event schema and allow-listed diagnostic metadata. Birth details, Kundli, consultation text, images and voice content are not accepted.

## API
- `POST /api/v1/marketing/events` — app/web event intake (202 accepted; duplicate IDs ignored).
- `GET /api/v1/admin/marketing/summary` — requires `marketing.manage`.
- `GET /api/v1/admin/marketing/attribution/{anonymous_id}` — requires `marketing.manage`.
- `PUT /api/v1/admin/marketing/platforms/{META|GOOGLE|TIKTOK|CHATGPT}` — requires `marketing.manage`.

## Important Alpha limitations
- Alpha 7 records events and attribution touchpoints; it does not yet dispatch events to Meta CAPI, Google, TikTok or OpenAI endpoints.
- No advertising API credentials are stored. `credential_status` remains `NOT_CONFIGURED`.
- Revenue events are deliberately blocked from client intake and are not yet wired into the verified Razorpay payment-success transaction. Do not count this release as live purchase conversion tracking.
- No ad-spend API integration or ROAS calculation is included.
- Platform switches are configuration metadata only until delivery adapters and encrypted credential vault are implemented.
- Browser/device end-to-end and PostgreSQL production tests remain outstanding.

## Verification
Run from `backend/`:

```bash
PYTHONPATH=. pytest -q
python -m compileall -q app tests
DATABASE_URL=sqlite:////absolute/path/alpha7.db alembic upgrade head
```

Alpha 7 verification in the build environment: 91 tests passed; Python compilation passed; fresh SQLite Alembic upgrade reached `20261110_marketing`; Admin Panel JavaScript syntax check passed.
