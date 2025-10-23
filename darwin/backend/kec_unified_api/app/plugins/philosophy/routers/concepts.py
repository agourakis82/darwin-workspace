"""Concept Mapping Router"""
from fastapi import APIRouter, HTTPException, Body
from typing import List
router = APIRouter()
concept_mapper = None

def set_services(mapper):
    global concept_mapper
    concept_mapper = mapper

@router.get("/health")
async def health_check():
    return {"status": "operational", "service": "concept_mapping"}

@router.post("/map")
async def map_concepts(domain: str = Body(...), concepts: List[str] = Body(...)):
    if not concept_mapper:
        raise HTTPException(503, "Service not initialized")
    return await concept_mapper.map_concepts(domain, concepts)

@router.post("/compare-frameworks")
async def compare_frameworks(framework1: str = Body(...), framework2: str = Body(...)):
    if not concept_mapper:
        raise HTTPException(503, "Service not initialized")
    return await concept_mapper.compare_frameworks(framework1, framework2)
