"""Experiment Design Router"""
from fastapi import APIRouter, HTTPException, Body
from typing import List
router = APIRouter()
experiment_designer = None
plugin_orchestrator = None

def set_services(designer, orchestrator):
    global experiment_designer, plugin_orchestrator
    experiment_designer = designer
    plugin_orchestrator = orchestrator

@router.get("/health")
async def health_check():
    return {"status": "operational", "service": "autonomous_experiment_design"}

@router.post("/design")
async def design_experiment(hypothesis: str = Body(...), domains: List[str] = Body(...)):
    if not experiment_designer:
        raise HTTPException(503, "Service not initialized")
    return await experiment_designer.design_experiment(hypothesis, domains)
