"""
Psychiatry Plugin - Mental Health NLP Service
Integrates Mental-BERT and Clinical-BERT for sentiment analysis
"""

import logging
import re
from typing import Dict, List, Any, Optional
import numpy as np
from ..models.assessments import MentalHealthSentiment, SentimentAnalysisRequest

logger = logging.getLogger(__name__)


class MentalNLPService:
    """Service for mental health natural language processing"""
    
    def __init__(self):
        self.mental_health_keywords = {
            "depression": [
                "depressed", "sad", "hopeless", "worthless", "empty", "numb",
                "suicidal", "death", "die", "kill myself", "end it all",
                "can't go on", "no point", "meaningless", "useless"
            ],
            "anxiety": [
                "anxious", "worried", "nervous", "panic", "fear", "scared",
                "overwhelmed", "stressed", "tense", "restless", "on edge",
                "can't relax", "racing thoughts", "catastrophizing"
            ],
            "trauma": [
                "trauma", "ptsd", "flashback", "nightmare", "triggered",
                "dissociation", "numb", "hypervigilant", "startled",
                "avoidance", "re-experiencing"
            ],
            "substance_use": [
                "drinking", "alcohol", "drugs", "using", "addiction",
                "withdrawal", "craving", "relapse", "sober", "clean"
            ],
            "psychosis": [
                "hearing voices", "delusions", "hallucinations", "paranoid",
                "conspiracy", "being watched", "special powers", "reality"
            ],
            "mania": [
                "manic", "high", "euphoric", "invincible", "grandiose",
                "racing thoughts", "sleepless", "impulsive", "spending"
            ],
            "eating_disorders": [
                "anorexia", "bulimia", "binge", "purge", "body image",
                "weight", "food", "starving", "overeating"
            ]
        }
        
        self.risk_factors = [
            "suicide", "kill", "death", "die", "end it", "no point",
            "hopeless", "worthless", "burden", "better off dead"
        ]
        
        self.protective_factors = [
            "hope", "future", "family", "children", "support", "therapy",
            "medication", "getting better", "recovery", "strength"
        ]
        
        # Simple sentiment analysis (in production, would use Mental-BERT)
        self.positive_words = [
            "good", "great", "excellent", "wonderful", "amazing", "happy",
            "joy", "pleasure", "content", "satisfied", "hopeful", "optimistic"
        ]
        
        self.negative_words = [
            "bad", "terrible", "awful", "horrible", "sad", "depressed",
            "angry", "frustrated", "hopeless", "worthless", "empty", "numb"
        ]

    def analyze_sentiment(self, request: SentimentAnalysisRequest) -> MentalHealthSentiment:
        """Analyze mental health sentiment from text"""
        try:
            text = request.text.lower()
            
            # Basic sentiment analysis (would be replaced with Mental-BERT in production)
            positive_score = sum(1 for word in self.positive_words if word in text)
            negative_score = sum(1 for word in self.negative_words if word in text)
            
            # Normalize scores
            total_words = len(text.split())
            if total_words > 0:
                positive_score = positive_score / total_words
                negative_score = negative_score / total_words
            
            # Determine overall sentiment
            if positive_score > negative_score:
                overall_sentiment = "positive"
            elif negative_score > positive_score:
                overall_sentiment = "negative"
            else:
                overall_sentiment = "neutral"
            
            # Detect mental health indicators
            mental_health_indicators = []
            for condition, keywords in self.mental_health_keywords.items():
                if any(keyword in text for keyword in keywords):
                    mental_health_indicators.append(condition)
            
            # Risk assessment
            risk_factors = []
            if request.include_risk_assessment:
                for risk_word in self.risk_factors:
                    if risk_word in text:
                        risk_factors.append(risk_word)
            
            # Protective factors
            protective_factors = []
            for protective_word in self.protective_factors:
                if protective_word in text:
                    protective_factors.append(protective_word)
            
            # Calculate confidence based on keyword matches and text length
            confidence = min(0.9, 0.3 + (len(mental_health_indicators) * 0.1) + (len(text.split()) * 0.001))
            
            return MentalHealthSentiment(
                overall_sentiment=overall_sentiment,
                sentiment_scores={
                    "positive": positive_score,
                    "negative": negative_score,
                    "neutral": 1.0 - positive_score - negative_score
                },
                mental_health_indicators=mental_health_indicators,
                risk_factors=risk_factors,
                protective_factors=protective_factors,
                confidence=confidence
            )
            
        except Exception as e:
            logger.error(f"Error analyzing sentiment: {e}")
            raise

    def extract_clinical_insights(self, text: str) -> Dict[str, Any]:
        """Extract clinical insights from text"""
        try:
            insights = {
                "symptom_severity": "unknown",
                "functional_impact": "unknown",
                "treatment_mentions": [],
                "social_support": "unknown",
                "coping_strategies": [],
                "medication_mentions": []
            }
            
            text_lower = text.lower()
            
            # Symptom severity indicators
            severity_indicators = {
                "mild": ["slightly", "a bit", "somewhat", "minor"],
                "moderate": ["moderately", "fairly", "quite", "noticeable"],
                "severe": ["extremely", "very", "intense", "overwhelming", "unbearable"]
            }
            
            for severity, indicators in severity_indicators.items():
                if any(indicator in text_lower for indicator in indicators):
                    insights["symptom_severity"] = severity
                    break
            
            # Functional impact
            functional_impact_words = [
                "can't work", "can't sleep", "can't eat", "can't concentrate",
                "can't function", "can't get out of bed", "can't socialize"
            ]
            
            if any(impact in text_lower for impact in functional_impact_words):
                insights["functional_impact"] = "significant"
            
            # Treatment mentions
            treatment_keywords = [
                "therapy", "counseling", "medication", "antidepressant",
                "anxiolytic", "psychiatrist", "psychologist", "treatment"
            ]
            
            for keyword in treatment_keywords:
                if keyword in text_lower:
                    insights["treatment_mentions"].append(keyword)
            
            # Social support
            support_keywords = [
                "family", "friends", "support", "loved ones", "partner",
                "spouse", "children", "support group"
            ]
            
            if any(keyword in text_lower for keyword in support_keywords):
                insights["social_support"] = "present"
            
            # Coping strategies
            coping_keywords = [
                "exercise", "meditation", "breathing", "relaxation",
                "hobbies", "music", "reading", "walking", "yoga"
            ]
            
            for keyword in coping_keywords:
                if keyword in text_lower:
                    insights["coping_strategies"].append(keyword)
            
            # Medication mentions
            medication_patterns = [
                r"\b(?:lexapro|escitalopram|prozac|fluoxetine|zoloft|sertraline)\b",
                r"\b(?:xanax|alprazolam|klonopin|clonazepam|ativan|lorazepam)\b",
                r"\b(?:wellbutrin|bupropion|cymbalta|duloxetine)\b"
            ]
            
            for pattern in medication_patterns:
                matches = re.findall(pattern, text_lower)
                insights["medication_mentions"].extend(matches)
            
            return insights
            
        except Exception as e:
            logger.error(f"Error extracting clinical insights: {e}")
            raise

    def detect_crisis_language(self, text: str) -> Dict[str, Any]:
        """Detect crisis language and suicide risk"""
        try:
            crisis_indicators = {
                "immediate_risk": [
                    "kill myself", "end it all", "suicide", "kill me",
                    "better off dead", "want to die", "end my life"
                ],
                "moderate_risk": [
                    "hopeless", "worthless", "no point", "can't go on",
                    "burden", "everyone would be better without me"
                ],
                "passive_ideation": [
                    "don't want to wake up", "wish I was dead",
                    "not worth living", "life is meaningless"
                ]
            }
            
            text_lower = text.lower()
            detected_risks = []
            
            for risk_level, indicators in crisis_indicators.items():
                for indicator in indicators:
                    if indicator in text_lower:
                        detected_risks.append(risk_level)
                        break
            
            # Calculate risk score
            risk_score = 0
            if "immediate_risk" in detected_risks:
                risk_score = 3
            elif "moderate_risk" in detected_risks:
                risk_score = 2
            elif "passive_ideation" in detected_risks:
                risk_score = 1
            
            return {
                "risk_level": detected_risks,
                "risk_score": risk_score,
                "requires_immediate_intervention": risk_score >= 2,
                "recommendations": self._get_crisis_recommendations(risk_score)
            }
            
        except Exception as e:
            logger.error(f"Error detecting crisis language: {e}")
            raise

    def _get_crisis_recommendations(self, risk_score: int) -> List[str]:
        """Get crisis intervention recommendations based on risk score"""
        if risk_score >= 3:
            return [
                "URGENT: Immediate crisis intervention required",
                "Contact emergency services (911)",
                "Do not leave person alone",
                "Remove means of self-harm",
                "Contact crisis hotline immediately"
            ]
        elif risk_score >= 2:
            return [
                "High risk - immediate assessment needed",
                "Contact mental health professional immediately",
                "Consider hospitalization",
                "Develop safety plan",
                "Increase monitoring and support"
            ]
        elif risk_score >= 1:
            return [
                "Moderate risk - clinical assessment recommended",
                "Schedule appointment with mental health professional",
                "Develop safety plan",
                "Increase support and monitoring",
                "Consider crisis hotline for support"
            ]
        else:
            return [
                "Continue monitoring",
                "Regular follow-up recommended",
                "Provide support and resources"
            ]

    def generate_clinical_summary(self, sentiment: MentalHealthSentiment, insights: Dict[str, Any], crisis: Dict[str, Any]) -> str:
        """Generate a clinical summary from analysis results"""
        try:
            summary_parts = []
            
            # Overall sentiment
            summary_parts.append(f"Overall sentiment: {sentiment.overall_sentiment}")
            
            # Mental health indicators
            if sentiment.mental_health_indicators:
                indicators_str = ", ".join(sentiment.mental_health_indicators)
                summary_parts.append(f"Mental health indicators: {indicators_str}")
            
            # Risk assessment
            if crisis["risk_score"] > 0:
                summary_parts.append(f"Risk level: {crisis['risk_score']}/3")
                if crisis["requires_immediate_intervention"]:
                    summary_parts.append("URGENT: Immediate intervention required")
            
            # Functional impact
            if insights["functional_impact"] != "unknown":
                summary_parts.append(f"Functional impact: {insights['functional_impact']}")
            
            # Treatment mentions
            if insights["treatment_mentions"]:
                treatments_str = ", ".join(insights["treatment_mentions"])
                summary_parts.append(f"Treatment mentions: {treatments_str}")
            
            # Social support
            if insights["social_support"] != "unknown":
                summary_parts.append(f"Social support: {insights['social_support']}")
            
            return ". ".join(summary_parts) + "."
            
        except Exception as e:
            logger.error(f"Error generating clinical summary: {e}")
            raise