"""
Solar Effects Predictor Service for Heliobiology Plugin

This service predicts biological and health effects based on solar activity
forecasts, historical correlations, and individual sensitivity profiles.
"""

import logging
from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass
from enum import Enum
import numpy as np
from datetime import datetime, timedelta
import statistics
from ..services.biological_correlations import BiologicalSystem, BiologicalEffect, CorrelationStrength

logger = logging.getLogger(__name__)

class PredictionConfidence(Enum):
    """Prediction confidence levels"""
    LOW = "low"
    MODERATE = "moderate"
    HIGH = "high"
    VERY_HIGH = "very_high"

class HealthRiskLevel(Enum):
    """Health risk levels"""
    MINIMAL = "minimal"
    LOW = "low"
    MODERATE = "moderate"
    HIGH = "high"
    CRITICAL = "critical"

@dataclass
class SolarEffectPrediction:
    """Prediction of solar activity effects"""
    prediction_id: str
    solar_parameter: str
    predicted_value: float
    biological_system: BiologicalSystem
    predicted_effect: str
    effect_magnitude: float
    confidence: PredictionConfidence
    risk_level: HealthRiskLevel
    time_window: Tuple[datetime, datetime]
    individual_factors: Dict[str, Any]
    mitigation_strategies: List[str]
    monitoring_recommendations: List[str]

@dataclass
class HealthForecast:
    """Health forecast based on solar activity"""
    forecast_period: str
    overall_risk_level: HealthRiskLevel
    system_specific_risks: Dict[str, HealthRiskLevel]
    predicted_effects: List[SolarEffectPrediction]
    preventive_measures: List[str]
    emergency_preparedness: List[str]
    confidence_score: float
    forecast_date: datetime

class SolarEffectsPredictorService:
    """Service for predicting solar activity effects on health"""
    
    def __init__(self):
        self.prediction_models = self._initialize_prediction_models()
        self.risk_thresholds = self._initialize_risk_thresholds()
        self.mitigation_strategies = self._initialize_mitigation_strategies()
        self.individual_factors = self._initialize_individual_factors()
        self.historical_patterns = self._initialize_historical_patterns()
        
    def _initialize_prediction_models(self) -> Dict[str, Dict[str, Any]]:
        """Initialize prediction models for different biological systems"""
        return {
            "circadian_rhythm": {
                "sunspot_number": {
                    "model_type": "linear",
                    "coefficient": -0.3,
                    "threshold": 50,
                    "lag_hours": 2,
                    "duration_hours": 24
                },
                "geomagnetic_activity": {
                    "model_type": "exponential",
                    "coefficient": -0.4,
                    "threshold": 3.0,
                    "lag_hours": 1,
                    "duration_hours": 12
                }
            },
            "cardiovascular": {
                "sunspot_number": {
                    "model_type": "linear",
                    "coefficient": 0.2,
                    "threshold": 30,
                    "lag_hours": 6,
                    "duration_hours": 48
                },
                "geomagnetic_activity": {
                    "model_type": "quadratic",
                    "coefficient": 0.3,
                    "threshold": 2.0,
                    "lag_hours": 4,
                    "duration_hours": 24
                }
            },
            "neurological": {
                "geomagnetic_activity": {
                    "model_type": "exponential",
                    "coefficient": 0.4,
                    "threshold": 2.5,
                    "lag_hours": 1,
                    "duration_hours": 6
                },
                "solar_flares": {
                    "model_type": "step",
                    "coefficient": 0.35,
                    "threshold": 1.0,
                    "lag_hours": 0,
                    "duration_hours": 12
                }
            },
            "immune_system": {
                "sunspot_number": {
                    "model_type": "linear",
                    "coefficient": -0.2,
                    "threshold": 40,
                    "lag_hours": 12,
                    "duration_hours": 72
                },
                "geomagnetic_activity": {
                    "model_type": "exponential",
                    "coefficient": -0.3,
                    "threshold": 2.5,
                    "lag_hours": 8,
                    "duration_hours": 48
                }
            }
        }
    
    def _initialize_risk_thresholds(self) -> Dict[str, Dict[str, float]]:
        """Initialize risk thresholds for different parameters"""
        return {
            "sunspot_number": {
                "minimal": 0,
                "low": 30,
                "moderate": 60,
                "high": 100,
                "critical": 150
            },
            "geomagnetic_activity": {
                "minimal": 0,
                "low": 2.0,
                "moderate": 4.0,
                "high": 6.0,
                "critical": 8.0
            },
            "solar_flux": {
                "minimal": 70,
                "low": 100,
                "moderate": 150,
                "high": 200,
                "critical": 250
            },
            "solar_wind_speed": {
                "minimal": 300,
                "low": 400,
                "high": 600,
                "moderate": 500,
                "critical": 800
            }
        }
    
    def _initialize_mitigation_strategies(self) -> Dict[str, List[str]]:
        """Initialize mitigation strategies for different risk levels"""
        return {
            "circadian_rhythm": {
                "minimal": ["Maintain regular sleep schedule"],
                "low": ["Use blackout curtains", "Avoid blue light before bed"],
                "moderate": ["Melatonin supplementation", "Light therapy"],
                "high": ["Strict sleep hygiene", "Professional consultation"],
                "critical": ["Medical intervention", "Sleep study evaluation"]
            },
            "cardiovascular": {
                "minimal": ["Regular exercise", "Healthy diet"],
                "low": ["Monitor blood pressure", "Reduce stress"],
                "moderate": ["Increase hydration", "Limit caffeine"],
                "high": ["Frequent vital signs monitoring", "Medication review"],
                "critical": ["Emergency medical evaluation", "Cardiac monitoring"]
            },
            "neurological": {
                "minimal": ["Stress management", "Adequate sleep"],
                "low": ["Avoid triggers", "Stay hydrated"],
                "moderate": ["Headache prevention", "Cognitive rest"],
                "high": ["Neurological monitoring", "Medication adjustment"],
                "critical": ["Emergency evaluation", "Neurological consultation"]
            },
            "immune_system": {
                "minimal": ["Balanced nutrition", "Regular exercise"],
                "low": ["Vitamin supplementation", "Adequate rest"],
                "moderate": ["Immune support", "Avoid crowds"],
                "high": ["Medical monitoring", "Preventive measures"],
                "critical": ["Isolation protocols", "Medical intervention"]
            }
        }
    
    def _initialize_individual_factors(self) -> Dict[str, Dict[str, float]]:
        """Initialize individual sensitivity factors"""
        return {
            "age": {
                "pediatric": 1.5,  # Children more sensitive
                "adult": 1.0,
                "elderly": 1.3  # Elderly more sensitive
            },
            "gender": {
                "male": 1.0,
                "female": 1.2  # Females slightly more sensitive
            },
            "health_conditions": {
                "cardiovascular_disease": 1.5,
                "neurological_disorders": 1.4,
                "immune_disorders": 1.3,
                "mental_health_conditions": 1.2,
                "chronic_fatigue": 1.6,
                "migraine": 1.4
            },
            "medications": {
                "anticoagulants": 1.2,
                "antihypertensives": 1.1,
                "psychiatric_medications": 1.3,
                "immunosuppressants": 1.4
            },
            "lifestyle": {
                "high_stress": 1.3,
                "poor_sleep": 1.2,
                "sedentary": 1.1,
                "smoking": 1.2,
                "alcohol_use": 1.1
            }
        }
    
    def _initialize_historical_patterns(self) -> Dict[str, Dict[str, Any]]:
        """Initialize historical patterns for prediction validation"""
        return {
            "seasonal_patterns": {
                "spring": {"sensitivity_multiplier": 1.1, "common_effects": ["circadian_rhythm", "immune_system"]},
                "summer": {"sensitivity_multiplier": 1.0, "common_effects": ["cardiovascular", "neurological"]},
                "autumn": {"sensitivity_multiplier": 1.2, "common_effects": ["circadian_rhythm", "immune_system"]},
                "winter": {"sensitivity_multiplier": 1.3, "common_effects": ["circadian_rhythm", "immune_system", "neurological"]}
            },
            "solar_cycle_patterns": {
                "solar_minimum": {"sensitivity_multiplier": 0.8, "dominant_effects": ["immune_system"]},
                "solar_maximum": {"sensitivity_multiplier": 1.2, "dominant_effects": ["cardiovascular", "neurological"]},
                "rising_phase": {"sensitivity_multiplier": 1.1, "dominant_effects": ["circadian_rhythm", "cardiovascular"]},
                "declining_phase": {"sensitivity_multiplier": 1.0, "dominant_effects": ["immune_system", "neurological"]}
            }
        }
    
    def predict_solar_effects(
        self,
        solar_forecast: Dict[str, Any],
        individual_profile: Dict[str, Any],
        prediction_horizon: str = "7_days"
    ) -> HealthForecast:
        """
        Predict health effects based on solar activity forecast
        
        Args:
            solar_forecast: Solar activity forecast data
            individual_profile: Individual health and sensitivity profile
            prediction_horizon: Time horizon for prediction
            
        Returns:
            Health forecast with predicted effects and recommendations
        """
        try:
            # Calculate individual sensitivity factor
            sensitivity_factor = self._calculate_sensitivity_factor(individual_profile)
            
            # Get prediction time window
            time_window = self._get_prediction_time_window(prediction_horizon)
            
            # Predict effects for each biological system
            predicted_effects = []
            system_risks = {}
            
            for system in BiologicalSystem:
                system_predictions = self._predict_system_effects(
                    system, solar_forecast, individual_profile, sensitivity_factor, time_window
                )
                predicted_effects.extend(system_predictions)
                
                # Calculate system-specific risk level
                system_risk = self._calculate_system_risk(system_predictions)
                system_risks[system.value] = system_risk
            
            # Calculate overall risk level
            overall_risk = self._calculate_overall_risk(system_risks)
            
            # Generate preventive measures
            preventive_measures = self._generate_preventive_measures(system_risks, individual_profile)
            
            # Generate emergency preparedness recommendations
            emergency_preparedness = self._generate_emergency_preparedness(overall_risk, system_risks)
            
            # Calculate confidence score
            confidence_score = self._calculate_confidence_score(solar_forecast, predicted_effects)
            
            return HealthForecast(
                forecast_period=prediction_horizon,
                overall_risk_level=overall_risk,
                system_specific_risks=system_risks,
                predicted_effects=predicted_effects,
                preventive_measures=preventive_measures,
                emergency_preparedness=emergency_preparedness,
                confidence_score=confidence_score,
                forecast_date=datetime.now()
            )
            
        except Exception as e:
            logger.error(f"Error predicting solar effects: {e}")
            raise
    
    def _calculate_sensitivity_factor(self, individual_profile: Dict[str, Any]) -> float:
        """Calculate individual sensitivity factor"""
        base_sensitivity = 1.0
        
        # Age factor
        age = individual_profile.get("age", 30)
        if age < 18:
            age_factor = self.individual_factors["age"]["pediatric"]
        elif age > 65:
            age_factor = self.individual_factors["age"]["elderly"]
        else:
            age_factor = self.individual_factors["age"]["adult"]
        
        # Gender factor
        gender = individual_profile.get("gender", "unknown")
        gender_factor = self.individual_factors["gender"].get(gender, 1.0)
        
        # Health conditions factor
        health_conditions = individual_profile.get("health_conditions", [])
        health_factor = 1.0
        for condition in health_conditions:
            condition_factor = self.individual_factors["health_conditions"].get(condition, 1.0)
            health_factor *= condition_factor
        
        # Medications factor
        medications = individual_profile.get("medications", [])
        medication_factor = 1.0
        for medication in medications:
            med_factor = self.individual_factors["medications"].get(medication, 1.0)
            medication_factor *= med_factor
        
        # Lifestyle factor
        lifestyle_factors = individual_profile.get("lifestyle_factors", [])
        lifestyle_factor = 1.0
        for factor in lifestyle_factors:
            factor_value = self.individual_factors["lifestyle"].get(factor, 1.0)
            lifestyle_factor *= factor_value
        
        # Seasonal factor
        current_month = datetime.now().month
        if current_month in [3, 4, 5]:  # Spring
            seasonal_factor = self.historical_patterns["seasonal_patterns"]["spring"]["sensitivity_multiplier"]
        elif current_month in [6, 7, 8]:  # Summer
            seasonal_factor = self.historical_patterns["seasonal_patterns"]["summer"]["sensitivity_multiplier"]
        elif current_month in [9, 10, 11]:  # Autumn
            seasonal_factor = self.historical_patterns["seasonal_patterns"]["autumn"]["sensitivity_multiplier"]
        else:  # Winter
            seasonal_factor = self.historical_patterns["seasonal_patterns"]["winter"]["sensitivity_multiplier"]
        
        # Calculate total sensitivity factor
        total_sensitivity = (base_sensitivity * age_factor * gender_factor * 
                           health_factor * medication_factor * lifestyle_factor * seasonal_factor)
        
        return min(total_sensitivity, 3.0)  # Cap at 3.0
    
    def _get_prediction_time_window(self, prediction_horizon: str) -> Tuple[datetime, datetime]:
        """Get prediction time window"""
        start_time = datetime.now()
        
        if prediction_horizon == "1_day":
            end_time = start_time + timedelta(days=1)
        elif prediction_horizon == "3_days":
            end_time = start_time + timedelta(days=3)
        elif prediction_horizon == "7_days":
            end_time = start_time + timedelta(days=7)
        elif prediction_horizon == "14_days":
            end_time = start_time + timedelta(days=14)
        else:
            end_time = start_time + timedelta(days=7)  # Default
        
        return (start_time, end_time)
    
    def _predict_system_effects(
        self,
        system: BiologicalSystem,
        solar_forecast: Dict[str, Any],
        individual_profile: Dict[str, Any],
        sensitivity_factor: float,
        time_window: Tuple[datetime, datetime]
    ) -> List[SolarEffectPrediction]:
        """Predict effects for a specific biological system"""
        predictions = []
        
        # Get prediction models for this system
        system_models = self.prediction_models.get(system.value, {})
        
        for solar_param, predicted_value in solar_forecast.items():
            if solar_param in system_models:
                model = system_models[solar_param]
                
                # Calculate predicted effect magnitude
                effect_magnitude = self._calculate_effect_magnitude(
                    predicted_value, model, sensitivity_factor
                )
                
                # Determine confidence level
                confidence = self._determine_prediction_confidence(
                    predicted_value, model, solar_param
                )
                
                # Determine risk level
                risk_level = self._determine_risk_level(solar_param, predicted_value)
                
                # Generate prediction
                prediction = SolarEffectPrediction(
                    prediction_id=f"{system.value}_{solar_param}_{datetime.now().strftime('%Y%m%d_%H%M')}",
                    solar_parameter=solar_param,
                    predicted_value=predicted_value,
                    biological_system=system,
                    predicted_effect=self._get_predicted_effect_description(system, solar_param, effect_magnitude),
                    effect_magnitude=effect_magnitude,
                    confidence=confidence,
                    risk_level=risk_level,
                    time_window=time_window,
                    individual_factors=individual_profile,
                    mitigation_strategies=self._get_mitigation_strategies(system, risk_level),
                    monitoring_recommendations=self._get_monitoring_recommendations(system, risk_level)
                )
                
                predictions.append(prediction)
        
        return predictions
    
    def _calculate_effect_magnitude(
        self,
        predicted_value: float,
        model: Dict[str, Any],
        sensitivity_factor: float
    ) -> float:
        """Calculate predicted effect magnitude"""
        coefficient = model["coefficient"]
        threshold = model["threshold"]
        
        # Apply model type
        if model["model_type"] == "linear":
            effect = coefficient * (predicted_value - threshold)
        elif model["model_type"] == "exponential":
            effect = coefficient * np.exp((predicted_value - threshold) / 10)
        elif model["model_type"] == "quadratic":
            effect = coefficient * ((predicted_value - threshold) ** 2) / 100
        elif model["model_type"] == "step":
            effect = coefficient if predicted_value > threshold else 0
        else:
            effect = coefficient * (predicted_value - threshold)
        
        # Apply sensitivity factor
        effect *= sensitivity_factor
        
        return max(0, effect)  # Ensure non-negative
    
    def _determine_prediction_confidence(
        self,
        predicted_value: float,
        model: Dict[str, Any],
        solar_param: str
    ) -> PredictionConfidence:
        """Determine prediction confidence level"""
        # Base confidence on model reliability and data quality
        base_confidence = 0.7
        
        # Adjust based on parameter type
        if solar_param == "sunspot_number":
            base_confidence += 0.1  # Well-studied parameter
        elif solar_param == "geomagnetic_activity":
            base_confidence += 0.05  # Moderately studied
        
        # Adjust based on prediction magnitude
        if predicted_value > model.get("threshold", 0) * 2:
            base_confidence -= 0.1  # Less confident for extreme values
        
        # Determine confidence level
        if base_confidence >= 0.9:
            return PredictionConfidence.VERY_HIGH
        elif base_confidence >= 0.8:
            return PredictionConfidence.HIGH
        elif base_confidence >= 0.7:
            return PredictionConfidence.MODERATE
        else:
            return PredictionConfidence.LOW
    
    def _determine_risk_level(self, solar_param: str, predicted_value: float) -> HealthRiskLevel:
        """Determine health risk level based on predicted value"""
        thresholds = self.risk_thresholds.get(solar_param, {})
        
        if predicted_value >= thresholds.get("critical", float('inf')):
            return HealthRiskLevel.CRITICAL
        elif predicted_value >= thresholds.get("high", float('inf')):
            return HealthRiskLevel.HIGH
        elif predicted_value >= thresholds.get("moderate", float('inf')):
            return HealthRiskLevel.MODERATE
        elif predicted_value >= thresholds.get("low", float('inf')):
            return HealthRiskLevel.LOW
        else:
            return HealthRiskLevel.MINIMAL
    
    def _get_predicted_effect_description(
        self,
        system: BiologicalSystem,
        solar_param: str,
        effect_magnitude: float
    ) -> str:
        """Get description of predicted effect"""
        descriptions = {
            (BiologicalSystem.CIRCADIAN_RHYTHM, "sunspot_number"): f"Circadian rhythm disruption (magnitude: {effect_magnitude:.2f})",
            (BiologicalSystem.CIRCADIAN_RHYTHM, "geomagnetic_activity"): f"Melatonin suppression (magnitude: {effect_magnitude:.2f})",
            (BiologicalSystem.CARDIOVASCULAR, "sunspot_number"): f"Cardiovascular stress increase (magnitude: {effect_magnitude:.2f})",
            (BiologicalSystem.CARDIOVASCULAR, "geomagnetic_activity"): f"Heart rate variability changes (magnitude: {effect_magnitude:.2f})",
            (BiologicalSystem.NEUROLOGICAL, "geomagnetic_activity"): f"Neurological sensitivity increase (magnitude: {effect_magnitude:.2f})",
            (BiologicalSystem.NEUROLOGICAL, "solar_flares"): f"Cognitive effects (magnitude: {effect_magnitude:.2f})",
            (BiologicalSystem.IMMUNE_SYSTEM, "sunspot_number"): f"Immune function suppression (magnitude: {effect_magnitude:.2f})",
            (BiologicalSystem.IMMUNE_SYSTEM, "geomagnetic_activity"): f"Immune system stress (magnitude: {effect_magnitude:.2f})"
        }
        
        return descriptions.get(
            (system, solar_param),
            f"{system.value} effect from {solar_param} (magnitude: {effect_magnitude:.2f})"
        )
    
    def _get_mitigation_strategies(self, system: BiologicalSystem, risk_level: HealthRiskLevel) -> List[str]:
        """Get mitigation strategies for system and risk level"""
        strategies = self.mitigation_strategies.get(system.value, {})
        return strategies.get(risk_level.value, ["Monitor symptoms", "Maintain healthy lifestyle"])
    
    def _get_monitoring_recommendations(self, system: BiologicalSystem, risk_level: HealthRiskLevel) -> List[str]:
        """Get monitoring recommendations for system and risk level"""
        monitoring = {
            BiologicalSystem.CIRCADIAN_RHYTHM: {
                HealthRiskLevel.MINIMAL: ["Track sleep quality"],
                HealthRiskLevel.LOW: ["Monitor sleep patterns", "Track mood changes"],
                HealthRiskLevel.MODERATE: ["Daily sleep diary", "Mood assessment"],
                HealthRiskLevel.HIGH: ["Frequent sleep monitoring", "Professional consultation"],
                HealthRiskLevel.CRITICAL: ["Continuous monitoring", "Medical evaluation"]
            },
            BiologicalSystem.CARDIOVASCULAR: {
                HealthRiskLevel.MINIMAL: ["Regular blood pressure checks"],
                HealthRiskLevel.LOW: ["Daily vital signs", "Heart rate monitoring"],
                HealthRiskLevel.MODERATE: ["Frequent vital signs", "ECG monitoring"],
                HealthRiskLevel.HIGH: ["Continuous monitoring", "Cardiac evaluation"],
                HealthRiskLevel.CRITICAL: ["Emergency monitoring", "Cardiac consultation"]
            },
            BiologicalSystem.NEUROLOGICAL: {
                HealthRiskLevel.MINIMAL: ["Monitor for headaches"],
                HealthRiskLevel.LOW: ["Track neurological symptoms", "Cognitive assessment"],
                HealthRiskLevel.MODERATE: ["Frequent symptom monitoring", "Neurological evaluation"],
                HealthRiskLevel.HIGH: ["Continuous monitoring", "Neurological consultation"],
                HealthRiskLevel.CRITICAL: ["Emergency evaluation", "Neurological emergency"]
            },
            BiologicalSystem.IMMUNE_SYSTEM: {
                HealthRiskLevel.MINIMAL: ["Monitor for infections"],
                HealthRiskLevel.LOW: ["Track immune function", "Vital signs monitoring"],
                HealthRiskLevel.MODERATE: ["Frequent monitoring", "Immune function tests"],
                HealthRiskLevel.HIGH: ["Continuous monitoring", "Medical consultation"],
                HealthRiskLevel.CRITICAL: ["Emergency monitoring", "Medical intervention"]
            }
        }
        
        system_monitoring = monitoring.get(system, {})
        return system_monitoring.get(risk_level, ["General health monitoring"])
    
    def _calculate_system_risk(self, predictions: List[SolarEffectPrediction]) -> HealthRiskLevel:
        """Calculate overall risk level for a biological system"""
        if not predictions:
            return HealthRiskLevel.MINIMAL
        
        # Get highest risk level from predictions
        risk_levels = [pred.risk_level for pred in predictions]
        risk_values = {
            HealthRiskLevel.MINIMAL: 0,
            HealthRiskLevel.LOW: 1,
            HealthRiskLevel.MODERATE: 2,
            HealthRiskLevel.HIGH: 3,
            HealthRiskLevel.CRITICAL: 4
        }
        
        max_risk_value = max(risk_values[risk] for risk in risk_levels)
        
        for risk_level, value in risk_values.items():
            if value == max_risk_value:
                return risk_level
        
        return HealthRiskLevel.MINIMAL
    
    def _calculate_overall_risk(self, system_risks: Dict[str, HealthRiskLevel]) -> HealthRiskLevel:
        """Calculate overall health risk level"""
        if not system_risks:
            return HealthRiskLevel.MINIMAL
        
        # Get highest risk level across all systems
        risk_values = {
            HealthRiskLevel.MINIMAL: 0,
            HealthRiskLevel.LOW: 1,
            HealthRiskLevel.MODERATE: 2,
            HealthRiskLevel.HIGH: 3,
            HealthRiskLevel.CRITICAL: 4
        }
        
        max_risk_value = max(risk_values[risk] for risk in system_risks.values())
        
        for risk_level, value in risk_values.items():
            if value == max_risk_value:
                return risk_level
        
        return HealthRiskLevel.MINIMAL
    
    def _generate_preventive_measures(
        self,
        system_risks: Dict[str, HealthRiskLevel],
        individual_profile: Dict[str, Any]
    ) -> List[str]:
        """Generate preventive measures based on system risks"""
        measures = []
        
        # General preventive measures
        measures.extend([
            "Maintain regular sleep schedule",
            "Stay hydrated",
            "Eat a balanced diet",
            "Exercise regularly",
            "Manage stress effectively"
        ])
        
        # System-specific measures
        for system, risk_level in system_risks.items():
            if risk_level in [HealthRiskLevel.HIGH, HealthRiskLevel.CRITICAL]:
                if system == "circadian_rhythm":
                    measures.extend([
                        "Use blackout curtains",
                        "Avoid blue light before bed",
                        "Consider melatonin supplementation"
                    ])
                elif system == "cardiovascular":
                    measures.extend([
                        "Monitor blood pressure frequently",
                        "Limit sodium intake",
                        "Avoid excessive caffeine"
                    ])
                elif system == "neurological":
                    measures.extend([
                        "Practice stress reduction techniques",
                        "Avoid known triggers",
                        "Maintain cognitive stimulation"
                    ])
                elif system == "immune_system":
                    measures.extend([
                        "Increase vitamin C and D intake",
                        "Avoid crowded places",
                        "Practice good hygiene"
                    ])
        
        return list(set(measures))  # Remove duplicates
    
    def _generate_emergency_preparedness(
        self,
        overall_risk: HealthRiskLevel,
        system_risks: Dict[str, HealthRiskLevel]
    ) -> List[str]:
        """Generate emergency preparedness recommendations"""
        preparedness = []
        
        if overall_risk in [HealthRiskLevel.HIGH, HealthRiskLevel.CRITICAL]:
            preparedness.extend([
                "Have emergency contact numbers readily available",
                "Keep medical records accessible",
                "Prepare emergency medication if applicable",
                "Inform family members of increased risk period",
                "Consider reducing non-essential activities"
            ])
        
        # System-specific emergency measures
        for system, risk_level in system_risks.items():
            if risk_level == HealthRiskLevel.CRITICAL:
                if system == "cardiovascular":
                    preparedness.extend([
                        "Have blood pressure monitor available",
                        "Know signs of heart attack",
                        "Have emergency cardiac medication ready"
                    ])
                elif system == "neurological":
                    preparedness.extend([
                        "Know signs of stroke",
                        "Have emergency neurological medication ready",
                        "Avoid activities requiring high concentration"
                    ])
        
        return list(set(preparedness))  # Remove duplicates
    
    def _calculate_confidence_score(
        self,
        solar_forecast: Dict[str, Any],
        predictions: List[SolarEffectPrediction]
    ) -> float:
        """Calculate overall confidence score for the forecast"""
        if not predictions:
            return 0.0
        
        # Calculate average confidence from predictions
        confidence_values = {
            PredictionConfidence.LOW: 0.3,
            PredictionConfidence.MODERATE: 0.6,
            PredictionConfidence.HIGH: 0.8,
            PredictionConfidence.VERY_HIGH: 0.95
        }
        
        avg_confidence = statistics.mean(
            confidence_values[pred.confidence] for pred in predictions
        )
        
        # Adjust based on forecast quality
        forecast_quality = 1.0
        if len(solar_forecast) < 3:  # Limited forecast data
            forecast_quality *= 0.8
        
        return min(avg_confidence * forecast_quality, 1.0)



