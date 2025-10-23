"""
Heliobiology Plugin - Health Correlations Service
Analyzes correlations between solar/geomagnetic activity and health outcomes
"""

import logging
import numpy as np
from typing import List, Dict, Any, Optional, Tuple
from datetime import datetime, timedelta
from scipy import stats
from ..models.solar_models import (
    HealthCorrelation, SolarActivity, GeomagneticActivity,
    HealthCorrelationRequest
)

logger = logging.getLogger(__name__)


class HealthCorrelationService:
    """Service for analyzing health correlations with solar/geomagnetic activity"""
    
    def __init__(self):
        # Known health correlations from research literature
        self.known_correlations = {
            "cardiovascular": {
                "myocardial_infarction": {
                    "solar_activity": {"correlation": 0.15, "p_value": 0.05, "lag_hours": 24},
                    "geomagnetic_activity": {"correlation": 0.12, "p_value": 0.08, "lag_hours": 12}
                },
                "stroke": {
                    "solar_activity": {"correlation": 0.18, "p_value": 0.03, "lag_hours": 48},
                    "geomagnetic_activity": {"correlation": 0.14, "p_value": 0.06, "lag_hours": 24}
                },
                "hypertension": {
                    "solar_activity": {"correlation": 0.08, "p_value": 0.15, "lag_hours": 6},
                    "geomagnetic_activity": {"correlation": 0.11, "p_value": 0.09, "lag_hours": 12}
                }
            },
            "mental_health": {
                "depression": {
                    "solar_activity": {"correlation": -0.12, "p_value": 0.07, "lag_hours": 72},
                    "geomagnetic_activity": {"correlation": -0.09, "p_value": 0.12, "lag_hours": 48}
                },
                "anxiety": {
                    "solar_activity": {"correlation": 0.16, "p_value": 0.04, "lag_hours": 24},
                    "geomagnetic_activity": {"correlation": 0.13, "p_value": 0.06, "lag_hours": 12}
                },
                "suicide_attempts": {
                    "solar_activity": {"correlation": 0.21, "p_value": 0.02, "lag_hours": 48},
                    "geomagnetic_activity": {"correlation": 0.18, "p_value": 0.03, "lag_hours": 24}
                }
            },
            "neurological": {
                "migraine": {
                    "solar_activity": {"correlation": 0.14, "p_value": 0.05, "lag_hours": 12},
                    "geomagnetic_activity": {"correlation": 0.17, "p_value": 0.03, "lag_hours": 6}
                },
                "epilepsy": {
                    "solar_activity": {"correlation": 0.11, "p_value": 0.08, "lag_hours": 24},
                    "geomagnetic_activity": {"correlation": 0.13, "p_value": 0.06, "lag_hours": 12}
                },
                "sleep_disorders": {
                    "solar_activity": {"correlation": 0.09, "p_value": 0.11, "lag_hours": 48},
                    "geomagnetic_activity": {"correlation": 0.12, "p_value": 0.07, "lag_hours": 24}
                }
            },
            "immune_system": {
                "autoimmune_flares": {
                    "solar_activity": {"correlation": 0.13, "p_value": 0.06, "lag_hours": 72},
                    "geomagnetic_activity": {"correlation": 0.10, "p_value": 0.09, "lag_hours": 48}
                },
                "infections": {
                    "solar_activity": {"correlation": 0.07, "p_value": 0.18, "lag_hours": 24},
                    "geomagnetic_activity": {"correlation": 0.08, "p_value": 0.15, "lag_hours": 12}
                }
            }
        }

    def analyze_health_correlation(self, request: HealthCorrelationRequest) -> List[HealthCorrelation]:
        """Analyze correlation between health data and solar/geomagnetic activity"""
        try:
            correlations = []
            
            # Extract health metrics from data
            health_metrics = self._extract_health_metrics(request.health_data)
            solar_metrics = self._extract_solar_metrics(request.solar_data)
            
            # Analyze correlations for each health metric
            for health_metric, health_values in health_metrics.items():
                for solar_metric, solar_values in solar_metrics.items():
                    # Calculate correlation with different time lags
                    for lag in range(0, request.max_lag + 1, 6):  # Every 6 hours
                        correlation_result = self._calculate_correlation(
                            health_values, solar_values, lag, request.correlation_type
                        )
                        
                        if correlation_result:
                            correlations.append(HealthCorrelation(
                                health_metric=f"{health_metric} vs {solar_metric}",
                                correlation_coefficient=correlation_result["correlation"],
                                p_value=correlation_result["p_value"],
                                sample_size=correlation_result["sample_size"],
                                time_lag=lag,
                                confidence_interval=correlation_result["confidence_interval"],
                                interpretation=self._interpret_correlation(
                                    correlation_result["correlation"],
                                    correlation_result["p_value"],
                                    health_metric,
                                    solar_metric
                                )
                            ))
            
            # Sort by absolute correlation strength
            correlations.sort(key=lambda x: abs(x.correlation_coefficient), reverse=True)
            
            return correlations[:20]  # Return top 20 correlations
            
        except Exception as e:
            logger.error(f"Error analyzing health correlation: {e}")
            raise

    def get_known_correlations(self, health_category: Optional[str] = None) -> Dict[str, Any]:
        """Get known health correlations from literature"""
        try:
            if health_category:
                if health_category in self.known_correlations:
                    return {
                        "category": health_category,
                        "correlations": self.known_correlations[health_category]
                    }
                else:
                    return {"error": f"Health category '{health_category}' not found"}
            else:
                return {
                    "total_categories": len(self.known_correlations),
                    "categories": list(self.known_correlations.keys()),
                    "correlations": self.known_correlations
                }
                
        except Exception as e:
            logger.error(f"Error getting known correlations: {e}")
            raise

    def analyze_mental_health_correlations(self, mental_health_data: List[Dict[str, Any]], 
                                         solar_data: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Analyze correlations specifically for mental health outcomes"""
        try:
            correlations = {}
            
            # Extract mental health metrics
            depression_scores = [d.get("depression_score", 0) for d in mental_health_data]
            anxiety_scores = [d.get("anxiety_score", 0) for d in mental_health_data]
            suicide_risk = [d.get("suicide_risk", 0) for d in mental_health_data]
            
            # Extract solar metrics
            sunspot_numbers = [s.get("sunspot_number", 0) for s in solar_data]
            kp_indices = [s.get("kp_index", 0) for s in solar_data]
            
            # Calculate correlations
            if len(depression_scores) > 10:
                dep_solar_corr = self._calculate_correlation(depression_scores, sunspot_numbers, 0, "pearson")
                dep_geomag_corr = self._calculate_correlation(depression_scores, kp_indices, 0, "pearson")
                
                correlations["depression"] = {
                    "solar_activity": dep_solar_corr,
                    "geomagnetic_activity": dep_geomag_corr
                }
            
            if len(anxiety_scores) > 10:
                anx_solar_corr = self._calculate_correlation(anxiety_scores, sunspot_numbers, 0, "pearson")
                anx_geomag_corr = self._calculate_correlation(anxiety_scores, kp_indices, 0, "pearson")
                
                correlations["anxiety"] = {
                    "solar_activity": anx_solar_corr,
                    "geomagnetic_activity": anx_geomag_corr
                }
            
            if len(suicide_risk) > 10:
                sui_solar_corr = self._calculate_correlation(suicide_risk, sunspot_numbers, 0, "pearson")
                sui_geomag_corr = self._calculate_correlation(suicide_risk, kp_indices, 0, "pearson")
                
                correlations["suicide_risk"] = {
                    "solar_activity": sui_solar_corr,
                    "geomagnetic_activity": sui_geomag_corr
                }
            
            return {
                "mental_health_correlations": correlations,
                "interpretation": self._interpret_mental_health_correlations(correlations),
                "recommendations": self._generate_mental_health_recommendations(correlations)
            }
            
        except Exception as e:
            logger.error(f"Error analyzing mental health correlations: {e}")
            raise

    def analyze_cardiovascular_correlations(self, cardiovascular_data: List[Dict[str, Any]], 
                                          solar_data: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Analyze correlations specifically for cardiovascular outcomes"""
        try:
            correlations = {}
            
            # Extract cardiovascular metrics
            heart_rate = [d.get("heart_rate", 0) for d in cardiovascular_data]
            blood_pressure = [d.get("systolic_bp", 0) for d in cardiovascular_data]
            cardiac_events = [d.get("cardiac_event", 0) for d in cardiovascular_data]
            
            # Extract solar metrics
            sunspot_numbers = [s.get("sunspot_number", 0) for s in solar_data]
            kp_indices = [s.get("kp_index", 0) for s in solar_data]
            
            # Calculate correlations
            if len(heart_rate) > 10:
                hr_solar_corr = self._calculate_correlation(heart_rate, sunspot_numbers, 0, "pearson")
                hr_geomag_corr = self._calculate_correlation(heart_rate, kp_indices, 0, "pearson")
                
                correlations["heart_rate"] = {
                    "solar_activity": hr_solar_corr,
                    "geomagnetic_activity": hr_geomag_corr
                }
            
            if len(blood_pressure) > 10:
                bp_solar_corr = self._calculate_correlation(blood_pressure, sunspot_numbers, 0, "pearson")
                bp_geomag_corr = self._calculate_correlation(blood_pressure, kp_indices, 0, "pearson")
                
                correlations["blood_pressure"] = {
                    "solar_activity": bp_solar_corr,
                    "geomagnetic_activity": bp_geomag_corr
                }
            
            if len(cardiac_events) > 10:
                ce_solar_corr = self._calculate_correlation(cardiac_events, sunspot_numbers, 0, "pearson")
                ce_geomag_corr = self._calculate_correlation(cardiac_events, kp_indices, 0, "pearson")
                
                correlations["cardiac_events"] = {
                    "solar_activity": ce_solar_corr,
                    "geomagnetic_activity": ce_geomag_corr
                }
            
            return {
                "cardiovascular_correlations": correlations,
                "interpretation": self._interpret_cardiovascular_correlations(correlations),
                "recommendations": self._generate_cardiovascular_recommendations(correlations)
            }
            
        except Exception as e:
            logger.error(f"Error analyzing cardiovascular correlations: {e}")
            raise

    def _extract_health_metrics(self, health_data: List[Dict[str, Any]]) -> Dict[str, List[float]]:
        """Extract health metrics from raw data"""
        metrics = {}
        
        # Common health metrics
        metric_names = [
            "heart_rate", "blood_pressure", "temperature", "respiratory_rate",
            "depression_score", "anxiety_score", "pain_level", "sleep_quality",
            "migraine_intensity", "seizure_frequency", "immune_response"
        ]
        
        for metric in metric_names:
            values = []
            for data_point in health_data:
                if metric in data_point:
                    try:
                        values.append(float(data_point[metric]))
                    except (ValueError, TypeError):
                        continue
            
            if values:
                metrics[metric] = values
        
        return metrics

    def _extract_solar_metrics(self, solar_data: List[Dict[str, Any]]) -> Dict[str, List[float]]:
        """Extract solar metrics from raw data"""
        metrics = {}
        
        # Common solar metrics
        metric_names = [
            "sunspot_number", "solar_flux", "xray_flux", "kp_index", "ap_index",
            "solar_wind_speed", "magnetic_field_strength"
        ]
        
        for metric in metric_names:
            values = []
            for data_point in solar_data:
                if metric in data_point:
                    try:
                        values.append(float(data_point[metric]))
                    except (ValueError, TypeError):
                        continue
            
            if values:
                metrics[metric] = values
        
        return metrics

    def _calculate_correlation(self, x: List[float], y: List[float], lag: int, 
                             correlation_type: str) -> Optional[Dict[str, Any]]:
        """Calculate correlation between two time series with lag"""
        try:
            if len(x) != len(y) or len(x) < 10:
                return None
            
            # Apply lag
            if lag > 0:
                x_lagged = x[lag:]
                y_lagged = y[:-lag]
            else:
                x_lagged = x
                y_lagged = y
            
            if len(x_lagged) < 10:
                return None
            
            # Convert to numpy arrays
            x_array = np.array(x_lagged)
            y_array = np.array(y_lagged)
            
            # Calculate correlation
            if correlation_type.lower() == "pearson":
                correlation, p_value = stats.pearsonr(x_array, y_array)
            elif correlation_type.lower() == "spearman":
                correlation, p_value = stats.spearmanr(x_array, y_array)
            else:
                correlation, p_value = stats.pearsonr(x_array, y_array)
            
            # Calculate confidence interval
            n = len(x_lagged)
            se = np.sqrt((1 - correlation**2) / (n - 2))
            t_critical = stats.t.ppf(0.975, n - 2)
            margin_error = t_critical * se
            
            confidence_interval = [
                correlation - margin_error,
                correlation + margin_error
            ]
            
            return {
                "correlation": correlation,
                "p_value": p_value,
                "sample_size": n,
                "confidence_interval": confidence_interval
            }
            
        except Exception as e:
            logger.error(f"Error calculating correlation: {e}")
            return None

    def _interpret_correlation(self, correlation: float, p_value: float, 
                             health_metric: str, solar_metric: str) -> str:
        """Interpret correlation result"""
        if p_value > 0.05:
            return f"No significant correlation between {health_metric} and {solar_metric}"
        
        strength = "weak"
        if abs(correlation) > 0.7:
            strength = "strong"
        elif abs(correlation) > 0.3:
            strength = "moderate"
        
        direction = "positive" if correlation > 0 else "negative"
        
        return f"{strength.capitalize()} {direction} correlation between {health_metric} and {solar_metric} (r={correlation:.3f}, p={p_value:.3f})"

    def _interpret_mental_health_correlations(self, correlations: Dict[str, Any]) -> str:
        """Interpret mental health correlations"""
        interpretations = []
        
        for condition, data in correlations.items():
            if "solar_activity" in data and data["solar_activity"]:
                solar_corr = data["solar_activity"]["correlation"]
                solar_p = data["solar_activity"]["p_value"]
                if solar_p < 0.05:
                    direction = "increases" if solar_corr > 0 else "decreases"
                    interpretations.append(f"Solar activity {direction} {condition} symptoms")
            
            if "geomagnetic_activity" in data and data["geomagnetic_activity"]:
                geomag_corr = data["geomagnetic_activity"]["correlation"]
                geomag_p = data["geomagnetic_activity"]["p_value"]
                if geomag_p < 0.05:
                    direction = "increases" if geomag_corr > 0 else "decreases"
                    interpretations.append(f"Geomagnetic activity {direction} {condition} symptoms")
        
        return ". ".join(interpretations) if interpretations else "No significant correlations found"

    def _interpret_cardiovascular_correlations(self, correlations: Dict[str, Any]) -> str:
        """Interpret cardiovascular correlations"""
        interpretations = []
        
        for condition, data in correlations.items():
            if "solar_activity" in data and data["solar_activity"]:
                solar_corr = data["solar_activity"]["correlation"]
                solar_p = data["solar_activity"]["p_value"]
                if solar_p < 0.05:
                    direction = "increases" if solar_corr > 0 else "decreases"
                    interpretations.append(f"Solar activity {direction} {condition}")
            
            if "geomagnetic_activity" in data and data["geomagnetic_activity"]:
                geomag_corr = data["geomagnetic_activity"]["correlation"]
                geomag_p = data["geomagnetic_activity"]["p_value"]
                if geomag_p < 0.05:
                    direction = "increases" if geomag_corr > 0 else "decreases"
                    interpretations.append(f"Geomagnetic activity {direction} {condition}")
        
        return ". ".join(interpretations) if interpretations else "No significant correlations found"

    def _generate_mental_health_recommendations(self, correlations: Dict[str, Any]) -> List[str]:
        """Generate mental health recommendations based on correlations"""
        recommendations = []
        
        # Check for significant correlations
        has_significant_correlations = False
        for condition, data in correlations.items():
            if "solar_activity" in data and data["solar_activity"] and data["solar_activity"]["p_value"] < 0.05:
                has_significant_correlations = True
                break
            if "geomagnetic_activity" in data and data["geomagnetic_activity"] and data["geomagnetic_activity"]["p_value"] < 0.05:
                has_significant_correlations = True
                break
        
        if has_significant_correlations:
            recommendations.extend([
                "Monitor space weather conditions during high-risk periods",
                "Consider increased mental health support during solar storms",
                "Implement stress management techniques during geomagnetic activity",
                "Maintain regular sleep schedule to minimize space weather effects"
            ])
        else:
            recommendations.append("No significant space weather correlations detected - continue standard care")
        
        return recommendations

    def _generate_cardiovascular_recommendations(self, correlations: Dict[str, Any]) -> List[str]:
        """Generate cardiovascular recommendations based on correlations"""
        recommendations = []
        
        # Check for significant correlations
        has_significant_correlations = False
        for condition, data in correlations.items():
            if "solar_activity" in data and data["solar_activity"] and data["solar_activity"]["p_value"] < 0.05:
                has_significant_correlations = True
                break
            if "geomagnetic_activity" in data and data["geomagnetic_activity"] and data["geomagnetic_activity"]["p_value"] < 0.05:
                has_significant_correlations = True
                break
        
        if has_significant_correlations:
            recommendations.extend([
                "Monitor cardiovascular parameters during high solar activity",
                "Consider increased monitoring during geomagnetic storms",
                "Maintain regular exercise and healthy diet to minimize space weather effects",
                "Consult healthcare provider if symptoms worsen during space weather events"
            ])
        else:
            recommendations.append("No significant space weather correlations detected - continue standard care")
        
        return recommendations
