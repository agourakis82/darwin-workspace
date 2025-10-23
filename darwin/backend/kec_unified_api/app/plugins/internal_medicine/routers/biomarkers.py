"""Biomarker Interpretation Router"""
from fastapi import APIRouter, HTTPException, Body
from typing import Dict
router = APIRouter()
biomarker_interpreter = None

def set_services(interpreter):
    global biomarker_interpreter
    biomarker_interpreter = interpreter

@router.get("/health")
async def health_check():
    return {"status": "operational", "service": "biomarker_interpretation"}

@router.post("/interpret")
async def interpret_labs(lab_results: Dict = Body(...)):
    if not biomarker_interpreter:
        raise HTTPException(503, "Service not initialized")
    return await biomarker_interpreter.interpret_labs(lab_results)
