"""
Darwin Discovery System - Universal Scientific Discovery Engine

Meta-framework para descoberta científica verificável em qualquer domínio.
Arquitetura: Search → Evaluate → Verify

Componentes:
- core: Meta-engine agnóstico de domínio
- agents: Multi-LLM ensemble orchestration
- judges: Domain-specific evaluation
- verifiers: Multi-level validation (formal, empirical, epistemic)
- domains: Plug & play domain adapters (biomaterials, neuroscience, philosophy)
"""

from .core.models import (
    ResearchQuestion,
    Hypothesis,
    Discovery,
    EvaluationReport,
    VerificationReport,
)
from .core.engine import UniversalDiscoveryEngine
from .router import discovery_router

__all__ = [
    "ResearchQuestion",
    "Hypothesis",
    "Discovery",
    "EvaluationReport",
    "VerificationReport",
    "UniversalDiscoveryEngine",
    "discovery_router",
]