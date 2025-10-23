"""Research Synthesis Router"""
from fastapi import APIRouter, HTTPException, Body
from typing import List, Dict
router = APIRouter()
research_synthesizer = None
knowledge_graph = None

def set_services(synthesizer, graph):
    global research_synthesizer, knowledge_graph
    research_synthesizer = synthesizer
    knowledge_graph = graph

@router.get("/health")
async def health_check():
    return {"status": "operational", "service": "research_synthesis"}

@router.post("/synthesize")
async def synthesize_discoveries(discoveries: List[Dict] = Body(...)):
    if not research_synthesizer:
        raise HTTPException(503, "Service not initialized")
    return await research_synthesizer.synthesize_discoveries(discoveries)
