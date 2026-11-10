from types import SimpleNamespace
import pytest
from app.domain.knowledge_base import content_digest, split_passages, retrieve_passages, render_retrieved_context


def test_digest_is_stable_and_content_sensitive():
    assert content_digest("vedic astrology") == content_digest("vedic astrology")
    assert content_digest("vedic astrology") != content_digest("vedic numerology")


def test_chunking_preserves_long_content_and_bounds_chunks():
    content = ("Paragraph about planetary dignity and classical interpretation. " * 30) + "\n\nSecond paragraph."
    chunks = split_passages(content, max_chars=400, overlap_chars=50)
    assert len(chunks) > 1
    assert all(len(chunk) <= 400 for chunk in chunks)
    assert "Second paragraph." in " ".join(chunks)


def test_retrieval_is_consultant_scope_and_approval_filtered_by_caller():
    docs = [
        SimpleNamespace(id=1, title="Dasha guide", language_code="en", status="APPROVED", content="Vimshottari dasha begins from the Moon nakshatra and its balance at birth."),
        SimpleNamespace(id=2, title="Draft", language_code="en", status="DRAFT", content="Vimshottari dasha Moon nakshatra."),
        SimpleNamespace(id=3, title="Tamil notes", language_code="ta", status="APPROVED", content="Vimshottari dasha Moon nakshatra."),
    ]
    result = retrieve_passages("How is Vimshottari dasha balance calculated?", docs, language_code="en")
    assert result and result[0].document_id == 1
    assert all(item.document_id != 2 for item in result)


def test_retrieval_returns_no_unrelated_passage():
    docs = [SimpleNamespace(id=1, title="Yoga", language_code="en", status="APPROVED", content="Yoga practice focuses on breath and posture.")]
    assert retrieve_passages("Vimshottari dasha", docs, language_code="en") == []


def test_context_has_source_provenance_and_budget():
    docs = [SimpleNamespace(id=7, title="Approved reference", language_code="en", status="APPROVED", content="Vimshottari dasha sequence and balance at birth are calculated from the Moon's nakshatra.")]
    passages = retrieve_passages("Moon nakshatra dasha", docs, language_code="en")
    rendered = render_retrieved_context(passages, max_total_chars=500)
    assert "document_id=7" in rendered
    assert "Approved reference" in rendered
