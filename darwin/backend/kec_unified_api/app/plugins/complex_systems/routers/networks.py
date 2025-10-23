"""Network Analysis Router"""
from fastapi import APIRouter, HTTPException, Body
from typing import List, Dict
router = APIRouter()
network_analyzer = None

def set_services(analyzer):
    global network_analyzer
    network_analyzer = analyzer

@router.get("/health")
async def health_check():
    return {"status": "operational", "service": "network_analysis"}

@router.post("/analyze")
async def analyze_network(edges: List = Body(...), nodes: List = Body(...)):
    if not network_analyzer:
        raise HTTPException(503, "Service not initialized")
    return await network_analyzer.analyze_network(edges, nodes)

@router.post("/communities")
async def detect_communities(edges: List = Body(...)):
    if not network_analyzer:
        raise HTTPException(503, "Service not initialized")
    return await network_analyzer.detect_communities(edges)
