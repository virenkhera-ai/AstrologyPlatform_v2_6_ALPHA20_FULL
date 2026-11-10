from __future__ import annotations
import hashlib
import re
from collections import Counter
from dataclasses import dataclass
from typing import Iterable

WORD_RE = re.compile(r"[\w'-]+", re.UNICODE)

@dataclass(frozen=True)
class RetrievedPassage:
    document_id: int
    title: str
    language_code: str
    text: str
    score: float

def content_digest(content: str) -> str:
    return hashlib.sha256(content.encode("utf-8")).hexdigest()

def tokenize(text: str) -> list[str]:
    return [w.casefold() for w in WORD_RE.findall(text) if len(w) > 1]

def split_passages(content: str, max_chars: int = 900, overlap_chars: int = 120) -> list[str]:
    """Deterministic paragraph-aware chunking; avoids silently truncating source material."""
    if max_chars < 200 or overlap_chars < 0 or overlap_chars >= max_chars:
        raise ValueError("Invalid chunk sizing")
    paragraphs = [p.strip() for p in re.split(r"\n\s*\n", content) if p.strip()]
    chunks: list[str] = []
    current = ""
    for para in paragraphs:
        if len(para) > max_chars:
            if current:
                chunks.append(current); current = ""
            start = 0
            while start < len(para):
                end = min(len(para), start + max_chars)
                chunks.append(para[start:end])
                if end == len(para): break
                start = end - overlap_chars
            continue
        candidate = para if not current else current + "\n\n" + para
        if len(candidate) <= max_chars:
            current = candidate
        else:
            chunks.append(current)
            tail = current[-overlap_chars:] if overlap_chars else ""
            current = (tail + "\n" if tail else "") + para
    if current: chunks.append(current)
    return chunks

def retrieve_passages(query: str, documents: Iterable[object], *, language_code: str, limit: int = 4) -> list[RetrievedPassage]:
    """Small-corpus lexical retrieval (BM25-inspired); only caller-supplied approved docs are searched."""
    if not query.strip() or limit < 1 or limit > 8:
        return []
    q = Counter(tokenize(query))
    if not q: return []
    scored: list[RetrievedPassage] = []
    for doc in documents:
        if getattr(doc, "status", None) != "APPROVED": continue
        doc_lang = getattr(doc, "language_code", "en")
        if doc_lang not in (language_code, "en"): continue
        for passage in split_passages(doc.content):
            terms = Counter(tokenize(passage))
            overlap = sum(min(freq, terms.get(term, 0)) for term, freq in q.items())
            if not overlap: continue
            coverage = overlap / max(1, sum(q.values()))
            density = overlap / max(1, len(tokenize(passage)) ** 0.5)
            language_bonus = 0.15 if doc_lang == language_code else 0.0
            scored.append(RetrievedPassage(doc.id, doc.title, doc_lang, passage, coverage + density * 0.08 + language_bonus))
    scored.sort(key=lambda x: (-x.score, x.document_id, x.text[:40]))
    return scored[:limit]

def render_retrieved_context(passages: list[RetrievedPassage], max_total_chars: int = 5000) -> str:
    if not passages: return ""
    blocks=[]; used=0
    for p in passages:
        block=f"[Knowledge source: {p.title}; document_id={p.document_id}; language={p.language_code}]\n{p.text}"
        if used + len(block) > max_total_chars: break
        blocks.append(block); used += len(block)
    return "\n\n---\n\n".join(blocks)
