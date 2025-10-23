"""Hypothesis Generation Router"""
from fastapi import APIRouter, HTTPException, Query, Body
from typing import List, Optional
router = APIRouter()
hypothesis_generator = None
plugin_orchestrator = None

def set_services(generator, orchestrator):
    global hypothesis_generator, plugin_orchestrator
    hypothesis_generator = generator
    plugin_orchestrator = orchestrator

@router.get("/health")
async def health_check():
    return {"status": "operational", "service": "autonomous_hypothesis_generation", "revolutionary": True}

@router.post("/generate")
async def generate_hypothesis(domains: Optional[List[str]] = Body(None), mode: str = Body("exploratory")):
    if not hypothesis_generator:
        raise HTTPException(503, "Service not initialized")
    return await hypothesis_generator.generate_cross_domain_hypothesis(domains, mode)

@router.post("/generate-batch")
async def generate_batch(num_hypotheses: int = Body(10, embed=True), mode: str = Body("exploratory", embed=True)):
    if not hypothesis_generator:
        raise HTTPException(503, "Service not initialized")
    return await hypothesis_generator.generate_batch_hypotheses(num_hypotheses, mode)

@router.get("/seed-hypotheses")
async def get_seed_hypotheses():
    from ..config import SEED_HYPOTHESES
    return {"count": len(SEED_HYPOTHESES), "hypotheses": SEED_HYPOTHESES}
