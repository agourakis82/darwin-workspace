"""
Internal Medicine Core Service

Main orchestration service for Internal Medicine plugin that integrates
diagnosis engine, lab analyzer, and imaging interpreter services.
"""

import logging
from typing import Dict, List, Any, Optional
from datetime import datetime
import asyncio

from ..services.diagnosis_engine import DiagnosisEngineService, Diagnosis, SeverityLevel
from ..services.lab_analyzer import LabAnalyzerService, LabResult, LabValueStatus
from ..services.imaging_interpreter import ImagingInterpreterService, ImagingReport, ImagingModality

logger = logging.getLogger(__name__)

class InternalMedicineCore:
    """Core service for Internal Medicine plugin"""
    
    def __init__(self):
        self.diagnosis_engine = DiagnosisEngineService()
        self.lab_analyzer = LabAnalyzerService()
        self.imaging_interpreter = ImagingInterpreterService()
        
        # Clinical decision support rules
        self.clinical_rules = self._initialize_clinical_rules()
        self.quality_metrics = self._initialize_quality_metrics()
        
    def _initialize_clinical_rules(self) -> Dict[str, Any]:
        """Initialize clinical decision support rules"""
        return {
            "hypertension": {
                "diagnostic_criteria": {
                    "systolic_bp": {"threshold": 130, "unit": "mmHg"},
                    "diastolic_bp": {"threshold": 80, "unit": "mmHg"}
                },
                "risk_factors": ["age", "family_history", "diabetes", "smoking", "obesity"],
                "target_organs": ["heart", "brain", "kidneys", "eyes"],
                "treatment_goals": {
                    "bp_target": "<130/80 mmHg",
                    "risk_reduction": "cardiovascular_risk"
                }
            },
            "diabetes": {
                "diagnostic_criteria": {
                    "hba1c": {"threshold": 6.5, "unit": "%"},
                    "fasting_glucose": {"threshold": 126, "unit": "mg/dL"},
                    "random_glucose": {"threshold": 200, "unit": "mg/dL"}
                },
                "complications": ["retinopathy", "nephropathy", "neuropathy", "cardiovascular"],
                "monitoring": {
                    "hba1c": "every_3_months",
                    "microalbumin": "annually",
                    "eye_exam": "annually"
                }
            },
            "heart_failure": {
                "diagnostic_criteria": {
                    "bnp": {"threshold": 100, "unit": "pg/mL"},
                    "nt_probnp": {"threshold": 125, "unit": "pg/mL"},
                    "ejection_fraction": {"threshold": 50, "unit": "%"}
                },
                "stages": ["A", "B", "C", "D"],
                "treatment_goals": {
                    "symptom_control": "improve_quality_of_life",
                    "mortality_reduction": "reduce_hospitalizations"
                }
            }
        }
    
    def _initialize_quality_metrics(self) -> Dict[str, Any]:
        """Initialize quality metrics for internal medicine"""
        return {
            "diagnostic_accuracy": {
                "target": 0.95,
                "measurement": "correct_diagnosis_rate"
            },
            "time_to_diagnosis": {
                "target": 24,  # hours
                "measurement": "hours_from_presentation"
            },
            "patient_satisfaction": {
                "target": 4.5,  # out of 5
                "measurement": "patient_survey_score"
            },
            "clinical_outcomes": {
                "target": 0.90,
                "measurement": "favorable_outcome_rate"
            }
        }
    
    async def comprehensive_patient_assessment(
        self,
        patient_id: str,
        presenting_symptoms: List[str],
        vital_signs: Dict[str, Any],
        lab_results: Dict[str, float],
        imaging_studies: List[Dict[str, Any]],
        medical_history: Dict[str, Any],
        medications: List[str] = None
    ) -> Dict[str, Any]:
        """
        Perform comprehensive patient assessment
        
        Args:
            patient_id: Unique patient identifier
            presenting_symptoms: List of presenting symptoms
            vital_signs: Vital signs measurements
            lab_results: Laboratory test results
            imaging_studies: List of imaging studies
            medical_history: Patient medical history
            medications: Current medications
            
        Returns:
            Comprehensive assessment report
        """
        try:
            logger.info(f"Starting comprehensive assessment for patient {patient_id}")
            
            # Prepare patient demographics
            patient_demographics = {
                "age": medical_history.get("age", 0),
                "gender": medical_history.get("gender", "unknown"),
                "medical_history": medical_history.get("conditions", []),
                "family_history": medical_history.get("family_history", []),
                "medications": medications or []
            }
            
            # Parallel processing of different assessments
            tasks = [
                self._assess_symptoms(presenting_symptoms, patient_demographics),
                self._assess_vital_signs(vital_signs, patient_demographics),
                self._assess_lab_results(lab_results, patient_demographics, medications),
                self._assess_imaging_studies(imaging_studies, patient_demographics)
            ]
            
            # Execute assessments in parallel
            results = await asyncio.gather(*tasks)
            symptom_assessment, vital_signs_assessment, lab_assessment, imaging_assessment = results
            
            # Generate differential diagnosis
            differential_diagnosis = self.diagnosis_engine.generate_differential_diagnosis(
                presenting_symptoms, patient_demographics
            )
            
            # Clinical decision support
            clinical_recommendations = self._generate_clinical_recommendations(
                symptom_assessment, vital_signs_assessment, lab_assessment, imaging_assessment
            )
            
            # Risk stratification
            risk_assessment = self._perform_risk_stratification(
                patient_demographics, lab_assessment, imaging_assessment
            )
            
            # Treatment plan
            treatment_plan = self._generate_treatment_plan(
                differential_diagnosis, patient_demographics, medications
            )
            
            # Quality metrics
            quality_metrics = self._calculate_quality_metrics(
                symptom_assessment, lab_assessment, imaging_assessment
            )
            
            return {
                "patient_id": patient_id,
                "assessment_timestamp": datetime.now().isoformat(),
                "symptom_assessment": symptom_assessment,
                "vital_signs_assessment": vital_signs_assessment,
                "lab_assessment": lab_assessment,
                "imaging_assessment": imaging_assessment,
                "differential_diagnosis": differential_diagnosis,
                "clinical_recommendations": clinical_recommendations,
                "risk_assessment": risk_assessment,
                "treatment_plan": treatment_plan,
                "quality_metrics": quality_metrics,
                "follow_up_plan": self._generate_follow_up_plan(
                    differential_diagnosis, risk_assessment, treatment_plan
                )
            }
            
        except Exception as e:
            logger.error(f"Error in comprehensive assessment: {e}")
            raise
    
    async def _assess_symptoms(self, symptoms: List[str], demographics: Dict[str, Any]) -> Dict[str, Any]:
        """Assess presenting symptoms"""
        try:
            # Analyze symptom patterns
            symptom_analysis = self.diagnosis_engine._analyze_symptoms(symptoms)
            
            # Determine symptom severity
            severity_scores = []
            for symptom in symptoms:
                # Simple severity scoring based on symptom type
                if any(severe_word in symptom.lower() for severe_word in ["severe", "intense", "unbearable"]):
                    severity_scores.append(3)
                elif any(moderate_word in symptom.lower() for moderate_word in ["moderate", "significant"]):
                    severity_scores.append(2)
                else:
                    severity_scores.append(1)
            
            overall_severity = max(severity_scores) if severity_scores else 1
            
            return {
                "symptoms": symptoms,
                "symptom_analysis": symptom_analysis,
                "overall_severity": overall_severity,
                "severity_interpretation": self._interpret_severity(overall_severity),
                "red_flags": self._identify_symptom_red_flags(symptoms),
                "urgency_level": self._determine_urgency_level(symptoms, overall_severity)
            }
            
        except Exception as e:
            logger.error(f"Error assessing symptoms: {e}")
            return {"error": str(e)}
    
    async def _assess_vital_signs(self, vital_signs: Dict[str, Any], demographics: Dict[str, Any]) -> Dict[str, Any]:
        """Assess vital signs"""
        try:
            assessment = {
                "vital_signs": vital_signs,
                "abnormal_values": [],
                "critical_values": [],
                "overall_assessment": "normal",
                "recommendations": []
            }
            
            # Blood pressure assessment
            if "systolic_bp" in vital_signs and "diastolic_bp" in vital_signs:
                systolic = vital_signs["systolic_bp"]
                diastolic = vital_signs["diastolic_bp"]
                
                if systolic >= 180 or diastolic >= 120:
                    assessment["critical_values"].append("Hypertensive crisis")
                    assessment["recommendations"].append("Immediate medical attention required")
                elif systolic >= 140 or diastolic >= 90:
                    assessment["abnormal_values"].append("Hypertension")
                    assessment["recommendations"].append("Consider antihypertensive therapy")
                elif systolic < 90 or diastolic < 60:
                    assessment["abnormal_values"].append("Hypotension")
                    assessment["recommendations"].append("Monitor for signs of shock")
            
            # Heart rate assessment
            if "heart_rate" in vital_signs:
                hr = vital_signs["heart_rate"]
                if hr > 100:
                    assessment["abnormal_values"].append("Tachycardia")
                elif hr < 60:
                    assessment["abnormal_values"].append("Bradycardia")
            
            # Temperature assessment
            if "temperature" in vital_signs:
                temp = vital_signs["temperature"]
                if temp > 100.4:  # Fahrenheit
                    assessment["abnormal_values"].append("Fever")
                    assessment["recommendations"].append("Consider infection workup")
                elif temp < 95:
                    assessment["abnormal_values"].append("Hypothermia")
                    assessment["recommendations"].append("Warming measures required")
            
            # Respiratory rate assessment
            if "respiratory_rate" in vital_signs:
                rr = vital_signs["respiratory_rate"]
                if rr > 20:
                    assessment["abnormal_values"].append("Tachypnea")
                elif rr < 12:
                    assessment["abnormal_values"].append("Bradypnea")
            
            # Oxygen saturation assessment
            if "oxygen_saturation" in vital_signs:
                spo2 = vital_signs["oxygen_saturation"]
                if spo2 < 90:
                    assessment["critical_values"].append("Hypoxemia")
                    assessment["recommendations"].append("Oxygen therapy required")
                elif spo2 < 95:
                    assessment["abnormal_values"].append("Mild hypoxemia")
            
            # Determine overall assessment
            if assessment["critical_values"]:
                assessment["overall_assessment"] = "critical"
            elif assessment["abnormal_values"]:
                assessment["overall_assessment"] = "abnormal"
            
            return assessment
            
        except Exception as e:
            logger.error(f"Error assessing vital signs: {e}")
            return {"error": str(e)}
    
    async def _assess_lab_results(self, lab_results: Dict[str, float], demographics: Dict[str, Any], medications: List[str]) -> Dict[str, Any]:
        """Assess laboratory results"""
        try:
            if not lab_results:
                return {"status": "no_lab_results", "message": "No laboratory results available"}
            
            # Analyze individual lab results
            analyzed_results = []
            critical_values = []
            abnormal_values = []
            
            for test_name, value in lab_results.items():
                try:
                    result = self.lab_analyzer.analyze_lab_result(
                        test_name, value, "", demographics, medications
                    )
                    analyzed_results.append(result)
                    
                    if result.status in [LabValueStatus.CRITICAL_LOW, LabValueStatus.CRITICAL_HIGH]:
                        critical_values.append(result)
                    elif result.status in [LabValueStatus.LOW, LabValueStatus.HIGH]:
                        abnormal_values.append(result)
                        
                except Exception as e:
                    logger.warning(f"Error analyzing lab result {test_name}: {e}")
                    continue
            
            # Generate overall assessment
            overall_assessment = "normal"
            if critical_values:
                overall_assessment = "critical"
            elif abnormal_values:
                overall_assessment = "abnormal"
            
            # Generate recommendations
            recommendations = []
            if critical_values:
                recommendations.append("IMMEDIATE: Notify physician of critical values")
            if abnormal_values:
                recommendations.append("Review abnormal values with clinical context")
            
            return {
                "analyzed_results": analyzed_results,
                "critical_values": critical_values,
                "abnormal_values": abnormal_values,
                "overall_assessment": overall_assessment,
                "recommendations": recommendations,
                "quality_score": self._calculate_lab_quality_score(analyzed_results)
            }
            
        except Exception as e:
            logger.error(f"Error assessing lab results: {e}")
            return {"error": str(e)}
    
    async def _assess_imaging_studies(self, imaging_studies: List[Dict[str, Any]], demographics: Dict[str, Any]) -> Dict[str, Any]:
        """Assess imaging studies"""
        try:
            if not imaging_studies:
                return {"status": "no_imaging", "message": "No imaging studies available"}
            
            analyzed_studies = []
            critical_findings = []
            abnormal_findings = []
            
            for study in imaging_studies:
                try:
                    # Create imaging report
                    modality = ImagingModality(study.get("modality", "xray"))
                    report = self.imaging_interpreter.analyze_imaging_study(
                        study_id=study.get("study_id", "unknown"),
                        modality=modality,
                        body_part=study.get("body_part", "unknown"),
                        clinical_history=study.get("clinical_history", ""),
                        technique=study.get("technique", "")
                    )
                    
                    analyzed_studies.append(report)
                    
                    # Categorize findings
                    for finding in report.findings:
                        if finding.urgency.value in ["stat", "emergent"]:
                            critical_findings.append(finding)
                        elif finding.severity != finding.severity.NORMAL:
                            abnormal_findings.append(finding)
                            
                except Exception as e:
                    logger.warning(f"Error analyzing imaging study: {e}")
                    continue
            
            # Generate overall assessment
            overall_assessment = "normal"
            if critical_findings:
                overall_assessment = "critical"
            elif abnormal_findings:
                overall_assessment = "abnormal"
            
            return {
                "analyzed_studies": analyzed_studies,
                "critical_findings": critical_findings,
                "abnormal_findings": abnormal_findings,
                "overall_assessment": overall_assessment,
                "recommendations": self._generate_imaging_recommendations(critical_findings, abnormal_findings)
            }
            
        except Exception as e:
            logger.error(f"Error assessing imaging studies: {e}")
            return {"error": str(e)}
    
    def _generate_clinical_recommendations(
        self,
        symptom_assessment: Dict[str, Any],
        vital_signs_assessment: Dict[str, Any],
        lab_assessment: Dict[str, Any],
        imaging_assessment: Dict[str, Any]
    ) -> List[str]:
        """Generate clinical recommendations based on all assessments"""
        recommendations = []
        
        # Critical findings recommendations
        if vital_signs_assessment.get("overall_assessment") == "critical":
            recommendations.append("IMMEDIATE: Critical vital signs - emergency evaluation required")
        
        if lab_assessment.get("overall_assessment") == "critical":
            recommendations.append("IMMEDIATE: Critical lab values - notify physician immediately")
        
        if imaging_assessment.get("overall_assessment") == "critical":
            recommendations.append("IMMEDIATE: Critical imaging findings - emergency evaluation required")
        
        # Symptom-based recommendations
        if symptom_assessment.get("urgency_level") == "emergent":
            recommendations.append("URGENT: Emergent symptoms - expedite evaluation")
        elif symptom_assessment.get("urgency_level") == "urgent":
            recommendations.append("URGENT: Urgent symptoms - same-day evaluation recommended")
        
        # Lab-based recommendations
        if lab_assessment.get("abnormal_values"):
            recommendations.append("Review abnormal lab values with clinical context")
            recommendations.append("Consider repeat testing as clinically indicated")
        
        # Imaging-based recommendations
        if imaging_assessment.get("abnormal_findings"):
            recommendations.append("Review abnormal imaging findings")
            recommendations.append("Consider additional imaging or specialist consultation")
        
        # General recommendations
        recommendations.extend([
            "Clinical correlation recommended",
            "Patient education and counseling",
            "Follow-up as clinically indicated"
        ])
        
        return list(set(recommendations))  # Remove duplicates
    
    def _perform_risk_stratification(
        self,
        demographics: Dict[str, Any],
        lab_assessment: Dict[str, Any],
        imaging_assessment: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Perform risk stratification"""
        risk_factors = []
        risk_score = 0
        
        # Age risk
        age = demographics.get("age", 0)
        if age >= 65:
            risk_factors.append("Advanced age")
            risk_score += 2
        elif age >= 50:
            risk_factors.append("Middle age")
            risk_score += 1
        
        # Medical history risk
        medical_history = demographics.get("medical_history", [])
        if "diabetes" in medical_history:
            risk_factors.append("Diabetes")
            risk_score += 2
        if "hypertension" in medical_history:
            risk_factors.append("Hypertension")
            risk_score += 1
        if "heart_disease" in medical_history:
            risk_factors.append("Heart disease")
            risk_score += 3
        
        # Lab risk
        if lab_assessment.get("overall_assessment") == "critical":
            risk_factors.append("Critical lab values")
            risk_score += 3
        elif lab_assessment.get("overall_assessment") == "abnormal":
            risk_factors.append("Abnormal lab values")
            risk_score += 1
        
        # Imaging risk
        if imaging_assessment.get("overall_assessment") == "critical":
            risk_factors.append("Critical imaging findings")
            risk_score += 3
        elif imaging_assessment.get("overall_assessment") == "abnormal":
            risk_factors.append("Abnormal imaging findings")
            risk_score += 1
        
        # Determine risk level
        if risk_score >= 6:
            risk_level = "high"
        elif risk_score >= 3:
            risk_level = "moderate"
        else:
            risk_level = "low"
        
        return {
            "risk_factors": risk_factors,
            "risk_score": risk_score,
            "risk_level": risk_level,
            "risk_reduction_strategies": self._get_risk_reduction_strategies(risk_factors)
        }
    
    def _generate_treatment_plan(
        self,
        differential_diagnosis: Dict[str, Any],
        demographics: Dict[str, Any],
        medications: List[str]
    ) -> Dict[str, Any]:
        """Generate treatment plan"""
        if not differential_diagnosis.get("differential_diagnoses"):
            return {"status": "no_diagnosis", "message": "No diagnosis available for treatment planning"}
        
        # Get top diagnosis
        top_diagnosis = differential_diagnosis["differential_diagnoses"][0]
        
        # Create diagnosis object for treatment planning
        diagnosis = Diagnosis(
            icd10_code=top_diagnosis.get("icd10", "Z00.00"),
            diagnosis_name=top_diagnosis.get("diagnosis", "Unknown"),
            severity=SeverityLevel.MODERATE,  # Default severity
            confidence_score=top_diagnosis.get("score", 0.5)
        )
        
        # Generate treatment plan
        treatment_plan = self.diagnosis_engine.create_treatment_plan(
            diagnosis, demographics, medications
        )
        
        return treatment_plan
    
    def _generate_follow_up_plan(
        self,
        differential_diagnosis: Dict[str, Any],
        risk_assessment: Dict[str, Any],
        treatment_plan: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Generate follow-up plan"""
        follow_up_plan = {
            "immediate_follow_up": "2-4 weeks",
            "routine_follow_up": "3-6 months",
            "specialist_referral": "as needed",
            "monitoring_plan": [],
            "patient_education": [],
            "quality_metrics": []
        }
        
        # Adjust based on risk level
        risk_level = risk_assessment.get("risk_level", "low")
        if risk_level == "high":
            follow_up_plan["immediate_follow_up"] = "1-2 weeks"
            follow_up_plan["routine_follow_up"] = "1-3 months"
        elif risk_level == "moderate":
            follow_up_plan["immediate_follow_up"] = "2-4 weeks"
            follow_up_plan["routine_follow_up"] = "3-6 months"
        else:
            follow_up_plan["immediate_follow_up"] = "4-6 weeks"
            follow_up_plan["routine_follow_up"] = "6-12 months"
        
        # Add monitoring plan from treatment plan
        if treatment_plan.get("monitoring_plan"):
            follow_up_plan["monitoring_plan"] = treatment_plan["monitoring_plan"]
        
        # Add patient education
        if treatment_plan.get("patient_education"):
            follow_up_plan["patient_education"] = treatment_plan["patient_education"]
        
        return follow_up_plan
    
    def _calculate_quality_metrics(
        self,
        symptom_assessment: Dict[str, Any],
        lab_assessment: Dict[str, Any],
        imaging_assessment: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Calculate quality metrics"""
        metrics = {
            "assessment_completeness": 0.0,
            "critical_finding_detection": 0.0,
            "recommendation_quality": 0.0,
            "overall_quality_score": 0.0
        }
        
        # Assessment completeness
        total_assessments = 3  # symptoms, lab, imaging
        completed_assessments = 0
        
        if symptom_assessment and not symptom_assessment.get("error"):
            completed_assessments += 1
        if lab_assessment and not lab_assessment.get("error"):
            completed_assessments += 1
        if imaging_assessment and not imaging_assessment.get("error"):
            completed_assessments += 1
        
        metrics["assessment_completeness"] = completed_assessments / total_assessments
        
        # Critical finding detection
        critical_findings = 0
        if symptom_assessment.get("urgency_level") == "emergent":
            critical_findings += 1
        if lab_assessment.get("overall_assessment") == "critical":
            critical_findings += 1
        if imaging_assessment.get("overall_assessment") == "critical":
            critical_findings += 1
        
        metrics["critical_finding_detection"] = min(critical_findings / 3, 1.0)
        
        # Recommendation quality (simplified)
        metrics["recommendation_quality"] = 0.8  # Default good quality
        
        # Overall quality score
        metrics["overall_quality_score"] = (
            metrics["assessment_completeness"] * 0.4 +
            metrics["critical_finding_detection"] * 0.4 +
            metrics["recommendation_quality"] * 0.2
        )
        
        return metrics
    
    def _interpret_severity(self, severity_score: int) -> str:
        """Interpret severity score"""
        if severity_score >= 3:
            return "severe"
        elif severity_score >= 2:
            return "moderate"
        else:
            return "mild"
    
    def _identify_symptom_red_flags(self, symptoms: List[str]) -> List[str]:
        """Identify symptom red flags"""
        red_flags = []
        symptoms_lower = [symptom.lower() for symptom in symptoms]
        
        if any("chest pain" in symptom for symptom in symptoms_lower):
            red_flags.append("Chest pain - rule out cardiac causes")
        if any("shortness of breath" in symptom for symptom in symptoms_lower):
            red_flags.append("Dyspnea - assess for respiratory compromise")
        if any("severe headache" in symptom for symptom in symptoms_lower):
            red_flags.append("Severe headache - rule out intracranial pathology")
        if any("abdominal pain" in symptom for symptom in symptoms_lower):
            red_flags.append("Abdominal pain - rule out surgical emergency")
        
        return red_flags
    
    def _determine_urgency_level(self, symptoms: List[str], severity: int) -> str:
        """Determine urgency level"""
        symptoms_lower = [symptom.lower() for symptom in symptoms]
        
        # Emergent symptoms
        if any(emergent_word in " ".join(symptoms_lower) for emergent_word in ["chest pain", "severe headache", "difficulty breathing"]):
            return "emergent"
        
        # Urgent symptoms
        if severity >= 3 or any(urgent_word in " ".join(symptoms_lower) for urgent_word in ["severe", "intense", "unbearable"]):
            return "urgent"
        
        # Routine
        return "routine"
    
    def _calculate_lab_quality_score(self, analyzed_results: List[LabResult]) -> float:
        """Calculate lab quality score"""
        if not analyzed_results:
            return 0.0
        
        # Simple quality scoring based on result status
        total_score = 0
        for result in analyzed_results:
            if result.status == LabValueStatus.NORMAL:
                total_score += 1.0
            elif result.status in [LabValueStatus.LOW, LabValueStatus.HIGH]:
                total_score += 0.7
            else:  # Critical values
                total_score += 0.3
        
        return total_score / len(analyzed_results)
    
    def _generate_imaging_recommendations(self, critical_findings: List, abnormal_findings: List) -> List[str]:
        """Generate imaging recommendations"""
        recommendations = []
        
        if critical_findings:
            recommendations.append("IMMEDIATE: Critical imaging findings - notify physician immediately")
            recommendations.append("Consider emergency evaluation")
        
        if abnormal_findings:
            recommendations.append("Review abnormal imaging findings")
            recommendations.append("Consider specialist consultation")
        
        return recommendations
    
    def _get_risk_reduction_strategies(self, risk_factors: List[str]) -> List[str]:
        """Get risk reduction strategies"""
        strategies = []
        
        if "Advanced age" in risk_factors:
            strategies.append("Geriatric assessment and monitoring")
        if "Diabetes" in risk_factors:
            strategies.append("Tight glycemic control")
        if "Hypertension" in risk_factors:
            strategies.append("Blood pressure management")
        if "Heart disease" in risk_factors:
            strategies.append("Cardiovascular risk reduction")
        
        # General strategies
        strategies.extend([
            "Lifestyle modifications",
            "Medication adherence",
            "Regular monitoring",
            "Patient education"
        ])
        
        return strategies



