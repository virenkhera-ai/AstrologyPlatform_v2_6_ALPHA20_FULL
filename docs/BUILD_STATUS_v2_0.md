# Build Status — v2.0

- API version: 2.0.0
- Added a lightweight browser-based consultant knowledge admin page at `/admin/knowledge`.
- Added authenticated raw-byte document import endpoint for TXT, MD, PDF, DOCX.
- Added file size, extension, encoding, extraction length, encrypted/malformed PDF and duplicate-content checks.
- Imports are always DRAFT; explicit approval required before retrieval.
- Added `pypdf` runtime dependency for PDF text extraction.
- Automated backend tests: 77 passed.
- Python compileall: passed.
- Alembic reports one migration head: `20261110_knowledge`.
- No new database table was required; existing v1.9 knowledge document model is reused.

Limitations: no OCR for scanned PDFs, no vector embeddings/semantic search, no production RBAC/audit log, no live PostgreSQL/VPS validation, and no Android integration. This is a development build, not a production release.
