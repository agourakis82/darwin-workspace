"""Argument Analysis Router"""
from fastapi import APIRouter, HTTPException, Body
router = APIRouter()
argument_analyzer = None

def set_services(analyzer):
    global argument_analyzer
    argument_analyzer = analyzer

@router.get("/health")
async def health_check():
    return {"status": "operational", "service": "argument_analysis"}

@router.post("/analyze")
async def analyze_argument(text: str = Body(..., embed=True)):
    if not argument_analyzer:
        raise HTTPException(503, "Service not initialized")
    return await argument_analyzer.analyze_argument(text)

@router.post("/detect-fallacies")
async def detect_fallacies(text: str = Body(..., embed=True)):
    if not argument_analyzer:
        raise HTTPException(503, "Service not initialized")
    return await argument_analyzer.detect_fallacies(text)
