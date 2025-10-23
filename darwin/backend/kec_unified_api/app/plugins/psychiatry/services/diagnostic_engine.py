"""
Psychiatry Plugin - Diagnostic Engine Service
Implements DSM-5 and ICD-11 diagnostic criteria matching
"""

import logging
from typing import List, Dict, Any, Optional
from ..models.assessments import (
    DSM5Criteria, ICD11Criteria, DiagnosticSuggestion, DiagnosticRequest
)

logger = logging.getLogger(__name__)


class DiagnosticEngine:
    """Service for psychiatric diagnostic assessment"""
    
    def __init__(self):
        # DSM-5 diagnostic criteria (simplified for demonstration)
        self.dsm5_criteria = {
            "296.23": {  # Major Depressive Disorder, Single Episode, Severe
                "name": "Major Depressive Disorder, Single Episode, Severe",
                "criteria": [
                    "Five or more symptoms during 2-week period",
                    "At least one symptom is depressed mood or loss of interest/pleasure",
                    "Depressed mood most of the day, nearly every day",
                    "Markedly diminished interest or pleasure in activities",
                    "Significant weight loss or gain, or appetite change",
                    "Insomnia or hypersomnia nearly every day",
                    "Psychomotor agitation or retardation",
                    "Fatigue or loss of energy",
                    "Feelings of worthlessness or excessive guilt",
                    "Diminished ability to think or concentrate",
                    "Recurrent thoughts of death or suicide",
                    "Symptoms cause clinically significant distress or impairment",
                    "Episode not attributable to substance or medical condition"
                ],
                "specifiers": ["with psychotic features", "with catatonia", "with peripartum onset"],
                "severity": ["mild", "moderate", "severe"]
            },
            "300.02": {  # Generalized Anxiety Disorder
                "name": "Generalized Anxiety Disorder",
                "criteria": [
                    "Excessive anxiety and worry occurring more days than not for at least 6 months",
                    "Worry about a number of events or activities",
                    "Difficulty controlling the worry",
                    "Anxiety and worry associated with three or more symptoms",
                    "Restlessness or feeling keyed up or on edge",
                    "Being easily fatigued",
                    "Difficulty concentrating or mind going blank",
                    "Irritability",
                    "Muscle tension",
                    "Sleep disturbance",
                    "Symptoms cause clinically significant distress or impairment",
                    "Disturbance not attributable to substance or medical condition"
                ],
                "specifiers": ["with panic attacks"],
                "severity": ["mild", "moderate", "severe"]
            },
            "309.81": {  # Posttraumatic Stress Disorder
                "name": "Posttraumatic Stress Disorder",
                "criteria": [
                    "Exposure to actual or threatened death, serious injury, or sexual violence",
                    "Presence of one or more intrusion symptoms",
                    "Recurrent, involuntary, and intrusive distressing memories",
                    "Recurrent distressing dreams related to the event",
                    "Dissociative reactions (flashbacks)",
                    "Intense psychological distress at exposure to cues",
                    "Marked physiological reactions to cues",
                    "Persistent avoidance of stimuli associated with the trauma",
                    "Avoidance of trauma-related thoughts, feelings, or memories",
                    "Avoidance of trauma-related external reminders",
                    "Negative alterations in cognitions and mood",
                    "Inability to remember important aspects of the trauma",
                    "Persistent negative beliefs about self, others, or world",
                    "Persistent distorted cognitions about cause or consequences",
                    "Persistent negative emotional state",
                    "Markedly diminished interest in activities",
                    "Feelings of detachment or estrangement from others",
                    "Persistent inability to experience positive emotions",
                    "Marked alterations in arousal and reactivity",
                    "Irritable behavior and angry outbursts",
                    "Reckless or self-destructive behavior",
                    "Hypervigilance",
                    "Exaggerated startle response",
                    "Problems with concentration",
                    "Sleep disturbance",
                    "Duration more than 1 month",
                    "Symptoms cause clinically significant distress or impairment",
                    "Disturbance not attributable to substance or medical condition"
                ],
                "specifiers": ["with dissociative symptoms", "with delayed expression"],
                "severity": ["mild", "moderate", "severe"]
            },
            "296.43": {  # Bipolar I Disorder, Most Recent Episode Manic
                "name": "Bipolar I Disorder, Most Recent Episode Manic",
                "criteria": [
                    "A distinct period of abnormally and persistently elevated mood",
                    "Duration of at least 1 week",
                    "Three or more symptoms of mania",
                    "Inflated self-esteem or grandiosity",
                    "Decreased need for sleep",
                    "More talkative than usual or pressure to keep talking",
                    "Flight of ideas or subjective experience of racing thoughts",
                    "Distractibility",
                    "Increase in goal-directed activity or psychomotor agitation",
                    "Excessive involvement in activities with high potential for painful consequences",
                    "Mood disturbance sufficiently severe to cause marked impairment",
                    "Not attributable to substance or medical condition"
                ],
                "specifiers": ["with psychotic features", "with catatonia", "with peripartum onset"],
                "severity": ["mild", "moderate", "severe"]
            }
        }
        
        # ICD-11 diagnostic criteria (simplified)
        self.icd11_criteria = {
            "6A70": {  # Single episode depressive disorder
                "name": "Single episode depressive disorder",
                "criteria": [
                    "Depressed mood or loss of interest or pleasure",
                    "Duration of at least 2 weeks",
                    "At least 4 additional symptoms",
                    "Significant weight loss or gain",
                    "Insomnia or hypersomnia",
                    "Psychomotor agitation or retardation",
                    "Fatigue or loss of energy",
                    "Feelings of worthlessness or guilt",
                    "Diminished ability to think or concentrate",
                    "Recurrent thoughts of death or suicide",
                    "Symptoms cause significant distress or impairment"
                ],
                "qualifiers": ["mild", "moderate", "severe", "with psychotic symptoms"]
            },
            "6B00": {  # Generalized anxiety disorder
                "name": "Generalized anxiety disorder",
                "criteria": [
                    "Excessive anxiety and worry",
                    "Duration of at least 6 months",
                    "Worry about multiple events or activities",
                    "Difficulty controlling the worry",
                    "At least 3 additional symptoms",
                    "Restlessness or feeling on edge",
                    "Being easily fatigued",
                    "Difficulty concentrating",
                    "Irritability",
                    "Muscle tension",
                    "Sleep disturbance",
                    "Symptoms cause significant distress or impairment"
                ],
                "qualifiers": ["mild", "moderate", "severe"]
            }
        }
        
        # Symptom mapping for pattern matching
        self.symptom_patterns = {
            "depression": [
                "depressed", "sad", "hopeless", "worthless", "empty", "numb",
                "loss of interest", "anhedonia", "fatigue", "sleep problems",
                "appetite changes", "concentration problems", "suicidal thoughts"
            ],
            "anxiety": [
                "anxious", "worried", "nervous", "panic", "fear", "scared",
                "restless", "on edge", "tension", "irritability", "sleep problems"
            ],
            "trauma": [
                "trauma", "ptsd", "flashback", "nightmare", "triggered",
                "avoidance", "hypervigilance", "startled", "dissociation"
            ],
            "mania": [
                "manic", "high", "euphoric", "grandiose", "racing thoughts",
                "decreased sleep", "increased activity", "impulsive", "spending"
            ],
            "psychosis": [
                "hearing voices", "delusions", "hallucinations", "paranoid",
                "conspiracy", "being watched", "special powers"
            ]
        }

    def suggest_diagnosis(self, request: DiagnosticRequest) -> DiagnosticSuggestion:
        """Suggest psychiatric diagnosis based on symptoms"""
        try:
            symptoms_lower = [symptom.lower() for symptom in request.symptoms]
            
            # Score each disorder based on symptom matches
            disorder_scores = {}
            
            for disorder_code, criteria in self.dsm5_criteria.items():
                score = self._calculate_disorder_score(symptoms_lower, criteria["criteria"])
                disorder_scores[disorder_code] = {
                    "score": score,
                    "criteria": criteria,
                    "code": disorder_code
                }
            
            # Sort by score and get primary diagnosis
            sorted_disorders = sorted(disorder_scores.items(), key=lambda x: x[1]["score"], reverse=True)
            
            if not sorted_disorders or sorted_disorders[0][1]["score"] == 0:
                # No clear diagnosis
                primary_diagnosis = DSM5Criteria(
                    disorder_code="Z03.89",
                    disorder_name="No mental disorder",
                    criteria_met=[],
                    criteria_not_met=[],
                    specifiers=[],
                    severity=None,
                    confidence=0.1
                )
            else:
                primary_code, primary_data = sorted_disorders[0]
                primary_diagnosis = self._create_dsm5_criteria(primary_code, primary_data, symptoms_lower)
            
            # Get differential diagnoses (top 3 excluding primary)
            differential_diagnoses = []
            for i in range(1, min(4, len(sorted_disorders))):
                if sorted_disorders[i][1]["score"] > 0:
                    code, data = sorted_disorders[i]
                    diff_diagnosis = self._create_dsm5_criteria(code, data, symptoms_lower)
                    differential_diagnoses.append(diff_diagnosis)
            
            # Get ICD-11 diagnoses
            icd11_diagnoses = self._get_icd11_diagnoses(symptoms_lower)
            
            # Generate recommendations
            recommendations = self._generate_recommendations(primary_diagnosis, request)
            
            # Check for red flags
            red_flags = self._check_red_flags(symptoms_lower, request)
            
            return DiagnosticSuggestion(
                primary_diagnosis=primary_diagnosis,
                differential_diagnoses=differential_diagnoses,
                icd11_diagnoses=icd11_diagnoses,
                recommended_assessments=self._get_recommended_assessments(primary_diagnosis),
                red_flags=red_flags,
                treatment_recommendations=recommendations
            )
            
        except Exception as e:
            logger.error(f"Error suggesting diagnosis: {e}")
            raise

    def _calculate_disorder_score(self, symptoms: List[str], criteria: List[str]) -> float:
        """Calculate how well symptoms match disorder criteria"""
        score = 0.0
        total_criteria = len(criteria)
        
        for criterion in criteria:
            criterion_lower = criterion.lower()
            
            # Check for direct symptom matches
            for symptom in symptoms:
                if any(keyword in criterion_lower for keyword in symptom.split()):
                    score += 1.0
                    break
            
            # Check for pattern matches
            for pattern_category, patterns in self.symptom_patterns.items():
                if any(pattern in criterion_lower for pattern in patterns):
                    if any(pattern in " ".join(symptoms) for pattern in patterns):
                        score += 0.5
                        break
        
        return score / total_criteria if total_criteria > 0 else 0.0

    def _create_dsm5_criteria(self, code: str, data: Dict[str, Any], symptoms: List[str]) -> DSM5Criteria:
        """Create DSM-5 criteria object"""
        criteria_met = []
        criteria_not_met = []
        
        # Simple matching - in production would be more sophisticated
        for criterion in data["criteria"]:
            criterion_lower = criterion.lower()
            if any(symptom in criterion_lower for symptom in symptoms):
                criteria_met.append(criterion)
            else:
                criteria_not_met.append(criterion)
        
        # Calculate confidence based on percentage of criteria met
        confidence = len(criteria_met) / len(data["criteria"]) if data["criteria"] else 0.0
        
        # Determine severity (simplified)
        severity = None
        if confidence >= 0.8:
            severity = "severe"
        elif confidence >= 0.6:
            severity = "moderate"
        elif confidence >= 0.4:
            severity = "mild"
        
        return DSM5Criteria(
            disorder_code=code,
            disorder_name=data["name"],
            criteria_met=criteria_met,
            criteria_not_met=criteria_not_met,
            specifiers=data.get("specifiers", []),
            severity=severity,
            confidence=confidence
        )

    def _get_icd11_diagnoses(self, symptoms: List[str]) -> List[ICD11Criteria]:
        """Get matching ICD-11 diagnoses"""
        icd11_diagnoses = []
        
        for code, criteria in self.icd11_criteria.items():
            score = self._calculate_disorder_score(symptoms, criteria["criteria"])
            
            if score > 0.3:  # Threshold for inclusion
                criteria_met = []
                criteria_not_met = []
                
                for criterion in criteria["criteria"]:
                    criterion_lower = criterion.lower()
                    if any(symptom in criterion_lower for symptom in symptoms):
                        criteria_met.append(criterion)
                    else:
                        criteria_not_met.append(criterion)
                
                confidence = len(criteria_met) / len(criteria["criteria"]) if criteria["criteria"] else 0.0
                
                icd11_diagnoses.append(ICD11Criteria(
                    disorder_code=code,
                    disorder_name=criteria["name"],
                    criteria_met=criteria_met,
                    criteria_not_met=criteria_not_met,
                    qualifiers=criteria.get("qualifiers", []),
                    confidence=confidence
                ))
        
        return sorted(icd11_diagnoses, key=lambda x: x.confidence, reverse=True)

    def _generate_recommendations(self, diagnosis: DSM5Criteria, request: DiagnosticRequest) -> List[str]:
        """Generate treatment recommendations based on diagnosis"""
        recommendations = []
        
        if "depression" in diagnosis.disorder_name.lower():
            recommendations.extend([
                "Consider antidepressant medication (SSRI/SNRI)",
                "Psychotherapy (CBT, IPT, or psychodynamic)",
                "Regular follow-up appointments",
                "Monitor for suicidal ideation",
                "Lifestyle interventions (exercise, sleep hygiene)"
            ])
        elif "anxiety" in diagnosis.disorder_name.lower():
            recommendations.extend([
                "Consider anxiolytic medication (SSRI/SNRI)",
                "Psychotherapy (CBT, exposure therapy)",
                "Relaxation techniques and stress management",
                "Regular follow-up appointments",
                "Gradual exposure to feared situations"
            ])
        elif "trauma" in diagnosis.disorder_name.lower():
            recommendations.extend([
                "Trauma-focused psychotherapy (EMDR, TF-CBT)",
                "Consider medication for comorbid symptoms",
                "Safety planning and stabilization",
                "Regular follow-up appointments",
                "Support groups for trauma survivors"
            ])
        elif "bipolar" in diagnosis.disorder_name.lower():
            recommendations.extend([
                "Mood stabilizer medication (lithium, anticonvulsants)",
                "Psychoeducation about bipolar disorder",
                "Regular monitoring of mood symptoms",
                "Sleep hygiene and routine",
                "Avoidance of substances and stress"
            ])
        else:
            recommendations.extend([
                "Comprehensive psychiatric evaluation",
                "Consider appropriate medication",
                "Psychotherapy as indicated",
                "Regular follow-up appointments",
                "Monitor symptoms and treatment response"
            ])
        
        # Add general recommendations
        if request.duration and "chronic" in request.duration.lower():
            recommendations.append("Consider long-term treatment planning")
        
        if request.functional_impact and "severe" in request.functional_impact.lower():
            recommendations.append("Consider intensive treatment or hospitalization")
        
        return recommendations

    def _get_recommended_assessments(self, diagnosis: DSM5Criteria) -> List[str]:
        """Get recommended additional assessments"""
        assessments = []
        
        if "depression" in diagnosis.disorder_name.lower():
            assessments.extend(["PHQ-9", "MADRS", "Beck Depression Inventory"])
        elif "anxiety" in diagnosis.disorder_name.lower():
            assessments.extend(["GAD-7", "Beck Anxiety Inventory", "Hamilton Anxiety Scale"])
        elif "trauma" in diagnosis.disorder_name.lower():
            assessments.extend(["PCL-5", "CAPS-5", "Trauma History Questionnaire"])
        elif "bipolar" in diagnosis.disorder_name.lower():
            assessments.extend(["YMRS", "MADRS", "Mood Disorder Questionnaire"])
        
        # General assessments
        assessments.extend([
            "Mental Status Examination",
            "Suicide Risk Assessment",
            "Substance Use Assessment",
            "Medical History Review"
        ])
        
        return assessments

    def _check_red_flags(self, symptoms: List[str], request: DiagnosticRequest) -> List[str]:
        """Check for clinical red flags"""
        red_flags = []
        
        # Suicide risk
        suicide_keywords = ["suicide", "kill myself", "end it all", "better off dead"]
        if any(keyword in " ".join(symptoms) for keyword in suicide_keywords):
            red_flags.append("Active suicidal ideation - immediate risk assessment needed")
        
        # Psychosis
        psychosis_keywords = ["hearing voices", "delusions", "hallucinations", "paranoid"]
        if any(keyword in " ".join(symptoms) for keyword in psychosis_keywords):
            red_flags.append("Psychotic symptoms - rule out organic causes")
        
        # Mania
        mania_keywords = ["manic", "high", "euphoric", "grandiose", "racing thoughts"]
        if any(keyword in " ".join(symptoms) for keyword in mania_keywords):
            red_flags.append("Manic symptoms - assess for bipolar disorder")
        
        # Substance use
        if request.medical_history:
            substance_keywords = ["alcohol", "drugs", "substance", "addiction"]
            if any(keyword in " ".join(request.medical_history).lower() for keyword in substance_keywords):
                red_flags.append("Substance use history - assess for dual diagnosis")
        
        # Family history of suicide
        if request.family_history:
            if any("suicide" in history.lower() for history in request.family_history):
                red_flags.append("Family history of suicide - increased risk")
        
        return red_flags