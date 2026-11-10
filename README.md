# AI Astrology + Numerology Platform — Development Build v0.2

This is an evolving development source package, **not a production-ready release APK**.

## Implemented in v0.2
- FastAPI backend foundation with SQLAlchemy models for consultants, plans, users, subscriptions, wallets, credit ledger, conversations and messages.
- PostgreSQL-ready configuration and initial Alembic migration.
- Active consultant catalog API.
- Protected bootstrap-admin create/update consultant APIs.
- Configurable plan catalog APIs.
- PostgreSQL + Redis Docker Compose development scaffold.
- Domain rules and API tests (9 tests passing in the current environment).
- Product rules recorded from the user's decisions.

## Confirmed product rules encoded in the design
- AI-only consultants in V1.
- Consultant profile shows name, profile image, role label (e.g. Astrologist / Numerologist) and specialization.
- Chat history list shows consultant name only.
- Logged-in customers can browse consultant profiles even after plan expiry.
- New chat and old chat history require a valid 30-day plan and remaining credits.
- Expiry locks access but does not delete the stored conversation.
- New plan immediately replaces an existing plan only after successful payment verification; unused old credits expire.
- Plans remain configurable; initial examples ₹199/200, ₹499/600+100 bonus, ₹799/1000+200 bonus.
- Razorpay is the selected gateway; live integration requires merchant credentials and verification.
- Astrology engine is not selected until technical and commercial-license evaluation is complete.

## Not yet production-ready
OTP/JWT authentication, full RBAC admin panel, payment orders/signature/webhooks, persistent purchase/expiry/debit services, AI integrations, astrology/numerology engines, full Android screens, localization QA, security audit, VPS deployment and signed APK are pending. Do not accept real payments or deploy this package as a live production service.

See `docs/BUILD_STATUS.md`, `docs/PRODUCT_RULES.md`, and `backend/README.md`.


Latest milestone: v0.4 adds OTP challenge/authentication foundation, JWT-protected profile endpoints, and an Alembic migration. Production SMS delivery remains unconfigured.


## v0.4 local backend
1. Copy `backend/.env.example` to `backend/.env` and set strong secrets.
2. Set `POSTGRES_PASSWORD` in the root `.env` file.
3. Start infrastructure with `docker compose up -d postgres redis`.
4. Install backend dependencies in a virtual environment.
5. From `backend/`, run `alembic upgrade head`.
6. Start API with `uvicorn app.main:app --host 0.0.0.0 --port 8000`.

Do not enable `AUTH_DEV_OTP` in production. SMS delivery remains disabled until a supported vendor adapter and approved India DLT configuration are supplied.


## v0.7
Birth profile and deterministic numerology APIs are available. Chat receives bounded recent context and saved birth profile. See `docs/BUILD_STATUS.md` for implemented scope and limitations.

## v1.9 — Consultant Knowledge Base + RAG
- Admin-managed consultant-specific knowledge documents with DRAFT / APPROVED / ARCHIVED lifecycle.
- Duplicate detection using SHA-256 content fingerprints.
- Bounded paragraph-aware chunking and language-aware lexical retrieval.
- Only approved documents for the active consultant are passed to the AI context, with source provenance.
- See `docs/CONSULTANT_KNOWLEDGE_RAG_v1_9.md` and `docs/BUILD_STATUS_v1_9.md`.

This remains a development build. It does not include a production admin UI, vector embeddings, PDF/OCR ingestion, live AI provider tests, or production deployment validation.


## v2.0 Consultant knowledge admin

See `docs/KNOWLEDGE_INGESTION_ADMIN_v2_0.md`. Start the API, configure `ADMIN_API_KEY`, and open `/admin/knowledge` to import and review consultant knowledge documents. Imports remain drafts until approved.

## v2.6 Alpha 7
Marketing event collection and First/Last/Assisted touchpoint attribution foundation is documented in `README_v2_6_ALPHA7.md` and `docs/MARKETING_ATTRIBUTION_V2_6_ALPHA7.md`. Provider delivery APIs and verified server-side purchase event dispatch are not yet implemented.


## Latest increment
See `README_v2_6_ALPHA8.md` for the v2.6 Alpha 8 Marketing Delivery and Verified Purchase Events increment.
