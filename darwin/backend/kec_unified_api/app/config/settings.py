"""Application settings loader for DARWIN Meta-Research Brain."""

from __future__ import annotations

import os
from pathlib import Path
from typing import Any, Dict

import yaml
from pydantic import Field, validator
from pydantic_settings import BaseSettings

from .models import (
    DatabaseConfig,
    DiscoveryConfig,
    DomainConfig,
    HybridAIConfig,
    MCPConfig,
    MonitoringConfig,
    MultiAIConfig,
    SecurityConfig,
)


class Settings(BaseSettings):
    """Main configuration class consolidating all settings."""

    # Application Settings
    app_name: str = Field(default="DARWIN Meta-Research Brain")
    app_version: str = Field(default="1.0.0")
    app_description: str = Field(
        default="Unified Scientific Discovery Platform with Multi-Domain Research Capabilities"
    )

    # Environment
    env: str = Field(default="development")
    debug: bool = Field(default=False)

    # Server Settings
    host: str = Field(default="0.0.0.0")
    port: int = Field(default=8000)
    reload: bool = Field(default=False)
    workers: int = Field(default=1)

    # CORS
    cors_enabled: bool = Field(default=True)
    cors_origins: list[str] = Field(default=["*"])
    cors_methods: list[str] = Field(default=["*"])
    cors_headers: list[str] = Field(default=["*"])

    # Static Files
    static_files_enabled: bool = Field(default=True)
    static_path: str = Field(default="static")

    # Paths
    base_path: Path = Field(default_factory=lambda: Path(__file__).parent.parent)
    data_path: Path = Field(default_factory=lambda: Path("data"))
    logs_path: Path = Field(default_factory=lambda: Path("logs"))

    # Sub-configurations
    multi_ai: MultiAIConfig = MultiAIConfig()
    database: DatabaseConfig = DatabaseConfig()
    domains: DomainConfig = DomainConfig()
    mcp: MCPConfig = MCPConfig()
    security: SecurityConfig = SecurityConfig()
    monitoring: MonitoringConfig = MonitoringConfig()
    discovery: DiscoveryConfig = DiscoveryConfig()
    hybrid: HybridAIConfig = HybridAIConfig()

    plugins_auto_load: list[str] = Field(
        default_factory=lambda: [
            "biomaterials",
            "huggingface",
            "heliobiology",
            "psychiatry",
            "complex_systems",
            "internal_medicine",
            "philosophy",
            "meta_discovery",
            "chemistry",
            "physics",
            "q1_scholar",
        ]
    )

    # Feature Flags
    features_enabled: Dict[str, bool] = Field(
        default_factory=lambda: {
            "multi_ai_hub": True,
            "knowledge_graph": True,
            "cross_domain_discovery": True,
            "mcp_server": True,
            "real_time_processing": True,
            "advanced_analytics": True,
            "experimental_features": False,
        }
    )

    @validator("cors_origins", pre=True)
    def parse_cors_origins(cls, value: Any) -> list[str]:
        if isinstance(value, str):
            return [origin.strip() for origin in value.split(",")]
        return value

    @validator("cors_methods", "cors_headers", pre=True)
    def parse_cors_lists(cls, value: Any) -> list[str]:
        if isinstance(value, str):
            stripped = value.strip()
            if stripped == "*":
                return ["*"]
            return [item.strip() for item in stripped.split(",") if item.strip()]
        return value

    # Convenience helpers -------------------------------------------------

    @property
    def database_url(self) -> str:
        """Generate PostgreSQL database URL."""
        return (
            f"postgresql://{self.database.postgres_user}:{self.database.postgres_password}"
            f"@{self.database.postgres_host}:{self.database.postgres_port}/{self.database.postgres_db}"
        )

    @property
    def redis_url(self) -> str:
        """Generate Redis connection URL."""
        auth = f":{self.database.redis_password}@" if self.database.redis_password else ""
        return f"redis://{auth}{self.database.redis_host}:{self.database.redis_port}/{self.database.redis_db}"

    @property
    def is_production(self) -> bool:
        return self.env.lower() == "production"

    @property
    def is_development(self) -> bool:
        return self.env.lower() == "development"

    def get_domain_config(self, domain: str) -> Dict[str, Any]:
        domain_configs = {
            "biomaterials": {
                "enabled": self.domains.biomaterials_enabled,
                "kec_threshold": self.domains.kec_alpha_threshold,
                "percolation_threshold": self.domains.percolation_threshold,
            },
            "neuroscience": {
                "enabled": self.domains.neuroscience_enabled,
                "eeg_sample_rate": self.domains.eeg_sample_rate,
                "mne_verbose": self.domains.mne_verbose,
            },
            "philosophy": {
                "enabled": self.domains.philosophy_enabled,
                "logic_engine": self.domains.logic_engine,
                "reasoning_depth": self.domains.reasoning_depth,
            },
            "quantum_mechanics": {
                "enabled": self.domains.quantum_enabled,
                "backend": self.domains.quantum_backend,
                "simulator": self.domains.quantum_simulator,
                "max_qubits": self.domains.max_qubits,
            },
            "psychiatry": {
                "enabled": self.domains.psychiatry_enabled,
                "model_path": self.domains.clinical_model_path,
                "psychopy_backend": self.domains.psychopy_backend,
            },
        }
        return domain_configs.get(domain, {})

    def get_ai_provider_config(self, provider: str) -> Dict[str, Any]:
        provider_configs = {
            "openai": {
                "api_key": self.multi_ai.openai_api_key,
                "model": self.multi_ai.openai_model,
                "max_tokens": self.multi_ai.openai_max_tokens,
            },
            "anthropic": {
                "api_key": self.multi_ai.anthropic_api_key,
                "model": self.multi_ai.anthropic_model,
                "max_tokens": self.multi_ai.anthropic_max_tokens,
            },
            "vertex_ai": {
                "project_id": self.multi_ai.gcp_project_id,
                "region": self.multi_ai.gcp_region,
                "model": self.multi_ai.vertex_ai_model,
            },
            "cohere": {
                "api_key": self.multi_ai.cohere_api_key,
                "model": self.multi_ai.cohere_model,
            },
            "mistral": {
                "api_key": self.multi_ai.mistral_api_key,
                "model": self.multi_ai.mistral_model,
            },
        }
        return provider_configs.get(provider, {})

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False
        use_enum_values = True
        extra = "ignore"


def _apply_yaml_overrides(instance: Settings, overrides: Dict[str, Any]) -> None:
    hybrid_cfg = overrides.get("hybrid_ai") or {}
    if isinstance(hybrid_cfg, dict):
        if "local_first" in hybrid_cfg:
            instance.hybrid.local_first = bool(hybrid_cfg["local_first"])
        if "allow_web_bursts" in hybrid_cfg:
            instance.hybrid.allow_web_bursts = bool(hybrid_cfg["allow_web_bursts"])
        if "default_provider" in hybrid_cfg:
            instance.multi_ai.default_provider = str(hybrid_cfg["default_provider"])

        timeouts = hybrid_cfg.get("timeouts") or {}
        if "request_timeout" in timeouts:
            instance.hybrid.request_timeout = int(timeouts["request_timeout"])

        retries = hybrid_cfg.get("retries") or {}
        if "max_attempts" in retries:
            instance.hybrid.retries = int(retries["max_attempts"])

        routing = hybrid_cfg.get("routing") or {}
        weights = routing.get("weights") if isinstance(routing, dict) else None
        if isinstance(weights, dict):
            instance.hybrid.routing_weights = {str(k): int(v) for k, v in weights.items()}

    features = overrides.get("features") or {}
    if isinstance(features, dict):
        instance.features_enabled.update({str(k): bool(v) for k, v in features.items()})

    plugins_cfg = overrides.get("plugins") or {}
    if isinstance(plugins_cfg, dict):
        auto_load = plugins_cfg.get("auto_load")
        if isinstance(auto_load, list):
            instance.plugins_auto_load = [str(name) for name in auto_load]


def load_settings() -> Settings:
    settings = Settings()

    cfg_path = os.getenv("CONFIG_FILE")
    if cfg_path and os.path.exists(cfg_path):
        try:
            with open(cfg_path, "r", encoding="utf-8") as handle:
                payload = yaml.safe_load(handle) or {}
            if isinstance(payload, dict):
                _apply_yaml_overrides(settings, payload)
        except Exception:
            # Ignore YAML errors to avoid breaking startup
            pass

    return settings


settings = load_settings()


def get_settings() -> Settings:
    """Convenience accessor for dependency injection."""
    return settings


__all__ = [
    "Settings",
    "settings",
    "get_settings",
    "load_settings",
]
