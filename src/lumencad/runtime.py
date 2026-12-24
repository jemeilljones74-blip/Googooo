"""Runtime environment policy helpers."""
from __future__ import annotations


def is_production_environment(value: str | None) -> bool:
    """Return True for explicitly production-like environment labels."""
    return str(value or "").strip().lower() in {"production", "prod"}
