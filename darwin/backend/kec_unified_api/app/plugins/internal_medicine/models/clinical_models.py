"""
Internal Medicine Plugin - Pydantic Models for Clinical Data
"""

from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any, Union
from enum import Enum
from datetime import datetime


class SeverityLevel(str, Enum):
    """Severity levels for clinical findings"""
    NORMAL = "normal"
    MILD = "mild"
    MODERATE = "moderate"
    SEVERE = "severe"
    CRITICAL = "critical"


class LabTestResult(BaseModel):
    """Laboratory test result"""
    test_name: str = Field(..., description="Name of the lab test")
    value: Union[float, str] = Field(..., description="Test result value")
    unit: str = Field(..., description="Unit of measurement")
    reference_range: str = Field(..., description="Normal reference range")
    status: str = Field(..., description="Normal/High/Low/Critical")
    interpretation: str = Field(..., description="Clinical interpretation")
    timestamp: Optional[datetime] = Field(None, description="Test timestamp")


class VitalSigns(BaseModel):
    """Vital signs measurement - accepts wide range for robustness, validation done at service level"""
    systolic_bp: Union[int, str, None] = Field(None, description="Systolic blood pressure (mmHg)")
    diastolic_bp: Union[int, str, None] = Field(None, description="Diastolic blood pressure (mmHg)")
    heart_rate: Union[int, str, None] = Field(None, description="Heart rate (bpm)")
    temperature: Union[float, str, None] = Field(None, description="Temperature (°C)")
    respiratory_rate: Union[int, str, None] = Field(None, description="Respiratory rate (breaths/min)")
    oxygen_saturation: Union[float, str, None] = Field(None, description="Oxygen saturation (%)")
    timestamp: Optional[datetime] = Field(None, description="Measurement timestamp")


class Diagnosis(BaseModel):
    """Clinical diagnosis"""
    icd10_code: str = Field(..., description="ICD-10 diagnosis code")
    diagnosis_name: str = Field(..., description="Diagnosis name")
    confidence: float = Field(..., ge=0.0, le=1.0, description="Diagnostic confidence")
    severity: SeverityLevel = Field(..., description="Severity level")
    differential_diagnoses: List[str] = Field(default_factory=list, description="Differential diagnoses")
    supporting_evidence: List[str] = Field(default_factory=list, description="Supporting clinical evidence")
    contraindications: List[str] = Field(default_factory=list, description="Contraindications")


class DrugInteraction(BaseModel):
    """Drug interaction information"""
    drug1: str = Field(..., description="First drug name")
    drug2: str = Field(..., description="Second drug name")
    interaction_type: str = Field(..., description="Type of interaction")
    severity: str = Field(..., description="Severity of interaction")
    description: str = Field(..., description="Interaction description")
    clinical_effect: str = Field(..., description="Clinical effect")
    management: str = Field(..., description="Management recommendations")
    evidence_level: str = Field(..., description="Evidence level")


class ClinicalGuideline(BaseModel):
    """Clinical practice guideline"""
    guideline_id: str = Field(..., description="Guideline identifier")
    title: str = Field(..., description="Guideline title")
    condition: str = Field(..., description="Medical condition")
    recommendations: List[str] = Field(..., description="Clinical recommendations")
    evidence_level: str = Field(..., description="Evidence level")
    source: str = Field(..., description="Guideline source")
    last_updated: Optional[datetime] = Field(None, description="Last update date")


class SymptomAnalysis(BaseModel):
    """Symptom analysis result"""
    primary_symptoms: List[str] = Field(..., description="Primary symptoms")
    associated_symptoms: List[str] = Field(default_factory=list, description="Associated symptoms")
    symptom_severity: Dict[str, str] = Field(..., description="Severity of each symptom")
    duration: Optional[str] = Field(None, description="Symptom duration")
    pattern: Optional[str] = Field(None, description="Symptom pattern")
    triggers: List[str] = Field(default_factory=list, description="Symptom triggers")
    relieving_factors: List[str] = Field(default_factory=list, description="Relieving factors")


class ClinicalAssessmentRequest(BaseModel):
    """Request for clinical assessment"""
    patient_id: Optional[str] = Field(None, description="Patient identifier")
    symptoms: List[str] = Field(..., description="Reported symptoms")
    vital_signs: Optional[VitalSigns] = Field(None, description="Vital signs")
    lab_results: Optional[List[LabTestResult]] = Field(default_factory=list, description="Lab results")
    medical_history: Optional[List[str]] = Field(default_factory=list, description="Medical history")
    current_medications: Optional[List[str]] = Field(default_factory=list, description="Current medications")
    allergies: Optional[List[str]] = Field(default_factory=list, description="Known allergies")
    age: Optional[int] = Field(None, ge=0, le=120, description="Patient age")
    sex: Optional[str] = Field(None, description="Patient sex")


class LabInterpretationRequest(BaseModel):
    """Request for lab test interpretation"""
    lab_results: List[LabTestResult] = Field(..., description="Lab test results")
    patient_age: Optional[int] = Field(None, ge=0, le=120, description="Patient age")
    patient_sex: Optional[str] = Field(None, description="Patient sex")
    clinical_context: Optional[str] = Field(None, description="Clinical context")
    medications: Optional[List[str]] = Field(default_factory=list, description="Current medications")


class DrugInteractionRequest(BaseModel):
    """Request for drug interaction check - accepts 0+ medications for edge case testing"""
    medications: List[str] = Field(..., description="List of medications to check")
    patient_age: Optional[int] = Field(None, ge=0, le=120, description="Patient age")
    medical_conditions: Optional[List[str]] = Field(default_factory=list, description="Medical conditions")


class VitalSignsAssessment(BaseModel):
    """Vital signs assessment result"""
    vital_signs: VitalSigns = Field(..., description="Vital signs measurements")
    assessment: str = Field(..., description="Overall assessment")
    abnormalities: List[str] = Field(default_factory=list, description="Detected abnormalities")
    severity: SeverityLevel = Field(..., description="Overall severity")
    recommendations: List[str] = Field(default_factory=list, description="Clinical recommendations")
    requires_immediate_attention: bool = Field(..., description="Requires immediate attention")


class ICD10SearchRequest(BaseModel):
    """Request for ICD-10 code search"""
    query: str = Field(..., min_length=2, description="Search query")
    category: Optional[str] = Field(None, description="ICD-10 category filter")
    limit: int = Field(10, ge=1, le=50, description="Maximum number of results")


class ICD10Code(BaseModel):
    """ICD-10 diagnosis code"""
    code: str = Field(..., description="ICD-10 code")
    description: str = Field(..., description="Code description")
    category: str = Field(..., description="ICD-10 category")
    subcategory: Optional[str] = Field(None, description="Subcategory")
    billable: bool = Field(..., description="Whether code is billable")


class ClinicalDecisionSupport(BaseModel):
    """Clinical decision support result"""
    primary_diagnosis: Diagnosis = Field(..., description="Primary diagnosis")
    differential_diagnoses: List[Diagnosis] = Field(default_factory=list, description="Differential diagnoses")
    recommended_tests: List[str] = Field(default_factory=list, description="Recommended diagnostic tests")
    treatment_recommendations: List[str] = Field(default_factory=list, description="Treatment recommendations")
    follow_up_plan: List[str] = Field(default_factory=list, description="Follow-up plan")
    red_flags: List[str] = Field(default_factory=list, description="Clinical red flags")
    guidelines: List[ClinicalGuideline] = Field(default_factory=list, description="Relevant guidelines")


class MIMICDataPoint(BaseModel):
    """MIMIC-IV data point"""
    patient_id: str = Field(..., description="MIMIC patient ID")
    admission_id: str = Field(..., description="Admission ID")
    timestamp: datetime = Field(..., description="Data timestamp")
    data_type: str = Field(..., description="Type of data (lab, vital, medication)")
    value: Union[float, str] = Field(..., description="Data value")
    unit: Optional[str] = Field(None, description="Unit of measurement")
    category: Optional[str] = Field(None, description="Data category")


class ClinicalRiskAssessment(BaseModel):
    """Clinical risk assessment"""
    risk_factors: List[str] = Field(..., description="Identified risk factors")
    risk_score: float = Field(..., ge=0.0, le=1.0, description="Overall risk score")
    risk_level: str = Field(..., description="Risk level (low/medium/high/critical)")
    recommendations: List[str] = Field(default_factory=list, description="Risk mitigation recommendations")
    monitoring_plan: List[str] = Field(default_factory=list, description="Monitoring plan")
    follow_up_interval: Optional[str] = Field(None, description="Recommended follow-up interval")
