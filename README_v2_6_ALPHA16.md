# Astrology Platform v2.6 Alpha 16

## Changes
- Adds baseline security response headers to API and admin web responses.
- Prevents browser caching of admin pages and admin API responses.
- Emits HSTS only on HTTPS requests.
- Adds an operator-run database backup utility for SQLite and PostgreSQL.
- SQLite backup uses the online backup API and an integrity check.
- PostgreSQL backup uses `pg_dump` custom format.
- Writes a SHA-256 manifest without exposing database credentials.
- Refuses to overwrite existing backup artifacts.
- Documents a safe, separately approved restore procedure.

## Verification
- Backend regression suite: 119 tests passed before Alpha 16 changes.
- Alpha 16 adds focused security-header and backup utility tests.
- Python compilation and ZIP integrity are checked for this package.

## Limitations
- No public or automatic restore endpoint is provided.
- Real PostgreSQL backup/restore drill requires the target PostgreSQL service and `pg_dump`.
- TLS proxy, browser CSP, backup encryption, off-host retention and disaster-recovery drills
  must be configured and verified in the deployment environment.
- This is an Alpha increment, not production certification.
