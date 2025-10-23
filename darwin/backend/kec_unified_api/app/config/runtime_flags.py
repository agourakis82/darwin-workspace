"""Runtime feature flags exposed via environment variables.

These toggles centralize optional integrations so the backend can run in a
local-only setup without pulling heavy cloud dependencies.
"""

from __future__ import annotations

import os
from functools import lru_cache

_TRUE_VALUES = {"1", "true", "yes", "on"}


def _env_flag(name: str, default: str = "false") -> bool:
    value = os.getenv(name)
    if value is None:
        value = default
    return value.strip().lower() in _TRUE_VALUES


@lru_cache
def gcp_enabled() -> bool:
    """Global kill-switch for any GCP/Vertex/BigQuery integration."""
    return _env_flag("ENABLE_GCP_INTEGRATIONS", "false")


@lru_cache
def vertex_ai_enabled() -> bool:
    """Whether Vertex AI should be wired up."""
    base = _env_flag("ENABLE_VERTEX_AI", os.getenv("VERTEX_AI_ENABLED", "false") or "false")
    return base and gcp_enabled()


@lru_cache
def bigquery_enabled() -> bool:
    """Whether BigQuery analytics should be active."""
    base = _env_flag("ENABLE_BIGQUERY", os.getenv("BIGQUERY_ENABLED", "false") or "false")
    return base and gcp_enabled()


__all__ = ["gcp_enabled", "vertex_ai_enabled", "bigquery_enabled"]
