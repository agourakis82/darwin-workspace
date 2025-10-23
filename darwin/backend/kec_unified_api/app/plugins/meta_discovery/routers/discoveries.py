"""Discovery Management Router"""
from fastapi import APIRouter, HTTPException, Body
from typing import Dict
router = APIRouter()
novelty_detector = None
knowledge_graph = None

def set_services(detector, graph):
    global novelty_detector, knowledge_graph
    novelty_detector = detector
    knowledge_graph = graph

@router.get("/health")
async def health_check():
    return {"status": "operational", "service": "discovery_management"}

@router.post("/score-novelty")
async def score_novelty(discovery: Dict = Body(...)):
    if not novelty_detector:
        raise HTTPException(503, "Service not initialized")
    return await novelty_detector.score_discovery(discovery)

@router.get("/knowledge-graph/patterns")
async def find_patterns():
    if not knowledge_graph:
        raise HTTPException(503, "Service not initialized")
    return await knowledge_graph.find_patterns()
