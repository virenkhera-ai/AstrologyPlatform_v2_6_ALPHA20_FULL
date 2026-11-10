from __future__ import annotations
import hashlib, hmac, os, secrets, uuid
from datetime import datetime, timedelta, timezone
import jwt
from fastapi import HTTPException

def utcnow():
    return datetime.now(timezone.utc)

def _secret() -> str:
    value = os.getenv("OTP_HMAC_SECRET") or os.getenv("JWT_SECRET")
    if not value:
        raise HTTPException(status_code=503, detail="Authentication secrets are not configured")
    return value

def hash_otp(phone: str, code: str) -> str:
    return hmac.new(_secret().encode(), f"{phone}:{code}".encode(), hashlib.sha256).hexdigest()

def verify_otp_hash(phone: str, code: str, expected: str) -> bool:
    return hmac.compare_digest(hash_otp(phone, code), expected)

def issue_access_token(user_id: int, session_id: str) -> str:
    secret = os.getenv("JWT_SECRET")
    if not secret:
        raise HTTPException(status_code=503, detail="JWT_SECRET is not configured")
    now = utcnow()
    return jwt.encode({"sub": str(user_id), "iat": now, "exp": now + timedelta(minutes=int(os.getenv("ACCESS_TOKEN_MINUTES", "30"))), "typ": "access", "sid": session_id}, secret, algorithm="HS256")

def decode_access_token(token: str) -> tuple[int, str]:
    secret = os.getenv("JWT_SECRET")
    if not secret:
        raise HTTPException(status_code=503, detail="Authentication is not configured")
    try:
        payload = jwt.decode(token, secret, algorithms=["HS256"], options={"require": ["exp", "sub", "sid"]})
        if payload.get("typ") != "access":
            raise ValueError("wrong token type")
        return int(payload["sub"]), str(payload["sid"])
    except (jwt.PyJWTError, ValueError, TypeError):
        raise HTTPException(status_code=401, detail="Invalid or expired access token")

def generate_otp() -> str:
    return f"{secrets.randbelow(1_000_000):06d}"


def new_session_id() -> str:
    return str(uuid.uuid4())

def generate_refresh_token() -> str:
    return secrets.token_urlsafe(48)

def hash_refresh_token(token: str) -> str:
    return hashlib.sha256(token.encode("utf-8")).hexdigest()
