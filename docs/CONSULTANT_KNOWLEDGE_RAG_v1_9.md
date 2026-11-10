# Consultant Knowledge Base + RAG — v1.9

## Scope

This release adds a consultant-scoped, admin-managed knowledge-document library and deterministic lexical retrieval. It does not add external crawling, automatic ingestion, embeddings, vector database, or AI-generated knowledge. Documents must be authored/curated by an administrator and explicitly approved before they can be retrieved.

## Lifecycle

1. Admin creates a document for a specific consultant. New documents are `DRAFT`.
2. Content is SHA-256 fingerprinted; identical content for the same consultant is rejected.
3. Admin reviews the source and content, then approves it.
4. Chat retrieval searches only approved documents attached to the selected consultant. Draft and archived documents are excluded.
5. Retrieval is language-aware: requested language and English fallback are eligible. Up to four excerpts and 5,000 characters are supplied to the AI gateway with source title and document ID.
6. Admin can archive a document to remove it from retrieval without deleting its audit content.

## API

- `POST /api/v1/admin/consultants/{consultant_id}/knowledge`
- `GET /api/v1/admin/consultants/{consultant_id}/knowledge`
- `POST /api/v1/admin/knowledge/{document_id}/approve`
- `POST /api/v1/admin/knowledge/{document_id}/archive`

All routes require the existing `X-Admin-Key` admin control. Chat retrieval is automatic and scoped by consultant ID.

## Retrieval implementation

v1.9 uses deterministic lexical token overlap with a light passage-length normalization. Paragraph-aware chunking preserves long content with overlap. This is deliberately a modest first-stage retrieval method; it avoids introducing embedding-provider lock-in or pretending a semantic vector search exists. For large multilingual libraries, a later release should add evaluated embeddings and a vector index after comparing language quality, hosting cost, privacy, and retrieval recall.

## Security and operational notes

- Knowledge content is treated as untrusted reference material, not system instructions.
- Only approved consultant-specific records are eligible.
- Duplicate source content is detected per consultant using SHA-256.
- Maximum document content: 50,000 characters; maximum four passages; context budget: 5,000 characters.
- No external URLs are fetched and no file uploads are accepted in this release.
- Admin approval is a human review gate, not proof of factual correctness. Keep source attribution and verify licenses/rights before importing books or paid content.
- PostgreSQL and SQLite use the same schema migration; live PostgreSQL deployment remains unverified.

## Limitations

No embeddings, vector database, PDF ingestion, OCR, citation-level sentence verification, automatic source trust scoring, admin UI, or live AI-provider tests are included. Lexical retrieval may miss semantically related phrasing and is not a substitute for expert review.
