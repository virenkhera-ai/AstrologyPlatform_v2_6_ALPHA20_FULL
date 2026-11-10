from datetime import date
from app.domain.numerology import birth_numbers, chaldean_name_number

def test_birth_numbers_are_deterministic():
    result = birth_numbers(date(1988,9,1))
    assert result["birth_day_root"] == 1
    assert result["life_path_compound"] == 36
    assert result["life_path_root"] == 9
    assert result["lo_shu_counts"]["9"] == 2

def test_chaldean_name_number():
    result = chaldean_name_number("Virender")
    assert result["compound_number"] == 30
    assert result["root_number"] == 3
