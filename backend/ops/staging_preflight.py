"""Production/staging configuration preflight. Never prints secret values."""
from __future__ import annotations

import os
import sys
from dataclasses import dataclass
from typing import Mapping

PLACEHOLDERS = ("change-me", "replace-with", "example.com", "your-secret", "changeme")


@dataclass(frozen=True)
class Check:
    name: str
    ok: bool
    detail: str


def _looks_configured(value: str | None, minimum: int = 1) -> bool:
    if not value or len(value.strip()) < minimum:
        return False
    lowered = value.lower()
    return not any(marker in lowered for marker in PLACEHOLDERS)


def inspect_environment(env: Mapping[str, str]) -> list[Check]:
    app_env = env.get("APP_ENV", "").strip().lower()
    database_url = env.get("DATABASE_URL", "")
    checks = [
        Check("APP_ENV", app_env in {"staging", "production"},
              "staging/production explicitly selected" if app_env in {"staging", "production"} else "set APP_ENV=staging or production"),
        Check("DATABASE_URL", database_url.startswith(("postgresql://", "postgresql+psycopg://")),
              "PostgreSQL URL configured" if database_url.startswith(("postgresql://", "postgresql+psycopg://")) else "staging/production requires PostgreSQL"),
        Check("AUTO_CREATE_SCHEMA", env.get("AUTO_CREATE_SCHEMA", "false").lower() != "true",
              "automatic schema creation disabled" if env.get("AUTO_CREATE_SCHEMA", "false").lower() != "true" else "must be false; use Alembic migrations"),
    ]
    for key in ("JWT_SECRET", "OTP_HMAC_SECRET"):
        value = env.get(key)
        ok = _looks_configured(value, 32)
        checks.append(Check(key, ok, "configured" if ok else "missing, placeholder, or shorter than 32 characters"))
    admin_key = env.get("ADMIN_API_KEY")
    admin_ok = _looks_configured(admin_key, 32)
    checks.append(Check("ADMIN_API_KEY", admin_ok, "configured" if admin_ok else "missing, placeholder, or shorter than 32 characters"))

    # A configured live marketing credential vault must have an encryption key.
    live_marketing = any(_looks_configured(env.get(k), 8) for k in (
        "META_CAPI_ACCESS_TOKEN", "GA4_API_SECRET", "TIKTOK_ACCESS_TOKEN"
    ))
    if live_marketing:
        vault_ok = _looks_configured(env.get("MARKETING_CREDENTIAL_ENCRYPTION_KEY"), 32)
        checks.append(Check("MARKETING_CREDENTIAL_ENCRYPTION_KEY", vault_ok,
                            "configured" if vault_ok else "required when marketing credentials are configured"))
    return checks


def main() -> int:
    checks = inspect_environment(os.environ)
    for item in checks:
        print(f"[{'PASS' if item.ok else 'FAIL'}] {item.name}: {item.detail}")
    failed = sum(not item.ok for item in checks)
    print(f"Preflight: {len(checks) - failed}/{len(checks)} checks passed")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
