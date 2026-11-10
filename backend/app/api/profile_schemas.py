from pydantic import BaseModel, Field, field_validator
from datetime import date, time

class BirthProfileInput(BaseModel):
    full_name: str = Field(min_length=2, max_length=160)
    gender: str | None = Field(default=None, max_length=30)
    birth_date: date
    birth_time: time | None = None
    birth_time_accuracy: str = Field(default="exact", pattern="^(exact|approximate|unknown)$")
    birth_place: str = Field(min_length=2, max_length=240)
    latitude: float | None = Field(default=None, ge=-90, le=90)
    longitude: float | None = Field(default=None, ge=-180, le=180)
    timezone_name: str | None = Field(default=None, max_length=80)

class BirthProfileOutput(BirthProfileInput):
    id: int
