# Astrology Platform v2.6 Alpha 14

This increment continues from Alpha 13.

## Changes
- Adds database-backed marketing worker heartbeat records.
- Marketing delivery worker updates its heartbeat after each completed batch.
- Adds permission-protected `/api/v1/admin/operations/workers` status endpoint.
- Heartbeat freshness is reported as `ONLINE` (<= 90 seconds) or `STALE`; the response explicitly does not equate heartbeat freshness with provider connectivity.
- Adds custom Admin Role create/update APIs with a strict permission allowlist.
- System roles cannot be edited; custom role changes are audit logged.
- Operations role receives `workers.read`.
- API version is `2.6.0-alpha.14`.

## Verification
- Backend automated test suite and compilation status recorded in the build report.
- SQLite migration smoke test is local-only; PostgreSQL deployment and multi-worker concurrency still require staging validation.

## Limitations
- This does not configure a process supervisor. Deploy the marketing worker as a separately supervised process.
- A heartbeat may be stale during idle periods if the worker is not running batches; tune heartbeat cadence/idle heartbeat before production.
- Role editor UI is not yet included; APIs are available for the next Admin UI increment.
- This is not a production certification.
