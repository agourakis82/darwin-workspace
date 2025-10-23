"""
Internal Medicine Plugin - Diagnosis Engine Service
Implements differential diagnosis and clinical decision support
"""

import logging
import re
from typing import List, Dict, Any, Optional, Union
from ..models.clinical_models import (
    ClinicalAssessmentRequest, Diagnosis, ClinicalDecisionSupport,
    SymptomAnalysis, SeverityLevel, ClinicalGuideline
)

logger = logging.getLogger(__name__)


class DiagnosisEngine:
    """Service for clinical diagnosis and decision support"""
    
    def __init__(self):
        # Common medical conditions with symptoms and ICD-10 codes
        self.medical_conditions = {
            "I10": {  # Essential hypertension
                "name": "Essential hypertension",
                "symptoms": ["high blood pressure", "headache", "dizziness", "fatigue"],
                "vital_signs": {"systolic_bp": ">140", "diastolic_bp": ">90"},
                "lab_findings": [],
                "differential": ["I15.0", "I15.1", "I15.2", "I15.8", "I15.9"]
            },
            "E11": {  # Type 2 diabetes mellitus
                "name": "Type 2 diabetes mellitus",
                "symptoms": ["polyuria", "polydipsia", "polyphagia", "weight loss", "fatigue"],
                "vital_signs": {},
                "lab_findings": ["elevated glucose", "elevated HbA1c"],
                "differential": ["E10", "E13", "E14", "R73.01"]
            },
            "J44.1": {  # COPD with acute exacerbation
                "name": "COPD with acute exacerbation",
                "symptoms": ["dyspnea", "cough", "sputum production", "wheezing"],
                "vital_signs": {"respiratory_rate": ">20", "oxygen_saturation": "<95"},
                "lab_findings": ["elevated WBC", "elevated CRP"],
                "differential": ["J44.0", "J44.9", "J45", "J96"]
            },
            "K21.9": {  # GERD
                "name": "Gastroesophageal reflux disease",
                "symptoms": ["heartburn", "regurgitation", "chest pain", "dysphagia"],
                "vital_signs": {},
                "lab_findings": [],
                "differential": ["K21.0", "K22.1", "I25.1", "R06.02"]
            },
            "M79.3": {  # Panniculitis, unspecified
                "name": "Panniculitis, unspecified",
                "symptoms": ["muscle pain", "joint pain", "fatigue", "fever"],
                "vital_signs": {"temperature": ">37.5"},
                "lab_findings": ["elevated ESR", "elevated CRP"],
                "differential": ["M79.1", "M79.2", "M79.9", "M25.5"]
            },
            "R50.9": {  # Fever, unspecified
                "name": "Fever, unspecified",
                "symptoms": ["fever", "chills", "malaise", "headache"],
                "vital_signs": {"temperature": ">38.0"},
                "lab_findings": ["elevated WBC"],
                "differential": ["A41.9", "J18.9", "N39.0", "K59.00"]
            },
            "I25.10": {  # Atherosclerotic heart disease
                "name": "Atherosclerotic heart disease",
                "symptoms": ["chest pain", "dyspnea", "fatigue", "palpitations"],
                "vital_signs": {"heart_rate": ">100"},
                "lab_findings": ["elevated troponin", "elevated CK-MB"],
                "differential": ["I25.9", "I21.9", "I20.9", "I50.9"]
            },
            "N18.6": {  # End stage renal disease
                "name": "End stage renal disease",
                "symptoms": ["fatigue", "nausea", "vomiting", "edema", "oliguria"],
                "vital_signs": {},
                "lab_findings": ["elevated creatinine", "elevated BUN", "low GFR"],
                "differential": ["N18.5", "N18.9", "N19", "I12.9"]
            }
        }
        
        # Symptom patterns for analysis
        self.symptom_patterns = {
            "cardiovascular": [
                "chest pain", "dyspnea", "palpitations", "syncope", "edema",
                "fatigue", "dizziness", "orthopnea", "paroxysmal nocturnal dyspnea"
            ],
            "respiratory": [
                "cough", "dyspnea", "wheezing", "sputum", "hemoptysis",
                "chest pain", "fever", "chills", "shortness of breath"
            ],
            "gastrointestinal": [
                "abdominal pain", "nausea", "vomiting", "diarrhea", "constipation",
                "heartburn", "dysphagia", "jaundice", "weight loss", "anorexia"
            ],
            "neurological": [
                "headache", "dizziness", "confusion", "seizures", "weakness",
                "numbness", "tingling", "memory problems", "speech problems"
            ],
            "endocrine": [
                "polyuria", "polydipsia", "polyphagia", "weight loss", "weight gain",
                "fatigue", "heat intolerance", "cold intolerance", "hair loss"
            ],
            "musculoskeletal": [
                "joint pain", "muscle pain", "stiffness", "swelling", "weakness",
                "back pain", "neck pain", "limb pain", "decreased range of motion"
            ]
        }
        
        # Clinical guidelines (simplified)
        self.clinical_guidelines = {
            "hypertension": ClinicalGuideline(
                guideline_id="HTN-2023",
                title="Hypertension Management Guidelines",
                condition="Essential Hypertension",
                recommendations=[
                    "Lifestyle modifications (diet, exercise, weight loss)",
                    "ACE inhibitors or ARBs as first-line therapy",
                    "Target BP <130/80 mmHg for most patients",
                    "Regular monitoring and follow-up"
                ],
                evidence_level="A",
                source="American Heart Association 2023"
            ),
            "diabetes": ClinicalGuideline(
                guideline_id="DM-2023",
                title="Type 2 Diabetes Management",
                condition="Type 2 Diabetes Mellitus",
                recommendations=[
                    "Metformin as first-line therapy",
                    "Target HbA1c <7% for most patients",
                    "Regular monitoring of complications",
                    "Lifestyle modifications and patient education"
                ],
                evidence_level="A",
                source="American Diabetes Association 2023"
            ),
            "copd": ClinicalGuideline(
                guideline_id="COPD-2023",
                title="COPD Management Guidelines",
                condition="Chronic Obstructive Pulmonary Disease",
                recommendations=[
                    "Smoking cessation counseling",
                    "Bronchodilators for symptom management",
                    "Pulmonary rehabilitation",
                    "Vaccination against influenza and pneumococcus"
                ],
                evidence_level="A",
                source="Global Initiative for COPD 2023"
            )
        }

    def suggest_diagnosis(self, request: ClinicalAssessmentRequest) -> ClinicalDecisionSupport:
        """Suggest clinical diagnosis based on symptoms and findings"""
        try:
            # Analyze symptoms
            symptom_analysis = self._analyze_symptoms(request.symptoms)
            
            # Score potential diagnoses
            diagnosis_scores = self._score_diagnoses(request, symptom_analysis)
            
            # Get primary diagnosis
            primary_diagnosis = self._get_primary_diagnosis(diagnosis_scores)
            
            # Get differential diagnoses
            differential_diagnoses = self._get_differential_diagnoses(diagnosis_scores, primary_diagnosis)
            
            # Generate recommendations
            recommendations = self._generate_recommendations(primary_diagnosis, request)
            
            # Check for red flags
            red_flags = self._check_red_flags(request)
            
            # Get relevant guidelines
            guidelines = self._get_relevant_guidelines(primary_diagnosis)
            
            return ClinicalDecisionSupport(
                primary_diagnosis=primary_diagnosis,
                differential_diagnoses=differential_diagnoses,
                recommended_tests=self._get_recommended_tests(primary_diagnosis, request),
                treatment_recommendations=recommendations,
                follow_up_plan=self._get_follow_up_plan(primary_diagnosis),
                red_flags=red_flags,
                guidelines=guidelines
            )
            
        except Exception as e:
            logger.error(f"Error suggesting diagnosis: {e}")
            raise

    def _analyze_symptoms(self, symptoms: List[str]) -> SymptomAnalysis:
        """Analyze symptoms for patterns and severity"""
        symptoms_lower = [symptom.lower() for symptom in symptoms]
        
        # Categorize symptoms by system
        primary_symptoms = []
        associated_symptoms = []
        symptom_severity = {}
        
        for symptom in symptoms_lower:
            # Determine if primary or associated based on specificity
            if any(keyword in symptom for keyword in ["pain", "fever", "shortness", "chest"]):
                primary_symptoms.append(symptom)
            else:
                associated_symptoms.append(symptom)
            
            # Estimate severity (simplified)
            if any(severe_word in symptom for severe_word in ["severe", "intense", "unbearable"]):
                symptom_severity[symptom] = "severe"
            elif any(moderate_word in symptom for moderate_word in ["moderate", "noticeable"]):
                symptom_severity[symptom] = "moderate"
            else:
                symptom_severity[symptom] = "mild"
        
        # Determine symptom pattern
        pattern = self._determine_symptom_pattern(symptoms_lower)
        
        return SymptomAnalysis(
            primary_symptoms=primary_symptoms,
            associated_symptoms=associated_symptoms,
            symptom_severity=symptom_severity,
            pattern=pattern
        )

    def _determine_symptom_pattern(self, symptoms: List[str]) -> str:
        """Determine the pattern of symptoms"""
        system_scores = {}
        
        for system, system_symptoms in self.symptom_patterns.items():
            score = sum(1 for symptom in symptoms if any(s in symptom for s in system_symptoms))
            system_scores[system] = score
        
        if system_scores:
            dominant_system = max(system_scores, key=system_scores.get)
            if system_scores[dominant_system] > 0:
                return f"{dominant_system} system involvement"
        
        return "multisystem or nonspecific"

    def _score_diagnoses(self, request: ClinicalAssessmentRequest, symptom_analysis: SymptomAnalysis) -> Dict[str, float]:
        """Score potential diagnoses based on symptoms and findings"""
        scores = {}
        symptoms_lower = [symptom.lower() for symptom in request.symptoms]
        
        for code, condition in self.medical_conditions.items():
            score = 0.0
            
            # Score based on symptom matches
            symptom_matches = sum(1 for symptom in condition["symptoms"] 
                                if any(s in " ".join(symptoms_lower) for s in symptom.split()))
            if condition["symptoms"]:
                score += (symptom_matches / len(condition["symptoms"])) * 0.6
            
            # Score based on vital signs
            if request.vital_signs and condition["vital_signs"]:
                vital_score = self._score_vital_signs(request.vital_signs, condition["vital_signs"])
                score += vital_score * 0.3
            
            # Score based on lab findings
            if request.lab_results and condition["lab_findings"]:
                lab_score = self._score_lab_findings(request.lab_results, condition["lab_findings"])
                score += lab_score * 0.1
            
            scores[code] = score
        
        return scores

    def _score_vital_signs(self, vital_signs, expected_vitals: Dict[str, str]) -> float:
        """Score vital signs against expected patterns"""
        score = 0.0
        matches = 0
        
        for vital, expected in expected_vitals.items():
            if hasattr(vital_signs, vital):
                value = getattr(vital_signs, vital)
                if value and self._check_vital_range(value, expected):
                    matches += 1
        
        if expected_vitals:
            score = matches / len(expected_vitals)
        
        return score

    def _check_vital_range(self, value: Union[int, float, str], expected: str) -> bool:
        """Check if vital sign value matches expected range"""
        # Validate value is numeric
        if not isinstance(value, (int, float)):
            try:
                value = float(value)
            except (ValueError, TypeError):
                return False
        
        if ">" in expected:
            threshold = float(expected.replace(">", ""))
            return value > threshold
        elif "<" in expected:
            threshold = float(expected.replace("<", ""))
            return value < threshold
        return False

    def _score_lab_findings(self, lab_results: List, expected_labs: List[str]) -> float:
        """Score lab findings against expected patterns"""
        if not lab_results or not expected_labs:
            return 0.0
        
        matches = 0
        for expected_lab in expected_labs:
            for lab_result in lab_results:
                if hasattr(lab_result, 'test_name') and expected_lab.lower() in lab_result.test_name.lower():
                    matches += 1
                    break
        
        return matches / len(expected_labs)

    def _get_primary_diagnosis(self, diagnosis_scores: Dict[str, float]) -> Diagnosis:
        """Get the primary diagnosis with highest score"""
        if not diagnosis_scores:
            return Diagnosis(
                icd10_code="Z03.9",
                diagnosis_name="No specific diagnosis",
                confidence=0.1,
                severity=SeverityLevel.MILD,
                differential_diagnoses=[],
                supporting_evidence=[],
                contraindications=[]
            )
        
        best_code = max(diagnosis_scores, key=diagnosis_scores.get)
        best_score = diagnosis_scores[best_code]
        
        if best_score < 0.3:
            return Diagnosis(
                icd10_code="Z03.9",
                diagnosis_name="No specific diagnosis",
                confidence=best_score,
                severity=SeverityLevel.MILD,
                differential_diagnoses=[],
                supporting_evidence=[],
                contraindications=[]
            )
        
        condition = self.medical_conditions[best_code]
        
        # Determine severity based on score and symptoms
        if best_score >= 0.8:
            severity = SeverityLevel.SEVERE
        elif best_score >= 0.6:
            severity = SeverityLevel.MODERATE
        else:
            severity = SeverityLevel.MILD
        
        return Diagnosis(
            icd10_code=best_code,
            diagnosis_name=condition["name"],
            confidence=best_score,
            severity=severity,
            differential_diagnoses=condition.get("differential", []),
            supporting_evidence=condition["symptoms"],
            contraindications=[]
        )

    def _get_differential_diagnoses(self, diagnosis_scores: Dict[str, float], primary: Diagnosis) -> List[Diagnosis]:
        """Get differential diagnoses"""
        differential = []
        
        # Get top 3 diagnoses excluding primary
        sorted_scores = sorted(diagnosis_scores.items(), key=lambda x: x[1], reverse=True)
        
        for code, score in sorted_scores[1:4]:  # Skip primary, get next 3
            if score > 0.2 and code != primary.icd10_code:
                condition = self.medical_conditions[code]
                differential.append(Diagnosis(
                    icd10_code=code,
                    diagnosis_name=condition["name"],
                    confidence=score,
                    severity=SeverityLevel.MILD if score < 0.5 else SeverityLevel.MODERATE,
                    differential_diagnoses=[],
                    supporting_evidence=condition["symptoms"],
                    contraindications=[]
                ))
        
        return differential

    def _generate_recommendations(self, diagnosis: Diagnosis, request: ClinicalAssessmentRequest) -> List[str]:
        """Generate treatment recommendations"""
        recommendations = []
        
        if "hypertension" in diagnosis.diagnosis_name.lower():
            recommendations.extend([
                "Lifestyle modifications (DASH diet, exercise, weight loss)",
                "Consider ACE inhibitor or ARB as first-line therapy",
                "Target BP <130/80 mmHg",
                "Regular BP monitoring"
            ])
        elif "diabetes" in diagnosis.diagnosis_name.lower():
            recommendations.extend([
                "Metformin as first-line therapy",
                "Target HbA1c <7%",
                "Regular glucose monitoring",
                "Lifestyle modifications and patient education"
            ])
        elif "copd" in diagnosis.diagnosis_name.lower():
            recommendations.extend([
                "Smoking cessation counseling",
                "Bronchodilators for symptom management",
                "Pulmonary rehabilitation",
                "Vaccination against influenza and pneumococcus"
            ])
        else:
            recommendations.extend([
                "Symptomatic treatment as indicated",
                "Regular follow-up",
                "Patient education",
                "Monitor for complications"
            ])
        
        # Add general recommendations based on severity
        if diagnosis.severity == SeverityLevel.SEVERE:
            recommendations.append("Consider immediate evaluation or hospitalization")
        elif diagnosis.severity == SeverityLevel.MODERATE:
            recommendations.append("Close monitoring and follow-up within 1-2 weeks")
        
        return recommendations

    def _get_recommended_tests(self, diagnosis: Diagnosis, request: ClinicalAssessmentRequest) -> List[str]:
        """Get recommended diagnostic tests"""
        tests = []
        
        if "hypertension" in diagnosis.diagnosis_name.lower():
            tests.extend(["Basic metabolic panel", "Lipid panel", "ECG", "Echocardiogram"])
        elif "diabetes" in diagnosis.diagnosis_name.lower():
            tests.extend(["HbA1c", "Fasting glucose", "Lipid panel", "Microalbuminuria"])
        elif "copd" in diagnosis.diagnosis_name.lower():
            tests.extend(["Chest X-ray", "Pulmonary function tests", "ABG", "CBC"])
        else:
            tests.extend(["Basic metabolic panel", "CBC", "Chest X-ray"])
        
        return tests

    def _get_follow_up_plan(self, diagnosis: Diagnosis) -> List[str]:
        """Get follow-up plan"""
        if diagnosis.severity == SeverityLevel.SEVERE:
            return ["Follow-up within 1 week", "Consider specialist referral", "Monitor symptoms closely"]
        elif diagnosis.severity == SeverityLevel.MODERATE:
            return ["Follow-up within 2-4 weeks", "Monitor symptoms", "Patient education"]
        else:
            return ["Follow-up in 4-6 weeks", "Monitor symptoms", "Lifestyle modifications"]

    def _check_red_flags(self, request: ClinicalAssessmentRequest) -> List[str]:
        """Check for clinical red flags"""
        red_flags = []
        
        # Check vital signs for red flags
        if request.vital_signs:
            # Validate types before comparison
            if request.vital_signs.systolic_bp and isinstance(request.vital_signs.systolic_bp, (int, float)) and request.vital_signs.systolic_bp > 180:
                red_flags.append("Severe hypertension - hypertensive crisis")
            if request.vital_signs.temperature and isinstance(request.vital_signs.temperature, (int, float)) and request.vital_signs.temperature > 39.0:
                red_flags.append("High fever - possible infection")
            if request.vital_signs.heart_rate and isinstance(request.vital_signs.heart_rate, (int, float)) and request.vital_signs.heart_rate > 120:
                red_flags.append("Tachycardia - possible cardiac issue")
            if request.vital_signs.oxygen_saturation and isinstance(request.vital_signs.oxygen_saturation, (int, float)) and request.vital_signs.oxygen_saturation < 90:
                red_flags.append("Hypoxemia - respiratory compromise")
        
        # Check symptoms for red flags
        symptoms_lower = [symptom.lower() for symptom in request.symptoms]
        if any("chest pain" in symptom for symptom in symptoms_lower):
            red_flags.append("Chest pain - rule out cardiac causes")
        if any("shortness of breath" in symptom for symptom in symptoms_lower):
            red_flags.append("Dyspnea - possible respiratory or cardiac issue")
        if any("severe" in symptom for symptom in symptoms_lower):
            red_flags.append("Severe symptoms - requires immediate evaluation")
        
        return red_flags

    def _get_relevant_guidelines(self, diagnosis: Diagnosis) -> List[ClinicalGuideline]:
        """Get relevant clinical guidelines"""
        guidelines = []
        
        if "hypertension" in diagnosis.diagnosis_name.lower():
            guidelines.append(self.clinical_guidelines["hypertension"])
        elif "diabetes" in diagnosis.diagnosis_name.lower():
            guidelines.append(self.clinical_guidelines["diabetes"])
        elif "copd" in diagnosis.diagnosis_name.lower():
            guidelines.append(self.clinical_guidelines["copd"])
        
        return guidelines

    def generate_differential_diagnosis(
        self,
        primary_symptoms: List[str],
        patient_demographics: Dict[str, Any],
        additional_findings: Dict[str, Any] = None
    ) -> Dict[str, Any]:
        """
        Generate comprehensive differential diagnosis list
        
        Args:
            primary_symptoms: List of primary symptoms
            patient_demographics: Patient age, gender, medical history
            additional_findings: Additional clinical findings
            
        Returns:
            Comprehensive differential diagnosis analysis
        """
        try:
            # Analyze symptom patterns
            symptom_analysis = self._analyze_symptoms(primary_symptoms)
            
            # Get age and gender-specific considerations
            age_gender_considerations = self._get_age_gender_considerations(
                patient_demographics, primary_symptoms
            )
            
            # Generate differential diagnoses
            differential_diagnoses = self._generate_comprehensive_differential(
                primary_symptoms, patient_demographics, additional_findings
            )
            
            # Rank by likelihood
            ranked_diagnoses = self._rank_diagnoses_by_likelihood(
                differential_diagnoses, patient_demographics
            )
            
            # Generate diagnostic workup
            diagnostic_workup = self._generate_diagnostic_workup(
                ranked_diagnoses, patient_demographics
            )
            
            return {
                "symptom_analysis": symptom_analysis,
                "age_gender_considerations": age_gender_considerations,
                "differential_diagnoses": ranked_diagnoses,
                "diagnostic_workup": diagnostic_workup,
                "red_flags": self._identify_red_flags(primary_symptoms, patient_demographics),
                "urgent_considerations": self._identify_urgent_considerations(primary_symptoms),
                "follow_up_recommendations": self._generate_follow_up_recommendations(ranked_diagnoses)
            }
            
        except Exception as e:
            logger.error(f"Error generating differential diagnosis: {e}")
            raise

    def _get_age_gender_considerations(self, demographics: Dict[str, Any], symptoms: List[str]) -> Dict[str, Any]:
        """Get age and gender-specific diagnostic considerations"""
        age = demographics.get("age", 0)
        gender = demographics.get("gender", "unknown")
        
        considerations = {
            "age_specific": [],
            "gender_specific": [],
            "risk_factors": []
        }
        
        # Age-specific considerations
        if age < 18:
            considerations["age_specific"].extend([
                "Pediatric differential diagnoses",
                "Growth and development considerations",
                "Immunization status review"
            ])
        elif age >= 65:
            considerations["age_specific"].extend([
                "Geriatric considerations",
                "Polypharmacy risks",
                "Atypical presentations",
                "Functional decline assessment"
            ])
        
        # Gender-specific considerations
        if gender.lower() == "female":
            considerations["gender_specific"].extend([
                "Pregnancy considerations",
                "Hormonal influences",
                "Autoimmune disease predisposition"
            ])
        elif gender.lower() == "male":
            considerations["gender_specific"].extend([
                "Prostate-related conditions",
                "Cardiovascular risk factors",
                "Substance use patterns"
            ])
        
        # Risk factors based on demographics
        medical_history = demographics.get("medical_history", [])
        family_history = demographics.get("family_history", [])
        
        if "diabetes" in medical_history:
            considerations["risk_factors"].append("Diabetes complications")
        if "hypertension" in medical_history:
            considerations["risk_factors"].append("Cardiovascular disease")
        if "cancer" in family_history:
            considerations["risk_factors"].append("Genetic predisposition")
        
        return considerations

    def _generate_comprehensive_differential(
        self,
        symptoms: List[str],
        demographics: Dict[str, Any],
        additional_findings: Dict[str, Any]
    ) -> List[Dict[str, Any]]:
        """Generate comprehensive differential diagnosis list"""
        differential = []
        symptoms_lower = [symptom.lower() for symptom in symptoms]
        
        # Cardiovascular differentials
        if any(cv_symptom in " ".join(symptoms_lower) for cv_symptom in ["chest pain", "dyspnea", "palpitations"]):
            differential.extend([
                {
                    "diagnosis": "Acute coronary syndrome",
                    "icd10": "I21.9",
                    "likelihood": "high" if "chest pain" in " ".join(symptoms_lower) else "moderate",
                    "key_symptoms": ["chest pain", "dyspnea", "diaphoresis"],
                    "diagnostic_tests": ["ECG", "Troponins", "Echocardiogram"]
                },
                {
                    "diagnosis": "Heart failure",
                    "icd10": "I50.9",
                    "likelihood": "moderate",
                    "key_symptoms": ["dyspnea", "edema", "fatigue"],
                    "diagnostic_tests": ["BNP", "Echocardiogram", "Chest X-ray"]
                }
            ])
        
        # Respiratory differentials
        if any(resp_symptom in " ".join(symptoms_lower) for resp_symptom in ["cough", "dyspnea", "wheezing"]):
            differential.extend([
                {
                    "diagnosis": "Pneumonia",
                    "icd10": "J18.9",
                    "likelihood": "high" if "fever" in " ".join(symptoms_lower) else "moderate",
                    "key_symptoms": ["cough", "fever", "dyspnea"],
                    "diagnostic_tests": ["Chest X-ray", "CBC", "Blood cultures"]
                },
                {
                    "diagnosis": "COPD exacerbation",
                    "icd10": "J44.1",
                    "likelihood": "moderate",
                    "key_symptoms": ["dyspnea", "cough", "sputum"],
                    "diagnostic_tests": ["Chest X-ray", "ABG", "Pulmonary function tests"]
                }
            ])
        
        # Gastrointestinal differentials
        if any(gi_symptom in " ".join(symptoms_lower) for gi_symptom in ["abdominal pain", "nausea", "vomiting"]):
            differential.extend([
                {
                    "diagnosis": "Acute appendicitis",
                    "icd10": "K35.9",
                    "likelihood": "moderate",
                    "key_symptoms": ["abdominal pain", "nausea", "fever"],
                    "diagnostic_tests": ["CBC", "CT abdomen", "Ultrasound"]
                },
                {
                    "diagnosis": "Gastroenteritis",
                    "icd10": "K59.1",
                    "likelihood": "high" if "diarrhea" in " ".join(symptoms_lower) else "moderate",
                    "key_symptoms": ["nausea", "vomiting", "diarrhea"],
                    "diagnostic_tests": ["Stool studies", "CBC", "Electrolytes"]
                }
            ])
        
        # Neurological differentials
        if any(neuro_symptom in " ".join(symptoms_lower) for neuro_symptom in ["headache", "dizziness", "confusion"]):
            differential.extend([
                {
                    "diagnosis": "Migraine",
                    "icd10": "G43.9",
                    "likelihood": "moderate",
                    "key_symptoms": ["headache", "nausea", "photophobia"],
                    "diagnostic_tests": ["Neurological exam", "CT head if red flags"]
                },
                {
                    "diagnosis": "Stroke",
                    "icd10": "I64",
                    "likelihood": "high" if "weakness" in " ".join(symptoms_lower) else "moderate",
                    "key_symptoms": ["weakness", "speech problems", "facial droop"],
                    "diagnostic_tests": ["CT head", "MRI", "Neurological exam"]
                }
            ])
        
        return differential

    def _rank_diagnoses_by_likelihood(
        self,
        differential_diagnoses: List[Dict[str, Any]],
        demographics: Dict[str, Any]
    ) -> List[Dict[str, Any]]:
        """Rank differential diagnoses by likelihood"""
        # Add scoring based on demographics and symptoms
        for diagnosis in differential_diagnoses:
            score = 0.5  # Base score
            
            # Adjust based on likelihood
            if diagnosis["likelihood"] == "high":
                score += 0.3
            elif diagnosis["likelihood"] == "moderate":
                score += 0.1
            
            # Adjust based on age
            age = demographics.get("age", 0)
            if age > 65 and "stroke" in diagnosis["diagnosis"].lower():
                score += 0.2
            elif age < 40 and "migraine" in diagnosis["diagnosis"].lower():
                score += 0.2
            
            # Adjust based on medical history
            medical_history = demographics.get("medical_history", [])
            if "diabetes" in medical_history and "heart failure" in diagnosis["diagnosis"].lower():
                score += 0.2
            
            diagnosis["score"] = min(score, 1.0)  # Cap at 1.0
        
        # Sort by score
        return sorted(differential_diagnoses, key=lambda x: x["score"], reverse=True)

    def _generate_diagnostic_workup(
        self,
        ranked_diagnoses: List[Dict[str, Any]],
        demographics: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Generate diagnostic workup plan"""
        workup = {
            "immediate_tests": [],
            "routine_tests": [],
            "specialized_tests": [],
            "imaging_studies": [],
            "consultations": []
        }
        
        # Collect all diagnostic tests from top diagnoses
        for diagnosis in ranked_diagnoses[:3]:  # Top 3 diagnoses
            tests = diagnosis.get("diagnostic_tests", [])
            for test in tests:
                if test in ["ECG", "Chest X-ray", "CBC", "Basic metabolic panel"]:
                    if test not in workup["immediate_tests"]:
                        workup["immediate_tests"].append(test)
                elif test in ["CT", "MRI", "Ultrasound", "Echocardiogram"]:
                    if test not in workup["imaging_studies"]:
                        workup["imaging_studies"].append(test)
                else:
                    if test not in workup["routine_tests"]:
                        workup["routine_tests"].append(test)
        
        # Add consultations based on diagnoses
        for diagnosis in ranked_diagnoses[:2]:  # Top 2 diagnoses
            diagnosis_name = diagnosis["diagnosis"].lower()
            if "cardiac" in diagnosis_name or "heart" in diagnosis_name:
                if "Cardiology" not in workup["consultations"]:
                    workup["consultations"].append("Cardiology")
            elif "stroke" in diagnosis_name or "neurological" in diagnosis_name:
                if "Neurology" not in workup["consultations"]:
                    workup["consultations"].append("Neurology")
            elif "pneumonia" in diagnosis_name or "copd" in diagnosis_name:
                if "Pulmonology" not in workup["consultations"]:
                    workup["consultations"].append("Pulmonology")
        
        return workup

    def _identify_red_flags(self, symptoms: List[str], demographics: Dict[str, Any]) -> List[str]:
        """Identify clinical red flags"""
        red_flags = []
        symptoms_lower = [symptom.lower() for symptom in symptoms]
        
        # Symptom-based red flags
        if any("severe chest pain" in symptom for symptom in symptoms_lower):
            red_flags.append("Severe chest pain - rule out MI")
        if any("sudden severe headache" in symptom for symptom in symptoms_lower):
            red_flags.append("Thunderclap headache - rule out SAH")
        if any("severe abdominal pain" in symptom for symptom in symptoms_lower):
            red_flags.append("Severe abdominal pain - rule out surgical emergency")
        if any("shortness of breath" in symptom for symptom in symptoms_lower):
            red_flags.append("Dyspnea - assess for respiratory compromise")
        
        # Age-based red flags
        age = demographics.get("age", 0)
        if age > 65 and any("confusion" in symptom for symptom in symptoms_lower):
            red_flags.append("Altered mental status in elderly - rule out delirium")
        
        # Medical history red flags
        medical_history = demographics.get("medical_history", [])
        if "diabetes" in medical_history and any("chest pain" in symptom for symptom in symptoms_lower):
            red_flags.append("Chest pain in diabetic - high risk for silent MI")
        
        return red_flags

    def _identify_urgent_considerations(self, symptoms: List[str]) -> List[str]:
        """Identify urgent clinical considerations"""
        urgent_considerations = []
        symptoms_lower = [symptom.lower() for symptom in symptoms]
        
        if any("chest pain" in symptom for symptom in symptoms_lower):
            urgent_considerations.append("Acute coronary syndrome")
        if any("stroke" in symptom or "weakness" in symptom for symptom in symptoms_lower):
            urgent_considerations.append("Acute stroke")
        if any("severe headache" in symptom for symptom in symptoms_lower):
            urgent_considerations.append("Subarachnoid hemorrhage")
        if any("severe abdominal pain" in symptom for symptom in symptoms_lower):
            urgent_considerations.append("Surgical abdomen")
        if any("difficulty breathing" in symptom for symptom in symptoms_lower):
            urgent_considerations.append("Respiratory failure")
        
        return urgent_considerations

    def _generate_follow_up_recommendations(self, ranked_diagnoses: List[Dict[str, Any]]) -> List[str]:
        """Generate follow-up recommendations"""
        recommendations = []
        
        # Based on top diagnosis
        if ranked_diagnoses:
            top_diagnosis = ranked_diagnoses[0]["diagnosis"].lower()
            
            if "acute" in top_diagnosis or "emergency" in top_diagnosis:
                recommendations.extend([
                    "Immediate evaluation required",
                    "Consider emergency department",
                    "Close monitoring of vital signs"
                ])
            elif "chronic" in top_diagnosis:
                recommendations.extend([
                    "Follow-up in 1-2 weeks",
                    "Specialist referral if needed",
                    "Patient education and counseling"
                ])
            else:
                recommendations.extend([
                    "Follow-up in 1-2 weeks",
                    "Monitor symptoms",
                    "Return if symptoms worsen"
                ])
        
        return recommendations

    def create_treatment_plan(
        self,
        diagnosis: Diagnosis,
        patient_profile: Dict[str, Any],
        comorbidities: List[str] = None
    ) -> Dict[str, Any]:
        """
        Create comprehensive treatment plan
        
        Args:
            diagnosis: Primary diagnosis
            patient_profile: Patient demographics and history
            comorbidities: List of comorbid conditions
            
        Returns:
            Comprehensive treatment plan
        """
        try:
            treatment_plan = {
                "primary_diagnosis": {
                    "icd10_code": diagnosis.icd10_code,
                    "diagnosis_name": diagnosis.diagnosis_name,
                    "severity": diagnosis.severity.value
                },
                "treatment_goals": self._define_treatment_goals(diagnosis, patient_profile),
                "pharmacological_treatment": self._recommend_medications(diagnosis, patient_profile, comorbidities),
                "non_pharmacological_treatment": self._recommend_non_pharmacological_treatment(diagnosis, patient_profile),
                "lifestyle_modifications": self._recommend_lifestyle_modifications(diagnosis, patient_profile),
                "monitoring_plan": self._create_monitoring_plan(diagnosis, patient_profile),
                "follow_up_schedule": self._create_follow_up_schedule(diagnosis, patient_profile),
                "patient_education": self._create_patient_education_plan(diagnosis, patient_profile),
                "comorbidity_management": self._manage_comorbidities(comorbidities or [], patient_profile),
                "risk_stratification": self._assess_risk_stratification(diagnosis, patient_profile),
                "quality_metrics": self._define_quality_metrics(diagnosis)
            }
            
            return treatment_plan
            
        except Exception as e:
            logger.error(f"Error creating treatment plan: {e}")
            raise

    def _define_treatment_goals(self, diagnosis: Diagnosis, patient_profile: Dict[str, Any]) -> List[str]:
        """Define treatment goals based on diagnosis"""
        goals = []
        
        if "hypertension" in diagnosis.diagnosis_name.lower():
            goals.extend([
                "Achieve target blood pressure <130/80 mmHg",
                "Reduce cardiovascular risk",
                "Prevent end-organ damage",
                "Improve quality of life"
            ])
        elif "diabetes" in diagnosis.diagnosis_name.lower():
            goals.extend([
                "Achieve HbA1c <7%",
                "Prevent microvascular complications",
                "Prevent macrovascular complications",
                "Maintain quality of life"
            ])
        elif "copd" in diagnosis.diagnosis_name.lower():
            goals.extend([
                "Improve symptoms and quality of life",
                "Reduce exacerbation frequency",
                "Improve exercise tolerance",
                "Prevent disease progression"
            ])
        else:
            goals.extend([
                "Symptom relief",
                "Disease management",
                "Prevent complications",
                "Improve functional status"
            ])
        
        return goals

    def _recommend_medications(
        self,
        diagnosis: Diagnosis,
        patient_profile: Dict[str, Any],
        comorbidities: List[str]
    ) -> Dict[str, Any]:
        """Recommend pharmacological treatment"""
        # Handle None comorbidities
        if comorbidities is None:
            comorbidities = []
        
        medications = {
            "first_line": [],
            "second_line": [],
            "adjunctive": [],
            "contraindications": [],
            "monitoring_requirements": []
        }
        
        if "hypertension" in diagnosis.diagnosis_name.lower():
            medications["first_line"] = ["ACE inhibitor or ARB"]
            medications["second_line"] = ["Thiazide diuretic", "Calcium channel blocker"]
            medications["monitoring_requirements"] = ["Blood pressure", "Kidney function", "Electrolytes"]
            
            # Consider comorbidities
            if "diabetes" in comorbidities:
                medications["first_line"] = ["ACE inhibitor or ARB (preferred in diabetes)"]
            if "heart failure" in comorbidities:
                medications["first_line"] = ["ACE inhibitor or ARB + Beta-blocker"]
        
        elif "diabetes" in diagnosis.diagnosis_name.lower():
            medications["first_line"] = ["Metformin"]
            medications["second_line"] = ["SGLT2 inhibitor", "GLP-1 receptor agonist"]
            medications["monitoring_requirements"] = ["Blood glucose", "HbA1c", "Kidney function"]
        
        elif "copd" in diagnosis.diagnosis_name.lower():
            medications["first_line"] = ["Short-acting bronchodilator"]
            medications["second_line"] = ["Long-acting bronchodilator", "Inhaled corticosteroid"]
            medications["monitoring_requirements"] = ["Pulmonary function", "Symptoms", "Exacerbations"]
        
        return medications

    def _recommend_non_pharmacological_treatment(
        self,
        diagnosis: Diagnosis,
        patient_profile: Dict[str, Any]
    ) -> List[str]:
        """Recommend non-pharmacological treatments"""
        treatments = []
        
        if "hypertension" in diagnosis.diagnosis_name.lower():
            treatments.extend([
                "DASH diet",
                "Regular aerobic exercise",
                "Weight reduction if overweight",
                "Sodium restriction",
                "Stress management"
            ])
        elif "diabetes" in diagnosis.diagnosis_name.lower():
            treatments.extend([
                "Medical nutrition therapy",
                "Regular physical activity",
                "Weight management",
                "Diabetes self-management education",
                "Blood glucose monitoring"
            ])
        elif "copd" in diagnosis.diagnosis_name.lower():
            treatments.extend([
                "Smoking cessation",
                "Pulmonary rehabilitation",
                "Oxygen therapy if indicated",
                "Vaccination (influenza, pneumococcal)",
                "Breathing exercises"
            ])
        
        return treatments

    def _recommend_lifestyle_modifications(
        self,
        diagnosis: Diagnosis,
        patient_profile: Dict[str, Any]
    ) -> List[str]:
        """Recommend lifestyle modifications"""
        modifications = []
        
        # General lifestyle modifications
        modifications.extend([
            "Regular physical activity",
            "Healthy diet",
            "Adequate sleep",
            "Stress management",
            "Avoid smoking and excessive alcohol"
        ])
        
        # Diagnosis-specific modifications
        if "hypertension" in diagnosis.diagnosis_name.lower():
            modifications.extend([
                "DASH diet",
                "Sodium restriction (<2.3g/day)",
                "Weight reduction if BMI >25",
                "Moderate alcohol consumption"
            ])
        elif "diabetes" in diagnosis.diagnosis_name.lower():
            modifications.extend([
                "Carbohydrate counting",
                "Regular meal timing",
                "Foot care",
                "Regular eye exams"
            ])
        
        return modifications

    def _create_monitoring_plan(
        self,
        diagnosis: Diagnosis,
        patient_profile: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Create monitoring plan"""
        monitoring = {
            "vital_signs": [],
            "laboratory_tests": [],
            "imaging_studies": [],
            "specialized_tests": [],
            "frequency": "as needed"
        }
        
        if "hypertension" in diagnosis.diagnosis_name.lower():
            monitoring["vital_signs"] = ["Blood pressure"]
            monitoring["laboratory_tests"] = ["Basic metabolic panel", "Lipid panel"]
            monitoring["imaging_studies"] = ["Echocardiogram (if indicated)"]
            monitoring["frequency"] = "Every 3-6 months"
        
        elif "diabetes" in diagnosis.diagnosis_name.lower():
            monitoring["vital_signs"] = ["Blood pressure", "Weight"]
            monitoring["laboratory_tests"] = ["HbA1c", "Fasting glucose", "Lipid panel", "Microalbuminuria"]
            monitoring["specialized_tests"] = ["Dilated eye exam", "Foot exam"]
            monitoring["frequency"] = "Every 3 months"
        
        elif "copd" in diagnosis.diagnosis_name.lower():
            monitoring["vital_signs"] = ["Oxygen saturation", "Respiratory rate"]
            monitoring["laboratory_tests"] = ["CBC", "ABG (if indicated)"]
            monitoring["specialized_tests"] = ["Pulmonary function tests"]
            monitoring["frequency"] = "Every 6-12 months"
        
        return monitoring

    def _create_follow_up_schedule(
        self,
        diagnosis: Diagnosis,
        patient_profile: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Create follow-up schedule"""
        schedule = {
            "initial_follow_up": "2-4 weeks",
            "routine_follow_up": "3-6 months",
            "specialist_referral": "as needed",
            "emergency_instructions": "Return if symptoms worsen"
        }
        
        if diagnosis.severity == SeverityLevel.SEVERE:
            schedule["initial_follow_up"] = "1-2 weeks"
            schedule["routine_follow_up"] = "1-3 months"
        elif diagnosis.severity == SeverityLevel.MODERATE:
            schedule["initial_follow_up"] = "2-4 weeks"
            schedule["routine_follow_up"] = "3-6 months"
        else:
            schedule["initial_follow_up"] = "4-6 weeks"
            schedule["routine_follow_up"] = "6-12 months"
        
        return schedule

    def _create_patient_education_plan(
        self,
        diagnosis: Diagnosis,
        patient_profile: Dict[str, Any]
    ) -> List[str]:
        """Create patient education plan"""
        education = []
        
        if "hypertension" in diagnosis.diagnosis_name.lower():
            education.extend([
                "Understanding hypertension and its complications",
                "Importance of medication adherence",
                "Blood pressure monitoring at home",
                "Lifestyle modifications",
                "When to seek medical attention"
            ])
        elif "diabetes" in diagnosis.diagnosis_name.lower():
            education.extend([
                "Understanding diabetes and its complications",
                "Blood glucose monitoring",
                "Medication management",
                "Diet and nutrition",
                "Foot care and eye care",
                "Hypoglycemia recognition and treatment"
            ])
        elif "copd" in diagnosis.diagnosis_name.lower():
            education.extend([
                "Understanding COPD and its progression",
                "Proper inhaler technique",
                "Recognizing exacerbations",
                "Breathing exercises",
                "Smoking cessation resources"
            ])
        
        return education

    def _manage_comorbidities(self, comorbidities: List[str], patient_profile: Dict[str, Any]) -> Dict[str, Any]:
        """Manage comorbid conditions"""
        comorbidity_management = {
            "identified_comorbidities": comorbidities,
            "management_plan": [],
            "drug_interactions": [],
            "monitoring_requirements": []
        }
        
        for comorbidity in comorbidities:
            if comorbidity == "diabetes":
                comorbidity_management["management_plan"].append("Optimize glycemic control")
                comorbidity_management["monitoring_requirements"].append("HbA1c every 3 months")
            elif comorbidity == "hypertension":
                comorbidity_management["management_plan"].append("Blood pressure control")
                comorbidity_management["monitoring_requirements"].append("BP monitoring")
            elif comorbidity == "heart_failure":
                comorbidity_management["management_plan"].append("Heart failure management")
                comorbidity_management["monitoring_requirements"].append("Echocardiogram")
        
        return comorbidity_management

    def _assess_risk_stratification(
        self,
        diagnosis: Diagnosis,
        patient_profile: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Assess risk stratification"""
        risk_assessment = {
            "overall_risk": "moderate",
            "risk_factors": [],
            "protective_factors": [],
            "risk_reduction_strategies": []
        }
        
        # Assess risk factors
        age = patient_profile.get("age", 0)
        if age > 65:
            risk_assessment["risk_factors"].append("Advanced age")
        
        medical_history = patient_profile.get("medical_history", [])
        if "diabetes" in medical_history:
            risk_assessment["risk_factors"].append("Diabetes")
        if "hypertension" in medical_history:
            risk_assessment["risk_factors"].append("Hypertension")
        
        # Determine overall risk
        if len(risk_assessment["risk_factors"]) >= 3:
            risk_assessment["overall_risk"] = "high"
        elif len(risk_assessment["risk_factors"]) >= 2:
            risk_assessment["overall_risk"] = "moderate"
        else:
            risk_assessment["overall_risk"] = "low"
        
        # Risk reduction strategies
        risk_assessment["risk_reduction_strategies"] = [
            "Lifestyle modifications",
            "Medication adherence",
            "Regular monitoring",
            "Patient education"
        ]
        
        return risk_assessment

    def _define_quality_metrics(self, diagnosis: Diagnosis) -> List[str]:
        """Define quality metrics for treatment"""
        metrics = []
        
        if "hypertension" in diagnosis.diagnosis_name.lower():
            metrics.extend([
                "Blood pressure control rate",
                "Medication adherence",
                "Lifestyle modification compliance",
                "Complication prevention"
            ])
        elif "diabetes" in diagnosis.diagnosis_name.lower():
            metrics.extend([
                "HbA1c control rate",
                "Blood glucose monitoring",
                "Complication screening",
                "Patient education completion"
            ])
        elif "copd" in diagnosis.diagnosis_name.lower():
            metrics.extend([
                "Symptom control",
                "Exacerbation prevention",
                "Medication adherence",
                "Pulmonary function maintenance"
            ])
        
        return metrics
