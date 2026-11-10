from __future__ import annotations
import os
from cryptography.fernet import Fernet, InvalidToken

class VaultNotConfigured(RuntimeError):
    pass

def _fernet() -> Fernet:
    key = os.getenv("MARKETING_CREDENTIAL_ENCRYPTION_KEY")
    if not key:
        raise VaultNotConfigured("MARKETING_CREDENTIAL_ENCRYPTION_KEY is not configured")
    try:
        return Fernet(key.encode("ascii"))
    except Exception as exc:
        raise VaultNotConfigured("Invalid marketing credential encryption key") from exc

def encrypt_credentials(payload: dict) -> str:
    import json
    return _fernet().encrypt(json.dumps(payload, separators=(",", ":")).encode()).decode()

def decrypt_credentials(token: str) -> dict:
    import json
    try:
        raw = _fernet().decrypt(token.encode())
        value = json.loads(raw)
        return value if isinstance(value, dict) else {}
    except InvalidToken as exc:
        raise VaultNotConfigured("Credential decryption failed; check encryption key") from exc
