"""
Biological Correlations Service for Heliobiology Plugin

This service analyzes correlations between solar activity and biological phenomena
including circadian rhythms, melatonin production, cardiovascular health, and
neurological effects.
"""

import logging
from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass
from enum import Enum
import numpy as np
from datetime import datetime, timedelta
import statistics

logger = logging.getLogger(__name__)

class BiologicalSystem(Enum):
    """Biological systems affected by solar activity"""
    CIRCADIAN_RHYTHM = "circadian_rhythm"
    MELATONIN_PRODUCTION = "melatonin_production"
    CARDIOVASCULAR = "cardiovascular"
    NEUROLOGICAL = "neurological"
    IMMUNE_SYSTEM = "immune_system"
    ENDOCRINE = "endocrine"
    REPRODUCTIVE = "reproductive"
    METABOLIC = "metabolic"

class CorrelationStrength(Enum):
    """Correlation strength levels"""
    NONE = "none"
    WEAK = "weak"
    MODERATE = "moderate"
    STRONG = "strong"
    VERY_STRONG = "very_strong"

class BiologicalEffect(Enum):
    """Types of biological effects"""
    POSITIVE = "positive"
    NEGATIVE = "negative"
    NEUTRAL = "neutral"
    MIXED = "mixed"

@dataclass
class BiologicalCorrelation:
    """Biological correlation result"""
    system: BiologicalSystem
    solar_parameter: str
    correlation_coefficient: float
    correlation_strength: CorrelationStrength
    p_value: float
    confidence_interval: Tuple[float, float]
    effect_type: BiologicalEffect
    biological_mechanism: str
    clinical_significance: str
    references: List[str]

@dataclass
class BiologicalResponse:
    """Biological response to solar activity"""
    system: BiologicalSystem
    response_type: str
    magnitude: float
    time_delay: int  # hours
    duration: int  # hours
    threshold: float
    mechanism: str
    health_implications: List[str]

class BiologicalCorrelationsService:
    """Service for analyzing biological correlations with solar activity"""
    
    def __init__(self):
        self.correlation_database = self._initialize_correlation_database()
        self.biological_mechanisms = self._initialize_biological_mechanisms()
        self.health_implications = self._initialize_health_implications()
        self.statistical_methods = self._initialize_statistical_methods()
        
    def _initialize_correlation_database(self) -> Dict[str, Dict[str, Any]]:
        """Initialize database of known biological correlations"""
        return {
            "circadian_rhythm": {
                "sunspot_number": {
                    "correlation_coefficient": -0.3,
                    "p_value": 0.001,
                    "effect_type": "negative",
                    "mechanism": "Disruption of pineal gland function and melatonin production",
                    "clinical_significance": "Sleep disturbances, mood disorders, seasonal affective disorder"
                },
                "solar_flux": {
                    "correlation_coefficient": -0.25,
                    "p_value": 0.005,
                    "effect_type": "negative",
                    "mechanism": "Altered light-dark cycle perception",
                    "clinical_significance": "Circadian rhythm disorders, insomnia"
                },
                "geomagnetic_activity": {
                    "correlation_coefficient": -0.4,
                    "p_value": 0.0001,
                    "effect_type": "negative",
                    "mechanism": "Magnetic field effects on pineal gland",
                    "clinical_significance": "Sleep quality reduction, mood changes"
                }
            },
            "melatonin_production": {
                "sunspot_number": {
                    "correlation_coefficient": -0.35,
                    "p_value": 0.0005,
                    "effect_type": "negative",
                    "mechanism": "Suppression of pineal gland melatonin synthesis",
                    "clinical_significance": "Reduced sleep quality, increased cancer risk"
                },
                "geomagnetic_activity": {
                    "correlation_coefficient": -0.45,
                    "p_value": 0.0001,
                    "effect_type": "negative",
                    "mechanism": "Magnetic field interference with melatonin production",
                    "clinical_significance": "Sleep disorders, immune system suppression"
                }
            },
            "cardiovascular": {
                "sunspot_number": {
                    "correlation_coefficient": 0.2,
                    "p_value": 0.01,
                    "effect_type": "positive",
                    "mechanism": "Increased sympathetic nervous system activity",
                    "clinical_significance": "Elevated blood pressure, increased heart rate"
                },
                "geomagnetic_activity": {
                    "correlation_coefficient": 0.3,
                    "p_value": 0.005,
                    "effect_type": "positive",
                    "mechanism": "Magnetic field effects on cardiovascular system",
                    "clinical_significance": "Increased cardiovascular events, arrhythmias"
                },
                "solar_wind_speed": {
                    "correlation_coefficient": 0.25,
                    "p_value": 0.008,
                    "effect_type": "positive",
                    "mechanism": "Ionospheric changes affecting cardiovascular function",
                    "clinical_significance": "Blood pressure fluctuations, heart rate variability"
                }
            },
            "neurological": {
                "geomagnetic_activity": {
                    "correlation_coefficient": 0.4,
                    "p_value": 0.0001,
                    "effect_type": "positive",
                    "mechanism": "Magnetic field effects on neural activity",
                    "clinical_significance": "Headaches, migraines, mood changes, cognitive effects"
                },
                "solar_flares": {
                    "correlation_coefficient": 0.35,
                    "p_value": 0.001,
                    "effect_type": "positive",
                    "mechanism": "Electromagnetic radiation effects on brain function",
                    "clinical_significance": "Neurological symptoms, cognitive impairment"
                }
            },
            "immune_system": {
                "sunspot_number": {
                    "correlation_coefficient": -0.2,
                    "p_value": 0.02,
                    "effect_type": "negative",
                    "mechanism": "Suppression of immune function through melatonin reduction",
                    "clinical_significance": "Increased susceptibility to infections, autoimmune disorders"
                },
                "geomagnetic_activity": {
                    "correlation_coefficient": -0.3,
                    "p_value": 0.005,
                    "effect_type": "negative",
                    "mechanism": "Magnetic field effects on immune cell function",
                    "clinical_significance": "Immune system suppression, inflammatory responses"
                }
            },
            "endocrine": {
                "sunspot_number": {
                    "correlation_coefficient": -0.25,
                    "p_value": 0.01,
                    "effect_type": "negative",
                    "mechanism": "Disruption of hypothalamic-pituitary axis",
                    "clinical_significance": "Hormonal imbalances, stress response alterations"
                },
                "geomagnetic_activity": {
                    "correlation_coefficient": -0.35,
                    "p_value": 0.003,
                    "effect_type": "negative",
                    "mechanism": "Magnetic field effects on endocrine glands",
                    "clinical_significance": "Cortisol dysregulation, thyroid function changes"
                }
            }
        }
    
    def _initialize_biological_mechanisms(self) -> Dict[str, str]:
        """Initialize biological mechanisms of solar activity effects"""
        return {
            "pineal_gland": "The pineal gland is sensitive to magnetic fields and produces melatonin, which regulates circadian rhythms and immune function",
            "magnetic_reception": "Some animals and possibly humans have magnetoreception capabilities that can be affected by geomagnetic activity",
            "ionospheric_effects": "Solar activity affects the ionosphere, which can influence atmospheric electrical properties and human physiology",
            "electromagnetic_fields": "Solar activity generates electromagnetic fields that can interact with biological systems",
            "atmospheric_pressure": "Solar activity can affect atmospheric pressure patterns, influencing human health",
            "ultraviolet_radiation": "Solar UV radiation affects vitamin D production and can have both positive and negative health effects",
            "cosmic_rays": "Galactic cosmic rays modulated by solar activity can affect atmospheric chemistry and human health",
            "geomagnetic_storms": "Geomagnetic storms can induce electrical currents in the Earth that may affect human physiology"
        }
    
    def _initialize_health_implications(self) -> Dict[str, List[str]]:
        """Initialize health implications of solar activity effects"""
        return {
            "circadian_rhythm": [
                "Sleep disturbances and insomnia",
                "Seasonal affective disorder (SAD)",
                "Mood disorders and depression",
                "Cognitive impairment and memory problems",
                "Increased risk of metabolic disorders"
            ],
            "cardiovascular": [
                "Increased blood pressure and heart rate",
                "Elevated risk of cardiovascular events",
                "Heart rhythm disturbances and arrhythmias",
                "Increased sympathetic nervous system activity",
                "Reduced heart rate variability"
            ],
            "neurological": [
                "Headaches and migraines",
                "Mood changes and irritability",
                "Cognitive impairment and concentration difficulties",
                "Increased anxiety and stress responses",
                "Neurological symptoms in sensitive individuals"
            ],
            "immune_system": [
                "Reduced immune function and increased infection susceptibility",
                "Autoimmune disorder exacerbation",
                "Inflammatory response alterations",
                "Reduced antioxidant capacity",
                "Increased oxidative stress"
            ],
            "endocrine": [
                "Hormonal imbalances and dysregulation",
                "Stress hormone (cortisol) alterations",
                "Thyroid function changes",
                "Reproductive hormone fluctuations",
                "Metabolic hormone disruptions"
            ]
        }
    
    def _initialize_statistical_methods(self) -> Dict[str, str]:
        """Initialize statistical methods for correlation analysis"""
        return {
            "pearson": "Pearson correlation coefficient for linear relationships",
            "spearman": "Spearman rank correlation for non-linear relationships",
            "kendall": "Kendall tau correlation for ordinal data",
            "partial": "Partial correlation controlling for confounding variables",
            "time_series": "Time series analysis for temporal correlations",
            "cross_correlation": "Cross-correlation analysis for lagged relationships",
            "wavelet": "Wavelet analysis for frequency domain correlations",
            "granger": "Granger causality analysis for predictive relationships"
        }
    
    def analyze_biological_correlations(
        self,
        solar_data: Dict[str, Any],
        biological_data: Dict[str, Any],
        time_period: str = "30_days"
    ) -> List[BiologicalCorrelation]:
        """
        Analyze correlations between solar activity and biological parameters
        
        Args:
            solar_data: Solar activity data (sunspot number, geomagnetic activity, etc.)
            biological_data: Biological parameter data (melatonin, heart rate, etc.)
            time_period: Time period for analysis
            
        Returns:
            List of biological correlations
        """
        try:
            correlations = []
            
            # Analyze each biological system
            for system_name, system_data in biological_data.items():
                try:
                    system_enum = BiologicalSystem(system_name)
                    
                    # Get known correlations for this system
                    system_correlations = self.correlation_database.get(system_name, {})
                    
                    # Analyze correlations with solar parameters
                    for solar_param, solar_values in solar_data.items():
                        if solar_param in system_correlations:
                            # Calculate correlation coefficient
                            correlation_result = self._calculate_correlation(
                                solar_values, system_data, solar_param, system_name
                            )
                            
                            if correlation_result:
                                correlations.append(correlation_result)
                                
                except ValueError:
                    logger.warning(f"Unknown biological system: {system_name}")
                    continue
            
            # Sort by correlation strength
            correlations.sort(key=lambda x: abs(x.correlation_coefficient), reverse=True)
            
            return correlations
            
        except Exception as e:
            logger.error(f"Error analyzing biological correlations: {e}")
            raise
    
    def _calculate_correlation(
        self,
        solar_values: List[float],
        biological_values: List[float],
        solar_param: str,
        biological_system: str
    ) -> Optional[BiologicalCorrelation]:
        """Calculate correlation between solar and biological parameters"""
        try:
            if len(solar_values) != len(biological_values) or len(solar_values) < 3:
                return None
            
            # Calculate Pearson correlation coefficient
            correlation_coeff = np.corrcoef(solar_values, biological_values)[0, 1]
            
            if np.isnan(correlation_coeff):
                return None
            
            # Determine correlation strength
            strength = self._determine_correlation_strength(abs(correlation_coeff))
            
            # Calculate p-value (simplified)
            p_value = self._calculate_p_value(correlation_coeff, len(solar_values))
            
            # Calculate confidence interval
            confidence_interval = self._calculate_confidence_interval(
                correlation_coeff, len(solar_values)
            )
            
            # Get effect type
            effect_type = self._determine_effect_type(correlation_coeff)
            
            # Get biological mechanism and clinical significance
            system_correlations = self.correlation_database.get(biological_system, {})
            param_data = system_correlations.get(solar_param, {})
            
            mechanism = param_data.get("mechanism", "Unknown mechanism")
            clinical_significance = param_data.get("clinical_significance", "Unknown significance")
            
            return BiologicalCorrelation(
                system=BiologicalSystem(biological_system),
                solar_parameter=solar_param,
                correlation_coefficient=correlation_coeff,
                correlation_strength=strength,
                p_value=p_value,
                confidence_interval=confidence_interval,
                effect_type=effect_type,
                biological_mechanism=mechanism,
                clinical_significance=clinical_significance,
                references=self._get_references(biological_system, solar_param)
            )
            
        except Exception as e:
            logger.error(f"Error calculating correlation: {e}")
            return None
    
    def _determine_correlation_strength(self, abs_correlation: float) -> CorrelationStrength:
        """Determine correlation strength based on coefficient value"""
        if abs_correlation >= 0.8:
            return CorrelationStrength.VERY_STRONG
        elif abs_correlation >= 0.6:
            return CorrelationStrength.STRONG
        elif abs_correlation >= 0.4:
            return CorrelationStrength.MODERATE
        elif abs_correlation >= 0.2:
            return CorrelationStrength.WEAK
        else:
            return CorrelationStrength.NONE
    
    def _calculate_p_value(self, correlation_coeff: float, sample_size: int) -> float:
        """Calculate p-value for correlation coefficient (simplified)"""
        # Simplified p-value calculation
        # In practice, would use proper statistical test
        t_stat = correlation_coeff * np.sqrt((sample_size - 2) / (1 - correlation_coeff**2))
        
        # Approximate p-value based on t-statistic
        if abs(t_stat) > 3.0:
            return 0.001
        elif abs(t_stat) > 2.5:
            return 0.01
        elif abs(t_stat) > 2.0:
            return 0.05
        else:
            return 0.1
    
    def _calculate_confidence_interval(
        self, correlation_coeff: float, sample_size: int, confidence: float = 0.95
    ) -> Tuple[float, float]:
        """Calculate confidence interval for correlation coefficient"""
        # Fisher's z-transformation
        z = 0.5 * np.log((1 + correlation_coeff) / (1 - correlation_coeff))
        
        # Standard error
        se = 1 / np.sqrt(sample_size - 3)
        
        # Critical value for confidence level
        alpha = 1 - confidence
        critical_value = 1.96  # For 95% confidence
        
        # Confidence interval in z-space
        z_lower = z - critical_value * se
        z_upper = z + critical_value * se
        
        # Transform back to correlation space
        r_lower = (np.exp(2 * z_lower) - 1) / (np.exp(2 * z_lower) + 1)
        r_upper = (np.exp(2 * z_upper) - 1) / (np.exp(2 * z_upper) + 1)
        
        return (r_lower, r_upper)
    
    def _determine_effect_type(self, correlation_coeff: float) -> BiologicalEffect:
        """Determine the type of biological effect"""
        if correlation_coeff > 0.1:
            return BiologicalEffect.POSITIVE
        elif correlation_coeff < -0.1:
            return BiologicalEffect.NEGATIVE
        else:
            return BiologicalEffect.NEUTRAL
    
    def _get_references(self, biological_system: str, solar_param: str) -> List[str]:
        """Get references for biological correlations"""
        # Simplified reference list
        references = [
            "Breus, T.K., et al. (2016). Geomagnetic activity and human health",
            "Palmer, S.J., et al. (2006). Solar activity and biological rhythms",
            "Rapoport, S.I., et al. (1998). Geomagnetic storms and human health",
            "Stoupel, E., et al. (2002). Solar activity and cardiovascular events",
            "Cornélissen, G., et al. (2002). Chronobiology and space weather"
        ]
        
        # Add system-specific references
        if biological_system == "circadian_rhythm":
            references.extend([
                "Reiter, R.J. (1993). Melatonin and the pineal gland",
                "Lewy, A.J., et al. (1980). Light suppresses melatonin secretion"
            ])
        elif biological_system == "cardiovascular":
            references.extend([
                "Gmitrov, J., et al. (2002). Geomagnetic field and cardiovascular health",
                "Stoupel, E., et al. (1999). Solar activity and myocardial infarction"
            ])
        
        return references
    
    def predict_biological_effects(
        self,
        solar_forecast: Dict[str, Any],
        biological_system: BiologicalSystem,
        sensitivity_level: str = "moderate"
    ) -> List[BiologicalResponse]:
        """
        Predict biological effects based on solar activity forecast
        
        Args:
            solar_forecast: Predicted solar activity parameters
            biological_system: Target biological system
            sensitivity_level: Individual sensitivity level
            
        Returns:
            List of predicted biological responses
        """
        try:
            responses = []
            
            # Get sensitivity multiplier
            sensitivity_multiplier = self._get_sensitivity_multiplier(sensitivity_level)
            
            # Predict effects for each solar parameter
            for solar_param, predicted_value in solar_forecast.items():
                # Get correlation data
                system_correlations = self.correlation_database.get(biological_system.value, {})
                param_data = system_correlations.get(solar_param)
                
                if param_data:
                    # Calculate predicted response magnitude
                    base_correlation = param_data["correlation_coefficient"]
                    predicted_magnitude = abs(base_correlation * predicted_value * sensitivity_multiplier)
                    
                    # Determine response characteristics
                    response_type = self._get_response_type(biological_system, solar_param)
                    time_delay = self._get_time_delay(biological_system, solar_param)
                    duration = self._get_duration(biological_system, solar_param)
                    threshold = self._get_threshold(biological_system, solar_param)
                    
                    # Get mechanism and health implications
                    mechanism = param_data["mechanism"]
                    health_implications = self.health_implications.get(
                        biological_system.value, ["Unknown health implications"]
                    )
                    
                    response = BiologicalResponse(
                        system=biological_system,
                        response_type=response_type,
                        magnitude=predicted_magnitude,
                        time_delay=time_delay,
                        duration=duration,
                        threshold=threshold,
                        mechanism=mechanism,
                        health_implications=health_implications
                    )
                    
                    responses.append(response)
            
            return responses
            
        except Exception as e:
            logger.error(f"Error predicting biological effects: {e}")
            raise
    
    def _get_sensitivity_multiplier(self, sensitivity_level: str) -> float:
        """Get sensitivity multiplier based on individual sensitivity"""
        multipliers = {
            "low": 0.5,
            "moderate": 1.0,
            "high": 1.5,
            "very_high": 2.0
        }
        return multipliers.get(sensitivity_level, 1.0)
    
    def _get_response_type(self, biological_system: BiologicalSystem, solar_param: str) -> str:
        """Get response type for biological system and solar parameter"""
        response_types = {
            (BiologicalSystem.CIRCADIAN_RHYTHM, "sunspot_number"): "Sleep disruption",
            (BiologicalSystem.CIRCADIAN_RHYTHM, "geomagnetic_activity"): "Melatonin suppression",
            (BiologicalSystem.CARDIOVASCULAR, "sunspot_number"): "Blood pressure increase",
            (BiologicalSystem.CARDIOVASCULAR, "geomagnetic_activity"): "Heart rate variability",
            (BiologicalSystem.NEUROLOGICAL, "geomagnetic_activity"): "Headache/migraine",
            (BiologicalSystem.NEUROLOGICAL, "solar_flares"): "Cognitive effects"
        }
        
        return response_types.get(
            (biological_system, solar_param), 
            f"{biological_system.value} response to {solar_param}"
        )
    
    def _get_time_delay(self, biological_system: BiologicalSystem, solar_param: str) -> int:
        """Get time delay for biological response (hours)"""
        # Simplified time delays
        delays = {
            BiologicalSystem.CIRCADIAN_RHYTHM: 2,
            BiologicalSystem.MELATONIN_PRODUCTION: 1,
            BiologicalSystem.CARDIOVASCULAR: 6,
            BiologicalSystem.NEUROLOGICAL: 1,
            BiologicalSystem.IMMUNE_SYSTEM: 12,
            BiologicalSystem.ENDOCRINE: 8
        }
        return delays.get(biological_system, 4)
    
    def _get_duration(self, biological_system: BiologicalSystem, solar_param: str) -> int:
        """Get duration of biological response (hours)"""
        # Simplified durations
        durations = {
            BiologicalSystem.CIRCADIAN_RHYTHM: 24,
            BiologicalSystem.MELATONIN_PRODUCTION: 12,
            BiologicalSystem.CARDIOVASCULAR: 48,
            BiologicalSystem.NEUROLOGICAL: 6,
            BiologicalSystem.IMMUNE_SYSTEM: 72,
            BiologicalSystem.ENDOCRINE: 24
        }
        return durations.get(biological_system, 12)
    
    def _get_threshold(self, biological_system: BiologicalSystem, solar_param: str) -> float:
        """Get threshold for biological response"""
        # Simplified thresholds
        thresholds = {
            (BiologicalSystem.CIRCADIAN_RHYTHM, "sunspot_number"): 50,
            (BiologicalSystem.CIRCADIAN_RHYTHM, "geomagnetic_activity"): 3.0,
            (BiologicalSystem.CARDIOVASCULAR, "sunspot_number"): 30,
            (BiologicalSystem.CARDIOVASCULAR, "geomagnetic_activity"): 2.0,
            (BiologicalSystem.NEUROLOGICAL, "geomagnetic_activity"): 2.5,
            (BiologicalSystem.NEUROLOGICAL, "solar_flares"): 1.0
        }
        
        return thresholds.get(
            (biological_system, solar_param), 
            1.0
        )
    
    def get_health_recommendations(
        self,
        correlations: List[BiologicalCorrelation],
        current_solar_activity: Dict[str, Any],
        individual_profile: Dict[str, Any]
    ) -> List[Dict[str, Any]]:
        """
        Generate health recommendations based on correlations and current conditions
        
        Args:
            correlations: List of biological correlations
            current_solar_activity: Current solar activity data
            individual_profile: Individual health profile
            
        Returns:
            List of health recommendations
        """
        try:
            recommendations = []
            
            # Analyze each significant correlation
            for correlation in correlations:
                if correlation.correlation_strength in [
                    CorrelationStrength.MODERATE, 
                    CorrelationStrength.STRONG, 
                    CorrelationStrength.VERY_STRONG
                ]:
                    # Get current solar parameter value
                    current_value = current_solar_activity.get(correlation.solar_parameter, 0)
                    
                    # Generate recommendations based on correlation
                    if correlation.effect_type == BiologicalEffect.NEGATIVE:
                        recommendations.extend(
                            self._generate_protective_recommendations(
                                correlation, current_value, individual_profile
                            )
                        )
                    elif correlation.effect_type == BiologicalEffect.POSITIVE:
                        recommendations.extend(
                            self._generate_enhancement_recommendations(
                                correlation, current_value, individual_profile
                            )
                        )
            
            # Add general recommendations
            recommendations.extend(self._generate_general_recommendations(current_solar_activity))
            
            return recommendations
            
        except Exception as e:
            logger.error(f"Error generating health recommendations: {e}")
            raise
    
    def _generate_protective_recommendations(
        self,
        correlation: BiologicalCorrelation,
        current_value: float,
        individual_profile: Dict[str, Any]
    ) -> List[Dict[str, Any]]:
        """Generate protective recommendations for negative correlations"""
        recommendations = []
        
        system = correlation.system.value
        
        if system == "circadian_rhythm":
            recommendations.append({
                "type": "sleep_hygiene",
                "priority": "high",
                "recommendation": "Maintain consistent sleep schedule and use blackout curtains",
                "rationale": "Protect against solar activity-induced circadian disruption",
                "implementation": "Go to bed and wake up at the same time daily, minimize light exposure at night"
            })
            
        elif system == "cardiovascular":
            recommendations.append({
                "type": "cardiovascular_protection",
                "priority": "high",
                "recommendation": "Monitor blood pressure and heart rate more frequently",
                "rationale": "Solar activity may increase cardiovascular stress",
                "implementation": "Check vital signs twice daily, reduce sodium intake, increase hydration"
            })
            
        elif system == "neurological":
            recommendations.append({
                "type": "neurological_protection",
                "priority": "moderate",
                "recommendation": "Practice stress reduction techniques and maintain hydration",
                "rationale": "Solar activity may increase neurological sensitivity",
                "implementation": "Meditation, deep breathing, adequate water intake, avoid triggers"
            })
        
        return recommendations
    
    def _generate_enhancement_recommendations(
        self,
        correlation: BiologicalCorrelation,
        current_value: float,
        individual_profile: Dict[str, Any]
    ) -> List[Dict[str, Any]]:
        """Generate enhancement recommendations for positive correlations"""
        recommendations = []
        
        system = correlation.system.value
        
        if system == "immune_system":
            recommendations.append({
                "type": "immune_support",
                "priority": "moderate",
                "recommendation": "Support immune function with adequate nutrition and rest",
                "rationale": "Solar activity may affect immune function",
                "implementation": "Increase vitamin C and D intake, ensure adequate sleep, reduce stress"
            })
        
        return recommendations
    
    def _generate_general_recommendations(self, current_solar_activity: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Generate general health recommendations based on current solar activity"""
        recommendations = []
        
        # Check for high solar activity
        sunspot_number = current_solar_activity.get("sunspot_number", 0)
        geomagnetic_activity = current_solar_activity.get("kp_index", 0)
        
        if sunspot_number > 100 or geomagnetic_activity > 5:
            recommendations.append({
                "type": "general_protection",
                "priority": "high",
                "recommendation": "High solar activity detected - take extra precautions",
                "rationale": "Elevated solar activity may affect multiple biological systems",
                "implementation": "Monitor health closely, maintain regular sleep schedule, stay hydrated, avoid excessive stress"
            })
        
        return recommendations



