from pydantic import BaseModel, Field
import re

class OtpRequest(BaseModel):
    phone_e164: str = Field(min_length=8, max_length=16, pattern=r"^\+[1-9][0-9]{7,14}$")

class OtpVerify(BaseModel):
    phone_e164: str = Field(min_length=8, max_length=16, pattern=r"^\+[1-9][0-9]{7,14}$")
    code: str = Field(min_length=6, max_length=6, pattern=r"^[0-9]{6}$")

class AuthToken(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_in: int
    user_id: int
    is_new_user: bool


class RefreshRequest(BaseModel):
    refresh_token: str = Field(min_length=40, max_length=200)

class AuthSessionToken(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int
    refresh_expires_in: int
    user_id: int
    is_new_user: bool = False
