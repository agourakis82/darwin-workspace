"""
DARWIN Drug Repurposing - FastAPI Router
REST API endpoints for drug repurposing
Author: Dr. Demetrios Chiuratto Agourakis
"""

from fastapi import APIRouter, HTTPException, Query
from typing import List, Optional
from pydantic import BaseModel

from .core.base_models import (
    RepurposingCandidate, Drug, RepurposingPipeline,
    RepurposingMethod, EvidenceLevel
)
from .services.repurposing_orchestrator import RepurposingOrchestrator

router = APIRouter(prefix="/drug-repurposing", tags=["drug-repurposing"])

# Initialize orchestrator (singleton pattern in production)
orchestrator = RepurposingOrchestrator()


class RepurposingRequest(BaseModel):
    """Request to find repurposing candidates"""
    drug_id: str
    drug_name: str
    methods: List[RepurposingMethod] = [
        RepurposingMethod.NETWORK_MEDICINE,
        RepurposingMethod.SIGNATURE_MATCHING,
        RepurposingMethod.ML_PREDICTION
    ]
    min_score: float = 0.5
    max_candidates: int = 20
    include_pbpk: bool = False  # CPU-intensive
    include_toxicity: bool = True


class RepurposingResponse(BaseModel):
    """Response with repurposing candidates"""
    drug_id: str
    drug_name: str
    n_candidates: int
    candidates: List[RepurposingCandidate]
    pipeline_config: RepurposingPipeline


@router.post("/find-candidates", response_model=RepurposingResponse)
async def find_repurposing_candidates(request: RepurposingRequest):
    """
    Find drug repurposing candidates
    
    **Methods available:**
    - `network_medicine`: Network proximity analysis
    - `signature_matching`: Gene expression signature matching (LINCS)
    - `ml_prediction`: GNN-based prediction
    - `multi_omics`: Multi-omics integration (TODO)
    - `real_world_evidence`: RWE from FDA FAERS (TODO)
    - `pbpk_simulation`: PBPK dose optimization (TODO)
    
    **Returns:**
    - List of ranked repurposing candidates
    - Evidence level (strong/moderate/weak/computational)
    - Supporting data (targets, pathways, signatures)
    - Toxicity predictions (if requested)
    - Optimal dose (if PBPK enabled)
    """
    try:
        # Create Drug object
        drug = Drug(
            drug_id=request.drug_id,
            name=request.drug_name
        )
        
        # Create pipeline config
        pipeline = RepurposingPipeline(
            methods=request.methods,
            min_score=request.min_score,
            max_candidates=request.max_candidates,
            include_pbpk=request.include_pbpk,
            include_toxicity=request.include_toxicity
        )
        
        # Run repurposing pipeline
        candidates = orchestrator.find_repurposing_candidates(
            drug=drug,
            pipeline=pipeline,
            top_k=request.max_candidates
        )
        
        return RepurposingResponse(
            drug_id=request.drug_id,
            drug_name=request.drug_name,
            n_candidates=len(candidates),
            candidates=candidates,
            pipeline_config=pipeline
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/evidence-levels", response_model=List[str])
async def get_evidence_levels():
    """Get available evidence levels"""
    return [level.value for level in EvidenceLevel]


@router.get("/methods", response_model=List[str])
async def get_repurposing_methods():
    """Get available repurposing methods"""
    return [method.value for method in RepurposingMethod]


@router.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "service": "DARWIN Drug Repurposing",
        "version": "0.1.0-alpha",
        "modules": {
            "network_medicine": "loaded",
            "signature_matching": "loaded",
            "ml_predictor": "loaded",
            "orchestrator": "initialized"
        }
    }



