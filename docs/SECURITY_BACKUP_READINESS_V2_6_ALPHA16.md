# v2.6 Alpha 16 — Security & Backup Readiness

## Browser/API security headers
The API now emits baseline browser security headers. `/admin` and `/api/v1/admin/*`
responses are marked `Cache-Control: no-store`. HSTS is emitted only when the
application sees an HTTPS request. If TLS terminates at a reverse proxy, configure
the proxy to set the correct forwarded scheme and verify HSTS at the public edge.
The current inline admin UI requires the CSP inline allowances; migrate scripts
and styles to nonces/hashes before tightening that policy.

## Database backup
Run from `backend/` with the production `DATABASE_URL` supplied through the
deployment secret manager:

```bash
python ops/create_backup.py --output /secure-backups/astro-$(date -u +%Y%m%dT%H%M%SZ).dump
```

- SQLite uses the online backup API and checks `PRAGMA integrity_check`.
- PostgreSQL uses `pg_dump` custom format; `pg_dump` must be installed.
- A SHA-256 JSON manifest is written beside the backup.
- Existing output paths are never overwritten.
- Credentials are not written to the manifest or printed.
- Store backups off-host, encrypt storage/transport, restrict access, and apply
  a retention policy in the hosting environment.

## Restore policy
This increment deliberately does **not** expose a public restore API or automatically
overwrite a live database. Restore must be a separately approved operator action:
restore into an isolated staging database, run schema migrations in the documented
order, validate row counts and application smoke tests, then plan a maintenance
window and rollback. `restore_tested` remains false until that exercise is completed.

## Remaining production checks
- Run backup and restore drills against the actual PostgreSQL service.
- Verify reverse-proxy TLS/HSTS and CSP in a browser.
- Configure process supervision, secrets, log rotation, off-host backup retention,
  alerting, and disaster-recovery RPO/RTO.
- Complete independent security review and browser E2E suite.

Alpha 16 is not production certification.
