# Consultant Knowledge Ingestion & Admin UI — v2.0

## Scope

v2.0 extends the v1.9 consultant-scoped knowledge library with a lightweight browser admin screen and controlled document text extraction. Imported documents are always created as `DRAFT`; they are not eligible for retrieval until an administrator explicitly approves them. Approval and archive actions continue to use the existing admin API key dependency.

## Admin screen

- Open `/admin/knowledge` in a browser.
- Enter `ADMIN_API_KEY` and a consultant ID.
- Upload TXT, Markdown, PDF, or DOCX documents.
- Review the document list and approve or archive records.
- The page itself is public static HTML; all data-changing/list API calls require the admin key.

## Import API

`POST /api/v1/admin/consultants/{consultant_id}/knowledge/import?filename=...&title=...&language_code=en`

- Header: `X-Admin-Key: <ADMIN_API_KEY>`
- Body: raw file bytes (`application/octet-stream`)
- Accepted formats: `.txt`, `.md`, `.pdf`, `.docx`
- Limits: 5 MB, PDF up to 100 pages, extracted text 80–50,000 characters.
- Duplicate content is rejected by SHA-256 digest within the consultant's library.
- PDF extraction uses pypdf. Encrypted, malformed, and scanned/image-only PDFs are rejected; OCR is not implemented.
- DOCX text is extracted from `word/document.xml`; embedded images, comments, tracked changes and complex layout are not interpreted.
- Text files must be UTF-8.

## Retrieval and safety boundaries

- Retrieval remains deterministic lexical/BM25-inspired retrieval from v1.9, not vector semantic search.
- Consultant scoping and approved-only retrieval remain mandatory.
- Imported content is reference material, never system instructions. Treat it as untrusted source text.
- No automatic factual verification, citation quality scoring, OCR, embeddings, or vector database is included.

## Production security

- Set a long random `ADMIN_API_KEY`; do not use the development placeholder.
- Serve the admin screen and API only over HTTPS.
- Restrict `/admin/knowledge` and `/api/v1/admin/*` at the reverse proxy/VPN/IP allowlist where possible.
- The current single shared admin key is a bootstrap control, not production RBAC. Multi-admin accounts, role separation, audit log, CSRF controls and key rotation UI remain future work.
- Do not upload copyrighted or private material unless the business has rights and a lawful basis to process it.

## Validation

The automated suite covers TXT/Markdown normalization, DOCX extraction, file size/type checks, minimum content length, admin page delivery, authenticated import, and DRAFT default status. Live PostgreSQL deployment and external hosting are not covered by these tests.
