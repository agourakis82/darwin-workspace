"""
Psychiatry Plugin - Clinical Assessment Services
Implements PHQ-9, GAD-7, and MADRS scoring algorithms
"""

import logging
from typing import List, Dict, Any, Optional
from ..models.assessments import (
    PHQ9Assessment, PHQ9Response, GAD7Assessment, GAD7Response,
    MADRSAssessment, MADRSResponse, SeverityLevel
)

logger = logging.getLogger(__name__)


class ClinicalAssessmentService:
    """Service for clinical assessment scoring and interpretation"""
    
    def __init__(self):
        self.phq9_questions = [
            "Little interest or pleasure in doing things",
            "Feeling down, depressed, or hopeless",
            "Trouble falling or staying asleep, or sleeping too much",
            "Feeling tired or having little energy",
            "Poor appetite or overeating",
            "Feeling bad about yourself - or that you are a failure or have let yourself or your family down",
            "Trouble concentrating on things, such as reading the newspaper or watching television",
            "Moving or speaking so slowly that other people could have noticed, or the opposite - being so fidgety or restless that you have been moving around a lot more than usual",
            "Thoughts that you would be better off dead, or of hurting yourself"
        ]
        
        self.phq9_responses = [
            "Not at all",
            "Several days",
            "More than half the days",
            "Nearly every day"
        ]
        
        self.gad7_questions = [
            "Feeling nervous, anxious, or on edge",
            "Not being able to stop or control worrying",
            "Worrying too much about different things",
            "Trouble relaxing",
            "Being so restless that it's hard to sit still",
            "Becoming easily annoyed or irritable",
            "Feeling afraid as if something awful might happen"
        ]
        
        self.gad7_responses = [
            "Not at all",
            "Several days",
            "More than half the days",
            "Nearly every day"
        ]
        
        self.madrs_items = [
            ("Apparent Sadness", "Despondency, gloom, despair, feeling of hopelessness"),
            ("Reported Sadness", "Feeling blue, sad, down in the dumps, depressed"),
            ("Inner Tension", "Feelings of unease, restlessness, inner turmoil"),
            ("Reduced Sleep", "Difficulty falling asleep, broken sleep, unsatisfying sleep"),
            ("Reduced Appetite", "Feeling less need for food, eating less"),
            ("Concentration Difficulties", "Difficulties collecting one's thoughts, focusing"),
            ("Lassitude", "Feeling of weariness, fatigue, lack of energy"),
            ("Inability to Feel", "Feeling of detachment, emotional numbness"),
            ("Pessimistic Thoughts", "Negative thoughts about the future, hopelessness"),
            ("Suicidal Thoughts", "Thoughts of death, suicide, or self-harm")
        ]

    def score_phq9(self, responses: List[Dict[str, Any]]) -> PHQ9Assessment:
        """Score PHQ-9 depression assessment"""
        try:
            if len(responses) != 9:
                raise ValueError("PHQ-9 requires exactly 9 responses")
            
            phq9_responses = []
            total_score = 0
            
            for i, response in enumerate(responses):
                score = response.get('score', 0)
                if not 0 <= score <= 3:
                    raise ValueError(f"PHQ-9 score must be 0-3, got {score}")
                
                phq9_responses.append(PHQ9Response(
                    question_id=i + 1,
                    score=score,
                    question_text=self.phq9_questions[i],
                    response_text=self.phq9_responses[score]
                ))
                total_score += score
            
            # Determine severity
            if total_score <= 4:
                severity = SeverityLevel.MINIMAL
                interpretation = "Minimal depression symptoms"
                recommendations = ["Continue monitoring", "Maintain healthy lifestyle"]
            elif total_score <= 9:
                severity = SeverityLevel.MILD
                interpretation = "Mild depression symptoms"
                recommendations = ["Watchful waiting", "Lifestyle interventions", "Consider therapy"]
            elif total_score <= 14:
                severity = SeverityLevel.MODERATE
                interpretation = "Moderate depression symptoms"
                recommendations = ["Psychotherapy recommended", "Consider medication", "Regular follow-up"]
            elif total_score <= 19:
                severity = SeverityLevel.MODERATELY_SEVERE
                interpretation = "Moderately severe depression symptoms"
                recommendations = ["Medication recommended", "Psychotherapy", "Close monitoring"]
            else:
                severity = SeverityLevel.SEVERE
                interpretation = "Severe depression symptoms"
                recommendations = ["Immediate treatment", "Medication + therapy", "Consider hospitalization"]
            
            # Check for suicidal ideation (question 9)
            suicidal_ideation = phq9_responses[8].score >= 1
            
            # Functional impairment (score >= 10)
            functional_impairment = total_score >= 10
            
            if suicidal_ideation:
                recommendations.append("URGENT: Assess suicide risk immediately")
            
            return PHQ9Assessment(
                responses=phq9_responses,
                total_score=total_score,
                severity=severity,
                interpretation=interpretation,
                recommendations=recommendations,
                functional_impairment=functional_impairment,
                suicidal_ideation=suicidal_ideation
            )
            
        except Exception as e:
            logger.error(f"Error scoring PHQ-9: {e}")
            raise

    def score_gad7(self, responses: List[Dict[str, Any]]) -> GAD7Assessment:
        """Score GAD-7 anxiety assessment"""
        try:
            if len(responses) != 7:
                raise ValueError("GAD-7 requires exactly 7 responses")
            
            gad7_responses = []
            total_score = 0
            
            for i, response in enumerate(responses):
                score = response.get('score', 0)
                if not 0 <= score <= 3:
                    raise ValueError(f"GAD-7 score must be 0-3, got {score}")
                
                gad7_responses.append(GAD7Response(
                    question_id=i + 1,
                    score=score,
                    question_text=self.gad7_questions[i],
                    response_text=self.gad7_responses[score]
                ))
                total_score += score
            
            # Determine severity
            if total_score <= 4:
                severity = SeverityLevel.MINIMAL
                interpretation = "Minimal anxiety symptoms"
                recommendations = ["Continue monitoring", "Stress management techniques"]
            elif total_score <= 9:
                severity = SeverityLevel.MILD
                interpretation = "Mild anxiety symptoms"
                recommendations = ["Relaxation techniques", "Consider therapy", "Lifestyle modifications"]
            elif total_score <= 14:
                severity = SeverityLevel.MODERATE
                interpretation = "Moderate anxiety symptoms"
                recommendations = ["Psychotherapy recommended", "Consider medication", "Regular follow-up"]
            else:
                severity = SeverityLevel.SEVERE
                interpretation = "Severe anxiety symptoms"
                recommendations = ["Medication recommended", "Psychotherapy", "Close monitoring"]
            
            # Functional impairment (score >= 10)
            functional_impairment = total_score >= 10
            
            return GAD7Assessment(
                responses=gad7_responses,
                total_score=total_score,
                severity=severity,
                interpretation=interpretation,
                recommendations=recommendations,
                functional_impairment=functional_impairment
            )
            
        except Exception as e:
            logger.error(f"Error scoring GAD-7: {e}")
            raise

    def score_madrs(self, responses: List[Dict[str, Any]]) -> MADRSAssessment:
        """Score MADRS depression rating scale"""
        try:
            if len(responses) != 10:
                raise ValueError("MADRS requires exactly 10 responses")
            
            madrs_responses = []
            total_score = 0
            
            for i, response in enumerate(responses):
                score = response.get('score', 0)
                if not 0 <= score <= 6:
                    raise ValueError(f"MADRS score must be 0-6, got {score}")
                
                item_name, description = self.madrs_items[i]
                madrs_responses.append(MADRSResponse(
                    item_id=i + 1,
                    score=score,
                    item_name=item_name,
                    description=description
                ))
                total_score += score
            
            # Determine severity
            if total_score <= 6:
                severity = SeverityLevel.MINIMAL
                interpretation = "Normal mood, no depression"
                recommendations = ["Continue monitoring"]
            elif total_score <= 12:
                severity = SeverityLevel.MILD
                interpretation = "Mild depression"
                recommendations = ["Watchful waiting", "Lifestyle interventions"]
            elif total_score <= 20:
                severity = SeverityLevel.MODERATE
                interpretation = "Moderate depression"
                recommendations = ["Psychotherapy recommended", "Consider medication"]
            elif total_score <= 34:
                severity = SeverityLevel.MODERATELY_SEVERE
                interpretation = "Moderately severe depression"
                recommendations = ["Medication recommended", "Psychotherapy", "Close monitoring"]
            else:
                severity = SeverityLevel.SEVERE
                interpretation = "Severe depression"
                recommendations = ["Immediate treatment", "Medication + therapy", "Consider hospitalization"]
            
            return MADRSAssessment(
                responses=madrs_responses,
                total_score=total_score,
                severity=severity,
                interpretation=interpretation,
                recommendations=recommendations
            )
            
        except Exception as e:
            logger.error(f"Error scoring MADRS: {e}")
            raise

    def get_assessment_questions(self, assessment_type: str) -> Dict[str, Any]:
        """Get questions for a specific assessment type"""
        if assessment_type.upper() == "PHQ9":
            return {
                "assessment_name": "Patient Health Questionnaire-9 (PHQ-9)",
                "description": "9-item depression screening tool",
                "questions": [
                    {
                        "id": i + 1,
                        "text": question,
                        "responses": self.phq9_responses
                    }
                    for i, question in enumerate(self.phq9_questions)
                ]
            }
        elif assessment_type.upper() == "GAD7":
            return {
                "assessment_name": "Generalized Anxiety Disorder-7 (GAD-7)",
                "description": "7-item anxiety screening tool",
                "questions": [
                    {
                        "id": i + 1,
                        "text": question,
                        "responses": self.gad7_responses
                    }
                    for i, question in enumerate(self.gad7_questions)
                ]
            }
        elif assessment_type.upper() == "MADRS":
            return {
                "assessment_name": "Montgomery-Åsberg Depression Rating Scale (MADRS)",
                "description": "10-item clinician-rated depression scale",
                "items": [
                    {
                        "id": i + 1,
                        "name": item_name,
                        "description": description,
                        "scale": "0-6 (0=none, 6=severe)"
                    }
                    for i, (item_name, description) in enumerate(self.madrs_items)
                ]
            }
        else:
            raise ValueError(f"Unknown assessment type: {assessment_type}")

    def interpret_composite_score(self, phq9_score: int, gad7_score: int) -> Dict[str, Any]:
        """Interpret composite PHQ-9 and GAD-7 scores"""
        try:
            # Common mental health conditions based on scores
            conditions = []
            
            if phq9_score >= 10 and gad7_score >= 10:
                conditions.append("Mixed anxiety and depressive disorder")
            elif phq9_score >= 10:
                conditions.append("Major depressive disorder")
            elif gad7_score >= 10:
                conditions.append("Generalized anxiety disorder")
            
            # Risk assessment
            risk_level = "low"
            if phq9_score >= 15 or gad7_score >= 15:
                risk_level = "high"
            elif phq9_score >= 10 or gad7_score >= 10:
                risk_level = "moderate"
            
            # Treatment recommendations
            recommendations = []
            if risk_level == "high":
                recommendations.extend([
                    "Immediate clinical assessment recommended",
                    "Consider medication and psychotherapy",
                    "Close monitoring required"
                ])
            elif risk_level == "moderate":
                recommendations.extend([
                    "Clinical assessment recommended",
                    "Consider psychotherapy",
                    "Regular follow-up"
                ])
            else:
                recommendations.extend([
                    "Continue monitoring",
                    "Lifestyle interventions",
                    "Watchful waiting"
                ])
            
            return {
                "composite_interpretation": f"PHQ-9: {phq9_score}, GAD-7: {gad7_score}",
                "suggested_conditions": conditions,
                "risk_level": risk_level,
                "recommendations": recommendations,
                "requires_immediate_attention": phq9_score >= 15 or gad7_score >= 15
            }
            
        except Exception as e:
            logger.error(f"Error interpreting composite score: {e}")
            raise

    def score_panss(self, responses: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Score PANSS (Positive and Negative Syndrome Scale) for schizophrenia"""
        try:
            if len(responses) != 30:
                raise ValueError("PANSS requires exactly 30 responses")
            
            # PANSS subscales
            positive_items = list(range(1, 8))  # Items 1-7
            negative_items = list(range(8, 15))  # Items 8-14
            general_items = list(range(15, 31))  # Items 15-30
            
            positive_score = sum(responses[i-1]['score'] for i in positive_items)
            negative_score = sum(responses[i-1]['score'] for i in negative_items)
            general_score = sum(responses[i-1]['score'] for i in general_items)
            total_score = positive_score + negative_score + general_score
            
            # Determine severity
            if total_score <= 58:
                severity = "minimal"
            elif total_score <= 75:
                severity = "mild"
            elif total_score <= 95:
                severity = "moderate"
            elif total_score <= 116:
                severity = "moderately_severe"
            else:
                severity = "severe"
            
            return {
                "positive_score": positive_score,
                "negative_score": negative_score,
                "general_score": general_score,
                "total_score": total_score,
                "severity": severity,
                "interpretation": f"PANSS total score: {total_score} ({severity} symptoms)",
                "recommendations": self._get_panss_recommendations(severity)
            }
            
        except Exception as e:
            logger.error(f"Error scoring PANSS: {e}")
            raise

    def score_ymrs(self, responses: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Score YMRS (Young Mania Rating Scale) for bipolar disorder"""
        try:
            if len(responses) != 11:
                raise ValueError("YMRS requires exactly 11 responses")
            
            total_score = sum(response['score'] for response in responses)
            
            # Determine severity
            if total_score <= 12:
                severity = "minimal"
            elif total_score <= 20:
                severity = "mild"
            elif total_score <= 30:
                severity = "moderate"
            else:
                severity = "severe"
            
            return {
                "total_score": total_score,
                "severity": severity,
                "interpretation": f"YMRS total score: {total_score} ({severity} mania symptoms)",
                "recommendations": self._get_ymrs_recommendations(severity)
            }
            
        except Exception as e:
            logger.error(f"Error scoring YMRS: {e}")
            raise

    def score_ham_d(self, responses: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Score HAM-D (Hamilton Depression Rating Scale)"""
        try:
            if len(responses) != 17:
                raise ValueError("HAM-D requires exactly 17 responses")
            
            total_score = sum(response['score'] for response in responses)
            
            # Determine severity
            if total_score <= 7:
                severity = "normal"
            elif total_score <= 13:
                severity = "mild"
            elif total_score <= 18:
                severity = "moderate"
            elif total_score <= 24:
                severity = "severe"
            else:
                severity = "very_severe"
            
            return {
                "total_score": total_score,
                "severity": severity,
                "interpretation": f"HAM-D total score: {total_score} ({severity} depression)",
                "recommendations": self._get_ham_d_recommendations(severity)
            }
            
        except Exception as e:
            logger.error(f"Error scoring HAM-D: {e}")
            raise

    def score_ham_a(self, responses: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Score HAM-A (Hamilton Anxiety Rating Scale)"""
        try:
            if len(responses) != 14:
                raise ValueError("HAM-A requires exactly 14 responses")
            
            total_score = sum(response['score'] for response in responses)
            
            # Determine severity
            if total_score <= 7:
                severity = "minimal"
            elif total_score <= 14:
                severity = "mild"
            elif total_score <= 21:
                severity = "moderate"
            elif total_score <= 28:
                severity = "severe"
            else:
                severity = "very_severe"
            
            return {
                "total_score": total_score,
                "severity": severity,
                "interpretation": f"HAM-A total score: {total_score} ({severity} anxiety)",
                "recommendations": self._get_ham_a_recommendations(severity)
            }
            
        except Exception as e:
            logger.error(f"Error scoring HAM-A: {e}")
            raise

    def _get_panss_recommendations(self, severity: str) -> List[str]:
        """Get treatment recommendations based on PANSS severity"""
        recommendations = {
            "minimal": ["Continue current treatment", "Regular monitoring"],
            "mild": ["Consider medication adjustment", "Psychosocial interventions"],
            "moderate": ["Medication review", "Intensive psychosocial support"],
            "moderately_severe": ["Medication optimization", "Crisis intervention planning"],
            "severe": ["Immediate medication review", "Consider hospitalization", "Crisis intervention"]
        }
        return recommendations.get(severity, ["Clinical assessment recommended"])

    def _get_ymrs_recommendations(self, severity: str) -> List[str]:
        """Get treatment recommendations based on YMRS severity"""
        recommendations = {
            "minimal": ["Continue current treatment", "Monitor for mood changes"],
            "mild": ["Consider mood stabilizer adjustment", "Psychoeducation"],
            "moderate": ["Medication optimization", "Close monitoring"],
            "severe": ["Immediate medication review", "Consider hospitalization", "Crisis intervention"]
        }
        return recommendations.get(severity, ["Clinical assessment recommended"])

    def _get_ham_d_recommendations(self, severity: str) -> List[str]:
        """Get treatment recommendations based on HAM-D severity"""
        recommendations = {
            "normal": ["Continue monitoring", "Maintain healthy lifestyle"],
            "mild": ["Watchful waiting", "Lifestyle interventions"],
            "moderate": ["Psychotherapy recommended", "Consider medication"],
            "severe": ["Medication recommended", "Psychotherapy", "Close monitoring"],
            "very_severe": ["Immediate treatment", "Medication + therapy", "Consider hospitalization"]
        }
        return recommendations.get(severity, ["Clinical assessment recommended"])

    def _get_ham_a_recommendations(self, severity: str) -> List[str]:
        """Get treatment recommendations based on HAM-A severity"""
        recommendations = {
            "minimal": ["Continue monitoring", "Stress management"],
            "mild": ["Relaxation techniques", "Consider therapy"],
            "moderate": ["Psychotherapy recommended", "Consider medication"],
            "severe": ["Medication recommended", "Psychotherapy", "Close monitoring"],
            "very_severe": ["Immediate treatment", "Medication + therapy", "Crisis intervention"]
        }
        return recommendations.get(severity, ["Clinical assessment recommended"])

    def get_all_assessment_types(self) -> Dict[str, Any]:
        """Get information about all available assessment types"""
        return {
            "phq9": {
                "name": "Patient Health Questionnaire-9 (PHQ-9)",
                "description": "9-item depression screening tool",
                "items": 9,
                "scale": "0-3",
                "time_to_complete": "2-3 minutes"
            },
            "gad7": {
                "name": "Generalized Anxiety Disorder-7 (GAD-7)",
                "description": "7-item anxiety screening tool",
                "items": 7,
                "scale": "0-3",
                "time_to_complete": "1-2 minutes"
            },
            "madrs": {
                "name": "Montgomery-Åsberg Depression Rating Scale (MADRS)",
                "description": "10-item clinician-rated depression scale",
                "items": 10,
                "scale": "0-6",
                "time_to_complete": "10-15 minutes"
            },
            "panss": {
                "name": "Positive and Negative Syndrome Scale (PANSS)",
                "description": "30-item schizophrenia assessment scale",
                "items": 30,
                "scale": "1-7",
                "time_to_complete": "30-45 minutes"
            },
            "ymrs": {
                "name": "Young Mania Rating Scale (YMRS)",
                "description": "11-item mania assessment scale",
                "items": 11,
                "scale": "0-4",
                "time_to_complete": "15-20 minutes"
            },
            "ham_d": {
                "name": "Hamilton Depression Rating Scale (HAM-D)",
                "description": "17-item clinician-rated depression scale",
                "items": 17,
                "scale": "0-4",
                "time_to_complete": "20-30 minutes"
            },
            "ham_a": {
                "name": "Hamilton Anxiety Rating Scale (HAM-A)",
                "description": "14-item clinician-rated anxiety scale",
                "items": 14,
                "scale": "0-4",
                "time_to_complete": "15-20 minutes"
            }
        }

    def generate_clinical_summary(self, assessments: Dict[str, Any]) -> Dict[str, Any]:
        """Generate a comprehensive clinical summary from multiple assessments"""
        try:
            summary = {
                "assessment_date": assessments.get("date", "Unknown"),
                "total_assessments": len(assessments.get("scores", {})),
                "primary_concerns": [],
                "severity_levels": {},
                "risk_factors": [],
                "treatment_recommendations": [],
                "follow_up_plan": []
            }
            
            scores = assessments.get("scores", {})
            
            # Analyze each assessment
            for assessment_type, score_data in scores.items():
                severity = score_data.get("severity", "unknown")
                summary["severity_levels"][assessment_type] = severity
                
                # Identify primary concerns
                if severity in ["moderate", "moderately_severe", "severe", "very_severe"]:
                    summary["primary_concerns"].append(f"{assessment_type.upper()}: {severity}")
                
                # Extract recommendations
                recommendations = score_data.get("recommendations", [])
                summary["treatment_recommendations"].extend(recommendations)
            
            # Determine overall risk level
            high_severity_count = sum(1 for severity in summary["severity_levels"].values() 
                                    if severity in ["severe", "very_severe"])
            
            if high_severity_count > 0:
                summary["overall_risk"] = "high"
                summary["risk_factors"].append("Multiple severe symptoms present")
            elif any(severity in ["moderate", "moderately_severe"] for severity in summary["severity_levels"].values()):
                summary["overall_risk"] = "moderate"
            else:
                summary["overall_risk"] = "low"
            
            # Generate follow-up plan
            if summary["overall_risk"] == "high":
                summary["follow_up_plan"] = [
                    "Immediate clinical assessment",
                    "Weekly monitoring",
                    "Crisis intervention planning"
                ]
            elif summary["overall_risk"] == "moderate":
                summary["follow_up_plan"] = [
                    "Clinical assessment within 1 week",
                    "Bi-weekly monitoring",
                    "Treatment plan development"
                ]
            else:
                summary["follow_up_plan"] = [
                    "Monthly monitoring",
                    "Lifestyle interventions",
                    "Watchful waiting"
                ]
            
            return summary
            
        except Exception as e:
            logger.error(f"Error generating clinical summary: {e}")
            raise