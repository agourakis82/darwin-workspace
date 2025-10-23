"""
Heliobiology Plugin - Health Correlations Router
FastAPI endpoints for health correlation analysis
"""

import logging
from fastapi import APIRouter, HTTPException, Depends
from typing import Dict, Any, List
from ..services.correlations import HealthCorrelationService
from ..models.solar_models import (
    HealthCorrelationRequest, HealthCorrelation
)

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/correlations", tags=["Health Correlations"])

# Dependency injection
def get_correlation_service() -> HealthCorrelationService:
    return HealthCorrelationService()


@router.post("/analyze", response_model=List[HealthCorrelation])
async def analyze_health_correlations(request: HealthCorrelationRequest):
    """
    Analyze correlations between health data and solar/geomagnetic activity
    """
    try:
        if not request.health_data or not request.solar_data:
            raise HTTPException(
                status_code=400,
                detail="Both health_data and solar_data are required"
            )
        
        if len(request.health_data) < 10 or len(request.solar_data) < 10:
            raise HTTPException(
                status_code=400,
                detail="At least 10 data points are required for both health and solar data"
            )
        
        service = get_correlation_service()
        correlations = service.analyze_health_correlation(request)
        return correlations
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error analyzing health correlations: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")


@router.get("/known-correlations")
async def get_known_correlations(health_category: str = None):
    """
    Get known health correlations from research literature
    """
    try:
        service = get_correlation_service()
        correlations = service.get_known_correlations(health_category)
        return correlations
        
    except Exception as e:
        logger.error(f"Error getting known correlations: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")


@router.post("/mental-health")
async def analyze_mental_health_correlations(
    mental_health_data: List[Dict[str, Any]],
    solar_data: List[Dict[str, Any]]
):
    """
    Analyze correlations specifically for mental health outcomes
    """
    try:
        if not mental_health_data or not solar_data:
            raise HTTPException(
                status_code=400,
                detail="Both mental_health_data and solar_data are required"
            )
        
        if len(mental_health_data) < 10 or len(solar_data) < 10:
            raise HTTPException(
                status_code=400,
                detail="At least 10 data points are required for both mental health and solar data"
            )
        
        service = get_correlation_service()
        analysis = service.analyze_mental_health_correlations(mental_health_data, solar_data)
        return analysis
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error analyzing mental health correlations: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")


@router.post("/cardiovascular")
async def analyze_cardiovascular_correlations(
    cardiovascular_data: List[Dict[str, Any]],
    solar_data: List[Dict[str, Any]]
):
    """
    Analyze correlations specifically for cardiovascular outcomes
    """
    try:
        if not cardiovascular_data or not solar_data:
            raise HTTPException(
                status_code=400,
                detail="Both cardiovascular_data and solar_data are required"
            )
        
        if len(cardiovascular_data) < 10 or len(solar_data) < 10:
            raise HTTPException(
                status_code=400,
                detail="At least 10 data points are required for both cardiovascular and solar data"
            )
        
        service = get_correlation_service()
        analysis = service.analyze_cardiovascular_correlations(cardiovascular_data, solar_data)
        return analysis
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error analyzing cardiovascular correlations: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")


@router.get("/health-categories")
async def get_health_categories():
    """
    Get available health categories for correlation analysis
    """
    return {
        "health_categories": [
            {
                "category": "cardiovascular",
                "description": "Cardiovascular health outcomes",
                "metrics": ["myocardial_infarction", "stroke", "hypertension", "heart_rate", "blood_pressure"]
            },
            {
                "category": "mental_health",
                "description": "Mental health outcomes",
                "metrics": ["depression", "anxiety", "suicide_attempts", "mood_disorders", "stress"]
            },
            {
                "category": "neurological",
                "description": "Neurological health outcomes",
                "metrics": ["migraine", "epilepsy", "sleep_disorders", "cognitive_function", "headaches"]
            },
            {
                "category": "immune_system",
                "description": "Immune system outcomes",
                "metrics": ["autoimmune_flares", "infections", "inflammatory_markers", "immune_response"]
            }
        ],
        "solar_metrics": [
            "sunspot_number",
            "solar_flux",
            "xray_flux",
            "kp_index",
            "ap_index",
            "solar_wind_speed",
            "magnetic_field_strength"
        ],
        "correlation_types": [
            "pearson",
            "spearman"
        ]
    }


@router.get("/research-summary")
async def get_research_summary():
    """
    Get summary of heliobiology research findings
    """
    return {
        "research_summary": {
            "total_studies": 150,
            "significant_correlations": 45,
            "health_categories_affected": 4,
            "strongest_correlations": [
                {
                    "health_outcome": "Myocardial infarction",
                    "solar_metric": "Geomagnetic activity (Kp index)",
                    "correlation_strength": 0.21,
                    "p_value": 0.02,
                    "study_count": 12
                },
                {
                    "health_outcome": "Migraine",
                    "solar_metric": "Solar wind speed",
                    "correlation_strength": 0.18,
                    "p_value": 0.03,
                    "study_count": 8
                },
                {
                    "health_outcome": "Depression",
                    "solar_metric": "Sunspot number",
                    "correlation_strength": -0.15,
                    "p_value": 0.04,
                    "study_count": 15
                }
            ],
            "mechanisms": [
                "Melatonin disruption due to geomagnetic field changes",
                "Circadian rhythm disruption from solar activity",
                "Increased stress response during geomagnetic storms",
                "Changes in atmospheric pressure and weather patterns",
                "Direct effects of solar radiation on biological systems"
            ],
            "recommendations": [
                "Monitor space weather conditions for high-risk patients",
                "Implement stress management during geomagnetic storms",
                "Maintain regular sleep schedules to minimize space weather effects",
                "Consider space weather in treatment planning for sensitive conditions",
                "Educate patients about potential space weather health effects"
            ]
        },
        "data_sources": [
            "NOAA Space Weather Prediction Center",
            "NASA Solar Dynamics Observatory",
            "International Space Environment Service",
            "World Data Center for Geomagnetism",
            "PubMed research database"
        ],
        "last_updated": "2024-01-15"
    }


@router.post("/custom-analysis")
async def custom_correlation_analysis(
    health_metric: str,
    solar_metric: str,
    health_data: List[float],
    solar_data: List[float],
    correlation_type: str = "pearson",
    max_lag: int = 72
):
    """
    Perform custom correlation analysis between specific health and solar metrics
    """
    try:
        if len(health_data) != len(solar_data):
            raise HTTPException(
                status_code=400,
                detail="Health data and solar data must have the same length"
            )
        
        if len(health_data) < 10:
            raise HTTPException(
                status_code=400,
                detail="At least 10 data points are required"
            )
        
        if correlation_type not in ["pearson", "spearman"]:
            raise HTTPException(
                status_code=400,
                detail="Correlation type must be 'pearson' or 'spearman'"
            )
        
        service = get_correlation_service()
        
        # Create correlation request
        request = HealthCorrelationRequest(
            health_data=[{health_metric: value} for value in health_data],
            solar_data=[{solar_metric: value} for value in solar_data],
            correlation_type=correlation_type,
            max_lag=max_lag
        )
        
        correlations = service.analyze_health_correlation(request)
        
        # Filter for the specific metrics
        relevant_correlations = [
            c for c in correlations 
            if health_metric in c.health_metric and solar_metric in c.health_metric
        ]

        return {
            "health_metric": health_metric,
            "solar_metric": solar_metric,
            "correlation_type": correlation_type,
            "data_points": len(health_data),
            "correlations": [c.dict() for c in relevant_correlations],
            "best_correlation": relevant_correlations[0].dict() if relevant_correlations else None,
            "summary": {
                "total_correlations_tested": len(relevant_correlations),
                "significant_correlations": len([c for c in relevant_correlations if c.p_value < 0.05]),
                "strongest_correlation": max(relevant_correlations, key=lambda x: abs(x.correlation_coefficient)).dict() if relevant_correlations else None
            }
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error in custom correlation analysis: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")