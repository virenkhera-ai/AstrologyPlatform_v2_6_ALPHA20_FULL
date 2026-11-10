from ops.staging_preflight import inspect_environment


def valid_env():
    return {
        "APP_ENV": "staging",
        "DATABASE_URL": "postgresql+psycopg://astro:secret@localhost:5432/astro",
        "AUTO_CREATE_SCHEMA": "false",
        "JWT_SECRET": "j" * 48,
        "OTP_HMAC_SECRET": "o" * 48,
        "ADMIN_API_KEY": "a" * 48,
    }


def test_staging_preflight_accepts_secure_postgres_configuration():
    checks = inspect_environment(valid_env())
    assert all(check.ok for check in checks)


def test_staging_preflight_rejects_sqlite_and_auto_schema():
    env = valid_env()
    env["DATABASE_URL"] = "sqlite:///./dev.db"
    env["AUTO_CREATE_SCHEMA"] = "true"
    checks = {check.name: check for check in inspect_environment(env)}
    assert not checks["DATABASE_URL"].ok
    assert not checks["AUTO_CREATE_SCHEMA"].ok


def test_staging_preflight_rejects_short_or_placeholder_secrets():
    env = valid_env()
    env["JWT_SECRET"] = "replace-with-secret"
    env["OTP_HMAC_SECRET"] = "short"
    env["ADMIN_API_KEY"] = "change-me"
    checks = {check.name: check for check in inspect_environment(env)}
    assert not checks["JWT_SECRET"].ok
    assert not checks["OTP_HMAC_SECRET"].ok
    assert not checks["ADMIN_API_KEY"].ok


def test_live_marketing_requires_vault_encryption_key():
    env = valid_env()
    env["META_CAPI_ACCESS_TOKEN"] = "real-token-value"
    checks = {check.name: check for check in inspect_environment(env)}
    assert "MARKETING_CREDENTIAL_ENCRYPTION_KEY" in checks
    assert not checks["MARKETING_CREDENTIAL_ENCRYPTION_KEY"].ok
    env["MARKETING_CREDENTIAL_ENCRYPTION_KEY"] = "k" * 48
    checks = {check.name: check for check in inspect_environment(env)}
    assert checks["MARKETING_CREDENTIAL_ENCRYPTION_KEY"].ok
