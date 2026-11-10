from datetime import date
import pytest
from app.domain.numerology import (birth_numbers, chaldean_name_number,
    pythagorean_name_number, name_analysis, compare_names, lo_shu_grid)


def test_pythagorean_name_mapping_and_root():
    result = pythagorean_name_number("ABC")
    assert result["letter_values"] == [1, 2, 3]
    assert result["compound_number"] == 6
    assert result["root_number"] == 6


def test_chaldean_existing_reference_remains_stable():
    assert chaldean_name_number("Virender")["compound_number"] == 30


def test_lo_shu_standard_layout_and_zero_exclusion():
    result = lo_shu_grid(date(1988, 9, 1))
    assert [[x["number"] for x in row] for row in result["layout"]] == [[4,9,2],[3,5,7],[8,1,6]]
    assert result["counts"]["9"] == 2
    assert "0" not in result["counts"]
    assert result["missing_numbers"] == [2,3,4,5,6,7]


def test_birth_numbers_add_personal_year_without_changing_life_path():
    result = birth_numbers(date(1988,9,1), date(2026,1,1))
    assert result["life_path_compound"] == 36
    assert result["personal_year"]["year"] == 2026
    assert result["personal_year"]["root_number"] == 2


def test_compare_names_is_bounded_and_keeps_both_systems():
    result = compare_names(["Virender", "Virindra"])
    assert len(result) == 2
    assert "chaldean" in result[0] and "pythagorean" in result[0]
    with pytest.raises(ValueError):
        compare_names([])


def test_name_validation_rejects_non_latin_only():
    with pytest.raises(ValueError):
        name_analysis("१२३")

from app.domain.numerology import (
    reduce_number, interpret_number, detailed_name_analysis,
    recommend_name_candidates, validate_latin_transliteration,
)


def test_master_number_policy_is_explicit_and_configurable():
    collapsed = reduce_number(11, preserve_master_numbers=False)
    preserved = reduce_number(11, preserve_master_numbers=True)
    assert collapsed["root_number"] == 2
    assert preserved["root_number"] == 11
    assert preserved["master_number_preserved"] is True


def test_compound_and_root_interpretation_is_tagged_as_tradition_based():
    result = interpret_number(23, "CHALDEAN")
    assert result["root_number"] == 5
    assert "supportive" in result["compound_interpretation"]
    assert result["interpretation_status"] == "TRADITION_BASED_NOT_SCIENTIFICALLY_VALIDATED"


def test_detailed_name_analysis_has_both_system_interpretations():
    result = detailed_name_analysis("Virender")
    assert result["engine_version"] == "numerology-1.6.0"
    assert "interpretation" in result["chaldean"]
    assert "interpretation" in result["pythagorean"]


def test_candidate_name_recommendation_only_matches_declared_criteria():
    results = recommend_name_candidates(["ABC", "A"], target_system="CHALDEAN", target_root=6)
    assert results[0]["name"] == "ABC"
    assert results[0]["matches_requested_target"] is True
    assert results[1]["matches_requested_target"] is False


def test_candidate_name_recommendation_validates_target_and_limits():
    with pytest.raises(ValueError):
        recommend_name_candidates(["A"], target_root=10)
    with pytest.raises(ValueError):
        recommend_name_candidates(["A"] * 51)


def test_indic_script_name_requires_confirmed_latin_transliteration():
    result = validate_latin_transliteration("विरेंद्र", "Virender")
    assert result["status"] == "USER_CONFIRMED_LATIN_TRANSLITERATION"
    assert result["confirmed_latin_name"] == "VIRENDER"
    with pytest.raises(ValueError):
        validate_latin_transliteration("வீரேந்தர்", "")
