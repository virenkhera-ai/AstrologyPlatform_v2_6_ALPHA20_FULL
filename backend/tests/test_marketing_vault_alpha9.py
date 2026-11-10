import json
import pytest
from cryptography.fernet import Fernet
from app.domain.credential_vault import encrypt_credentials, decrypt_credentials, VaultNotConfigured

def test_vault_round_trip(monkeypatch):
    monkeypatch.setenv("MARKETING_CREDENTIAL_ENCRYPTION_KEY", Fernet.generate_key().decode())
    secret = {"access_token": "top-secret-token", "pixel_id": "123456"}
    encrypted = encrypt_credentials(secret)
    assert "top-secret-token" not in encrypted
    assert decrypt_credentials(encrypted) == secret

def test_vault_requires_key(monkeypatch):
    monkeypatch.delenv("MARKETING_CREDENTIAL_ENCRYPTION_KEY", raising=False)
    with pytest.raises(VaultNotConfigured):
        encrypt_credentials({"x": "y"})

def test_vault_rejects_wrong_key(monkeypatch):
    monkeypatch.setenv("MARKETING_CREDENTIAL_ENCRYPTION_KEY", Fernet.generate_key().decode())
    encrypted = encrypt_credentials({"access_token": "abc"})
    monkeypatch.setenv("MARKETING_CREDENTIAL_ENCRYPTION_KEY", Fernet.generate_key().decode())
    with pytest.raises(VaultNotConfigured):
        decrypt_credentials(encrypted)
