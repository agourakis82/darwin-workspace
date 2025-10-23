"""
Psychiatry Plugin - Clinical Assessment Router
FastAPI endpoints for clinical assessments (PHQ-9, GAD-7, MADRS)
"""

import logging
from fastapi import APIRouter, HTTPException, Depends
from typing import Dict, Any
from ..services.clinical_assessments import ClinicalAssessmentService
from ..models.assessments import (
    ClinicalAssessmentRequest, PHQ9Assessment, GAD7Assessment, MADRSAssessment
)

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/clinical", tags=["Clinical Assessments"])

# Dependency injection
def get_clinical_service() -> ClinicalAssessmentService:
    return ClinicalAssessmentService()


@router.post("/assess", response_model=Dict[str, Any])
async def assess_clinical_symptoms(request: ClinicalAssessmentRequest):
    """
    Perform clinical assessment (PHQ-9, GAD-7, or MADRS)
    """
    try:
        service = get_clinical_service()
        
        if request.assessment_type.upper() == "PHQ9":
            result = service.score_phq9(request.responses)
            return {
                "assessment_type": "PHQ-9",
                "result": result.dict(),
                "interpretation": result.interpretation,
                "recommendations": result.recommendations,
                "requires_immediate_attention": result.suicidal_ideation
            }
        elif request.assessment_type.upper() == "GAD7":
            result = service.score_gad7(request.responses)
            return {
                "assessment_type": "GAD-7",
                "result": result.dict(),
                "interpretation": result.interpretation,
                "recommendations": result.recommendations,
                "requires_immediate_attention": result.functional_impairment
            }
        elif request.assessment_type.upper() == "MADRS":
            result = service.score_madrs(request.responses)
            return {
                "assessment_type": "MADRS",
                "result": result.dict(),
                "interpretation": result.interpretation,
                "recommendations": result.recommendations,
                "requires_immediate_attention": result.total_score >= 35
            }
        else:
            raise HTTPException(
                status_code=400,
                detail=f"Unsupported assessment type: {request.assessment_type}. Supported types: PHQ9, GAD7, MADRS"
            )
            
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Error in clinical assessment: {e}")
        raise HTTPException(status_code=500, detail="Internal server error during assessment")


@router.get("/questions/{assessment_type}")
async def get_assessment_questions(assessment_type: str):
    """
    Get questions for a specific assessment type
    """
    try:
        service = get_clinical_service()
        questions = service.get_assessment_questions(assessment_type)
        return questions
        
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Error getting assessment questions: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")


@router.post("/phq9", response_model=PHQ9Assessment)
async def score_phq9(request: ClinicalAssessmentRequest):
    """
    Score PHQ-9 depression assessment
    """
    try:
        if request.assessment_type.upper() != "PHQ9":
            raise HTTPException(
                status_code=400,
                detail="Assessment type must be 'PHQ9' for this endpoint"
            )
        
        service = get_clinical_service()
        result = service.score_phq9(request.responses)
        return result
        
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Error scoring PHQ-9: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")


@router.post("/gad7", response_model=GAD7Assessment)
async def score_gad7(request: ClinicalAssessmentRequest):
    """
    Score GAD-7 anxiety assessment
    """
    try:
        if request.assessment_type.upper() != "GAD7":
            raise HTTPException(
                status_code=400,
                detail="Assessment type must be 'GAD7' for this endpoint"
            )
        
        service = get_clinical_service()
        result = service.score_gad7(request.responses)
        return result
        
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Error scoring GAD-7: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")


@router.post("/madrs", response_model=MADRSAssessment)
async def score_madrs(request: ClinicalAssessmentRequest):
    """
    Score MADRS depression rating scale
    """
    try:
        if request.assessment_type.upper() != "MADRS":
            raise HTTPException(
                status_code=400,
                detail="Assessment type must be 'MADRS' for this endpoint"
            )
        
        service = get_clinical_service()
        result = service.score_madrs(request.responses)
        return result
        
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Error scoring MADRS: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")


@router.post("/composite")
async def interpret_composite_scores(phq9_score: int, gad7_score: int):
    """
    Interpret composite PHQ-9 and GAD-7 scores
    """
    try:
        if not (0 <= phq9_score <= 27):
            raise HTTPException(
                status_code=400,
                detail="PHQ-9 score must be between 0 and 27"
            )
        
        if not (0 <= gad7_score <= 21):
            raise HTTPException(
                status_code=400,
                detail="GAD-7 score must be between 0 and 21"
            )
        
        service = get_clinical_service()
        interpretation = service.interpret_composite_score(phq9_score, gad7_score)
        
        return {
            "phq9_score": phq9_score,
            "gad7_score": gad7_score,
            "interpretation": interpretation
        }
        
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Error interpreting composite scores: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")


@router.get("/severity-levels")
async def get_severity_levels():
    """
    Get information about severity levels for clinical assessments
    """
    return {
        "severity_levels": {
            "minimal": {
                "description": "Minimal symptoms, no significant impairment",
                "recommendations": ["Continue monitoring", "Lifestyle interventions"]
            },
            "mild": {
                "description": "Mild symptoms, minimal functional impairment",
                "recommendations": ["Watchful waiting", "Consider therapy", "Lifestyle modifications"]
            },
            "moderate": {
                "description": "Moderate symptoms, noticeable functional impairment",
                "recommendations": ["Psychotherapy recommended", "Consider medication", "Regular follow-up"]
            },
            "moderately_severe": {
                "description": "Moderately severe symptoms, significant functional impairment",
                "recommendations": ["Medication recommended", "Psychotherapy", "Close monitoring"]
            },
            "severe": {
                "description": "Severe symptoms, marked functional impairment",
                "recommendations": ["Immediate treatment", "Medication + therapy", "Consider hospitalization"]
            }
        },
        "assessment_tools": {
            "PHQ-9": {
                "range": "0-27",
                "cutoffs": {
                    "minimal": "0-4",
                    "mild": "5-9",
                    "moderate": "10-14",
                    "moderately_severe": "15-19",
                    "severe": "20-27"
                }
            },
            "GAD-7": {
                "range": "0-21",
                "cutoffs": {
                    "minimal": "0-4",
                    "mild": "5-9",
                    "moderate": "10-14",
                    "severe": "15-21"
                }
            },
            "MADRS": {
                "range": "0-60",
                "cutoffs": {
                    "minimal": "0-6",
                    "mild": "7-12",
                    "moderate": "13-20",
                    "moderately_severe": "21-34",
                    "severe": "35-60"
                }
            }
        }
    }