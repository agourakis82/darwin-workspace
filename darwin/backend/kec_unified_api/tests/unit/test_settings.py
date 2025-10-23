import yaml
import pytest

from app.config import settings as settings_module
from app.config.settings import Settings, _apply_yaml_overrides, get_settings, load_settings

pytestmark = pytest.mark.unit


def test_settings_parses_cors_values():
    settings = Settings(
        cors_origins="https://foo.com, https://bar.com",
        cors_methods="GET, POST",
        cors_headers="*",
    )

    assert settings.cors_origins == ["https://foo.com", "https://bar.com"]
    assert settings.cors_methods == ["GET", "POST"]
    assert settings.cors_headers == ["*"]


def test_settings_connection_urls_and_environment_flags():
    settings = Settings(
        env="production",
        database={
            "postgres_user": "darwin",
            "postgres_password": "secret",
            "postgres_host": "db.internal",
            "postgres_port": 5433,
            "postgres_db": "metrics",
            "redis_host": "cache.internal",
            "redis_port": 6380,
            "redis_db": 2,
            "redis_password": "redis-secret",
        },
    )

    assert settings.database_url == "postgresql://darwin:secret@db.internal:5433/metrics"
    assert settings.redis_url == "redis://:redis-secret@cache.internal:6380/2"
    assert settings.is_production is True
    assert settings.is_development is False


def test_settings_domain_and_provider_configs():
    settings = Settings(
        domains={
            "biomaterials_enabled": False,
            "kec_alpha_threshold": 0.1,
            "percolation_threshold": 0.61,
        },
        multi_ai={
            "openai_api_key": "openai-key",
            "anthropic_api_key": "anthropic-key",
            "mistral_model": "mistral-latest",
        },
    )

    biomaterials_config = settings.get_domain_config("biomaterials")
    assert biomaterials_config["enabled"] is False
    assert biomaterials_config["kec_threshold"] == 0.1

    unknown_config = settings.get_domain_config("unknown")
    assert unknown_config == {}

    openai_config = settings.get_ai_provider_config("openai")
    assert openai_config["api_key"] == "openai-key"

    anthropic_config = settings.get_ai_provider_config("anthropic")
    assert anthropic_config["api_key"] == "anthropic-key"

    assert settings.get_ai_provider_config("missing") == {}


def test_apply_yaml_overrides_updates_nested_sections():
    settings = Settings()
    overrides = {
        "hybrid_ai": {
            "local_first": True,
            "allow_web_bursts": True,
            "default_provider": "anthropic",
            "timeouts": {"request_timeout": 42},
            "retries": {"max_attempts": 5},
            "routing": {"weights": {"claude": 2, "gpt": "3"}},
        },
        "features": {"experimental_features": True},
        "plugins": {"auto_load": ["kec", "rag"]},
    }

    _apply_yaml_overrides(settings, overrides)

    assert settings.hybrid.local_first is True
    assert settings.hybrid.allow_web_bursts is True
    assert settings.multi_ai.default_provider == "anthropic"
    assert settings.hybrid.request_timeout == 42
    assert settings.hybrid.retries == 5
    assert settings.hybrid.routing_weights == {"claude": 2, "gpt": 3}
    assert settings.features_enabled["experimental_features"] is True
    assert settings.plugins_auto_load == ["kec", "rag"]


def test_load_settings_honors_yaml_file(monkeypatch, tmp_path):
    overrides = {
        "hybrid_ai": {"local_first": True},
        "features": {"multi_ai_hub": False},
    }
    config_file = tmp_path / "settings.yaml"
    config_file.write_text(yaml.safe_dump(overrides), encoding="utf-8")

    monkeypatch.setenv("CONFIG_FILE", str(config_file))

    loaded = load_settings()

    assert loaded.hybrid.local_first is True
    assert loaded.features_enabled["multi_ai_hub"] is False


def test_get_settings_returns_cached_instance(monkeypatch):
    sentinel = Settings(env="staging")
    monkeypatch.setattr(settings_module, "settings", sentinel)

    assert get_settings() is sentinel
