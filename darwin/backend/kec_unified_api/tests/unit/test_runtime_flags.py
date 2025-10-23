import importlib

import pytest

pytestmark = pytest.mark.unit


def reload_flags(monkeypatch, **env):
    module = importlib.import_module("app.config.runtime_flags")
    for key in ["ENABLE_GCP_INTEGRATIONS", "ENABLE_VERTEX_AI", "VERTEX_AI_ENABLED", "ENABLE_BIGQUERY", "BIGQUERY_ENABLED"]:
        if key in env:
            monkeypatch.setenv(key, env[key])
        else:
            monkeypatch.delenv(key, raising=False)
    importlib.reload(module)
    return module


def test_flags_disabled_by_default(monkeypatch):
    flags = reload_flags(monkeypatch)
    assert flags.gcp_enabled() is False
    assert flags.vertex_ai_enabled() is False
    assert flags.bigquery_enabled() is False


def test_enabling_gcp_toggles_vertex_and_bigquery(monkeypatch):
    flags = reload_flags(
        monkeypatch,
        ENABLE_GCP_INTEGRATIONS="true",
        ENABLE_VERTEX_AI="true",
        ENABLE_BIGQUERY="true",
    )
    assert flags.gcp_enabled() is True
    assert flags.vertex_ai_enabled() is True
    assert flags.bigquery_enabled() is True


def test_vertex_flag_respects_legacy_env(monkeypatch):
    flags = reload_flags(
        monkeypatch,
        ENABLE_GCP_INTEGRATIONS="true",
        VERTEX_AI_ENABLED="true",
    )
    assert flags.vertex_ai_enabled() is True


def test_bigquery_flag_requires_global_toggle(monkeypatch):
    flags = reload_flags(
        monkeypatch,
        ENABLE_GCP_INTEGRATIONS="false",
        ENABLE_BIGQUERY="true",
    )
    assert flags.bigquery_enabled() is False
