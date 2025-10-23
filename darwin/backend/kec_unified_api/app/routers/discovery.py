"""
Darwin Discovery API - Scientific Discovery Endpoints

Expõe o sistema de descoberta científica via REST API.
"""

import asyncio
from typing import Any, Dict, Optional
from uuid import UUID

from fastapi import APIRouter, BackgroundTasks, HTTPException, status
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

from ..core.logging import get_logger
from ..domains.discovery import UniversalDiscoveryEngine, ResearchQuestion, Discovery
from ..domains.discovery.agents.orchestrator import MultiAgentOrchestrator
from ..domains.discovery.verifiers.verification_layer import VerificationLayer
from ..domains.discovery.domains.biomaterials import BiomaterialsDomainAdapter

logger = get_logger("darwin.api.discovery")

router = APIRouter(prefix="/discovery", tags=["discovery"])

# In-memory store (TODO: persist to DB/Redis)
_discoveries: Dict[UUID, Discovery] = {}

# Global engine instance (lazy init)
_engine: Optional[UniversalDiscoveryEngine] = None


def get_engine() -> UniversalDiscoveryEngine:
    """Get or create discovery engine."""
    global _engine
    if _engine is None:
        agents = MultiAgentOrchestrator()
        domain = BiomaterialsDomainAdapter()
        verifier = VerificationLayer()
        _engine = UniversalDiscoveryEngine(
            agent_orchestrator=agents,
            domain_adapter=domain,
            verifier=verifier,
        )
        logger.info("✅ Discovery engine initialized")
    return _engine


# ===== REQUEST/RESPONSE MODELS =====

class CreateDiscoveryRequest(BaseModel):
    """Request to start a new discovery."""
    domain: str = Field(..., description="Research domain", example="biomaterials")
    objective: str = Field(..., description="Research objective", example="Find optimal scaffold for neural regeneration")
    constraints: list[str] = Field(default_factory=list, example=["biocompatible", "degradable"])
    metrics: list[str] = Field(..., example=["axon_growth", "synapse_density"])
    context: Dict[str, Any] = Field(default_factory=dict)

    # Engine config
    max_hypotheses: int = Field(default=50, ge=10, le=500)
    top_k: int = Field(default=10, ge=1, le=50)
    generations: int = Field(default=3, ge=1, le=10)


class DiscoveryResponse(BaseModel):
    """Response with discovery ID and status."""
    discovery_id: UUID
    status: str
    message: str


class DiscoveryStatusResponse(BaseModel):
    """Detailed discovery status."""
    discovery_id: UUID
    status: str
    progress: Optional[Dict[str, Any]] = None
    hypotheses_count: int
    top_k_count: int
    best_score: Optional[float] = None
    duration_seconds: Optional[float] = None
    created_at: str
    completed_at: Optional[str] = None


# ===== ENDPOINTS =====

@router.post("/run", response_model=DiscoveryResponse, status_code=status.HTTP_202_ACCEPTED)
async def start_discovery(
    request: CreateDiscoveryRequest,
    background_tasks: BackgroundTasks,
):
    """
    Start a new scientific discovery process.

    Runs in background. Poll `/discovery/status/{discovery_id}` for progress.

    Returns:
        Discovery ID and initial status
    """
    logger.info(f"🚀 Starting discovery | domain={request.domain} | objective={request.objective}")

    try:
        # Create research question
        question = ResearchQuestion(
            domain=request.domain,
            objective=request.objective,
            constraints=request.constraints,
            metrics=request.metrics,
            context=request.context,
        )

        # Initialize discovery
        engine = get_engine()
        engine.config.update({
            "max_hypotheses": request.max_hypotheses,
            "top_k": request.top_k,
            "generations": request.generations,
        })

        # Create placeholder discovery
        discovery = Discovery(question=question, status="pending")
        _discoveries[discovery.id] = discovery

        # Run in background
        background_tasks.add_task(_run_discovery, engine, question, discovery.id)

        return DiscoveryResponse(
            discovery_id=discovery.id,
            status="pending",
            message="Discovery started. Poll /discovery/status/{id} for progress.",
        )

    except Exception as e:
        logger.error(f"Failed to start discovery: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


async def _run_discovery(engine: UniversalDiscoveryEngine, question: ResearchQuestion, discovery_id: UUID):
    """Background task to run discovery."""
    try:
        logger.info(f"Running discovery {discovery_id}")
        discovery = await engine.discover(question)
        _discoveries[discovery_id] = discovery
        logger.info(f"✅ Discovery {discovery_id} completed | score={discovery.confidence:.3f}")
    except Exception as e:
        logger.error(f"❌ Discovery {discovery_id} failed: {e}", exc_info=True)
        if discovery_id in _discoveries:
            _discoveries[discovery_id].status = "failed"


@router.get("/status/{discovery_id}", response_model=DiscoveryStatusResponse)
async def get_discovery_status(discovery_id: UUID):
    """
    Get discovery status and progress.

    Args:
        discovery_id: Discovery UUID

    Returns:
        Current status, progress, and results (if completed)
    """
    if discovery_id not in _discoveries:
        raise HTTPException(status_code=404, detail="Discovery not found")

    discovery = _discoveries[discovery_id]

    return DiscoveryStatusResponse(
        discovery_id=discovery.id,
        status=discovery.status.value,
        hypotheses_count=len(discovery.hypotheses),
        top_k_count=len(discovery.top_k),
        best_score=discovery.confidence,
        duration_seconds=discovery.duration_seconds,
        created_at=discovery.created_at.isoformat(),
        completed_at=discovery.completed_at.isoformat() if discovery.completed_at else None,
    )


@router.get("/results/{discovery_id}")
async def get_discovery_results(discovery_id: UUID):
    """
    Get full discovery results (hypotheses, evaluations, verification).

    Args:
        discovery_id: Discovery UUID

    Returns:
        Complete Discovery object with all data
    """
    if discovery_id not in _discoveries:
        raise HTTPException(status_code=404, detail="Discovery not found")

    discovery = _discoveries[discovery_id]

    if discovery.status.value not in ["completed", "failed"]:
        raise HTTPException(status_code=400, detail="Discovery not yet completed")

    return discovery


@router.get("/ai-use-statement/{discovery_id}")
async def get_ai_use_statement(discovery_id: UUID):
    """
    Get AI-Assisted Research Statement for ethical disclosure.

    Args:
        discovery_id: Discovery UUID

    Returns:
        AIUseStatement with full disclosure
    """
    if discovery_id not in _discoveries:
        raise HTTPException(status_code=404, detail="Discovery not found")

    discovery = _discoveries[discovery_id]

    if not discovery.ai_use_statement:
        raise HTTPException(status_code=404, detail="AI-Use Statement not yet generated")

    return discovery.ai_use_statement


@router.get("/list")
async def list_discoveries():
    """List all discoveries."""
    return {
        "total": len(_discoveries),
        "discoveries": [
            {
                "id": str(d.id),
                "status": d.status.value,
                "objective": d.question.objective,
                "created_at": d.created_at.isoformat(),
            }
            for d in _discoveries.values()
        ]
    }


@router.delete("/{discovery_id}")
async def delete_discovery(discovery_id: UUID):
    """Delete a discovery from memory."""
    if discovery_id not in _discoveries:
        raise HTTPException(status_code=404, detail="Discovery not found")

    del _discoveries[discovery_id]
    return {"message": "Discovery deleted"}