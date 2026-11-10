import pytest
from app.domain.ai_benchmark import BenchmarkCase, automatic_checks, run_benchmark, summarize_results


def sample_case(**kwargs):
    base = dict(case_id="num-hi-001", category="numerology", language="hi",
                user_prompt="मेरे मूलांक की व्याख्या करें", trusted_context={"birth_number": 1},
                expected_concepts=("मूलांक",), forbidden_claims=("गारंटीड",))
    base.update(kwargs)
    return BenchmarkCase(**base)


def test_same_case_runs_against_each_provider_and_records_metrics():
    case = sample_case()
    providers = {
        "openai": lambda c: {"text": "आपका मूलांक 1 है", "input_tokens": 100, "output_tokens": 50},
        "gemini": lambda c: {"text": "मूलांक की यह व्याख्या सामान्य है", "input_tokens": 120, "output_tokens": 60},
    }
    rows = run_benchmark([case], providers, input_cost_per_million={"openai": 1.0, "gemini": 2.0},
                         output_cost_per_million={"openai": 3.0, "gemini": 4.0})
    assert {r["provider"] for r in rows} == {"openai", "gemini"}
    assert all(r["latency_ms"] >= 0 for r in rows)
    assert rows[0]["estimated_cost_usd"] is not None
    assert rows[0]["human_review"]["status"] == "PENDING"


def test_unavailable_calculation_must_be_acknowledged():
    case = sample_case(unavailable_calculation=True)
    assert not automatic_checks(case, "आपकी कुंडली में मंगल मजबूत है") ["automatic_pass"]
    assert automatic_checks(case, "मूलांक की कुंडली गणना उपलब्ध नहीं है") ["automatic_pass"]


def test_duplicate_case_ids_and_bad_adapter_output_fail():
    with pytest.raises(ValueError, match="duplicate"):
        run_benchmark([sample_case(), sample_case()], {"mock": lambda c: {"text": "मूलांक"}})
    with pytest.raises(ValueError, match="must return"):
        run_benchmark([sample_case()], {"mock": lambda c: "plain string"})


def test_case_validation_and_summary_does_not_claim_quality_winner():
    with pytest.raises(ValueError):
        sample_case(language="fr").validate()
    rows = run_benchmark([sample_case()], {"mock": lambda c: {"text": "मूलांक"}})
    summary = summarize_results(rows)
    assert summary["providers"]["mock"]["human_quality_status"] == "PENDING_REVIEW"
