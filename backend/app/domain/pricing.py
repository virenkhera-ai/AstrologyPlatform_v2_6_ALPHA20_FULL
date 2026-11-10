from __future__ import annotations
import os

def credits_for_usage(usage_type: str) -> int:
    """Configurable credit tariff. Defaults charge one credit per text turn."""
    key = f"CREDITS_PER_{usage_type.upper()}"
    default = "1" if usage_type.upper() == "TEXT" else "0"
    try:
        value = int(os.getenv(key, default))
    except ValueError:
        raise ValueError(f"{key} must be an integer")
    if value < 0 or value > 1000:
        raise ValueError(f"{key} must be between 0 and 1000")
    return value
