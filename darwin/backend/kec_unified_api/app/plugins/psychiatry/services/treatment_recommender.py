"""
Psychiatry Plugin - Treatment Recommendation Service
Evidence-based treatment recommendations using clinical guidelines
"""

import logging
from typing import List, Dict, Any, Optional, Tuple
from datetime import datetime
from enum import Enum

logger = logging.getLogger(__name__)


class TreatmentModality(Enum):
    """Treatment modalities"""
    PSYCHOTHERAPY = "psychotherapy"
    MEDICATION = "medication"
    COMBINED = "combined"
    LIFESTYLE = "lifestyle"
    CRISIS_INTERVENTION = "crisis_intervention"


class TreatmentIntensity(Enum):
    """Treatment intensity levels"""
    MINIMAL = "minimal"
    LOW = "low"
    MODERATE = "moderate"
    HIGH = "high"
    INTENSIVE = "intensive"


class TreatmentRecommender:
    """Service for evidence-based treatment recommendations"""
    
    def __init__(self):
        # Evidence-based treatment guidelines
        self.treatment_guidelines = {
            "depression": {
                "mild": {
                    "first_line": [TreatmentModality.PSYCHOTHERAPY, TreatmentModality.LIFESTYLE],
                    "second_line": [TreatmentModality.MEDICATION],
                    "intensity": TreatmentIntensity.LOW,
                    "duration": "8-12 weeks"
                },
                "moderate": {
                    "first_line": [TreatmentModality.COMBINED],
                    "second_line": [TreatmentModality.PSYCHOTHERAPY, TreatmentModality.MEDICATION],
                    "intensity": TreatmentIntensity.MODERATE,
                    "duration": "12-16 weeks"
                },
                "severe": {
                    "first_line": [TreatmentModality.COMBINED],
                    "second_line": [TreatmentModality.MEDICATION],
                    "intensity": TreatmentIntensity.HIGH,
                    "duration": "16-24 weeks"
                }
            },
            "anxiety": {
                "mild": {
                    "first_line": [TreatmentModality.PSYCHOTHERAPY, TreatmentModality.LIFESTYLE],
                    "second_line": [TreatmentModality.MEDICATION],
                    "intensity": TreatmentIntensity.LOW,
                    "duration": "8-12 weeks"
                },
                "moderate": {
                    "first_line": [TreatmentModality.PSYCHOTHERAPY, TreatmentModality.MEDICATION],
                    "second_line": [TreatmentModality.COMBINED],
                    "intensity": TreatmentIntensity.MODERATE,
                    "duration": "12-16 weeks"
                },
                "severe": {
                    "first_line": [TreatmentModality.COMBINED],
                    "second_line": [TreatmentModality.MEDICATION],
                    "intensity": TreatmentIntensity.HIGH,
                    "duration": "16-24 weeks"
                }
            },
            "bipolar": {
                "mild": {
                    "first_line": [TreatmentModality.MEDICATION],
                    "second_line": [TreatmentModality.PSYCHOTHERAPY],
                    "intensity": TreatmentIntensity.MODERATE,
                    "duration": "ongoing"
                },
                "moderate": {
                    "first_line": [TreatmentModality.MEDICATION],
                    "second_line": [TreatmentModality.COMBINED],
                    "intensity": TreatmentIntensity.HIGH,
                    "duration": "ongoing"
                },
                "severe": {
                    "first_line": [TreatmentModality.MEDICATION],
                    "second_line": [TreatmentModality.CRISIS_INTERVENTION],
                    "intensity": TreatmentIntensity.INTENSIVE,
                    "duration": "ongoing"
                }
            },
            "schizophrenia": {
                "mild": {
                    "first_line": [TreatmentModality.MEDICATION],
                    "second_line": [TreatmentModality.PSYCHOTHERAPY],
                    "intensity": TreatmentIntensity.MODERATE,
                    "duration": "ongoing"
                },
                "moderate": {
                    "first_line": [TreatmentModality.MEDICATION],
                    "second_line": [TreatmentModality.COMBINED],
                    "intensity": TreatmentIntensity.HIGH,
                    "duration": "ongoing"
                },
                "severe": {
                    "first_line": [TreatmentModality.MEDICATION],
                    "second_line": [TreatmentModality.CRISIS_INTERVENTION],
                    "intensity": TreatmentIntensity.INTENSIVE,
                    "duration": "ongoing"
                }
            }
        }
        
        # Specific treatment options
        self.treatment_options = {
            TreatmentModality.PSYCHOTHERAPY: {
                "depression": [
                    "Cognitive Behavioral Therapy (CBT)",
                    "Interpersonal Therapy (IPT)",
                    "Behavioral Activation",
                    "Mindfulness-Based Cognitive Therapy (MBCT)"
                ],
                "anxiety": [
                    "Cognitive Behavioral Therapy (CBT)",
                    "Exposure Therapy",
                    "Acceptance and Commitment Therapy (ACT)",
                    "Mindfulness-Based Stress Reduction (MBSR)"
                ],
                "bipolar": [
                    "Cognitive Behavioral Therapy (CBT)",
                    "Family-Focused Therapy",
                    "Interpersonal and Social Rhythm Therapy",
                    "Psychoeducation"
                ],
                "schizophrenia": [
                    "Cognitive Behavioral Therapy for Psychosis (CBTp)",
                    "Family Therapy",
                    "Social Skills Training",
                    "Cognitive Remediation"
                ]
            },
            TreatmentModality.MEDICATION: {
                "depression": [
                    "Selective Serotonin Reuptake Inhibitors (SSRIs)",
                    "Serotonin-Norepinephrine Reuptake Inhibitors (SNRIs)",
                    "Atypical Antidepressants",
                    "Tricyclic Antidepressants (TCAs)"
                ],
                "anxiety": [
                    "Selective Serotonin Reuptake Inhibitors (SSRIs)",
                    "Serotonin-Norepinephrine Reuptake Inhibitors (SNRIs)",
                    "Benzodiazepines (short-term)",
                    "Buspirone"
                ],
                "bipolar": [
                    "Mood Stabilizers (Lithium, Valproate)",
                    "Atypical Antipsychotics",
                    "Anticonvulsants",
                    "Combination Therapy"
                ],
                "schizophrenia": [
                    "Atypical Antipsychotics",
                    "Typical Antipsychotics",
                    "Long-acting Injectable Antipsychotics",
                    "Clozapine (treatment-resistant)"
                ]
            },
            TreatmentModality.LIFESTYLE: {
                "depression": [
                    "Regular Exercise",
                    "Sleep Hygiene",
                    "Healthy Diet",
                    "Social Support",
                    "Stress Management"
                ],
                "anxiety": [
                    "Relaxation Techniques",
                    "Breathing Exercises",
                    "Regular Exercise",
                    "Sleep Hygiene",
                    "Caffeine Reduction"
                ],
                "bipolar": [
                    "Regular Sleep Schedule",
                    "Stress Management",
                    "Substance Avoidance",
                    "Regular Exercise",
                    "Mood Monitoring"
                ],
                "schizophrenia": [
                    "Regular Sleep Schedule",
                    "Substance Avoidance",
                    "Social Support",
                    "Stress Management",
                    "Routine Structure"
                ]
            }
        }
        
        # Drug-drug interaction database (simplified)
        self.drug_interactions = {
            "SSRIs": {
                "contraindicated": ["MAOIs", "Tricyclics"],
                "caution": ["Warfarin", "Aspirin", "NSAIDs"],
                "monitoring": ["Serotonin syndrome", "Bleeding risk"]
            },
            "Lithium": {
                "contraindicated": ["Diuretics", "ACE inhibitors"],
                "caution": ["NSAIDs", "Caffeine"],
                "monitoring": ["Lithium levels", "Kidney function", "Thyroid function"]
            },
            "Benzodiazepines": {
                "contraindicated": ["Alcohol", "Opioids"],
                "caution": ["Other CNS depressants"],
                "monitoring": ["Sedation", "Dependence", "Withdrawal"]
            }
        }

    def recommend_treatment(
        self,
        diagnosis: str,
        severity: str,
        patient_profile: Dict[str, Any],
        current_medications: List[str] = None
    ) -> Dict[str, Any]:
        """
        Generate evidence-based treatment recommendations
        
        Args:
            diagnosis: Primary diagnosis (depression, anxiety, bipolar, schizophrenia)
            severity: Severity level (mild, moderate, severe)
            patient_profile: Patient demographics and history
            current_medications: List of current medications
            
        Returns:
            Comprehensive treatment recommendations
        """
        try:
            # Get base treatment guidelines
            guidelines = self.treatment_guidelines.get(diagnosis, {}).get(severity, {})
            
            if not guidelines:
                return {"error": f"No guidelines found for {diagnosis} - {severity}"}
            
            # Generate recommendations
            recommendations = {
                "diagnosis": diagnosis,
                "severity": severity,
                "patient_profile": patient_profile,
                "treatment_plan": self._generate_treatment_plan(guidelines, diagnosis, patient_profile),
                "medication_recommendations": self._recommend_medications(diagnosis, severity, patient_profile, current_medications),
                "psychotherapy_recommendations": self._recommend_psychotherapy(diagnosis, severity, patient_profile),
                "lifestyle_recommendations": self._recommend_lifestyle_interventions(diagnosis, severity, patient_profile),
                "monitoring_plan": self._create_monitoring_plan(diagnosis, severity),
                "follow_up_schedule": self._create_follow_up_schedule(severity),
                "risk_assessment": self._assess_treatment_risks(diagnosis, severity, patient_profile, current_medications),
                "evidence_base": self._get_evidence_base(diagnosis, severity)
            }
            
            return recommendations
            
        except Exception as e:
            logger.error(f"Error generating treatment recommendations: {e}")
            raise

    def _generate_treatment_plan(self, guidelines: Dict[str, Any], diagnosis: str, patient_profile: Dict[str, Any]) -> Dict[str, Any]:
        """Generate comprehensive treatment plan"""
        return {
            "primary_modality": guidelines.get("first_line", [])[0].value if guidelines.get("first_line") else "psychotherapy",
            "secondary_modality": guidelines.get("second_line", [])[0].value if guidelines.get("second_line") else None,
            "intensity": guidelines.get("intensity", TreatmentIntensity.MODERATE).value,
            "duration": guidelines.get("duration", "12 weeks"),
            "goals": self._define_treatment_goals(diagnosis, patient_profile),
            "success_metrics": self._define_success_metrics(diagnosis),
            "adjustment_criteria": self._define_adjustment_criteria(diagnosis)
        }

    def _recommend_medications(self, diagnosis: str, severity: str, patient_profile: Dict[str, Any], current_medications: List[str]) -> Dict[str, Any]:
        """Recommend specific medications with safety considerations"""
        medications = self.treatment_options.get(TreatmentModality.MEDICATION, {}).get(diagnosis, [])
        
        recommendations = {
            "first_line_options": medications[:2] if len(medications) >= 2 else medications,
            "second_line_options": medications[2:4] if len(medications) >= 4 else medications[2:],
            "contraindications": self._check_contraindications(medications, patient_profile),
            "drug_interactions": self._check_drug_interactions(medications, current_medications),
            "monitoring_requirements": self._get_monitoring_requirements(medications),
            "dosing_considerations": self._get_dosing_considerations(medications, patient_profile),
            "side_effects": self._get_common_side_effects(medications)
        }
        
        return recommendations

    def _recommend_psychotherapy(self, diagnosis: str, severity: str, patient_profile: Dict[str, Any]) -> Dict[str, Any]:
        """Recommend psychotherapy approaches"""
        therapies = self.treatment_options.get(TreatmentModality.PSYCHOTHERAPY, {}).get(diagnosis, [])
        
        return {
            "recommended_therapies": therapies[:2] if len(therapies) >= 2 else therapies,
            "alternative_therapies": therapies[2:] if len(therapies) > 2 else [],
            "session_frequency": self._get_session_frequency(severity),
            "treatment_duration": self._get_therapy_duration(diagnosis, severity),
            "therapist_qualifications": self._get_therapist_requirements(diagnosis),
            "homework_assignments": self._get_homework_assignments(diagnosis),
            "progress_measures": self._get_therapy_progress_measures(diagnosis)
        }

    def _recommend_lifestyle_interventions(self, diagnosis: str, severity: str, patient_profile: Dict[str, Any]) -> Dict[str, Any]:
        """Recommend lifestyle interventions"""
        interventions = self.treatment_options.get(TreatmentModality.LIFESTYLE, {}).get(diagnosis, [])
        
        return {
            "primary_interventions": interventions[:3] if len(interventions) >= 3 else interventions,
            "secondary_interventions": interventions[3:] if len(interventions) > 3 else [],
            "implementation_plan": self._create_implementation_plan(interventions, patient_profile),
            "barriers_and_solutions": self._identify_barriers(interventions, patient_profile),
            "support_resources": self._get_support_resources(diagnosis, patient_profile)
        }

    def _create_monitoring_plan(self, diagnosis: str, severity: str) -> Dict[str, Any]:
        """Create monitoring and assessment plan"""
        return {
            "clinical_assessments": self._get_clinical_assessments(diagnosis),
            "frequency": self._get_monitoring_frequency(severity),
            "biomarkers": self._get_biomarkers(diagnosis),
            "side_effect_monitoring": self._get_side_effect_monitoring(diagnosis),
            "safety_checks": self._get_safety_checks(diagnosis, severity),
            "emergency_protocols": self._get_emergency_protocols(diagnosis, severity)
        }

    def _create_follow_up_schedule(self, severity: str) -> Dict[str, Any]:
        """Create follow-up schedule based on severity"""
        schedules = {
            "mild": {
                "initial_follow_up": "2 weeks",
                "regular_follow_up": "4-6 weeks",
                "total_duration": "12 weeks"
            },
            "moderate": {
                "initial_follow_up": "1 week",
                "regular_follow_up": "2-4 weeks",
                "total_duration": "16 weeks"
            },
            "severe": {
                "initial_follow_up": "3-5 days",
                "regular_follow_up": "1-2 weeks",
                "total_duration": "24 weeks"
            }
        }
        
        return schedules.get(severity, schedules["moderate"])

    def _assess_treatment_risks(self, diagnosis: str, severity: str, patient_profile: Dict[str, Any], current_medications: List[str]) -> Dict[str, Any]:
        """Assess treatment risks and safety considerations"""
        return {
            "suicide_risk": self._assess_suicide_risk(severity, patient_profile),
            "medication_risks": self._assess_medication_risks(diagnosis, patient_profile, current_medications),
            "contraindications": self._check_contraindications([], patient_profile),
            "pregnancy_considerations": self._check_pregnancy_considerations(patient_profile),
            "elderly_considerations": self._check_elderly_considerations(patient_profile),
            "substance_use_risks": self._assess_substance_use_risks(patient_profile),
            "medical_comorbidities": self._check_medical_comorbidities(patient_profile)
        }

    def _get_evidence_base(self, diagnosis: str, severity: str) -> Dict[str, Any]:
        """Get evidence base for recommendations"""
        return {
            "guidelines": ["APA", "NICE", "CANMAT"],
            "evidence_level": "A" if severity in ["moderate", "severe"] else "B",
            "key_studies": self._get_key_studies(diagnosis),
            "meta_analyses": self._get_meta_analyses(diagnosis),
            "clinical_trials": self._get_clinical_trials(diagnosis)
        }

    # Helper methods
    def _define_treatment_goals(self, diagnosis: str, patient_profile: Dict[str, Any]) -> List[str]:
        """Define treatment goals based on diagnosis"""
        goals = {
            "depression": [
                "Reduce depressive symptoms by 50%",
                "Improve functional capacity",
                "Prevent relapse",
                "Improve quality of life"
            ],
            "anxiety": [
                "Reduce anxiety symptoms by 50%",
                "Improve daily functioning",
                "Reduce avoidance behaviors",
                "Enhance coping skills"
            ],
            "bipolar": [
                "Stabilize mood episodes",
                "Prevent manic/depressive episodes",
                "Improve medication adherence",
                "Enhance psychosocial functioning"
            ],
            "schizophrenia": [
                "Reduce positive symptoms",
                "Improve negative symptoms",
                "Enhance social functioning",
                "Prevent relapse"
            ]
        }
        return goals.get(diagnosis, ["Improve symptoms", "Enhance functioning"])

    def _define_success_metrics(self, diagnosis: str) -> List[str]:
        """Define success metrics for treatment"""
        metrics = {
            "depression": ["PHQ-9 score < 5", "Functional improvement", "Remission rate"],
            "anxiety": ["GAD-7 score < 5", "Reduced avoidance", "Improved functioning"],
            "bipolar": ["Mood stability", "Reduced episodes", "Medication adherence"],
            "schizophrenia": ["PANSS score reduction", "Social functioning", "Relapse prevention"]
        }
        return metrics.get(diagnosis, ["Symptom reduction", "Functional improvement"])

    def _define_adjustment_criteria(self, diagnosis: str) -> List[str]:
        """Define criteria for treatment adjustment"""
        return [
            "No improvement after 4-6 weeks",
            "Worsening of symptoms",
            "Intolerable side effects",
            "Patient preference",
            "Safety concerns"
        ]

    def _check_contraindications(self, medications: List[str], patient_profile: Dict[str, Any]) -> List[str]:
        """Check for contraindications"""
        contraindications = []
        
        # Age considerations
        age = patient_profile.get("age", 0)
        if age < 18:
            contraindications.append("Pediatric considerations required")
        if age > 65:
            contraindications.append("Elderly considerations required")
        
        # Medical conditions
        medical_history = patient_profile.get("medical_history", [])
        if "liver_disease" in medical_history:
            contraindications.append("Liver function monitoring required")
        if "kidney_disease" in medical_history:
            contraindications.append("Kidney function monitoring required")
        if "heart_disease" in medical_history:
            contraindications.append("Cardiac monitoring required")
        
        return contraindications

    def _check_drug_interactions(self, medications: List[str], current_medications: List[str]) -> List[str]:
        """Check for drug interactions"""
        interactions = []
        
        if not current_medications:
            return interactions
        
        for med in medications:
            if med in self.drug_interactions:
                med_interactions = self.drug_interactions[med]
                for current_med in current_medications:
                    if current_med in med_interactions.get("contraindicated", []):
                        interactions.append(f"CONTRAINDICATED: {med} + {current_med}")
                    elif current_med in med_interactions.get("caution", []):
                        interactions.append(f"CAUTION: {med} + {current_med}")
        
        return interactions

    def _get_monitoring_requirements(self, medications: List[str]) -> List[str]:
        """Get monitoring requirements for medications"""
        monitoring = []
        
        for med in medications:
            if med in self.drug_interactions:
                med_monitoring = self.drug_interactions[med].get("monitoring", [])
                monitoring.extend(med_monitoring)
        
        return list(set(monitoring))  # Remove duplicates

    def _get_dosing_considerations(self, medications: List[str], patient_profile: Dict[str, Any]) -> List[str]:
        """Get dosing considerations"""
        considerations = []
        
        age = patient_profile.get("age", 0)
        weight = patient_profile.get("weight", 70)
        
        if age > 65:
            considerations.append("Start with lower doses in elderly")
        if weight < 50:
            considerations.append("Consider weight-based dosing")
        if age < 18:
            considerations.append("Pediatric dosing required")
        
        return considerations

    def _get_common_side_effects(self, medications: List[str]) -> Dict[str, List[str]]:
        """Get common side effects for medications"""
        side_effects = {
            "SSRIs": ["Nausea", "Headache", "Insomnia", "Sexual dysfunction"],
            "SNRIs": ["Nausea", "Headache", "Insomnia", "Increased blood pressure"],
            "Benzodiazepines": ["Sedation", "Dizziness", "Dependence", "Withdrawal"],
            "Lithium": ["Thirst", "Tremor", "Weight gain", "Kidney effects"],
            "Atypical Antipsychotics": ["Weight gain", "Metabolic effects", "Sedation", "Movement disorders"]
        }
        
        result = {}
        for med in medications:
            for category, effects in side_effects.items():
                if category.lower() in med.lower():
                    result[med] = effects
                    break
        
        return result

    def _get_session_frequency(self, severity: str) -> str:
        """Get recommended session frequency"""
        frequencies = {
            "mild": "Weekly",
            "moderate": "Weekly to bi-weekly",
            "severe": "Weekly"
        }
        return frequencies.get(severity, "Weekly")

    def _get_therapy_duration(self, diagnosis: str, severity: str) -> str:
        """Get recommended therapy duration"""
        durations = {
            "depression": "12-16 weeks",
            "anxiety": "12-20 weeks",
            "bipolar": "Ongoing",
            "schizophrenia": "Ongoing"
        }
        return durations.get(diagnosis, "12 weeks")

    def _get_therapist_requirements(self, diagnosis: str) -> List[str]:
        """Get therapist qualification requirements"""
        return [
            "Licensed mental health professional",
            "Experience with specific diagnosis",
            "Evidence-based therapy training",
            "Cultural competence"
        ]

    def _get_homework_assignments(self, diagnosis: str) -> List[str]:
        """Get recommended homework assignments"""
        assignments = {
            "depression": [
                "Mood tracking",
                "Activity scheduling",
                "Thought records",
                "Behavioral experiments"
            ],
            "anxiety": [
                "Exposure exercises",
                "Relaxation practice",
                "Worry time",
                "Breathing exercises"
            ],
            "bipolar": [
                "Mood charting",
                "Sleep tracking",
                "Medication adherence",
                "Stress monitoring"
            ],
            "schizophrenia": [
                "Reality testing",
                "Social skills practice",
                "Medication adherence",
                "Symptom monitoring"
            ]
        }
        return assignments.get(diagnosis, ["General monitoring", "Skill practice"])

    def _get_therapy_progress_measures(self, diagnosis: str) -> List[str]:
        """Get progress measures for therapy"""
        measures = {
            "depression": ["PHQ-9", "BDI-II", "Functional assessment"],
            "anxiety": ["GAD-7", "BAI", "Avoidance measures"],
            "bipolar": ["YMRS", "MADRS", "Mood stability"],
            "schizophrenia": ["PANSS", "Social functioning", "Quality of life"]
        }
        return measures.get(diagnosis, ["Symptom scales", "Functional measures"])

    def _create_implementation_plan(self, interventions: List[str], patient_profile: Dict[str, Any]) -> Dict[str, Any]:
        """Create implementation plan for lifestyle interventions"""
        return {
            "phase_1": interventions[:2] if len(interventions) >= 2 else interventions,
            "phase_2": interventions[2:4] if len(interventions) >= 4 else interventions[2:],
            "timeline": "4-8 weeks per phase",
            "support_needed": self._assess_support_needs(patient_profile),
            "resources_required": self._get_required_resources(interventions)
        }

    def _identify_barriers(self, interventions: List[str], patient_profile: Dict[str, Any]) -> Dict[str, List[str]]:
        """Identify potential barriers to implementation"""
        barriers = {
            "time_constraints": ["Work schedule", "Family responsibilities"],
            "financial_constraints": ["Cost of programs", "Transportation"],
            "motivation": ["Low energy", "Depression symptoms"],
            "access": ["Geographic location", "Transportation"],
            "support": ["Lack of family support", "Social isolation"]
        }
        
        # Customize based on patient profile
        identified_barriers = {}
        for category, potential_barriers in barriers.items():
            if self._barrier_applies(category, patient_profile):
                identified_barriers[category] = potential_barriers
        
        return identified_barriers

    def _get_support_resources(self, diagnosis: str, patient_profile: Dict[str, Any]) -> List[str]:
        """Get support resources for patient"""
        return [
            "Support groups",
            "Online resources",
            "Crisis hotlines",
            "Family education",
            "Community programs"
        ]

    def _get_clinical_assessments(self, diagnosis: str) -> List[str]:
        """Get recommended clinical assessments"""
        assessments = {
            "depression": ["PHQ-9", "MADRS", "HAM-D"],
            "anxiety": ["GAD-7", "HAM-A", "BAI"],
            "bipolar": ["YMRS", "MADRS", "Mood charting"],
            "schizophrenia": ["PANSS", "CGI", "Social functioning"]
        }
        return assessments.get(diagnosis, ["General assessment scales"])

    def _get_monitoring_frequency(self, severity: str) -> str:
        """Get monitoring frequency based on severity"""
        frequencies = {
            "mild": "Monthly",
            "moderate": "Bi-weekly",
            "severe": "Weekly"
        }
        return frequencies.get(severity, "Bi-weekly")

    def _get_biomarkers(self, diagnosis: str) -> List[str]:
        """Get relevant biomarkers for monitoring"""
        biomarkers = {
            "depression": ["Cortisol", "BDNF", "Inflammatory markers"],
            "anxiety": ["Cortisol", "Heart rate variability"],
            "bipolar": ["Lithium levels", "Thyroid function", "Kidney function"],
            "schizophrenia": ["Prolactin", "Metabolic markers", "Liver function"]
        }
        return biomarkers.get(diagnosis, ["General health markers"])

    def _get_side_effect_monitoring(self, diagnosis: str) -> List[str]:
        """Get side effect monitoring requirements"""
        return [
            "Weight monitoring",
            "Blood pressure",
            "Laboratory tests",
            "Movement assessment",
            "Cognitive assessment"
        ]

    def _get_safety_checks(self, diagnosis: str, severity: str) -> List[str]:
        """Get safety check requirements"""
        safety_checks = [
            "Suicide risk assessment",
            "Medication adherence",
            "Side effect monitoring",
            "Crisis plan review"
        ]
        
        if severity == "severe":
            safety_checks.extend([
                "Daily check-ins",
                "Family involvement",
                "Emergency contacts"
            ])
        
        return safety_checks

    def _get_emergency_protocols(self, diagnosis: str, severity: str) -> List[str]:
        """Get emergency protocols"""
        protocols = [
            "Crisis hotline numbers",
            "Emergency department contact",
            "On-call provider",
            "Family emergency contacts"
        ]
        
        if severity == "severe":
            protocols.extend([
                "24/7 crisis support",
                "Hospitalization criteria",
                "Involuntary treatment protocols"
            ])
        
        return protocols

    def _assess_suicide_risk(self, severity: str, patient_profile: Dict[str, Any]) -> Dict[str, Any]:
        """Assess suicide risk"""
        risk_factors = []
        protective_factors = []
        
        # Risk factors
        if severity in ["severe", "very_severe"]:
            risk_factors.append("Severe symptoms")
        
        history = patient_profile.get("history", {})
        if history.get("suicide_attempts", 0) > 0:
            risk_factors.append("Previous suicide attempts")
        
        if history.get("substance_use", False):
            risk_factors.append("Substance use")
        
        # Protective factors
        if patient_profile.get("family_support", False):
            protective_factors.append("Family support")
        
        if patient_profile.get("treatment_engagement", False):
            protective_factors.append("Treatment engagement")
        
        # Determine risk level
        if len(risk_factors) >= 3:
            risk_level = "high"
        elif len(risk_factors) >= 2:
            risk_level = "moderate"
        else:
            risk_level = "low"
        
        return {
            "risk_level": risk_level,
            "risk_factors": risk_factors,
            "protective_factors": protective_factors,
            "recommendations": self._get_suicide_risk_recommendations(risk_level)
        }

    def _get_suicide_risk_recommendations(self, risk_level: str) -> List[str]:
        """Get suicide risk management recommendations"""
        recommendations = {
            "high": [
                "Immediate safety planning",
                "24/7 monitoring",
                "Consider hospitalization",
                "Crisis intervention"
            ],
            "moderate": [
                "Safety planning",
                "Increased monitoring",
                "Crisis plan development",
                "Family involvement"
            ],
            "low": [
                "Routine monitoring",
                "Safety plan review",
                "Crisis resources"
            ]
        }
        return recommendations.get(risk_level, ["Routine monitoring"])

    def _assess_medication_risks(self, diagnosis: str, patient_profile: Dict[str, Any], current_medications: List[str]) -> Dict[str, Any]:
        """Assess medication-related risks"""
        return {
            "interaction_risks": self._check_drug_interactions([], current_medications),
            "side_effect_risks": self._assess_side_effect_risks(patient_profile),
            "adherence_risks": self._assess_adherence_risks(patient_profile),
            "overdose_risks": self._assess_overdose_risks(diagnosis, patient_profile)
        }

    def _assess_side_effect_risks(self, patient_profile: Dict[str, Any]) -> List[str]:
        """Assess side effect risks"""
        risks = []
        
        age = patient_profile.get("age", 0)
        if age > 65:
            risks.append("Increased sensitivity to side effects")
        
        medical_history = patient_profile.get("medical_history", [])
        if "diabetes" in medical_history:
            risks.append("Metabolic side effects")
        if "heart_disease" in medical_history:
            risks.append("Cardiac side effects")
        
        return risks

    def _assess_adherence_risks(self, patient_profile: Dict[str, Any]) -> List[str]:
        """Assess medication adherence risks"""
        risks = []
        
        if patient_profile.get("substance_use", False):
            risks.append("Substance use may affect adherence")
        
        if not patient_profile.get("family_support", False):
            risks.append("Lack of family support")
        
        if patient_profile.get("cognitive_impairment", False):
            risks.append("Cognitive impairment may affect adherence")
        
        return risks

    def _assess_overdose_risks(self, diagnosis: str, patient_profile: Dict[str, Any]) -> List[str]:
        """Assess overdose risks"""
        risks = []
        
        if diagnosis in ["depression", "bipolar"]:
            risks.append("Suicide risk with medication overdose")
        
        if patient_profile.get("substance_use", False):
            risks.append("Substance use increases overdose risk")
        
        return risks

    def _check_pregnancy_considerations(self, patient_profile: Dict[str, Any]) -> List[str]:
        """Check pregnancy-related considerations"""
        considerations = []
        
        if patient_profile.get("pregnant", False):
            considerations.extend([
                "Pregnancy category considerations",
                "Teratogenic risk assessment",
                "Fetal monitoring requirements",
                "Postpartum considerations"
            ])
        
        if patient_profile.get("breastfeeding", False):
            considerations.append("Breastfeeding safety considerations")
        
        return considerations

    def _check_elderly_considerations(self, patient_profile: Dict[str, Any]) -> List[str]:
        """Check elderly-specific considerations"""
        considerations = []
        
        age = patient_profile.get("age", 0)
        if age > 65:
            considerations.extend([
                "Start with lower doses",
                "Monitor for increased sensitivity",
                "Assess cognitive effects",
                "Review medication interactions"
            ])
        
        return considerations

    def _assess_substance_use_risks(self, patient_profile: Dict[str, Any]) -> Dict[str, Any]:
        """Assess substance use-related risks"""
        risks = {
            "alcohol_use": patient_profile.get("alcohol_use", False),
            "drug_use": patient_profile.get("drug_use", False),
            "interaction_risks": [],
            "treatment_implications": []
        }
        
        if risks["alcohol_use"]:
            risks["interaction_risks"].append("Alcohol-medication interactions")
            risks["treatment_implications"].append("Consider substance use treatment")
        
        if risks["drug_use"]:
            risks["interaction_risks"].append("Drug-medication interactions")
            risks["treatment_implications"].append("Dual diagnosis treatment needed")
        
        return risks

    def _check_medical_comorbidities(self, patient_profile: Dict[str, Any]) -> List[str]:
        """Check for medical comorbidities that affect treatment"""
        comorbidities = patient_profile.get("medical_history", [])
        considerations = []
        
        for condition in comorbidities:
            if condition in ["diabetes", "hypertension", "heart_disease"]:
                considerations.append(f"Monitor {condition} during treatment")
        
        return considerations

    def _get_key_studies(self, diagnosis: str) -> List[str]:
        """Get key studies supporting treatment recommendations"""
        studies = {
            "depression": [
                "STAR*D Study",
                "NIMH Treatment of Depression Collaborative Research Program",
                "EMBARC Study"
            ],
            "anxiety": [
                "CAMS Study",
                "ADAA Guidelines",
                "NICE Guidelines"
            ],
            "bipolar": [
                "STEP-BD Study",
                "CANMAT Guidelines",
                "ISBD Guidelines"
            ],
            "schizophrenia": [
                "CATIE Study",
                "CUtLASS Study",
                "NICE Guidelines"
            ]
        }
        return studies.get(diagnosis, ["General psychiatric literature"])

    def _get_meta_analyses(self, diagnosis: str) -> List[str]:
        """Get relevant meta-analyses"""
        return [
            f"Cochrane reviews for {diagnosis}",
            f"Systematic reviews of {diagnosis} treatments",
            f"Meta-analyses of {diagnosis} interventions"
        ]

    def _get_clinical_trials(self, diagnosis: str) -> List[str]:
        """Get relevant clinical trials"""
        return [
            f"RCTs for {diagnosis} treatment",
            f"Phase III trials for {diagnosis}",
            f"Comparative effectiveness studies"
        ]

    def _barrier_applies(self, category: str, patient_profile: Dict[str, Any]) -> bool:
        """Check if a barrier category applies to the patient"""
        if category == "time_constraints" and patient_profile.get("employed", False):
            return True
        if category == "financial_constraints" and patient_profile.get("low_income", False):
            return True
        if category == "motivation" and patient_profile.get("depression", False):
            return True
        if category == "support" and not patient_profile.get("family_support", False):
            return True
        return False

    def _assess_support_needs(self, patient_profile: Dict[str, Any]) -> List[str]:
        """Assess support needs for implementation"""
        needs = []
        
        if not patient_profile.get("family_support", False):
            needs.append("Family education and support")
        
        if patient_profile.get("low_income", False):
            needs.append("Financial assistance")
        
        if patient_profile.get("transportation_issues", False):
            needs.append("Transportation assistance")
        
        return needs

    def _get_required_resources(self, interventions: List[str]) -> List[str]:
        """Get resources required for interventions"""
        resources = []
        
        for intervention in interventions:
            if "exercise" in intervention.lower():
                resources.append("Access to exercise facilities or equipment")
            if "diet" in intervention.lower():
                resources.append("Nutritional counseling")
            if "sleep" in intervention.lower():
                resources.append("Sleep hygiene education")
        
        return resources



