from unittest.mock import Mock
import pytest
from fastapi import HTTPException
from app.main import readiness, schema_auto_create_enabled, API_VERSION

def test_production_disables_schema_auto_create_by_default(monkeypatch):
    monkeypatch.setenv("APP_ENV", "production")
    monkeypatch.delenv("AUTO_CREATE_SCHEMA", raising=False)
    assert schema_auto_create_enabled() is False

def test_development_keeps_local_schema_auto_create_default(monkeypatch):
    monkeypatch.setenv("APP_ENV", "development")
    monkeypatch.delenv("AUTO_CREATE_SCHEMA", raising=False)
    assert schema_auto_create_enabled() is True

def test_explicit_schema_override_is_respected(monkeypatch):
    monkeypatch.setenv("APP_ENV", "production")
    monkeypatch.setenv("AUTO_CREATE_SCHEMA", "true")
    assert schema_auto_create_enabled() is True

def test_readiness_requires_database_connectivity():
    db = Mock()
    db.execute.return_value = 1
    result = readiness(db)
    assert result["status"] == "ready"
    assert result["database"] == "reachable"
    assert API_VERSION.endswith("alpha.20")

def test_readiness_returns_503_when_database_unavailable():
    db = Mock()
    db.execute.side_effect = RuntimeError("connection refused")
    with pytest.raises(HTTPException) as exc:
        readiness(db)
    assert exc.value.status_code == 503
