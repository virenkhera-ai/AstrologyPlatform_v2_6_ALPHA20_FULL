"""Reference-driven astrology benchmark harness. No accuracy claims without fixtures."""
from __future__ import annotations
import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any

BENCHMARK_SCHEMA_VERSION = "1.0.0"

@dataclass(frozen=True)
class Comparison:
    path: str
    expected: Any
    actual: Any
    passed: bool
    error: float | None = None
    tolerance: float | None = None
    reason: str | None = None

def angular_error(actual: float, expected: float) -> float:
    """Smallest absolute angular separation in degrees."""
    return abs((float(actual) - float(expected) + 180.0) % 360.0 - 180.0)

def _get_path(value: dict, path: str):
    current = value
    for part in path.split("."):
        if isinstance(current, list):
            current = current[int(part)]
        else:
            current = current[part]
    return current

def compare_case(case: dict, actual: dict) -> list[Comparison]:
    """Compare declared expected fields. Missing actual fields always fail."""
    comparisons=[]
    for check in case.get("checks", []):
        path=check["path"]
        expected=check["expected"]
        kind=check.get("kind", "exact")
        tolerance=float(check.get("tolerance", 0.0))
        try:
            observed=_get_path(actual, path)
        except (KeyError, IndexError, TypeError, ValueError):
            comparisons.append(Comparison(path, expected, None, False, reason="actual field missing"))
            continue
        if kind == "angular_degrees":
            error=angular_error(float(observed), float(expected))
            passed=error <= tolerance
            comparisons.append(Comparison(path, expected, observed, passed, error, tolerance))
        elif kind == "numeric":
            error=abs(float(observed)-float(expected))
            passed=error <= tolerance
            comparisons.append(Comparison(path, expected, observed, passed, error, tolerance))
        elif kind == "exact":
            comparisons.append(Comparison(path, expected, observed, observed == expected))
        else:
            comparisons.append(Comparison(path, expected, observed, False, reason=f"unsupported comparison kind: {kind}"))
    return comparisons

def run_benchmark(fixtures_path: str | Path, calculator) -> dict:
    """Run validated fixture inputs against calculator(input)->dict.

    A case only counts toward accuracy if status='validated' and provenance is complete.
    Draft/unverified fixtures are reported but excluded from the score.
    """
    data=json.loads(Path(fixtures_path).read_text(encoding="utf-8"))
    cases=data.get("cases", [])
    results=[]
    validated=0
    passed_cases=0
    seen_ids=set()
    for case in cases:
        provenance=case.get("provenance") or {}
        required_provenance=("source", "reference_version", "reviewer", "verified_on")
        provenance_complete=all(isinstance(provenance.get(key), str) and provenance[key].strip()
                                for key in required_provenance)
        case_id=case.get("case_id", "unknown")
        unique_id=isinstance(case_id, str) and bool(case_id.strip()) and case_id not in seen_ids
        if unique_id:
            seen_ids.add(case_id)
        checks=case.get("checks")
        checks_valid=isinstance(checks, list) and len(checks) > 0
        eligible=(case.get("status") == "validated" and provenance_complete and unique_id
                  and isinstance(case.get("input"), dict) and checks_valid)
        if not eligible:
            results.append({"case_id":case_id, "status":"excluded_unverified",
                            "reason":"requires unique case_id, input, non-empty checks, and source/version/reviewer/verified_on provenance"})
            continue
        validated += 1
        try:
            actual=calculator(case["input"])
            if not isinstance(actual, dict):
                raise TypeError("calculator must return a dict")
            comparisons=compare_case(case, actual)
            passed=bool(comparisons) and all(c.passed for c in comparisons)
            if passed: passed_cases += 1
            results.append({"case_id":case["case_id"], "status":"passed" if passed else "failed",
                            "checks":[c.__dict__ for c in comparisons]})
        except Exception as exc:
            results.append({"case_id":case["case_id"], "status":"error", "error":str(exc)})
    return {"schema_version":BENCHMARK_SCHEMA_VERSION, "total_cases":len(cases),
            "validated_cases":validated, "excluded_cases":len(cases)-validated,
            "passed_cases":passed_cases, "failed_cases":validated-passed_cases,
            "accuracy_percent":(100.0*passed_cases/validated if validated else None),
            "benchmark_status":"insufficient_reference_data" if validated == 0 else "completed",
            "results":results}
