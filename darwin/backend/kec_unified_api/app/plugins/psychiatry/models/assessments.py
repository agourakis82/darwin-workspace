"""
Psychiatry Plugin - Pydantic Models for Clinical Assessments
"""

from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from enum import Enum


class SeverityLevel(str, Enum):
    """Severity levels for clinical assessments"""
    MINIMAL = "minimal"
    MILD = "mild"
    MODERATE = "moderate"
    MODERATELY_SEVERE = "moderately_severe"
    SEVERE = "severe"


class PHQ9Response(BaseModel):
    """PHQ-9 individual question response"""
    question_id: int = Field(..., ge=1, le=9, description="Question number (1-9)")
    score: int = Field(..., ge=0, le=3, description="Response score (0-3)")
    question_text: str = Field(..., description="Question text")
    response_text: str = Field(..., description="Selected response text")


class PHQ9Assessment(BaseModel):
    """PHQ-9 Depression Assessment"""
    responses: List[PHQ9Response] = Field(..., min_items=9, max_items=9)
    total_score: int = Field(..., ge=0, le=27)
    severity: SeverityLevel
    interpretation: str
    recommendations: List[str]
    functional_impairment: bool
    suicidal_ideation: bool = Field(..., description="Score >= 1 on question 9")


class GAD7Response(BaseModel):
    """GAD-7 individual question response"""
    question_id: int = Field(..., ge=1, le=7, description="Question number (1-7)")
    score: int = Field(..., ge=0, le=3, description="Response score (0-3)")
    question_text: str = Field(..., description="Question text")
    response_text: str = Field(..., description="Selected response text")


class GAD7Assessment(BaseModel):
    """GAD-7 Anxiety Assessment"""
    responses: List[GAD7Response] = Field(..., min_items=7, max_items=7)
    total_score: int = Field(..., ge=0, le=21)
    severity: SeverityLevel
    interpretation: str
    recommendations: List[str]
    functional_impairment: bool


class MADRSResponse(BaseModel):
    """MADRS individual item response"""
    item_id: int = Field(..., ge=1, le=10, description="Item number (1-10)")
    score: int = Field(..., ge=0, le=6, description="Item score (0-6)")
    item_name: str = Field(..., description="Item name")
    description: str = Field(..., description="Item description")


class MADRSAssessment(BaseModel):
    """MADRS Depression Rating Scale"""
    responses: List[MADRSResponse] = Field(..., min_items=10, max_items=10)
    total_score: int = Field(..., ge=0, le=60)
    severity: SeverityLevel
    interpretation: str
    recommendations: List[str]


class DSM5Criteria(BaseModel):
    """DSM-5 diagnostic criteria"""
    disorder_code: str = Field(..., description="DSM-5 disorder code")
    disorder_name: str = Field(..., description="Disorder name")
    criteria_met: List[str] = Field(..., description="Met criteria")
    criteria_not_met: List[str] = Field(..., description="Not met criteria")
    specifiers: List[str] = Field(default_factory=list, description="Diagnostic specifiers")
    severity: Optional[str] = Field(None, description="Severity specifier")
    confidence: float = Field(..., ge=0.0, le=1.0, description="Diagnostic confidence")


class ICD11Criteria(BaseModel):
    """ICD-11 diagnostic criteria"""
    disorder_code: str = Field(..., description="ICD-11 disorder code")
    disorder_name: str = Field(..., description="Disorder name")
    criteria_met: List[str] = Field(..., description="Met criteria")
    criteria_not_met: List[str] = Field(..., description="Not met criteria")
    qualifiers: List[str] = Field(default_factory=list, description="Diagnostic qualifiers")
    confidence: float = Field(..., ge=0.0, le=1.0, description="Diagnostic confidence")


class DiagnosticSuggestion(BaseModel):
    """Diagnostic suggestion based on symptoms"""
    primary_diagnosis: DSM5Criteria
    differential_diagnoses: List[DSM5Criteria] = Field(default_factory=list)
    icd11_diagnoses: List[ICD11Criteria] = Field(default_factory=list)
    recommended_assessments: List[str] = Field(default_factory=list)
    red_flags: List[str] = Field(default_factory=list)
    treatment_recommendations: List[str] = Field(default_factory=list)


class MentalHealthSentiment(BaseModel):
    """Mental health sentiment analysis result"""
    overall_sentiment: str = Field(..., description="Overall sentiment (positive/negative/neutral)")
    sentiment_scores: Dict[str, float] = Field(..., description="Sentiment category scores")
    mental_health_indicators: List[str] = Field(..., description="Detected mental health indicators")
    risk_factors: List[str] = Field(default_factory=list, description="Identified risk factors")
    protective_factors: List[str] = Field(default_factory=list, description="Identified protective factors")
    confidence: float = Field(..., ge=0.0, le=1.0, description="Analysis confidence")


class NeuroimagingAnalysis(BaseModel):
    """Basic neuroimaging analysis result"""
    scan_type: str = Field(..., description="Type of scan (fMRI, EEG, etc.)")
    findings: List[str] = Field(..., description="Key findings")
    abnormalities: List[str] = Field(default_factory=list, description="Detected abnormalities")
    normal_variants: List[str] = Field(default_factory=list, description="Normal variants")
    clinical_correlations: List[str] = Field(default_factory=list, description="Clinical correlations")
    recommendations: List[str] = Field(default_factory=list, description="Follow-up recommendations")


class CognitiveTestResult(BaseModel):
    """Cognitive assessment test result"""
    test_name: str = Field(..., description="Name of cognitive test")
    domain: str = Field(..., description="Cognitive domain tested")
    raw_score: float = Field(..., description="Raw test score")
    standardized_score: Optional[float] = Field(None, description="Standardized score (z-score)")
    percentile: Optional[float] = Field(None, description="Percentile rank")
    interpretation: str = Field(..., description="Score interpretation")
    recommendations: List[str] = Field(default_factory=list, description="Recommendations based on results")


class ClinicalAssessmentRequest(BaseModel):
    """Request for clinical assessment"""
    patient_id: Optional[str] = Field(None, description="Patient identifier")
    assessment_type: str = Field(..., description="Type of assessment (PHQ9, GAD7, MADRS)")
    responses: List[Dict[str, Any]] = Field(..., description="Assessment responses")
    additional_context: Optional[str] = Field(None, description="Additional clinical context")


class DiagnosticRequest(BaseModel):
    """Request for diagnostic assessment"""
    symptoms: List[str] = Field(..., description="Reported symptoms")
    duration: Optional[str] = Field(None, description="Symptom duration")
    severity: Optional[str] = Field(None, description="Symptom severity")
    functional_impact: Optional[str] = Field(None, description="Functional impact")
    medical_history: Optional[List[str]] = Field(default_factory=list, description="Relevant medical history")
    family_history: Optional[List[str]] = Field(default_factory=list, description="Family psychiatric history")
    current_medications: Optional[List[str]] = Field(default_factory=list, description="Current medications")


class SentimentAnalysisRequest(BaseModel):
    """Request for mental health sentiment analysis"""
    text: str = Field(..., min_length=10, description="Text to analyze")
    context: Optional[str] = Field(None, description="Additional context")
    include_risk_assessment: bool = Field(True, description="Include risk factor assessment")


class NeuroimagingRequest(BaseModel):
    """Request for neuroimaging analysis"""
    scan_data: str = Field(..., description="Base64 encoded scan data or file path")
    scan_type: str = Field(..., description="Type of scan (fMRI, EEG, etc.)")
    clinical_question: Optional[str] = Field(None, description="Specific clinical question")
    patient_age: Optional[int] = Field(None, ge=0, le=120, description="Patient age")
    patient_sex: Optional[str] = Field(None, description="Patient sex")


class CognitiveTestRequest(BaseModel):
    """Request for cognitive assessment"""
    test_name: str = Field(..., description="Name of cognitive test")
    responses: Dict[str, Any] = Field(..., description="Test responses")
    patient_age: Optional[int] = Field(None, ge=0, le=120, description="Patient age")
    education_level: Optional[str] = Field(None, description="Education level")
    cultural_background: Optional[str] = Field(None, description="Cultural background")
