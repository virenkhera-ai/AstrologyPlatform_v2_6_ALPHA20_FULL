# Build Status v1.9

- Added consultant-scoped knowledge document storage.
- Added admin create/list/approve/archive endpoints.
- Added SHA-256 duplicate detection per consultant.
- Added paragraph-aware deterministic chunking and bounded lexical retrieval.
- Retrieval excludes DRAFT/ARCHIVED documents and uses requested-language documents plus English fallback.
- Added source provenance in retrieved context and integrated it into the chat AI context.
- Added Alembic migration `20261110_knowledge` after `20261110_profiles`.
- No embeddings, vector database, PDF ingestion, external crawling, admin UI, or live AI-provider validation.
