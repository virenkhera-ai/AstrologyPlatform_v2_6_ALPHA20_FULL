from __future__ import annotations
import os
from typing import Protocol
from fastapi import HTTPException

class SmsProvider(Protocol):
    def send_otp(self, phone_e164: str, code: str) -> None: ...

class UnconfiguredSmsProvider:
    def send_otp(self, phone_e164: str, code: str) -> None:
        raise HTTPException(status_code=503, detail="SMS provider is not configured; OTP delivery is unavailable")

def get_sms_provider() -> SmsProvider:
    provider = os.getenv("SMS_PROVIDER", "unconfigured").lower()
    if provider == "unconfigured":
        return UnconfiguredSmsProvider()
    raise HTTPException(status_code=503, detail=f"Unsupported SMS_PROVIDER: {provider}")

def send_login_otp(phone_e164: str, code: str) -> None:
    if os.getenv("AUTH_DEV_OTP", "false").lower() == "true" and os.getenv("APP_ENV", "development") != "production":
        return
    get_sms_provider().send_otp(phone_e164, code)
