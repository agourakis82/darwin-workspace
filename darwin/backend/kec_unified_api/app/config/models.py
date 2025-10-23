"""Pydantic settings models used by DARWIN configuration."""

from typing import Dict, List, Optional

from pydantic import BaseModel, Field
from pydantic_settings import BaseSettings


class MultiAIConfig(BaseSettings):
    """Multi-AI provider configurations."""

    # OpenAI Configuration
    openai_api_key: Optional[str] = Field(default=None)
    openai_model: str = Field(default="gpt-4-turbo")
    openai_max_tokens: int = Field(default=4096)

    # Anthropic Configuration
    anthropic_api_key: Optional[str] = Field(default=None)
    anthropic_model: str = Field(default="claude-3-sonnet-20240229")
    anthropic_max_tokens: int = Field(default=4096)

    # Google/Vertex AI Configuration
    gcp_project_id: Optional[str] = Field(default=None)
    gcp_region: str = Field(default="us-central1")
    vertex_ai_model: str = Field(default="gemini-1.5-pro")

    # Cohere Configuration
    cohere_api_key: Optional[str] = Field(default=None)
    cohere_model: str = Field(default="command-r-plus")

    # Mistral Configuration
    mistral_api_key: Optional[str] = Field(default=None)
    mistral_model: str = Field(default="mistral-large-latest")

    # Default provider for multi-AI routing
    default_provider: str = Field(default="openai")

    class Config:
        env_prefix = "MULTI_AI_"
        case_sensitive = False


class DatabaseConfig(BaseSettings):
    """Database and storage configurations."""

    # PostgreSQL
    postgres_host: str = Field(default="localhost")
    postgres_port: int = Field(default=5432)
    postgres_db: str = Field(default="darwin_brain")
    postgres_user: str = Field(default="postgres")
    postgres_password: str = Field(default="")

    # Redis Cache
    redis_host: str = Field(default="localhost")
    redis_port: int = Field(default=6379)
    redis_db: int = Field(default=0)
    redis_password: Optional[str] = Field(default=None)

    # BigQuery (GCP)
    bq_dataset: Optional[str] = Field(default=None)
    bq_table: Optional[str] = Field(default=None)
    bq_location: str = Field(default="US")

    # ChromaDB Vector Store
    chroma_host: str = Field(default="localhost")
    chroma_port: int = Field(default=8000)
    chroma_collection: str = Field(default="darwin_knowledge")

    # Vector Backend Selection
    vector_backend: str = Field(default="chroma")  # chroma, gcp_bq, etc.

    class Config:
        env_prefix = "DB_"
        case_sensitive = False


class DomainConfig(BaseSettings):
    """Domain-specific research configurations."""

    # Biomaterials Domain
    biomaterials_enabled: bool = Field(default=True)
    kec_alpha_threshold: float = Field(default=0.05)
    percolation_threshold: float = Field(default=0.593)

    # Neuroscience Domain
    neuroscience_enabled: bool = Field(default=True)
    eeg_sample_rate: int = Field(default=1000)
    mne_verbose: str = Field(default="WARNING")

    # Philosophy Domain
    philosophy_enabled: bool = Field(default=True)
    logic_engine: str = Field(default="sympy")  # sympy, prolog, pyke
    reasoning_depth: int = Field(default=5)

    # Quantum Mechanics Domain
    quantum_enabled: bool = Field(default=True)
    quantum_backend: str = Field(default="qiskit")  # qiskit, cirq, pennylane
    quantum_simulator: str = Field(default="aer_simulator")
    max_qubits: int = Field(default=32)

    # Psychiatry Domain
    psychiatry_enabled: bool = Field(default=True)
    clinical_model_path: Optional[str] = Field(default=None)
    psychopy_backend: str = Field(default="pyglet")

    class Config:
        env_prefix = "DOMAIN_"
        case_sensitive = False


class MCPConfig(BaseSettings):
    """MCP Server configuration."""

    # MCP Server Settings
    mcp_enabled: bool = Field(default=True)
    mcp_name: str = Field(default="darwin-meta-research-brain")
    mcp_version: str = Field(default="1.0.0")
    mcp_description: str = Field(default="DARWIN Meta-Research Brain - Unified Scientific Discovery Platform")

    # MCP Tool Configuration
    mcp_tools_enabled: List[str] = Field(
        default=[
            "kec_metrics",
            "rag_plus",
            "tree_search",
            "discovery",
            "score_contracts",
            "multi_ai_chat",
            "philosophy_reasoning",
            "quantum_simulation",
            "psychiatry_assessment",
        ]
    )

    # MCP Resource Configuration
    mcp_resources_enabled: bool = Field(default=True)
    mcp_resource_templates: bool = Field(default=True)

    class Config:
        env_prefix = "MCP_"
        case_sensitive = False


class SecurityConfig(BaseSettings):
    """Security and authentication configuration."""

    # API Authentication
    api_key_required: bool = Field(default=False)
    api_key: Optional[str] = Field(default=None)
    jwt_secret_key: str = Field(default="your-secret-key-change-in-production")
    jwt_algorithm: str = Field(default="HS256")
    jwt_access_token_expire_minutes: int = Field(default=1440)

    # Rate Limiting
    rate_limit_enabled: bool = Field(default=True)
    rate_limit_requests_per_minute: int = Field(default=60)
    rate_limit_burst_size: int = Field(default=10)

    class Config:
        env_prefix = "SECURITY_"
        case_sensitive = False


class MonitoringConfig(BaseSettings):
    """Monitoring and observability configuration."""

    # Logging
    log_level: str = Field(default="INFO")
    log_format: str = Field(default="json")  # json, structured, simple
    log_file: Optional[str] = Field(default=None)

    # Metrics
    metrics_enabled: bool = Field(default=True)
    prometheus_port: int = Field(default=9090)

    # Tracing
    tracing_enabled: bool = Field(default=False)
    jaeger_endpoint: Optional[str] = Field(default=None)

    # Sentry Error Tracking
    sentry_dsn: Optional[str] = Field(default=None)
    sentry_environment: str = Field(default="development")

    class Config:
        env_prefix = "MONITORING_"
        case_sensitive = False


class DiscoveryConfig(BaseSettings):
    """Scientific discovery and RSS feed configuration."""

    # Discovery Settings
    discovery_enabled: bool = Field(default=True)
    discovery_interval: int = Field(default=3600)  # seconds
    novelty_threshold: float = Field(default=0.7)
    max_articles_per_run: int = Field(default=100)

    # RSS Feeds
    rss_feeds: List[str] = Field(
        default=[
            "https://arxiv.org/rss/cond-mat.mtrl-sci",  # Materials Science
            "https://arxiv.org/rss/q-bio",  # Quantitative Biology
            "https://arxiv.org/rss/physics.bio-ph",  # Biological Physics
            "https://arxiv.org/rss/quant-ph",  # Quantum Physics
            "https://arxiv.org/rss/cs.AI",  # Artificial Intelligence
            "https://www.nature.com/nature.rss",  # Nature
            "https://www.science.org/rss/current.xml",  # Science Magazine
        ]
    )

    # Content Processing
    content_extraction_enabled: bool = Field(default=True)
    full_text_extraction: bool = Field(default=True)

    class Config:
        env_prefix = "DISCOVERY_"
        case_sensitive = False


class HybridAIConfig(BaseModel):
    """Hybrid AI routing and toggles loaded optionally from YAML."""

    local_first: bool = Field(default=True)
    allow_web_bursts: bool = Field(default=True)
    request_timeout: int = Field(default=30)
    retries: int = Field(default=2)
    routing_weights: Dict[str, int] = Field(default_factory=dict)

    class Config:
        arbitrary_types_allowed = True


__all__ = [
    "MultiAIConfig",
    "DatabaseConfig",
    "DomainConfig",
    "MCPConfig",
    "SecurityConfig",
    "MonitoringConfig",
    "DiscoveryConfig",
    "HybridAIConfig",
]
