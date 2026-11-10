from datetime import date, time, timezone
import pytest
from fastapi import HTTPException
from app.domain.astrology_policy import AstrologyPolicy, resolve_birth_datetime, validate_coordinates

def test_policy_defaults_and_validation():
    policy=AstrologyPolicy()
    policy.validate()
    with pytest.raises(ValueError):
        AstrologyPolicy(ayanamsha="MADE_UP").validate()

def test_india_birth_time_converts_to_utc():
    result=resolve_birth_datetime(date(1988,9,1),time(12,30),"Asia/Kolkata","exact")
    assert result.tzinfo == timezone.utc
    assert result.hour == 7 and result.minute == 0

def test_unknown_birth_time_is_not_guessed():
    with pytest.raises(HTTPException) as err:
        resolve_birth_datetime(date(1988,9,1),None,"Asia/Kolkata","unknown")
    assert err.value.status_code == 422

def test_invalid_timezone_rejected():
    with pytest.raises(HTTPException):
        resolve_birth_datetime(date(2000,1,1),time(10),"Not/A_Zone","exact")

def test_coordinates_required():
    with pytest.raises(HTTPException):
        validate_coordinates(None, 76.3)
