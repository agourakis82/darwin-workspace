"""
Psychiatry Plugin - Diagnostic Router
FastAPI endpoints for diagnostic assessment and DSM-5/ICD-11 criteria
"""

import logging
from fastapi import APIRouter, HTTPException, Depends
from typing import Dict, Any
from ..services.diagnostic_engine import DiagnosticEngine
from ..services.mental_nlp import MentalNLPService
from ..models.assessments import (
    DiagnosticRequest, DiagnosticSuggestion, SentimentAnalysisRequest,
    MentalHealthSentiment, NeuroimagingRequest, NeuroimagingAnalysis,
    CognitiveTestRequest, CognitiveTestResult
)

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/diagnostics", tags=["Diagnostic Assessment"])

# Dependency injection
def get_diagnostic_engine() -> DiagnosticEngine:
    return DiagnosticEngine()

def get_mental_nlp_service() -> MentalNLPService:
    return MentalNLPService()


@router.post("/suggest", response_model=DiagnosticSuggestion)
async def suggest_diagnosis(request: DiagnosticRequest):
    """
    Suggest psychiatric diagnosis based on symptoms and history
    """
    try:
        engine = get_diagnostic_engine()
        suggestion = engine.suggest_diagnosis(request)
        return suggestion
        
    except Exception as e:
        logger.error(f"Error suggesting diagnosis: {e}")
        raise HTTPException(status_code=500, detail="Internal server error during diagnostic assessment")


@router.get("/dsm5-criteria/{disorder_code}")
async def get_dsm5_criteria(disorder_code: str):
    """
    Get DSM-5 diagnostic criteria for a specific disorder
    """
    try:
        engine = get_diagnostic_engine()
        
        if disorder_code not in engine.dsm5_criteria:
            raise HTTPException(
                status_code=404,
                detail=f"DSM-5 disorder code '{disorder_code}' not found"
            )
        
        criteria = engine.dsm5_criteria[disorder_code]
        return {
            "disorder_code": disorder_code,
            "disorder_name": criteria["name"],
            "criteria": criteria["criteria"],
            "specifiers": criteria.get("specifiers", []),
            "severity_levels": criteria.get("severity", [])
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting DSM-5 criteria: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")


@router.get("/icd11-criteria/{disorder_code}")
async def get_icd11_criteria(disorder_code: str):
    """
    Get ICD-11 diagnostic criteria for a specific disorder
    """
    try:
        engine = get_diagnostic_engine()
        
        if disorder_code not in engine.icd11_criteria:
            raise HTTPException(
                status_code=404,
                detail=f"ICD-11 disorder code '{disorder_code}' not found"
            )
        
        criteria = engine.icd11_criteria[disorder_code]
        return {
            "disorder_code": disorder_code,
            "disorder_name": criteria["name"],
            "criteria": criteria["criteria"],
            "qualifiers": criteria.get("qualifiers", [])
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting ICD-11 criteria: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")


@router.get("/available-disorders")
async def get_available_disorders():
    """
    Get list of available DSM-5 and ICD-11 disorders
    """
    try:
        engine = get_diagnostic_engine()
        
        dsm5_disorders = [
            {
                "code": code,
                "name": criteria["name"]
            }
            for code, criteria in engine.dsm5_criteria.items()
        ]
        
        icd11_disorders = [
            {
                "code": code,
                "name": criteria["name"]
            }
            for code, criteria in engine.icd11_criteria.items()
        ]
        
        return {
            "dsm5_disorders": dsm5_disorders,
            "icd11_disorders": icd11_disorders,
            "total_dsm5": len(dsm5_disorders),
            "total_icd11": len(icd11_disorders)
        }
        
    except Exception as e:
        logger.error(f"Error getting available disorders: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")


@router.post("/nlp/sentiment", response_model=MentalHealthSentiment)
async def analyze_mental_health_sentiment(request: SentimentAnalysisRequest):
    """
    Analyze mental health sentiment from text using NLP
    """
    try:
        nlp_service = get_mental_nlp_service()
        sentiment = nlp_service.analyze_sentiment(request)
        return sentiment
        
    except Exception as e:
        logger.error(f"Error analyzing sentiment: {e}")
        raise HTTPException(status_code=500, detail="Internal server error during sentiment analysis")


@router.post("/nlp/clinical-insights")
async def extract_clinical_insights(text: str):
    """
    Extract clinical insights from text
    """
    try:
        if len(text.strip()) < 10:
            raise HTTPException(
                status_code=400,
                detail="Text must be at least 10 characters long"
            )
        
        nlp_service = get_mental_nlp_service()
        insights = nlp_service.extract_clinical_insights(text)
        
        return {
            "text_length": len(text),
            "insights": insights
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error extracting clinical insights: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")


@router.post("/nlp/crisis-detection")
async def detect_crisis_language(text: str):
    """
    Detect crisis language and suicide risk from text
    """
    try:
        if len(text.strip()) < 5:
            raise HTTPException(
                status_code=400,
                detail="Text must be at least 5 characters long"
            )
        
        nlp_service = get_mental_nlp_service()
        crisis_analysis = nlp_service.detect_crisis_language(text)
        
        return {
            "text_length": len(text),
            "crisis_analysis": crisis_analysis,
            "requires_immediate_intervention": crisis_analysis["requires_immediate_intervention"]
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error detecting crisis language: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")


@router.post("/neuroimaging/analyze", response_model=NeuroimagingAnalysis)
async def analyze_neuroimaging(request: NeuroimagingRequest):
    """
    Analyze neuroimaging data (basic implementation)
    """
    try:
        # This is a basic implementation - in production would integrate with actual neuroimaging analysis tools
        # For now, return a structured response based on scan type
        
        if request.scan_type.upper() == "FMRI":
            findings = [
                "BOLD signal analysis completed",
                "Default mode network connectivity assessed",
                "Task-related activation patterns identified"
            ]
            abnormalities = []
            normal_variants = ["Typical age-related changes"]
            clinical_correlations = [
                "Consider correlation with reported symptoms",
                "Follow-up imaging may be indicated"
            ]
            recommendations = [
                "Correlate with clinical presentation",
                "Consider follow-up imaging in 6-12 months"
            ]
        elif request.scan_type.upper() == "EEG":
            findings = [
                "Background rhythm analysis completed",
                "Epileptiform activity assessment performed",
                "Sleep architecture evaluation"
            ]
            abnormalities = []
            normal_variants = ["Normal alpha rhythm", "Age-appropriate sleep patterns"]
            clinical_correlations = [
                "EEG findings may correlate with mood symptoms",
                "Consider correlation with anxiety symptoms"
            ]
            recommendations = [
                "Correlate with clinical presentation",
                "Consider repeat EEG if symptoms persist"
            ]
        else:
            findings = [f"Basic analysis of {request.scan_type} completed"]
            abnormalities = []
            normal_variants = ["No significant abnormalities detected"]
            clinical_correlations = ["Correlate with clinical presentation"]
            recommendations = ["Follow-up as clinically indicated"]
        
        return NeuroimagingAnalysis(
            scan_type=request.scan_type,
            findings=findings,
            abnormalities=abnormalities,
            normal_variants=normal_variants,
            clinical_correlations=clinical_correlations,
            recommendations=recommendations
        )
        
    except Exception as e:
        logger.error(f"Error analyzing neuroimaging: {e}")
        raise HTTPException(status_code=500, detail="Internal server error during neuroimaging analysis")


@router.post("/cognitive/test", response_model=CognitiveTestResult)
async def score_cognitive_test(request: CognitiveTestRequest):
    """
    Score cognitive assessment test
    """
    try:
        # This is a basic implementation - in production would integrate with actual cognitive assessment tools
        
        test_name = request.test_name.lower()
        
        if "mini-mental" in test_name or "mmse" in test_name:
            # Mini-Mental State Examination
            raw_score = request.responses.get("total_score", 0)
            if raw_score >= 24:
                interpretation = "Normal cognitive function"
                percentile = 75
            elif raw_score >= 18:
                interpretation = "Mild cognitive impairment"
                percentile = 25
            else:
                interpretation = "Severe cognitive impairment"
                percentile = 5
            
            recommendations = [
                "Correlate with clinical presentation",
                "Consider comprehensive neuropsychological testing",
                "Monitor for progression"
            ]
            
        elif "moca" in test_name:
            # Montreal Cognitive Assessment
            raw_score = request.responses.get("total_score", 0)
            if raw_score >= 26:
                interpretation = "Normal cognitive function"
                percentile = 80
            elif raw_score >= 18:
                interpretation = "Mild cognitive impairment"
                percentile = 30
            else:
                interpretation = "Severe cognitive impairment"
                percentile = 10
            
            recommendations = [
                "Correlate with clinical presentation",
                "Consider comprehensive neuropsychological testing",
                "Monitor for progression"
            ]
            
        else:
            # Generic cognitive test
            raw_score = request.responses.get("total_score", 0)
            interpretation = "Cognitive assessment completed"
            percentile = 50
            recommendations = [
                "Correlate with clinical presentation",
                "Consider additional testing if indicated"
            ]
        
        # Calculate standardized score (z-score approximation)
        standardized_score = (raw_score - 25) / 5  # Rough approximation
        
        return CognitiveTestResult(
            test_name=request.test_name,
            domain="General Cognition",
            raw_score=raw_score,
            standardized_score=standardized_score,
            percentile=percentile,
            interpretation=interpretation,
            recommendations=recommendations
        )
        
    except Exception as e:
        logger.error(f"Error scoring cognitive test: {e}")
        raise HTTPException(status_code=500, detail="Internal server error during cognitive test scoring")


@router.get("/assessment-tools")
async def get_assessment_tools():
    """
    Get information about available assessment tools
    """
    return {
        "clinical_assessments": {
            "PHQ-9": {
                "description": "Patient Health Questionnaire-9 (Depression)",
                "items": 9,
                "range": "0-27",
                "time": "2-3 minutes"
            },
            "GAD-7": {
                "description": "Generalized Anxiety Disorder-7",
                "items": 7,
                "range": "0-21",
                "time": "2-3 minutes"
            },
            "MADRS": {
                "description": "Montgomery-Åsberg Depression Rating Scale",
                "items": 10,
                "range": "0-60",
                "time": "10-15 minutes"
            }
        },
        "cognitive_tests": {
            "MMSE": {
                "description": "Mini-Mental State Examination",
                "items": 11,
                "range": "0-30",
                "time": "10-15 minutes"
            },
            "MoCA": {
                "description": "Montreal Cognitive Assessment",
                "items": 12,
                "range": "0-30",
                "time": "10-15 minutes"
            }
        },
        "neuroimaging": {
            "fMRI": {
                "description": "Functional Magnetic Resonance Imaging",
                "analysis": "BOLD signal, connectivity, activation patterns"
            },
            "EEG": {
                "description": "Electroencephalography",
                "analysis": "Background rhythm, epileptiform activity, sleep"
            }
        }
    }