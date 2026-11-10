from __future__ import annotations
import json
from datetime import date
from typing import Any

from .numerology import birth_numbers, detailed_name_analysis

ALLOWED_LANGUAGES = {"hi", "en", "hinglish", "ta", "te", "kn"}


def parse_consultant_knowledge(raw: str | None) -> dict[str, Any]:
    """Parse bounded admin-authored knowledge configuration; fail closed on malformed data."""
    if not raw:
        return {}
    try:
        value = json.loads(raw)
    except (TypeError, json.JSONDecodeError) as exc:
        raise ValueError("Consultant knowledge_config must be valid JSON") from exc
    if not isinstance(value, dict):
        raise ValueError("Consultant knowledge_config must be a JSON object")
    allowed = {"expertise", "methodology", "knowledge_notes", "disclaimers", "response_style"}
    unknown = set(value) - allowed
    if unknown:
        raise ValueError(f"Unsupported consultant knowledge keys: {', '.join(sorted(unknown))}")
    for key, item in value.items():
        if not isinstance(item, str) or len(item) > 6000:
            raise ValueError(f"{key} must be text no longer than 6000 characters")
    return value


def build_trusted_interpretation_context(*, full_name: str | None, birth_date: date | None,
                                         reference_date: date | None = None) -> dict[str, Any]:
    """Build facts only from deterministic backend engines; never accept client-supplied chart facts."""
    context: dict[str, Any] = {
        "contract_version": "interpretation-context-1.0",
        "calculation_policy": "AI may interpret supplied facts but must not invent or recalculate them.",
        "astrology": {"status": "NOT_CALCULATED", "reason": "A licensed, validated ephemeris provider is not currently confirmed."},
        "numerology": {"status": "NOT_AVAILABLE"},
    }
    if birth_date:
        context["numerology"] = {
            "status": "CALCULATED",
            "birth_numbers": birth_numbers(birth_date, reference_date),
        }
        if full_name and full_name.strip():
            try:
                context["numerology"]["name_analysis"] = detailed_name_analysis(full_name)
            except ValueError:
                context["numerology"]["name_analysis"] = {
                    "status": "NOT_CALCULATED",
                    "reason": "Name requires a user-confirmed Latin transliteration before scoring.",
                }
    return context


def render_interpretation_context(context: dict[str, Any]) -> str:
    return json.dumps(context, ensure_ascii=False, separators=(",", ":"))


def validate_language(language: str) -> str:
    normalized = language.strip().lower()
    if normalized not in ALLOWED_LANGUAGES:
        raise ValueError("Unsupported language. Supported: hi, en, hinglish, ta, te, kn")
    return normalized
