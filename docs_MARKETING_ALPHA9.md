# v2.6 Alpha 9 — Marketing Delivery Hardening

## Included
- Fernet-encrypted credential vault for Meta, Google GA4 and TikTok credentials.
- Credential write API never returns secret values; audit records only credential field names.
- Credential encryption requires `MARKETING_CREDENTIAL_ENCRYPTION_KEY` and fails closed when absent.
- DB-backed retry scheduling with exponential backoff (30 seconds, doubling, capped at 1 hour) and an eight-attempt dead-letter state.
- Standalone worker: `cd backend && python -m app.domain.marketing_worker`.
- Credential status endpoint for Admin diagnostics.

## Required environment
Generate a Fernet key once and store it in a production secret manager:

```bash
python -c 'from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())'
```

Set `MARKETING_CREDENTIAL_ENCRYPTION_KEY` before using the credential vault. **Do not rotate or lose this key without a planned decrypt/re-encrypt migration**, otherwise stored credentials cannot be recovered.

Apply migrations with `alembic upgrade head`. Run the worker as a supervised process (systemd/container orchestration); do not expose it as a public endpoint. Keep platform configs in test mode until provider-specific test events are verified.

## API
- `PUT /api/v1/admin/marketing/platforms/{platform}/credentials` — encrypted credential write; platform-specific allowlist; no secret echo.
- `GET /api/v1/admin/marketing/credential-status` — configured status only.
- Existing delivery diagnostics remain available at `/api/v1/admin/marketing/deliveries`.

## Limitations
- No real advertiser account credentials were supplied; live provider acceptance is not verified.
- ChatGPT remains attribution-only; no public conversion API is assumed.
- Worker is a single-process polling worker, not a distributed queue. Use one worker instance until DB-level claim/locking is implemented and tested for the selected production database.
- Provider-specific Meta/Google/TikTok payload compliance and app-event matching still require live test events and account-side diagnostics.
- Ad spend APIs and ROAS spend ingestion are not included.
