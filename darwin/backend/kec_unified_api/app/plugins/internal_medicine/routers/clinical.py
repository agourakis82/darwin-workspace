"""
Internal Medicine Plugin - Clinical Router
FastAPI endpoints for clinical assessments, lab interpretation, and drug interactions
"""

import logging
from fastapi import APIRouter, HTTPException, Depends
from typing import Dict, Any, List
from ..services.lab_analyzer import LabAnalyzerService
from ..services.drug_interactions import DrugInteractionService
from ..models.clinical_models import (
    LabInterpretationRequest, DrugInteractionRequest, VitalSignsAssessment,
    VitalSigns, SeverityLevel
)

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/clinical", tags=["Clinical Assessment"])

# Dependency injection
def get_lab_analyzer() -> LabAnalyzerService:
    return LabAnalyzerService()

def get_drug_interaction_service() -> DrugInteractionService:
    return DrugInteractionService()


@router.post("/lab/interpret")
async def interpret_lab_results(request: LabInterpretationRequest):
    """
    Interpret laboratory test results with reference ranges
    """
    try:
        analyzer = get_lab_analyzer()
        interpreted_results = analyzer.interpret_lab_results(request)
        
        # Generate summary
        summary = analyzer.generate_lab_summary(interpreted_results)
        
        return {
            "interpreted_results": [result.dict() for result in interpreted_results],
            "summary": summary,
            "total_tests": len(interpreted_results),
            "abnormal_tests": summary["summary"]["abnormal_tests"],
            "critical_tests": summary["summary"]["critical_tests"]
        }
        
    except Exception as e:
        logger.error(f"Error interpreting lab results: {e}")
        raise HTTPException(status_code=500, detail="Internal server error during lab interpretation")


@router.get("/lab/reference-ranges")
async def get_reference_ranges(test_name: str = None):
    """
    Get reference ranges for laboratory tests
    """
    try:
        analyzer = get_lab_analyzer()
        reference_ranges = analyzer.get_reference_ranges(test_name)
        return reference_ranges
        
    except Exception as e:
        logger.error(f"Error getting reference ranges: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")


@router.post("/lab/critical-values")
async def check_critical_values(lab_results: List[Dict[str, Any]]):
    """
    Check for critical laboratory values
    """
    try:
        from ...models.clinical_models import LabTestResult
        
        # Convert dict to LabTestResult objects
        lab_test_results = []
        for result in lab_results:
            lab_test_results.append(LabTestResult(**result))
        
        analyzer = get_lab_analyzer()
        critical_values = analyzer.check_critical_values(lab_test_results)
        
        return {
            "critical_values": critical_values,
            "total_critical": len(critical_values),
            "requires_immediate_attention": len(critical_values) > 0
        }
        
    except Exception as e:
        logger.error(f"Error checking critical values: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")


@router.post("/drug/interactions", response_model=List[Dict[str, Any]])
async def check_drug_interactions(request: DrugInteractionRequest):
    """
    Check for drug interactions between medications
    """
    try:
        service = get_drug_interaction_service()
        interactions = service.check_drug_interactions(request)
        
        # Generate summary
        summary = service.get_interaction_summary(interactions)
        
        return {
            "interactions": [interaction.dict() for interaction in interactions],
            "summary": summary,
            "total_interactions": len(interactions),
            "requires_immediate_attention": summary["requires_immediate_attention"]
        }
        
    except Exception as e:
        logger.error(f"Error checking drug interactions: {e}")
        raise HTTPException(status_code=500, detail="Internal server error during drug interaction check")


@router.get("/drug/information/{drug_name}")
async def get_drug_information(drug_name: str):
    """
    Get drug information from OpenFDA API
    """
    try:
        service = get_drug_interaction_service()
        drug_info = service.get_drug_information(drug_name)
        return drug_info
        
    except Exception as e:
        logger.error(f"Error getting drug information: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")


@router.post("/vitals/assess", response_model=VitalSignsAssessment)
async def assess_vital_signs(vital_signs: VitalSigns):
    """
    Assess vital signs for abnormalities
    """
    try:
        abnormalities = []
        severity = SeverityLevel.NORMAL
        requires_immediate_attention = False
        
        # Check blood pressure
        if vital_signs.systolic_bp and vital_signs.diastolic_bp:
            if vital_signs.systolic_bp > 180 or vital_signs.diastolic_bp > 110:
                abnormalities.append("Hypertensive crisis")
                severity = SeverityLevel.CRITICAL
                requires_immediate_attention = True
            elif vital_signs.systolic_bp > 140 or vital_signs.diastolic_bp > 90:
                abnormalities.append("Hypertension")
                if severity == SeverityLevel.NORMAL:
                    severity = SeverityLevel.MILD
            elif vital_signs.systolic_bp < 90 or vital_signs.diastolic_bp < 60:
                abnormalities.append("Hypotension")
                if severity == SeverityLevel.NORMAL:
                    severity = SeverityLevel.MILD
        
        # Check heart rate
        if vital_signs.heart_rate:
            if vital_signs.heart_rate > 120:
                abnormalities.append("Tachycardia")
                if severity == SeverityLevel.NORMAL:
                    severity = SeverityLevel.MILD
            elif vital_signs.heart_rate < 50:
                abnormalities.append("Bradycardia")
                if severity == SeverityLevel.NORMAL:
                    severity = SeverityLevel.MILD
        
        # Check temperature
        if vital_signs.temperature:
            if vital_signs.temperature > 39.0:
                abnormalities.append("High fever")
                severity = SeverityLevel.SEVERE
                requires_immediate_attention = True
            elif vital_signs.temperature > 38.0:
                abnormalities.append("Fever")
                if severity == SeverityLevel.NORMAL:
                    severity = SeverityLevel.MILD
            elif vital_signs.temperature < 36.0:
                abnormalities.append("Hypothermia")
                if severity == SeverityLevel.NORMAL:
                    severity = SeverityLevel.MILD
        
        # Check respiratory rate
        if vital_signs.respiratory_rate:
            if vital_signs.respiratory_rate > 24:
                abnormalities.append("Tachypnea")
                if severity == SeverityLevel.NORMAL:
                    severity = SeverityLevel.MILD
            elif vital_signs.respiratory_rate < 12:
                abnormalities.append("Bradypnea")
                if severity == SeverityLevel.NORMAL:
                    severity = SeverityLevel.MILD
        
        # Check oxygen saturation
        if vital_signs.oxygen_saturation:
            if vital_signs.oxygen_saturation < 90:
                abnormalities.append("Hypoxemia")
                severity = SeverityLevel.SEVERE
                requires_immediate_attention = True
            elif vital_signs.oxygen_saturation < 95:
                abnormalities.append("Mild hypoxemia")
                if severity == SeverityLevel.NORMAL:
                    severity = SeverityLevel.MILD
        
        # Generate assessment
        if not abnormalities:
            assessment = "All vital signs within normal limits"
        else:
            assessment = f"Abnormalities detected: {', '.join(abnormalities)}"
        
        # Generate recommendations
        recommendations = []
        if requires_immediate_attention:
            recommendations.append("Immediate medical attention required")
        elif severity in [SeverityLevel.SEVERE, SeverityLevel.CRITICAL]:
            recommendations.append("Urgent medical evaluation recommended")
        elif severity == SeverityLevel.MODERATE:
            recommendations.append("Medical evaluation recommended")
        else:
            recommendations.append("Continue monitoring")
        
        return VitalSignsAssessment(
            vital_signs=vital_signs,
            assessment=assessment,
            abnormalities=abnormalities,
            severity=severity,
            recommendations=recommendations,
            requires_immediate_attention=requires_immediate_attention
        )
        
    except Exception as e:
        logger.error(f"Error assessing vital signs: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")


@router.get("/vitals/normal-ranges")
async def get_vital_signs_normal_ranges():
    """
    Get normal ranges for vital signs
    """
    return {
        "blood_pressure": {
            "systolic": {"normal": "90-140", "unit": "mmHg", "critical_high": ">180"},
            "diastolic": {"normal": "60-90", "unit": "mmHg", "critical_high": ">110"}
        },
        "heart_rate": {
            "normal": "60-100", "unit": "bpm", "critical_high": ">120", "critical_low": "<50"
        },
        "temperature": {
            "normal": "36.0-38.0", "unit": "°C", "critical_high": ">39.0", "critical_low": "<36.0"
        },
        "respiratory_rate": {
            "normal": "12-20", "unit": "breaths/min", "critical_high": ">24", "critical_low": "<12"
        },
        "oxygen_saturation": {
            "normal": "95-100", "unit": "%", "critical_low": "<90"
        }
    }


@router.get("/clinical/guidelines")
async def get_clinical_guidelines():
    """
    Get clinical practice guidelines
    """
    return {
        "guidelines": [
            {
                "id": "HTN-2023",
                "title": "Hypertension Management Guidelines",
                "condition": "Essential Hypertension",
                "source": "American Heart Association 2023",
                "evidence_level": "A"
            },
            {
                "id": "DM-2023",
                "title": "Type 2 Diabetes Management",
                "condition": "Type 2 Diabetes Mellitus",
                "source": "American Diabetes Association 2023",
                "evidence_level": "A"
            },
            {
                "id": "COPD-2023",
                "title": "COPD Management Guidelines",
                "condition": "Chronic Obstructive Pulmonary Disease",
                "source": "Global Initiative for COPD 2023",
                "evidence_level": "A"
            }
        ],
        "total_guidelines": 3
    }


@router.post("/clinical/decision-support")
async def clinical_decision_support(
    symptoms: List[str],
    vital_signs: Dict[str, Any] = None,
    lab_results: List[Dict[str, Any]] = None,
    medications: List[str] = None
):
    """
    Provide clinical decision support based on multiple data sources
    """
    try:
        from ...models.clinical_models import ClinicalAssessmentRequest, VitalSigns, LabTestResult
        
        # Convert vital signs if provided
        vital_signs_obj = None
        if vital_signs:
            vital_signs_obj = VitalSigns(**vital_signs)
        
        # Convert lab results if provided
        lab_results_obj = []
        if lab_results:
            for result in lab_results:
                lab_results_obj.append(LabTestResult(**result))
        
        # Create assessment request
        request = ClinicalAssessmentRequest(
            symptoms=symptoms,
            vital_signs=vital_signs_obj,
            lab_results=lab_results_obj,
            current_medications=medications or []
        )
        
        # Get diagnosis suggestion
        from ...services.diagnosis_engine import DiagnosisEngine
        engine = DiagnosisEngine()
        diagnosis_suggestion = engine.suggest_diagnosis(request)
        
        # Check drug interactions if medications provided
        drug_interactions = []
        if medications and len(medications) > 1:
            from ...services.drug_interactions import DrugInteractionService
            drug_service = DrugInteractionService()
            interaction_request = DrugInteractionRequest(medications=medications)
            drug_interactions = drug_service.check_drug_interactions(interaction_request)
        
        # Assess vital signs if provided
        vital_signs_assessment = None
        if vital_signs_obj:
            from ...routers.clinical import assess_vital_signs
            vital_signs_assessment = await assess_vital_signs(vital_signs_obj)
        
        return {
            "diagnosis": diagnosis_suggestion.dict(),
            "drug_interactions": [interaction.dict() for interaction in drug_interactions],
            "vital_signs_assessment": vital_signs_assessment.dict() if vital_signs_assessment else None,
            "recommendations": {
                "diagnosis": diagnosis_suggestion.treatment_recommendations,
                "drug_interactions": drug_service.get_interaction_summary(drug_interactions)["recommendations"] if drug_interactions else [],
                "vital_signs": vital_signs_assessment.recommendations if vital_signs_assessment else []
            },
            "requires_immediate_attention": (
                diagnosis_suggestion.red_flags or
                (vital_signs_assessment and vital_signs_assessment.requires_immediate_attention) or
                any(interaction.severity == "Major" for interaction in drug_interactions)
            )
        }
        
    except Exception as e:
        logger.error(f"Error in clinical decision support: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")