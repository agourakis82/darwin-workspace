"""Helpers for loading optional FastAPI routers dynamically."""

from __future__ import annotations

import asyncio
from dataclasses import dataclass, field
from importlib import import_module
from typing import Any, Callable, Dict, List, Optional

from app.core.logging import get_logger

logger = get_logger("darwin.bootstrap.routers")

Callback = Callable[[], Any]


@dataclass
class RouterSpec:
    name: str
    module: str
    attr: str = "router"
    feature_flag: Optional[str] = None
    description: str = ""
    emoji: str = ""
    init_attr: Optional[str] = None
    shutdown_attr: Optional[str] = None
    init_module: Optional[str] = None
    shutdown_module: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)
    loader: Optional[Callable[[], "LoadedRouter"]] = None
    include_kwargs: Dict[str, Any] = field(default_factory=dict)


@dataclass
class LoadedRouter:
    name: str
    router: Optional[Any]
    startup: Optional[Callback]
    shutdown: Optional[Callback]
    available: bool
    description: str = ""
    emoji: str = ""
    metadata: Dict[str, Any] = field(default_factory=dict)
    include_kwargs: Dict[str, Any] = field(default_factory=dict)

    def is_enabled(self) -> bool:
        return self.available and self.router is not None


def _feature_enabled(settings, flag: Optional[str]) -> bool:
    if flag is None:
        return True
    try:
        return bool(settings.features_enabled.get(flag, True))
    except Exception:  # pragma: no cover - defensive
        return True


def _import_attribute(module_path: str, attribute: str) -> Any:
    module = import_module(module_path)
    return getattr(module, attribute)


def _load_from_spec(spec: RouterSpec) -> LoadedRouter:
    metadata = dict(spec.metadata)
    metadata.setdefault("feature_flag", spec.feature_flag)
    try:
        module = import_module(spec.module)
        router = getattr(module, spec.attr)
        init_module_name = spec.init_module or spec.module
        shutdown_module_name = spec.shutdown_module or init_module_name

        startup = getattr(import_module(init_module_name), spec.init_attr) if spec.init_attr else None
        shutdown = getattr(import_module(shutdown_module_name), spec.shutdown_attr) if spec.shutdown_attr else None

        logger.info("%s%s router loaded successfully", spec.emoji + " " if spec.emoji else "", spec.name)
        return LoadedRouter(
            name=spec.name,
            router=router,
            startup=startup,
            shutdown=shutdown,
            available=True,
            description=spec.description,
            emoji=spec.emoji,
            metadata=metadata,
            include_kwargs=dict(spec.include_kwargs),
        )
    except Exception as exc:
        logger.warning("%s router not available: %s", spec.name, exc)
        return LoadedRouter(
            name=spec.name,
            router=None,
            startup=None,
            shutdown=None,
            available=False,
            description=spec.description,
            emoji=spec.emoji,
            metadata=metadata,
            include_kwargs=dict(spec.include_kwargs),
        )


def _load_rag_router() -> LoadedRouter:
    """Custom loader for RAG router that tries full then basic implementation."""
    metadata: Dict[str, Any] = {}

    try:
        module = import_module("app.routers.rag_plus")
        router = getattr(module, "router")
        metadata["mode"] = "full"
        logger.info("🧠 RAG++ full router loaded successfully")
        return LoadedRouter(
            name="rag_plus",
            router=router,
            startup=None,
            shutdown=None,
            available=True,
            description="RAG++ Enhanced Research",
            emoji="🧠",
            metadata=metadata,
            include_kwargs={"prefix": "/api/v1", "tags": ["RAG++ Enhanced Research"]},
        )
    except Exception as exc:
        logger.warning("RAG++ full router not available: %s", exc)

    try:
        module = import_module("app.routers.rag_plus_basic")
        router = getattr(module, "router")
        metadata["mode"] = "basic"
        logger.info("🧠 RAG++ basic router loaded successfully")
        return LoadedRouter(
            name="rag_plus",
            router=router,
            startup=None,
            shutdown=None,
            available=True,
            description="RAG++ Basic Research",
            emoji="🧠",
            metadata=metadata,
            include_kwargs={"prefix": "/api/v1", "tags": ["RAG++ Enhanced Research"]},
        )
    except Exception as exc:
        logger.warning("RAG++ router not available: %s", exc)

    metadata["mode"] = "none"
    return LoadedRouter(
        name="rag_plus",
        router=None,
        startup=None,
        shutdown=None,
        available=False,
        description="RAG++ Research",
        emoji="🧠",
        metadata=metadata,
        include_kwargs={"prefix": "/api/v1", "tags": ["RAG++ Enhanced Research"]},
    )


ROUTER_SPECS: List[RouterSpec] = [
    RouterSpec(
        name="score_contracts",
        module="app.routers.score_contracts",
        description="Score Contracts with secure sandbox execution",
        include_kwargs={"prefix": "/api/v1", "tags": ["Score Contracts"]},
    ),
    RouterSpec(
        name="tree_search",
        module="app.routers.tree_search",
        description="Tree Search PUCT with advanced MCTS algorithms",
        include_kwargs={"prefix": "/api/v1", "tags": ["Tree Search PUCT"]},
    ),
    RouterSpec(
        name="scientific_discovery",
        module="app.routers.scientific_discovery",
        description="Scientific Discovery orchestration",
        feature_flag="cross_domain_discovery",
        include_kwargs={"prefix": "/api/v1", "tags": ["Scientific Discovery"]},
    ),
    RouterSpec(
        name="knowledge_graph",
        module="app.knowledge_graph",
        description="Knowledge Graph router",
        emoji="🌐",
        feature_flag="knowledge_graph",
        # Router already defines full '/api/v1/knowledge-graph' prefix
        include_kwargs={"tags": ["Knowledge Graph"]},
    ),
    RouterSpec(
        name="multi_ai",
        module="app.multi_ai",
        description="Multi-AI Hub orchestration",
        emoji="🎯",
        feature_flag="multi_ai_hub",
        init_attr="initialize_multi_ai_hub",
        shutdown_attr="shutdown_multi_ai_hub",
    ),
    RouterSpec(
        name="ai_agents",
        module="app.routers.ai_agents",
        description="AutoGen Multi-Agent Research Team",
        emoji="🤖",
        init_module="app.ai_agents",
        init_attr="initialize_research_team",
        shutdown_module="app.ai_agents",
        shutdown_attr="shutdown_research_team",
        include_kwargs={"tags": ["AI Agents Research Team"]},
    ),
    RouterSpec(
        name="discovery",
        module="app.routers.discovery",
        description="Universal Scientific Discovery",
        feature_flag="cross_domain_discovery",
        include_kwargs={"prefix": "/api/v1", "tags": ["Universal Scientific Discovery"]},
    ),
    RouterSpec(
        name="custom_gpt",
        module="app.routers.custom_gpt",
        description="ChatGPT Actions integration",
        include_kwargs={"prefix": "/api/v1", "tags": ["Custom GPT"]},
    ),
    RouterSpec(
        name="ultra_performance",
        module="app.routers.ultra_performance",
        description="JAX Ultra-Performance Engine",
        emoji="⚡",
        init_module="app.performance",
        init_attr="initialize_performance_engine",
        shutdown_module="app.performance",
        shutdown_attr="shutdown_performance_engine",
        include_kwargs={"tags": ["Ultra-Performance Revolutionary"]},
    ),
    RouterSpec(
        name="data_pipeline",
        module="app.routers.data_pipeline",
        description="Million Scaffold Data Pipeline",
        emoji="🌊",
        feature_flag="real_time_processing",
        init_attr="initialize_data_pipeline",
        shutdown_attr="shutdown_data_pipeline",
        include_kwargs={"tags": ["Data Pipeline Million Scaffold"]},
    ),
    RouterSpec(
        name="monitoring_dashboard",
        module="app.routers.monitoring_dashboard",
        description="Monitoring Dashboard",
        emoji="📊",
        feature_flag="advanced_analytics",
        include_kwargs={"tags": ["Monitoring"]},
    ),
    RouterSpec(
        name="mcp",
        module="app.routers.mcp",
        description="Claude Desktop MCP integration",
        emoji="🔌",
        feature_flag="mcp_server",
        include_kwargs={"prefix": "/api/v1/mcp", "tags": ["MCP"]},
    ),
    RouterSpec(
        name="memory",
        module="app.routers.memory",
        description="Semantic Memory API",
        emoji="🧠",
        include_kwargs={"tags": ["Memory"]},
    ),
    RouterSpec(
        name="ai_models",
        module="app.routers.ai_models_router",
        description="Local AI models API",
        include_kwargs={"tags": ["AI Models"]},
    ),
    RouterSpec(
        name="benchmark",
        module="app.routers.benchmark_router",
        description="Model benchmarking endpoints",
        include_kwargs={"tags": ["Benchmarks"]},
    ),
    RouterSpec(
        name="rag_test",
        module="app.routers.rag_test",
        description="RAG diagnostic endpoints",
        include_kwargs={"prefix": "/api/v1", "tags": ["RAG Test"]},
    ),
    RouterSpec(
        name="frontend",
        module="app.routers.frontend_router",
        description="Frontend proxy endpoints",
        include_kwargs={"tags": ["Frontend"]},
    ),
    RouterSpec(
        name="export_tools",
        module="app.routers.export_tools",
        description="Knowledge export tools",
        include_kwargs={"prefix": "/api/v1", "tags": ["Export Tools"]},
    ),
    RouterSpec(
        name="alerts",
        module="app.routers.alerts",
        description="Smart alerts for discoveries",
        emoji="🔔",
        include_kwargs={"prefix": "/api/v1", "tags": ["Smart Alerts"]},
    ),
    RouterSpec(
        name="trends",
        module="app.routers.trends",
        description="Emerging trends visualization",
        emoji="📈",
        include_kwargs={"prefix": "/api/v1", "tags": ["Emerging Trends"]},
    ),
    RouterSpec(
        name="multi_ai_comparison",
        module="app.routers.multi_ai_comparison",
        description="Multi-AI comparison endpoints",
        include_kwargs={"prefix": "/api/v1", "tags": ["Multi-AI Comparison"]},
    ),
    RouterSpec(
        name="rag_plus",
        module="app.routers.rag_plus",  # placeholder, handled by loader
        loader=_load_rag_router,
    ),
]


def load_optional_routers(settings) -> List[LoadedRouter]:
    """Load optional routers based on feature flags and availability."""
    loaded: List[LoadedRouter] = []
    for spec in ROUTER_SPECS:
        if spec.loader is not None:
            loaded.append(spec.loader())
            continue

        if not _feature_enabled(settings, spec.feature_flag):
            logger.info("%s%s router skipped (feature flag disabled)", spec.emoji + " " if spec.emoji else "", spec.name)
            continue

        loaded.append(_load_from_spec(spec))

    return loaded


async def run_startup(callbacks: List[Callback]) -> None:
    for callback in callbacks:
        try:
            result = callback()
            if asyncio.iscoroutine(result):
                await result
        except Exception as exc:  # pragma: no cover - startup robustness
            logger.error("Error during startup callback %s: %s", callback, exc)


async def run_shutdown(callbacks: List[Callback]) -> None:
    for callback in callbacks:
        try:
            result = callback()
            if asyncio.iscoroutine(result):
                await result
        except Exception as exc:  # pragma: no cover - shutdown best effort
            logger.error("Error during shutdown callback %s: %s", callback, exc)


__all__ = ["RouterSpec", "LoadedRouter", "load_optional_routers", "run_startup", "run_shutdown"]
