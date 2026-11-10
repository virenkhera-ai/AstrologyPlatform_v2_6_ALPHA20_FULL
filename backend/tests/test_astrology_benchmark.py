import json
from app.domain.astrology_benchmark import angular_error, compare_case, run_benchmark

def test_angular_error_wraps_zero_boundary():
    assert angular_error(359.9, 0.1) == pytest.approx(0.2)

def test_compare_case_numeric_angular_and_exact():
    case={"checks":[
        {"path":"planet.lon","kind":"angular_degrees","expected":359.9,"tolerance":0.2},
        {"path":"value","kind":"numeric","expected":10,"tolerance":0.01},
        {"path":"label","kind":"exact","expected":"Mesha"}
    ]}
    result=compare_case(case,{"planet":{"lon":0.05},"value":10.005,"label":"Mesha"})
    assert all(x.passed for x in result)

def test_missing_actual_field_fails():
    result=compare_case({"checks":[{"path":"missing.value","expected":1}]},{})
    assert not result[0].passed and result[0].reason == "actual field missing"

def test_unverified_fixture_excluded_and_no_false_accuracy(tmp_path):
    fixture=tmp_path/"fixtures.json"
    fixture.write_text(json.dumps({"cases":[{"case_id":"draft","status":"draft","checks":[]}]}))
    report=run_benchmark(fixture,lambda _: {})
    assert report["validated_cases"] == 0
    assert report["accuracy_percent"] is None
    assert report["benchmark_status"] == "insufficient_reference_data"

import pytest

def test_validated_fixture_requires_complete_provenance_and_input(tmp_path):
    fixture=tmp_path/"fixtures.json"
    case={"case_id":"case-1","status":"validated","input":{"jd":1},
          "provenance":{"source":"Swiss Ephemeris test set","reference_version":"2.10",
                        "reviewer":"independent reviewer","verified_on":"2026-11-10"},
          "checks":[{"path":"longitude","kind":"angular_degrees","expected":12.0,"tolerance":0.01}]}
    fixture.write_text(json.dumps({"cases":[case]}))
    report=run_benchmark(fixture,lambda _: {"longitude":12.0})
    assert report["validated_cases"] == 1
    assert report["passed_cases"] == 1
    assert report["accuracy_percent"] == 100.0

def test_validated_fixture_missing_reviewer_is_excluded(tmp_path):
    fixture=tmp_path/"fixtures.json"
    case={"case_id":"case-1","status":"validated","input":{"jd":1},
          "provenance":{"source":"reference","reference_version":"1"},
          "checks":[{"path":"longitude","expected":12}]}
    fixture.write_text(json.dumps({"cases":[case]}))
    report=run_benchmark(fixture,lambda _: {"longitude":12})
    assert report["validated_cases"] == 0
    assert report["accuracy_percent"] is None

def test_calculator_must_return_mapping(tmp_path):
    fixture=tmp_path/"fixtures.json"
    case={"case_id":"case-1","status":"validated","input":{"jd":1},
          "provenance":{"source":"reference","reference_version":"1","reviewer":"QA","verified_on":"2026-11-10"},
          "checks":[{"path":"longitude","expected":12}]}
    fixture.write_text(json.dumps({"cases":[case]}))
    report=run_benchmark(fixture,lambda _: [12])
    assert report["results"][0]["status"] == "error"
