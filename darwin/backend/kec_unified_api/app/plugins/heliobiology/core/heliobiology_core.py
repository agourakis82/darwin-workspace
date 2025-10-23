"""
Heliobiology Core Service

Main orchestration service for Heliobiology plugin that integrates
solar data, biological correlations, and health predictions.
"""

import logging
from typing import Dict, List, Any, Optional
from datetime import datetime, timedelta
import asyncio

from ..services.solar_data import SolarDataService
from ..services.biological_correlations import BiologicalCorrelationsService, BiologicalSystem
from ..services.solar_effects_predictor import SolarEffectsPredictorService, HealthRiskLevel
from ..services.correlation_engine import CorrelationEngineService
from ..services.mental_state_analyzer import MentalStateAnalyzerService

logger = logging.getLogger(__name__)

class HeliobiologyCore:
    """Core service for Heliobiology plugin"""
    
    def __init__(self):
        self.solar_data_service = SolarDataService()
        self.biological_correlations_service = BiologicalCorrelationsService()
        self.solar_effects_predictor = SolarEffectsPredictorService()
        self.correlation_engine = CorrelationEngineService()
        self.mental_state_analyzer = MentalStateAnalyzerService()
        
        # Health monitoring thresholds
        self.health_thresholds = self._initialize_health_thresholds()
        self.alert_systems = self._initialize_alert_systems()
        
    def _initialize_health_thresholds(self) -> Dict[str, Dict[str, Any]]:
        """Initialize health monitoring thresholds"""
        return {
            "solar_activity": {
                "sunspot_number": {"warning": 80, "critical": 120},
                "geomagnetic_activity": {"warning": 4.0, "critical": 6.0},
                "solar_flux": {"warning": 150, "critical": 200}
            },
            "biological_effects": {
                "circadian_disruption": {"warning": 0.3, "critical": 0.6},
                "cardiovascular_stress": {"warning": 0.4, "critical": 0.7},
                "neurological_sensitivity": {"warning": 0.5, "critical": 0.8},
                "immune_suppression": {"warning": 0.3, "critical": 0.6}
            },
            "health_risks": {
                "sleep_disturbance": {"warning": 0.4, "critical": 0.7},
                "mood_changes": {"warning": 0.3, "critical": 0.6},
                "headaches": {"warning": 0.5, "critical": 0.8},
                "fatigue": {"warning": 0.4, "critical": 0.7}
            }
        }
    
    def _initialize_alert_systems(self) -> Dict[str, Dict[str, Any]]:
        """Initialize alert systems for health monitoring"""
        return {
            "immediate_alerts": {
                "critical_solar_activity": {
                    "threshold": "critical",
                    "message": "Critical solar activity detected - take immediate precautions",
                    "actions": ["Avoid outdoor activities", "Monitor health closely", "Have emergency contacts ready"]
                },
                "severe_biological_effects": {
                    "threshold": "critical",
                    "message": "Severe biological effects predicted - medical attention may be needed",
                    "actions": ["Seek medical advice", "Reduce stress", "Monitor symptoms"]
                }
            },
            "warning_alerts": {
                "elevated_solar_activity": {
                    "threshold": "warning",
                    "message": "Elevated solar activity - increased health monitoring recommended",
                    "actions": ["Monitor health", "Maintain healthy lifestyle", "Be prepared for symptoms"]
                },
                "moderate_biological_effects": {
                    "threshold": "warning",
                    "message": "Moderate biological effects expected - preventive measures recommended",
                    "actions": ["Take preventive measures", "Monitor symptoms", "Maintain routine"]
                }
            }
        }
    
    async def comprehensive_heliobiology_assessment(
        self,
        individual_profile: Dict[str, Any],
        assessment_period: str = "7_days",
        include_predictions: bool = True
    ) -> Dict[str, Any]:
        """
        Perform comprehensive heliobiology assessment
        
        Args:
            individual_profile: Individual health and sensitivity profile
            assessment_period: Time period for assessment
            include_predictions: Whether to include future predictions
            
        Returns:
            Comprehensive heliobiology assessment report
        """
        try:
            logger.info(f"Starting comprehensive heliobiology assessment for {assessment_period}")
            
            # Get current solar activity
            current_solar_activity = self.solar_data_service.get_current_solar_activity()
            
            # Get historical solar data for correlation analysis
            end_date = datetime.now()
            start_date = end_date - timedelta(days=int(assessment_period.split('_')[0]))
            
            historical_solar_data = await self._get_historical_solar_data(start_date, end_date)
            
            # Get biological data (simulated based on individual profile)
            biological_data = await self._get_biological_data(individual_profile, start_date, end_date)
            
            # Analyze biological correlations
            correlations = self.biological_correlations_service.analyze_biological_correlations(
                historical_solar_data, biological_data, assessment_period
            )
            
            # Generate health recommendations
            health_recommendations = self.biological_correlations_service.get_health_recommendations(
                correlations, current_solar_activity, individual_profile
            )
            
            # Generate predictions if requested
            predictions = None
            if include_predictions:
                solar_forecast = self.solar_data_service.get_solar_forecast(assessment_period)
                predictions = self.solar_effects_predictor.predict_solar_effects(
                    solar_forecast.__dict__, individual_profile, assessment_period
                )
            
            # Perform mental state analysis
            mental_state_analysis = await self._analyze_mental_state(
                individual_profile, current_solar_activity, correlations
            )
            
            # Generate alerts
            alerts = self._generate_health_alerts(
                current_solar_activity, correlations, predictions, individual_profile
            )
            
            # Calculate risk assessment
            risk_assessment = self._calculate_risk_assessment(
                correlations, predictions, individual_profile
            )
            
            # Generate personalized recommendations
            personalized_recommendations = self._generate_personalized_recommendations(
                individual_profile, correlations, predictions, risk_assessment
            )
            
            return {
                "assessment_timestamp": datetime.now().isoformat(),
                "assessment_period": assessment_period,
                "individual_profile": individual_profile,
                "current_solar_activity": current_solar_activity.__dict__,
                "historical_solar_data": historical_solar_data,
                "biological_correlations": [
                    {
                        "system": corr.system.value,
                        "solar_parameter": corr.solar_parameter,
                        "correlation_coefficient": corr.correlation_coefficient,
                        "correlation_strength": corr.correlation_strength.value,
                        "p_value": corr.p_value,
                        "effect_type": corr.effect_type.value,
                        "biological_mechanism": corr.biological_mechanism,
                        "clinical_significance": corr.clinical_significance
                    }
                    for corr in correlations
                ],
                "health_recommendations": health_recommendations,
                "predictions": predictions.__dict__ if predictions else None,
                "mental_state_analysis": mental_state_analysis,
                "alerts": alerts,
                "risk_assessment": risk_assessment,
                "personalized_recommendations": personalized_recommendations,
                "quality_metrics": self._calculate_quality_metrics(correlations, predictions)
            }
            
        except Exception as e:
            logger.error(f"Error in comprehensive heliobiology assessment: {e}")
            raise
    
    async def _get_historical_solar_data(self, start_date: datetime, end_date: datetime) -> Dict[str, List[float]]:
        """Get historical solar data for correlation analysis"""
        try:
            # Get solar flares
            flares = self.solar_data_service.get_solar_flares(start_date, end_date)
            
            # Get solar wind data
            solar_wind = self.solar_data_service.get_solar_wind(start_date, end_date)
            
            # Get geomagnetic index data
            geomagnetic_data = self.solar_data_service.get_geomagnetic_index(start_date, end_date)
            
            # Extract time series data
            solar_data = {
                "sunspot_number": [self.solar_data_service.get_current_solar_activity().sunspot_number] * len(geomagnetic_data),
                "solar_flux": [self.solar_data_service.get_current_solar_activity().solar_flux] * len(geomagnetic_data),
                "geomagnetic_activity": [gm.kp_index for gm in geomagnetic_data],
                "solar_wind_speed": [sw.speed for sw in solar_wind],
                "solar_wind_density": [sw.density for sw in solar_wind],
                "flare_activity": [1 if f.class_type in ["M", "X"] else 0 for f in flares]
            }
            
            return solar_data
            
        except Exception as e:
            logger.error(f"Error getting historical solar data: {e}")
            return {}
    
    async def _get_biological_data(self, individual_profile: Dict[str, Any], start_date: datetime, end_date: datetime) -> Dict[str, List[float]]:
        """Get biological data for correlation analysis (simulated)"""
        try:
            # Simulate biological data based on individual profile
            # In a real implementation, this would come from health monitoring devices
            
            days = (end_date - start_date).days
            data_points = days * 24  # Hourly data points
            
            # Simulate circadian rhythm data (melatonin levels)
            circadian_rhythm = []
            for i in range(data_points):
                hour = i % 24
                # Simulate diurnal variation
                if 6 <= hour <= 18:  # Daytime
                    melatonin = 0.1 + (0.1 * (0.5 - (hour - 12) / 12))
                else:  # Nighttime
                    melatonin = 0.5 + (0.3 * (1 - abs(hour - 3) / 9))
                circadian_rhythm.append(melatonin)
            
            # Simulate cardiovascular data (heart rate variability)
            cardiovascular = []
            base_hrv = 50  # Base heart rate variability
            for i in range(data_points):
                # Add some variation
                hrv = base_hrv + (10 * (0.5 - (i % 24) / 24))
                cardiovascular.append(hrv)
            
            # Simulate neurological data (headache intensity)
            neurological = []
            for i in range(data_points):
                # Simulate occasional headaches
                headache = 0.1 if i % 48 < 2 else 0.0  # Headache every 2 days for 2 hours
                neurological.append(headache)
            
            # Simulate immune system data (immune function markers)
            immune_system = []
            for i in range(data_points):
                # Simulate immune function with some variation
                immune = 0.7 + (0.2 * (0.5 - (i % 12) / 12))
                immune_system.append(immune)
            
            return {
                "circadian_rhythm": circadian_rhythm,
                "cardiovascular": cardiovascular,
                "neurological": neurological,
                "immune_system": immune_system
            }
            
        except Exception as e:
            logger.error(f"Error getting biological data: {e}")
            return {}
    
    async def _analyze_mental_state(
        self,
        individual_profile: Dict[str, Any],
        current_solar_activity: Any,
        correlations: List[Any]
    ) -> Dict[str, Any]:
        """Analyze mental state in relation to solar activity"""
        try:
            # Get current mental state (simulated)
            current_mental_state = {
                "mood": "neutral",
                "stress_level": 0.3,
                "anxiety_level": 0.2,
                "sleep_quality": 0.7,
                "cognitive_function": 0.8,
                "energy_level": 0.6
            }
            
            # Analyze correlations with mental health
            mental_correlations = []
            for corr in correlations:
                if corr.system in [BiologicalSystem.NEUROLOGICAL, BiologicalSystem.CIRCADIAN_RHYTHM]:
                    mental_correlations.append({
                        "parameter": corr.solar_parameter,
                        "correlation": corr.correlation_coefficient,
                        "effect": corr.effect_type.value
                    })
            
            # Predict mental state effects
            predicted_effects = self.mental_state_analyzer.predict_mental_state_effects(
                current_solar_activity.__dict__, individual_profile
            )
            
            return {
                "current_mental_state": current_mental_state,
                "mental_correlations": mental_correlations,
                "predicted_effects": predicted_effects,
                "recommendations": self._get_mental_health_recommendations(
                    current_mental_state, mental_correlations, predicted_effects
                )
            }
            
        except Exception as e:
            logger.error(f"Error analyzing mental state: {e}")
            return {"error": str(e)}
    
    def _generate_health_alerts(
        self,
        current_solar_activity: Any,
        correlations: List[Any],
        predictions: Any,
        individual_profile: Dict[str, Any]
    ) -> List[Dict[str, Any]]:
        """Generate health alerts based on current conditions and predictions"""
        alerts = []
        
        # Check solar activity thresholds
        sunspot_number = current_solar_activity.sunspot_number
        geomagnetic_activity = getattr(current_solar_activity, 'kp_index', 3.0)
        
        if sunspot_number >= self.health_thresholds["solar_activity"]["sunspot_number"]["critical"]:
            alerts.append({
                "type": "critical_solar_activity",
                "severity": "critical",
                "message": f"Critical solar activity detected (Sunspot number: {sunspot_number})",
                "recommendations": self.alert_systems["immediate_alerts"]["critical_solar_activity"]["actions"],
                "timestamp": datetime.now().isoformat()
            })
        elif sunspot_number >= self.health_thresholds["solar_activity"]["sunspot_number"]["warning"]:
            alerts.append({
                "type": "elevated_solar_activity",
                "severity": "warning",
                "message": f"Elevated solar activity detected (Sunspot number: {sunspot_number})",
                "recommendations": self.alert_systems["warning_alerts"]["elevated_solar_activity"]["actions"],
                "timestamp": datetime.now().isoformat()
            })
        
        # Check for significant biological correlations
        significant_correlations = [
            corr for corr in correlations 
            if corr.correlation_strength.value in ["moderate", "strong", "very_strong"]
        ]
        
        if significant_correlations:
            alerts.append({
                "type": "significant_biological_correlations",
                "severity": "moderate",
                "message": f"Significant biological correlations detected ({len(significant_correlations)} systems affected)",
                "recommendations": ["Monitor health closely", "Take preventive measures", "Consider lifestyle adjustments"],
                "timestamp": datetime.now().isoformat()
            })
        
        # Check predictions for high-risk scenarios
        if predictions and predictions.overall_risk_level in [HealthRiskLevel.HIGH, HealthRiskLevel.CRITICAL]:
            alerts.append({
                "type": "high_risk_prediction",
                "severity": "high",
                "message": f"High health risk predicted ({predictions.overall_risk_level.value})",
                "recommendations": predictions.emergency_preparedness,
                "timestamp": datetime.now().isoformat()
            })
        
        return alerts
    
    def _calculate_risk_assessment(
        self,
        correlations: List[Any],
        predictions: Any,
        individual_profile: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Calculate comprehensive risk assessment"""
        try:
            # Calculate individual sensitivity
            sensitivity_factors = {
                "age": individual_profile.get("age", 30),
                "health_conditions": len(individual_profile.get("health_conditions", [])),
                "medications": len(individual_profile.get("medications", [])),
                "lifestyle_factors": len(individual_profile.get("lifestyle_factors", []))
            }
            
            # Calculate risk score
            base_risk = 0.3
            sensitivity_risk = sum(sensitivity_factors.values()) * 0.05
            correlation_risk = len([c for c in correlations if c.correlation_strength.value in ["moderate", "strong", "very_strong"]]) * 0.1
            
            total_risk = min(base_risk + sensitivity_risk + correlation_risk, 1.0)
            
            # Determine risk level
            if total_risk >= 0.8:
                risk_level = "critical"
            elif total_risk >= 0.6:
                risk_level = "high"
            elif total_risk >= 0.4:
                risk_level = "moderate"
            elif total_risk >= 0.2:
                risk_level = "low"
            else:
                risk_level = "minimal"
            
            return {
                "overall_risk_score": total_risk,
                "risk_level": risk_level,
                "sensitivity_factors": sensitivity_factors,
                "correlation_risk": correlation_risk,
                "prediction_risk": predictions.overall_risk_level.value if predictions else "unknown",
                "risk_factors": self._identify_risk_factors(individual_profile, correlations),
                "risk_mitigation": self._get_risk_mitigation_strategies(risk_level, individual_profile)
            }
            
        except Exception as e:
            logger.error(f"Error calculating risk assessment: {e}")
            return {"error": str(e)}
    
    def _generate_personalized_recommendations(
        self,
        individual_profile: Dict[str, Any],
        correlations: List[Any],
        predictions: Any,
        risk_assessment: Dict[str, Any]
    ) -> Dict[str, List[str]]:
        """Generate personalized recommendations based on individual profile and analysis"""
        recommendations = {
            "immediate_actions": [],
            "lifestyle_modifications": [],
            "monitoring_recommendations": [],
            "preventive_measures": [],
            "long_term_strategies": []
        }
        
        # Immediate actions based on risk level
        risk_level = risk_assessment.get("risk_level", "low")
        if risk_level in ["high", "critical"]:
            recommendations["immediate_actions"].extend([
                "Monitor health closely",
                "Have emergency contacts ready",
                "Consider reducing non-essential activities"
            ])
        
        # Lifestyle modifications based on correlations
        for corr in correlations:
            if corr.correlation_strength.value in ["moderate", "strong", "very_strong"]:
                if corr.system == BiologicalSystem.CIRCADIAN_RHYTHM:
                    recommendations["lifestyle_modifications"].extend([
                        "Maintain consistent sleep schedule",
                        "Use blackout curtains",
                        "Avoid blue light before bed"
                    ])
                elif corr.system == BiologicalSystem.CARDIOVASCULAR:
                    recommendations["lifestyle_modifications"].extend([
                        "Monitor blood pressure regularly",
                        "Limit sodium intake",
                        "Stay hydrated"
                    ])
                elif corr.system == BiologicalSystem.NEUROLOGICAL:
                    recommendations["lifestyle_modifications"].extend([
                        "Practice stress reduction techniques",
                        "Avoid known triggers",
                        "Maintain cognitive stimulation"
                    ])
        
        # Monitoring recommendations
        recommendations["monitoring_recommendations"].extend([
            "Track sleep quality and duration",
            "Monitor mood and energy levels",
            "Record any unusual symptoms",
            "Keep a health diary"
        ])
        
        # Preventive measures
        recommendations["preventive_measures"].extend([
            "Maintain healthy diet rich in antioxidants",
            "Exercise regularly but avoid overexertion",
            "Practice good sleep hygiene",
            "Manage stress effectively"
        ])
        
        # Long-term strategies
        recommendations["long_term_strategies"].extend([
            "Develop personalized heliobiology monitoring plan",
            "Work with healthcare provider on solar sensitivity management",
            "Consider environmental modifications for better health",
            "Stay informed about solar activity forecasts"
        ])
        
        # Remove duplicates
        for key in recommendations:
            recommendations[key] = list(set(recommendations[key]))
        
        return recommendations
    
    def _get_mental_health_recommendations(
        self,
        current_mental_state: Dict[str, Any],
        mental_correlations: List[Dict[str, Any]],
        predicted_effects: Dict[str, Any]
    ) -> List[str]:
        """Get mental health recommendations"""
        recommendations = []
        
        # Based on current mental state
        if current_mental_state.get("stress_level", 0) > 0.5:
            recommendations.append("Practice stress reduction techniques")
        
        if current_mental_state.get("sleep_quality", 0) < 0.6:
            recommendations.append("Improve sleep hygiene")
        
        if current_mental_state.get("mood") == "low":
            recommendations.append("Consider light therapy or mood support")
        
        # Based on correlations
        if mental_correlations:
            recommendations.append("Monitor mental health during solar activity periods")
            recommendations.append("Be prepared for mood changes during high solar activity")
        
        # Based on predicted effects
        if predicted_effects.get("predicted_mood_changes"):
            recommendations.append("Prepare for potential mood fluctuations")
        
        return recommendations
    
    def _identify_risk_factors(self, individual_profile: Dict[str, Any], correlations: List[Any]) -> List[str]:
        """Identify specific risk factors"""
        risk_factors = []
        
        # Age-related risks
        age = individual_profile.get("age", 30)
        if age > 65:
            risk_factors.append("Advanced age - increased sensitivity to solar effects")
        elif age < 18:
            risk_factors.append("Pediatric age - developing systems more sensitive")
        
        # Health condition risks
        health_conditions = individual_profile.get("health_conditions", [])
        for condition in health_conditions:
            if condition in ["cardiovascular_disease", "hypertension"]:
                risk_factors.append("Cardiovascular condition - increased risk during solar activity")
            elif condition in ["migraine", "epilepsy"]:
                risk_factors.append("Neurological condition - increased sensitivity to geomagnetic activity")
            elif condition in ["depression", "anxiety"]:
                risk_factors.append("Mental health condition - mood may be affected by solar activity")
        
        # Medication risks
        medications = individual_profile.get("medications", [])
        for medication in medications:
            if medication in ["anticoagulants", "blood_pressure_medications"]:
                risk_factors.append("Medication interaction - may be affected by solar activity")
        
        # Lifestyle risks
        lifestyle_factors = individual_profile.get("lifestyle_factors", [])
        if "high_stress" in lifestyle_factors:
            risk_factors.append("High stress lifestyle - increased vulnerability to solar effects")
        if "poor_sleep" in lifestyle_factors:
            risk_factors.append("Poor sleep quality - circadian rhythm already compromised")
        
        return risk_factors
    
    def _get_risk_mitigation_strategies(self, risk_level: str, individual_profile: Dict[str, Any]) -> List[str]:
        """Get risk mitigation strategies based on risk level"""
        strategies = []
        
        if risk_level in ["high", "critical"]:
            strategies.extend([
                "Develop emergency action plan",
                "Establish regular health monitoring",
                "Consider professional consultation",
                "Implement comprehensive lifestyle modifications"
            ])
        elif risk_level == "moderate":
            strategies.extend([
                "Increase health monitoring frequency",
                "Implement preventive measures",
                "Stay informed about solar forecasts"
            ])
        else:
            strategies.extend([
                "Maintain healthy lifestyle",
                "Monitor for any changes",
                "Stay aware of solar activity"
            ])
        
        return strategies
    
    def _calculate_quality_metrics(self, correlations: List[Any], predictions: Any) -> Dict[str, Any]:
        """Calculate quality metrics for the assessment"""
        metrics = {
            "correlation_analysis_quality": 0.0,
            "prediction_accuracy": 0.0,
            "data_completeness": 0.0,
            "overall_quality_score": 0.0
        }
        
        # Correlation analysis quality
        if correlations:
            significant_correlations = len([c for c in correlations if c.p_value < 0.05])
            metrics["correlation_analysis_quality"] = significant_correlations / len(correlations)
        
        # Prediction accuracy (simplified)
        if predictions:
            metrics["prediction_accuracy"] = predictions.confidence_score
        
        # Data completeness
        expected_systems = len(BiologicalSystem)
        analyzed_systems = len(set(c.system for c in correlations))
        metrics["data_completeness"] = analyzed_systems / expected_systems
        
        # Overall quality score
        metrics["overall_quality_score"] = (
            metrics["correlation_analysis_quality"] * 0.4 +
            metrics["prediction_accuracy"] * 0.3 +
            metrics["data_completeness"] * 0.3
        )
        
        return metrics



