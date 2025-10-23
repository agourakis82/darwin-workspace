"""
Internal Medicine Plugin - Diagnosis Router
FastAPI endpoints for clinical diagnosis and decision support
"""

import logging
from fastapi import APIRouter, HTTPException, Depends
from typing import Dict, Any, List
from ..services.diagnosis_engine import DiagnosisEngine
from ..models.clinical_models import (
    ClinicalAssessmentRequest, ClinicalDecisionSupport, ICD10SearchRequest, ICD10Code
)

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/diagnosis", tags=["Clinical Diagnosis"])

# Dependency injection
def get_diagnosis_engine() -> DiagnosisEngine:
    return DiagnosisEngine()


@router.post("/suggest", response_model=ClinicalDecisionSupport)
async def suggest_diagnosis(request: ClinicalAssessmentRequest):
    """
    Suggest clinical diagnosis based on symptoms, vital signs, and lab results
    """
    try:
        engine = get_diagnosis_engine()
        suggestion = engine.suggest_diagnosis(request)
        return suggestion
        
    except Exception as e:
        logger.error(f"Error suggesting diagnosis: {e}")
        raise HTTPException(status_code=500, detail="Internal server error during diagnostic assessment")


@router.post("/icd10/search", response_model=List[ICD10Code])
async def search_icd10_codes(request: ICD10SearchRequest):
    """
    Search ICD-10 diagnosis codes
    """
    try:
        engine = get_diagnosis_engine()
        
        # Simple search implementation - in production would use comprehensive ICD-10 database
        matching_codes = []
        query_lower = request.query.lower()
        
        for code, condition in engine.medical_conditions.items():
            if (query_lower in condition["name"].lower() or 
                any(query_lower in symptom for symptom in condition["symptoms"])):
                
                matching_codes.append(ICD10Code(
                    code=code,
                    description=condition["name"],
                    category=code.split('.')[0] if '.' in code else code,
                    subcategory=code.split('.')[1] if '.' in code else None,
                    billable=True
                ))
        
        # Limit results
        return matching_codes[:request.limit]
        
    except Exception as e:
        logger.error(f"Error searching ICD-10 codes: {e}")
        raise HTTPException(status_code=500, detail="Internal server error during ICD-10 search")


@router.get("/icd10/{code}")
async def get_icd10_code_details(code: str):
    """
    Get detailed information about a specific ICD-10 code
    """
    try:
        engine = get_diagnosis_engine()
        
        if code in engine.medical_conditions:
            condition = engine.medical_conditions[code]
            return {
                "code": code,
                "description": condition["name"],
                "symptoms": condition["symptoms"],
                "vital_signs": condition["vital_signs"],
                "lab_findings": condition["lab_findings"],
                "differential_diagnoses": condition.get("differential", []),
                "category": code.split('.')[0] if '.' in code else code,
                "subcategory": code.split('.')[1] if '.' in code else None,
                "billable": True
            }
        else:
            raise HTTPException(
                status_code=404,
                detail=f"ICD-10 code '{code}' not found"
            )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting ICD-10 code details: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")


@router.get("/available-conditions")
async def get_available_conditions():
    """
    Get list of available medical conditions for diagnosis
    """
    try:
        engine = get_diagnosis_engine()
        
        conditions = [
            {
                "code": code,
                "name": condition["name"],
                "symptoms": condition["symptoms"],
                "category": code.split('.')[0] if '.' in code else code
            }
            for code, condition in engine.medical_conditions.items()
        ]
        
        return {
            "total_conditions": len(conditions),
            "conditions": conditions,
            "categories": list(set(condition["category"] for condition in conditions))
        }
        
    except Exception as e:
        logger.error(f"Error getting available conditions: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")


@router.post("/symptom-analysis")
async def analyze_symptoms(symptoms: List[str]):
    """
    Analyze symptoms for patterns and categorization
    """
    try:
        if not symptoms:
            raise HTTPException(
                status_code=400,
                detail="At least one symptom is required"
            )
        
        engine = get_diagnosis_engine()
        analysis = engine._analyze_symptoms(symptoms)
        
        return {
            "symptoms_analyzed": len(symptoms),
            "primary_symptoms": analysis.primary_symptoms,
            "associated_symptoms": analysis.associated_symptoms,
            "symptom_severity": analysis.symptom_severity,
            "pattern": analysis.pattern,
            "system_involvement": analysis.pattern
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error analyzing symptoms: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")


@router.get("/clinical-guidelines")
async def get_clinical_guidelines():
    """
    Get available clinical practice guidelines
    """
    try:
        engine = get_diagnosis_engine()
        
        guidelines = [
            {
                "guideline_id": guideline.guideline_id,
                "title": guideline.title,
                "condition": guideline.condition,
                "evidence_level": guideline.evidence_level,
                "source": guideline.source,
                "recommendations_count": len(guideline.recommendations)
            }
            for guideline in engine.clinical_guidelines.values()
        ]
        
        return {
            "total_guidelines": len(guidelines),
            "guidelines": guidelines
        }
        
    except Exception as e:
        logger.error(f"Error getting clinical guidelines: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")


@router.get("/clinical-guidelines/{condition}")
async def get_guidelines_for_condition(condition: str):
    """
    Get clinical guidelines for a specific condition
    """
    try:
        engine = get_diagnosis_engine()
        
        condition_lower = condition.lower()
        matching_guidelines = []
        
        for guideline in engine.clinical_guidelines.values():
            if condition_lower in guideline.condition.lower():
                matching_guidelines.append(guideline)
        
        if not matching_guidelines:
            raise HTTPException(
                status_code=404,
                detail=f"No guidelines found for condition: {condition}"
            )
        
        return {
            "condition": condition,
            "guidelines": [
                {
                    "guideline_id": guideline.guideline_id,
                    "title": guideline.title,
                    "condition": guideline.condition,
                    "recommendations": guideline.recommendations,
                    "evidence_level": guideline.evidence_level,
                    "source": guideline.source,
                    "last_updated": guideline.last_updated
                }
                for guideline in matching_guidelines
            ]
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting guidelines for condition: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")


@router.post("/risk-assessment")
async def assess_clinical_risk(request: ClinicalAssessmentRequest):
    """
    Assess clinical risk based on symptoms and findings
    """
    try:
        engine = get_diagnosis_engine()
        
        # Get diagnosis suggestion
        suggestion = engine.suggest_diagnosis(request)
        
        # Assess risk based on findings
        risk_factors = []
        risk_score = 0.0
        
        # Check vital signs for risk factors
        if request.vital_signs:
            if request.vital_signs.systolic_bp and request.vital_signs.systolic_bp > 180:
                risk_factors.append("Severe hypertension")
                risk_score += 0.3
            if request.vital_signs.temperature and request.vital_signs.temperature > 39.0:
                risk_factors.append("High fever")
                risk_score += 0.2
            if request.vital_signs.heart_rate and request.vital_signs.heart_rate > 120:
                risk_factors.append("Tachycardia")
                risk_score += 0.2
            if request.vital_signs.oxygen_saturation and request.vital_signs.oxygen_saturation < 90:
                risk_factors.append("Hypoxemia")
                risk_score += 0.4
        
        # Check symptoms for risk factors
        symptoms_lower = [symptom.lower() for symptom in request.symptoms]
        if any("chest pain" in symptom for symptom in symptoms_lower):
            risk_factors.append("Chest pain")
            risk_score += 0.3
        if any("shortness of breath" in symptom for symptom in symptoms_lower):
            risk_factors.append("Dyspnea")
            risk_score += 0.2
        if any("severe" in symptom for symptom in symptoms_lower):
            risk_factors.append("Severe symptoms")
            risk_score += 0.2
        
        # Determine risk level
        if risk_score >= 0.7:
            risk_level = "critical"
        elif risk_score >= 0.4:
            risk_level = "high"
        elif risk_score >= 0.2:
            risk_level = "moderate"
        else:
            risk_level = "low"
        
        # Generate recommendations
        recommendations = []
        if risk_level == "critical":
            recommendations.extend([
                "Immediate medical evaluation required",
                "Consider emergency department visit",
                "Continuous monitoring recommended"
            ])
        elif risk_level == "high":
            recommendations.extend([
                "Urgent medical evaluation recommended",
                "Close monitoring required",
                "Consider specialist consultation"
            ])
        elif risk_level == "moderate":
            recommendations.extend([
                "Medical evaluation recommended within 24-48 hours",
                "Monitor symptoms closely",
                "Follow up as clinically indicated"
            ])
        else:
            recommendations.extend([
                "Routine follow-up as clinically indicated",
                "Continue monitoring symptoms",
                "Seek care if symptoms worsen"
            ])
        
        return {
            "risk_factors": risk_factors,
            "risk_score": min(risk_score, 1.0),
            "risk_level": risk_level,
            "recommendations": recommendations,
            "requires_immediate_attention": risk_level in ["critical", "high"],
            "primary_diagnosis": suggestion.primary_diagnosis.dict() if suggestion.primary_diagnosis else None,
            "red_flags": suggestion.red_flags
        }
        
    except Exception as e:
        logger.error(f"Error assessing clinical risk: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")
