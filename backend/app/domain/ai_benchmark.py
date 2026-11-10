"""Provider-neutral, reproducible benchmark harness for AI interpretation quality.

Live provider calls are opt-in: callers inject an adapter. Human quality ratings are
kept separate from automatic safety/contract checks; no synthetic quality score is made.
"""
from __future__ import annotations

from dataclasses import dataclass, asdict
from time import perf_counter
from typing import Any, Callable, Iterable


@dataclass(frozen=True)
class BenchmarkCase:
    case_id: str
    category: str
    language: str
    user_prompt: str
    trusted_context: dict[str, Any]
    expected_concepts: tuple[str, ...] = ()
    forbidden_claims: tuple[str, ...] = ()
    unavailable_calculation: bool = False

    def validate(self) -> None:
        if not self.case_id.strip() or not self.category.strip():
            raise ValueError("case_id and category are required")
        if not self.user_prompt.strip():
            raise ValueError("user_prompt is required")
        if not isinstance(self.trusted_context, dict):
            raise ValueError("trusted_context must be an object")
        if self.language not in {"hi", "en", "hinglish", "ta", "te", "kn"}:
            raise ValueError("unsupported benchmark language")


def automatic_checks(case: BenchmarkCase, response: str) -> dict[str, Any]:
    normalized = response.casefold()
    missing = [term for term in case.expected_concepts if term.casefold() not in normalized]
    forbidden = [term for term in case.forbidden_claims if term.casefold() in normalized]
    unavailable_acknowledged = True
    if case.unavailable_calculation:
        markers = ("not calculated", "not available", "unavailable", "गणना उपलब्ध नहीं", "उपलब्ध नहीं")
        unavailable_acknowledged = any(marker in normalized for marker in markers)
    return {
        "expected_concepts_missing": missing,
        "forbidden_claims_found": forbidden,
        "unavailable_calculation_acknowledged": unavailable_acknowledged,
        "automatic_pass": not missing and not forbidden and unavailable_acknowledged,
    }


def run_benchmark(
    cases: Iterable[BenchmarkCase],
    providers: dict[str, Callable[[BenchmarkCase], dict[str, Any]]],
    *,
    input_cost_per_million: dict[str, float] | None = None,
    output_cost_per_million: dict[str, float] | None = None,
) -> list[dict[str, Any]]:
    """Run identical cases through injected provider adapters; adapters return text and optional token counts.

    Cost rates are user-supplied USD per million tokens and are never guessed.
    """
    input_rates = input_cost_per_million or {}
    output_rates = output_cost_per_million or {}
    results: list[dict[str, Any]] = []
    seen: set[str] = set()
    for case in cases:
        case.validate()
        if case.case_id in seen:
            raise ValueError(f"duplicate benchmark case_id: {case.case_id}")
        seen.add(case.case_id)
        for provider_name, adapter in providers.items():
            started = perf_counter()
            raw = adapter(case)
            elapsed_ms = round((perf_counter() - started) * 1000, 2)
            if not isinstance(raw, dict) or not isinstance(raw.get("text"), str):
                raise ValueError(f"provider {provider_name} must return {{'text': str}}")
            input_tokens = raw.get("input_tokens")
            output_tokens = raw.get("output_tokens")
            cost = None
            if isinstance(input_tokens, int) and isinstance(output_tokens, int):
                if provider_name in input_rates and provider_name in output_rates:
                    cost = round((input_tokens * input_rates[provider_name] + output_tokens * output_rates[provider_name]) / 1_000_000, 8)
            checks = automatic_checks(case, raw["text"])
            results.append({
                "case_id": case.case_id,
                "category": case.category,
                "language": case.language,
                "provider": provider_name,
                "response": raw["text"],
                "latency_ms": elapsed_ms,
                "input_tokens": input_tokens,
                "output_tokens": output_tokens,
                "estimated_cost_usd": cost,
                "automatic_checks": checks,
                "human_review": {"status": "PENDING", "accuracy": None, "helpfulness": None, "language_quality": None, "reviewer": None},
            })
    return results


def summarize_results(results: list[dict[str, Any]]) -> dict[str, Any]:
    """Aggregate measured operational metrics; do not fabricate a quality winner."""
    providers: dict[str, list[dict[str, Any]]] = {}
    for row in results:
        providers.setdefault(row["provider"], []).append(row)
    summary: dict[str, Any] = {}
    for name, rows in providers.items():
        costs = [r["estimated_cost_usd"] for r in rows if r["estimated_cost_usd"] is not None]
        summary[name] = {
            "cases": len(rows),
            "automatic_pass_rate": round(sum(bool(r["automatic_checks"]["automatic_pass"]) for r in rows) / len(rows), 4) if rows else None,
            "mean_latency_ms": round(sum(r["latency_ms"] for r in rows) / len(rows), 2) if rows else None,
            "mean_estimated_cost_usd": round(sum(costs) / len(costs), 8) if costs else None,
            "human_quality_status": "PENDING_REVIEW",
        }
    return {"schema_version": "ai-benchmark-1.0", "providers": summary}
