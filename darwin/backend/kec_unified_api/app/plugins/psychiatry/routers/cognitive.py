"""Cognitive Assessment API Router"""
from fastapi import APIRouter, HTTPException, Body
from typing import Dict
router = APIRouter()
cognitive_profiler = None

def set_services(profiler):
    global cognitive_profiler
    cognitive_profiler = profiler

@router.get("/health")
async def health_check():
    return {"status": "operational", "service": "cognitive_assessment"}

@router.post("/assess")
async def assess_cognitive_profile(test_results: Dict = Body(...)):
    if not cognitive_profiler:
        raise HTTPException(503, "Service not initialized")
    return await cognitive_profiler.assess_cognitive_profile(test_results)
