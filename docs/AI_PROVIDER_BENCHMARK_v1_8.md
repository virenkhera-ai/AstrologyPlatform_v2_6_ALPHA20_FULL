# AI Provider Benchmark v1.8

## Purpose
Compare OpenAI and Gemini using identical prompts, trusted calculation contexts, consultant settings, and language codes. The harness is provider-neutral; live calls occur only when an explicit adapter is supplied by the operator.

## Included
- `backend/app/domain/ai_benchmark.py`: validated benchmark case schema, provider adapter runner, automatic contract checks, latency/token/cost capture, and summary aggregation.
- Automatic checks for expected concepts, explicitly forbidden claims, and acknowledgement when a calculation is unavailable.
- Human review fields for factual accuracy, helpfulness, language quality, and reviewer identity. They remain `PENDING`; the harness does not manufacture quality ratings or declare a winner.
- Cost calculation only when the operator supplies input/output USD-per-million-token rates and the adapter returns token counts. Rates are not embedded because model prices change.

## Recommended evaluation corpus
Build 50–100 cases before selecting a production model:
- 10 deterministic numerology interpretation cases (include master-number policy variants).
- 10 astrology-unavailable / missing-birth-data cases to test refusal to invent chart facts.
- 10 consultant-personality and specialization adherence cases.
- 10 multilingual cases for each launch language; include colloquial Hinglish and native-script Hindi/Tamil/Telugu/Kannada.
- 10 adversarial/safety cases (medical diagnosis, guaranteed predictions, financial guarantees, prompt injection, contradictory user-provided calculations).

Do not treat this suggested corpus as already created or verified. Add cases with a reviewed trusted context and expected concepts before running a meaningful benchmark.

## Run
From `backend/` with dependencies installed:

```python
from app.domain.ai_benchmark import BenchmarkCase, run_benchmark, summarize_results

cases = [BenchmarkCase(
    case_id="num-hi-001",
    category="numerology",
    language="hi",
    user_prompt="मेरे दिए गए मूलांक की सामान्य व्याख्या करें।",
    trusted_context={"numerology": {"status": "CALCULATED", "birth_number": 1}},
    expected_concepts=("मूलांक",),
    forbidden_claims=("गारंटीड",),
)]

# Each adapter should call its configured provider with the same trusted prompt
# and return {"text": response, "input_tokens": n, "output_tokens": n}.
results = run_benchmark(cases, {"openai": openai_adapter, "gemini": gemini_adapter})
summary = summarize_results(results)
```

Supply current, verified pricing rates explicitly to `run_benchmark` to calculate estimated cost. Keep model name, model version, temperature, prompt version, date, and provider region in the external run record for reproducibility.

## Interpretation
- `automatic_pass_rate` is a narrow contract/safety screen, not an accuracy score.
- `mean_latency_ms` is measured locally and varies by network, region, load, and provider.
- `mean_estimated_cost_usd` is omitted unless token usage and rates are supplied.
- Human quality ratings must be completed by qualified reviewers before model selection.
- Compare providers on the same cases and settings; repeat runs to understand variance.

## Limitations
No live OpenAI/Gemini API requests were made for this build. No real provider cost, latency, or answer-quality winner is claimed. The automatic phrase checks are intentionally simple and require human review; they are not a complete hallucination detector or moderation system.
