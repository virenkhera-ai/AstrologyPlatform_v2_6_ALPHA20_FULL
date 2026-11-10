from datetime import datetime, timezone
import pytest
from app.domain.vedic_calculations import (
    DASHA_SEQUENCE, calculate_divisional_chart, calculate_panchanga,
    divisional_sign, vimshottari_dasha,
)


def test_vimshottari_starts_from_moon_nakshatra_lord_and_balances():
    birth = datetime(2000, 1, 1, tzinfo=timezone.utc)
    # 0 degrees: Ashwini, Ketu; full 7-year balance.
    result = vimshottari_dasha(0, birth)
    assert result["janma_nakshatra_lord"] == "Ketu"
    assert result["birth_balance_years"] == pytest.approx(7)
    assert [x["lord"] for x in result["mahadashas"]] == [x[0] for x in DASHA_SEQUENCE]
    assert result["mahadashas"][0]["antardashas"][0]["lord"] == "Ketu"
    assert result["mahadashas"][-1]["end_utc"] == result["mahadashas"][-1]["antardashas"][-1]["end_utc"]


def test_vimshottari_half_nakshatra_balance():
    result = vimshottari_dasha(360 / 27 / 2, datetime(2000, 1, 1, tzinfo=timezone.utc), include_antardasha=False)
    assert result["birth_balance_years"] == pytest.approx(3.5)


def test_divisional_chart_mapping_examples():
    assert divisional_sign(0, 9) == 0  # Aries first navamsa Aries
    assert divisional_sign(30, 9) == 9  # Taurus first navamsa Capricorn
    assert divisional_sign(0, 10) == 0
    assert divisional_sign(30, 10) == 9  # Taurus even sign starts 9th
    assert divisional_sign(0, 3) == 0
    assert divisional_sign(0, 2) == 4  # Aries first hora Leo
    assert divisional_sign(15, 2) == 3  # Aries second hora Cancer


def test_divisional_chart_output_and_invalid_division():
    result = calculate_divisional_chart([{"body": "MOON", "longitude_degrees": 10}], 9)
    assert result["chart"] == "D9"
    assert result["planets"][0]["sign"] == "Karka"  # 10 degrees = 4th Navamsa
    with pytest.raises(ValueError):
        divisional_sign(10, 7)


def test_panchanga_boundaries_and_no_fake_sunrise():
    result = calculate_panchanga(100, 112)
    assert result["tithi"]["number"] == 2
    assert result["yoga"]["number"] == 16
    assert result["karana"]["number"] == 3
    assert "sunrise" in result["not_calculated"]
