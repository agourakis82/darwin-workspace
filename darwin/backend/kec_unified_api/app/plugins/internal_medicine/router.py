"""
Internal Medicine Plugin Router

FastAPI router for Internal Medicine plugin endpoints including
diagnosis, lab analysis, imaging interpretation, and comprehensive assessment.
"""

from fastapi import APIRouter, HTTPException, Depends, BackgroundTasks
from fastapi.responses import JSONResponse
from typing import Dict, List, Any, Optional
from pydantic import BaseModel, Field
from datetime import datetime
import logging

from .core.internal_medicine_core import InternalMedicineCore
from .services.diagnosis_engine import DiagnosisEngineService
from .services.lab_analyzer import LabAnalyzerService
from .services.imaging_interpreter import ImagingInterpreterService, ImagingModality

logger = logging.getLogger(__name__)

# Initialize router
router = APIRouter(prefix="/internal-medicine", tags=["Internal Medicine"])

# Initialize services
internal_medicine_core = InternalMedicineCore()
diagnosis_engine = DiagnosisEngineService()
lab_analyzer = LabAnalyzerService()
imaging_interpreter = ImagingInterpreterService()

# Pydantic models
class SymptomRequest(BaseModel):
    symptoms: List[str] = Field(..., description="List of presenting symptoms")
    patient_demographics: Dict[str, Any] = Field(..., description="Patient demographics and history")
    additional_findings: Optional[Dict[str, Any]] = Field(None, description="Additional clinical findings")

class LabResultRequest(BaseModel):
    test_name: str = Field(..., description="Name of the laboratory test")
    value: float = Field(..., description="Test result value")
    unit: str = Field("", description="Unit of measurement")
    patient_demographics: Dict[str, Any] = Field(..., description="Patient demographics")
    medications: Optional[List[str]] = Field(None, description="Current medications")

class LabPanelRequest(BaseModel):
    panel_name: str = Field(..., description="Name of the laboratory panel")
    results: Dict[str, float] = Field(..., description="Dictionary of test results")
    patient_demographics: Dict[str, Any] = Field(..., description="Patient demographics")
    medications: Optional[List[str]] = Field(None, description="Current medications")

class ImagingStudyRequest(BaseModel):
    study_id: str = Field(..., description="Unique study identifier")
    modality: str = Field(..., description="Imaging modality")
    body_part: str = Field(..., description="Anatomical region")
    clinical_history: str = Field("", description="Clinical context")
    technique: str = Field("", description="Imaging technique used")
    image_data: Optional[str] = Field(None, description="Base64 encoded image data")

class ComprehensiveAssessmentRequest(BaseModel):
    patient_id: str = Field(..., description="Unique patient identifier")
    presenting_symptoms: List[str] = Field(..., description="List of presenting symptoms")
    vital_signs: Dict[str, Any] = Field(..., description="Vital signs measurements")
    lab_results: Dict[str, float] = Field(..., description="Laboratory test results")
    imaging_studies: List[Dict[str, Any]] = Field(..., description="List of imaging studies")
    medical_history: Dict[str, Any] = Field(..., description="Patient medical history")
    medications: Optional[List[str]] = Field(None, description="Current medications")

class TreatmentPlanRequest(BaseModel):
    diagnosis: Dict[str, Any] = Field(..., description="Primary diagnosis")
    patient_profile: Dict[str, Any] = Field(..., description="Patient demographics and history")
    comorbidities: Optional[List[str]] = Field(None, description="List of comorbid conditions")

# Diagnosis endpoints
@router.post("/diagnosis/suggest")
async def suggest_diagnosis(request: SymptomRequest):
    """Suggest diagnosis based on symptoms and patient demographics"""
    try:
        result = diagnosis_engine.suggest_diagnosis(
            symptoms=request.symptoms,
            vital_signs=request.patient_demographics.get("vital_signs", {}),
            lab_findings=request.patient_demographics.get("lab_findings", {}),
            patient_demographics=request.patient_demographics
        )
        return JSONResponse(content=result)
    except Exception as e:
        logger.error(f"Error suggesting diagnosis: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/diagnosis/differential")
async def generate_differential_diagnosis(request: SymptomRequest):
    """Generate comprehensive differential diagnosis"""
    try:
        result = diagnosis_engine.generate_differential_diagnosis(
            primary_symptoms=request.symptoms,
            patient_demographics=request.patient_demographics,
            additional_findings=request.additional_findings
        )
        return JSONResponse(content=result)
    except Exception as e:
        logger.error(f"Error generating differential diagnosis: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/diagnosis/treatment-plan")
async def create_treatment_plan(request: TreatmentPlanRequest):
    """Create comprehensive treatment plan"""
    try:
        # Create diagnosis object
        from .services.diagnosis_engine import Diagnosis, SeverityLevel
        
        diagnosis = Diagnosis(
            icd10_code=request.diagnosis.get("icd10_code", "Z00.00"),
            diagnosis_name=request.diagnosis.get("diagnosis_name", "Unknown"),
            severity=SeverityLevel(request.diagnosis.get("severity", "moderate")),
            confidence_score=request.diagnosis.get("confidence_score", 0.5)
        )
        
        result = diagnosis_engine.create_treatment_plan(
            diagnosis=diagnosis,
            patient_profile=request.patient_profile,
            comorbidities=request.comorbidities
        )
        return JSONResponse(content=result)
    except Exception as e:
        logger.error(f"Error creating treatment plan: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# Laboratory analysis endpoints
@router.post("/lab/analyze-result")
async def analyze_lab_result(request: LabResultRequest):
    """Analyze individual laboratory result"""
    try:
        result = lab_analyzer.analyze_lab_result(
            test_name=request.test_name,
            value=request.value,
            unit=request.unit,
            patient_demographics=request.patient_demographics,
            medications=request.medications
        )
        
        # Convert result to dict for JSON response
        result_dict = {
            "test_name": result.test_name,
            "value": result.value,
            "unit": result.unit,
            "reference_range": {
                "normal_min": result.reference_range.normal_min,
                "normal_max": result.reference_range.normal_max,
                "critical_low": result.reference_range.critical_low,
                "critical_high": result.reference_range.critical_high,
                "unit": result.reference_range.unit
            },
            "status": result.status.value,
            "interpretation": result.interpretation,
            "clinical_significance": result.clinical_significance,
            "timestamp": result.timestamp.isoformat()
        }
        
        return JSONResponse(content=result_dict)
    except Exception as e:
        logger.error(f"Error analyzing lab result: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/lab/analyze-panel")
async def analyze_lab_panel(request: LabPanelRequest):
    """Analyze complete laboratory panel"""
    try:
        result = lab_analyzer.analyze_lab_panel(
            panel_name=request.panel_name,
            results=request.results,
            patient_demographics=request.patient_demographics,
            medications=request.medications
        )
        return JSONResponse(content=result)
    except Exception as e:
        logger.error(f"Error analyzing lab panel: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/lab/panels")
async def get_available_panels():
    """Get list of available laboratory panels"""
    try:
        panels = lab_analyzer.get_available_panels()
        return JSONResponse(content={"panels": panels})
    except Exception as e:
        logger.error(f"Error getting available panels: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/lab/reference-ranges")
async def get_reference_ranges(test_names: Optional[str] = None):
    """Get reference ranges for specified tests"""
    try:
        test_list = test_names.split(",") if test_names else None
        ranges = lab_analyzer.get_reference_ranges(test_list)
        return JSONResponse(content={"reference_ranges": ranges})
    except Exception as e:
        logger.error(f"Error getting reference ranges: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# Imaging interpretation endpoints
@router.post("/imaging/analyze-study")
async def analyze_imaging_study(request: ImagingStudyRequest):
    """Analyze medical imaging study"""
    try:
        # Convert modality string to enum
        try:
            modality = ImagingModality(request.modality.lower())
        except ValueError:
            raise HTTPException(status_code=400, detail=f"Invalid modality: {request.modality}")
        
        # Decode image data if provided
        image_data = None
        if request.image_data:
            try:
                image_data = base64.b64decode(request.image_data)
            except Exception as e:
                logger.warning(f"Error decoding image data: {e}")
        
        result = imaging_interpreter.analyze_imaging_study(
            study_id=request.study_id,
            modality=modality,
            body_part=request.body_part,
            image_data=image_data,
            clinical_history=request.clinical_history,
            technique=request.technique
        )
        
        # Convert result to dict for JSON response
        result_dict = imaging_interpreter.generate_structured_report(result)
        return JSONResponse(content=result_dict)
    except Exception as e:
        logger.error(f"Error analyzing imaging study: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/imaging/modalities")
async def get_available_modalities():
    """Get list of available imaging modalities"""
    try:
        modalities = imaging_interpreter.get_available_modalities()
        return JSONResponse(content={"modalities": modalities})
    except Exception as e:
        logger.error(f"Error getting available modalities: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# Comprehensive assessment endpoint
@router.post("/assessment/comprehensive")
async def comprehensive_patient_assessment(request: ComprehensiveAssessmentRequest):
    """Perform comprehensive patient assessment"""
    try:
        result = await internal_medicine_core.comprehensive_patient_assessment(
            patient_id=request.patient_id,
            presenting_symptoms=request.presenting_symptoms,
            vital_signs=request.vital_signs,
            lab_results=request.lab_results,
            imaging_studies=request.imaging_studies,
            medical_history=request.medical_history,
            medications=request.medications
        )
        return JSONResponse(content=result)
    except Exception as e:
        logger.error(f"Error in comprehensive assessment: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# Clinical decision support endpoints
@router.post("/clinical-decision-support/risk-stratification")
async def perform_risk_stratification(
    patient_demographics: Dict[str, Any],
    lab_results: Dict[str, float],
    imaging_findings: List[Dict[str, Any]]
):
    """Perform risk stratification"""
    try:
        # Simulate risk stratification
        risk_factors = []
        risk_score = 0
        
        # Age risk
        age = patient_demographics.get("age", 0)
        if age >= 65:
            risk_factors.append("Advanced age")
            risk_score += 2
        elif age >= 50:
            risk_factors.append("Middle age")
            risk_score += 1
        
        # Medical history risk
        medical_history = patient_demographics.get("medical_history", [])
        if "diabetes" in medical_history:
            risk_factors.append("Diabetes")
            risk_score += 2
        if "hypertension" in medical_history:
            risk_factors.append("Hypertension")
            risk_score += 1
        if "heart_disease" in medical_history:
            risk_factors.append("Heart disease")
            risk_score += 3
        
        # Determine risk level
        if risk_score >= 6:
            risk_level = "high"
        elif risk_score >= 3:
            risk_level = "moderate"
        else:
            risk_level = "low"
        
        result = {
            "risk_factors": risk_factors,
            "risk_score": risk_score,
            "risk_level": risk_level,
            "risk_reduction_strategies": [
                "Lifestyle modifications",
                "Medication adherence",
                "Regular monitoring",
                "Patient education"
            ]
        }
        
        return JSONResponse(content=result)
    except Exception as e:
        logger.error(f"Error in risk stratification: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/clinical-decision-support/quality-metrics")
async def calculate_quality_metrics(
    assessment_data: Dict[str, Any]
):
    """Calculate quality metrics for assessment"""
    try:
        # Simulate quality metrics calculation
        metrics = {
            "assessment_completeness": 0.95,
            "critical_finding_detection": 0.90,
            "recommendation_quality": 0.85,
            "overall_quality_score": 0.90,
            "timestamp": datetime.now().isoformat()
        }
        
        return JSONResponse(content=metrics)
    except Exception as e:
        logger.error(f"Error calculating quality metrics: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# Health check endpoint
@router.get("/health")
async def health_check():
    """Health check endpoint"""
    return JSONResponse(content={
        "status": "healthy",
        "service": "Internal Medicine Plugin",
        "timestamp": datetime.now().isoformat(),
        "version": "1.0.0"
    })

# Plugin information endpoint
@router.get("/info")
async def plugin_info():
    """Get plugin information"""
    return JSONResponse(content={
        "name": "Internal Medicine Plugin",
        "version": "1.0.0",
        "description": "Comprehensive internal medicine clinical decision support system",
        "capabilities": [
            "Diagnosis suggestion and differential diagnosis",
            "Laboratory result analysis and interpretation",
            "Medical imaging interpretation",
            "Comprehensive patient assessment",
            "Treatment plan generation",
            "Risk stratification",
            "Clinical decision support",
            "Quality metrics calculation"
        ],
        "endpoints": [
            "/diagnosis/suggest",
            "/diagnosis/differential",
            "/diagnosis/treatment-plan",
            "/lab/analyze-result",
            "/lab/analyze-panel",
            "/lab/panels",
            "/lab/reference-ranges",
            "/imaging/analyze-study",
            "/imaging/modalities",
            "/assessment/comprehensive",
            "/clinical-decision-support/risk-stratification",
            "/clinical-decision-support/quality-metrics"
        ],
        "supported_modalities": [modality.value for modality in ImagingModality],
        "supported_lab_panels": [panel["name"] for panel in lab_analyzer.get_available_panels()]
    })



