"""Neuroimaging Analysis API Router"""
from fastapi import APIRouter, HTTPException
router = APIRouter()
neuroimaging_analyzer = None

def set_services(analyzer):
    global neuroimaging_analyzer
    neuroimaging_analyzer = analyzer

@router.get("/health")
async def health_check():
    return {"status": "operational", "service": "neuroimaging", "modalities": ["fMRI", "EEG", "DTI"]}

@router.post("/analyze-fmri")
async def analyze_fmri(scan_path: str):
    if not neuroimaging_analyzer:
        raise HTTPException(503, "Service not initialized")
    return await neuroimaging_analyzer.analyze_fmri(scan_path)

@router.post("/analyze-eeg")
async def analyze_eeg(recording_path: str):
    if not neuroimaging_analyzer:
        raise HTTPException(503, "Service not initialized")
    return await neuroimaging_analyzer.analyze_eeg(recording_path)
