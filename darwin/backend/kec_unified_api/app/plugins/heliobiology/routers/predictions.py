"""
Prediction & Forecasting API Router
Predict mental state changes based on forecasted geomagnetic activity
"""

from fastapi import APIRouter, Query, HTTPException, Body
from typing import Optional, List, Dict
from pydantic import BaseModel
from datetime import datetime, timedelta

from ..services.noaa_client import NOAAClient
from ..services.correlation_engine import CorrelationEngine
from ..services.mental_state_analyzer import MentalStateAnalyzer

router = APIRouter()

# Service instances (will be injected by plugin)
noaa_client: Optional[NOAAClient] = None
correlation_engine: Optional[CorrelationEngine] = None
mental_state_analyzer: Optional[MentalStateAnalyzer] = None


def set_services(noaa: NOAAClient, corr: CorrelationEngine, mental: MentalStateAnalyzer):
    """Set service instances (called by plugin on_load)"""
    global noaa_client, correlation_engine, mental_state_analyzer
    noaa_client = noaa
    correlation_engine = corr
    mental_state_analyzer = mental


# Request models
class RiskPredictionRequest(BaseModel):
    user_id: str
    forecast_hours: int = 24
    mental_state_category: str = "anxiety"


class CohortRiskRequest(BaseModel):
    forecast_hours: int = 24
    mental_state_category: str = "anxiety"


@router.get("/health")
async def health_check():
    """Health check for prediction service"""
    return {
        "status": "operational",
        "service": "heliobiology_predictions",
        "capabilities": [
            "mental_state_risk_prediction",
            "cohort_risk_assessment",
            "geomagnetic_activity_forecast",
            "alert_generation"
        ]
    }


@router.get("/forecast-geomagnetic")
async def forecast_geomagnetic_activity(
    hours: int = Query(24, ge=1, le=72, description="Forecast horizon in hours")
):
    """
    Forecast geomagnetic activity based on current solar conditions

    Uses:
    - Current Kp index trends
    - Solar flare activity
    - CME trajectories
    - Solar wind speed

    Note: This is a simplified forecast. Full implementation would use
    NOAA's actual forecast models.
    """
    if not noaa_client:
        raise HTTPException(status_code=503, detail="NOAA client not initialized")

    # Get current conditions
    current_kp = await noaa_client.get_current_kp_index()
    solar_wind = await noaa_client.get_current_solar_wind()

    # Get recent activity
    end_date = datetime.utcnow()
    start_date = end_date - timedelta(days=3)

    cmes = await noaa_client.get_cmes(
        start_date.strftime("%Y-%m-%d"),
        end_date.strftime("%Y-%m-%d")
    )

    # Simple forecast logic
    forecast = []
    from datetime import timezone
    current_time = datetime.now(timezone.utc)

    # Base forecast on current Kp
    base_kp = current_kp.get("kp_index", 2)

    for hour in range(hours):
        forecast_time = current_time + timedelta(hours=hour)

        # Check for CME arrivals (simplified - assumes 48h transit time)
        cme_impact = False
        for cme in cmes:
            if cme.get("speed_km_s", 0) > 500:  # Fast CME
                cme_time = datetime.fromisoformat(cme["start_time"].replace("Z", "+00:00"))
                arrival_time = cme_time + timedelta(hours=48)

                if abs((forecast_time - arrival_time).total_seconds()) < 3600 * 6:  # Within 6h
                    cme_impact = True
                    break

        # Forecast Kp (simplified model)
        if cme_impact:
            forecast_kp = min(base_kp + 3, 9)
        else:
            # Gradual return to baseline
            forecast_kp = max(base_kp - (hour * 0.1), 2)

        forecast.append({
            "timestamp": forecast_time.isoformat(),
            "hours_ahead": hour,
            "forecast_kp": round(forecast_kp, 1),
            "confidence": "medium" if hour < 24 else "low",
            "cme_impact_expected": cme_impact
        })

    return {
        "forecast_horizon_hours": hours,
        "generated_at": current_time.isoformat(),
        "current_conditions": {
            "kp_index": current_kp.get("kp_index"),
            "solar_wind_speed": solar_wind.get("speed_km_s")
        },
        "upcoming_cmes": len([c for c in cmes if c.get("speed_km_s", 0) > 500]),
        "forecast": forecast,
        "note": "Simplified forecast model - integrate NOAA/SWPC operational forecasts for production"
    }


@router.post("/predict-mental-state-risk")
async def predict_mental_state_risk(request: RiskPredictionRequest = Body(...)):
    """
    Predict mental state risk based on forecasted geomagnetic activity

    Uses:
    1. User's baseline mental state metrics
    2. Historical correlation strength
    3. Forecasted geomagnetic activity
    4. Optimal lag time from correlation analysis

    Returns risk assessment and recommendations
    """
    if not all([noaa_client, correlation_engine, mental_state_analyzer]):
        raise HTTPException(status_code=503, detail="Services not initialized")

    # Get user baseline
    baseline = await mental_state_analyzer.compute_baseline_metrics(
        request.user_id,
        baseline_days=30
    )

    if "error" in baseline:
        raise HTTPException(status_code=404, detail=baseline["error"])

    # Get geomagnetic forecast
    forecast_response = await forecast_geomagnetic_activity(hours=request.forecast_hours)
    forecast = forecast_response["forecast"]

    # Calculate risk score for each forecast period
    risk_timeline = []

    for forecast_point in forecast:
        forecast_kp = forecast_point["forecast_kp"]

        # Risk calculation (simplified)
        if forecast_kp >= 7:
            risk_level = "HIGH"
            risk_score = 0.8
        elif forecast_kp >= 5:
            risk_level = "MODERATE"
            risk_score = 0.5
        elif forecast_kp >= 3:
            risk_level = "LOW"
            risk_score = 0.3
        else:
            risk_level = "MINIMAL"
            risk_score = 0.1

        risk_timeline.append({
            "timestamp": forecast_point["timestamp"],
            "hours_ahead": forecast_point["hours_ahead"],
            "forecast_kp": forecast_kp,
            "risk_level": risk_level,
            "risk_score": risk_score,
            "category": request.mental_state_category
        })

    # Overall assessment
    max_risk = max(risk_timeline, key=lambda x: x["risk_score"])
    avg_risk = sum(r["risk_score"] for r in risk_timeline) / len(risk_timeline)

    return {
        "user_id": request.user_id,
        "mental_state_category": request.mental_state_category,
        "forecast_horizon_hours": request.forecast_hours,
        "generated_at": datetime.utcnow().isoformat(),
        "baseline_metrics": baseline.get("baseline_metrics", {}).get(request.mental_state_category),
        "risk_timeline": risk_timeline,
        "summary": {
            "average_risk_score": round(avg_risk, 2),
            "peak_risk": {
                "timestamp": max_risk["timestamp"],
                "level": max_risk["risk_level"],
                "score": max_risk["risk_score"]
            },
            "high_risk_periods": len([r for r in risk_timeline if r["risk_level"] == "HIGH"]),
            "moderate_risk_periods": len([r for r in risk_timeline if r["risk_level"] == "MODERATE"])
        },
        "recommendations": self._generate_recommendations(max_risk, avg_risk, request.mental_state_category)
    }


@router.post("/cohort-risk-assessment")
async def cohort_risk_assessment(request: CohortRiskRequest = Body(...)):
    """
    Assess risk for entire cohort based on forecasted geomagnetic activity

    Population-level prediction for research planning
    """
    if not noaa_client:
        raise HTTPException(status_code=503, detail="NOAA client not initialized")

    # Get geomagnetic forecast
    forecast_response = await forecast_geomagnetic_activity(hours=request.forecast_hours)
    forecast = forecast_response["forecast"]

    # Calculate population risk
    risk_timeline = []

    for forecast_point in forecast:
        forecast_kp = forecast_point["forecast_kp"]

        # Population-level risk (percentage expected to show effects)
        if forecast_kp >= 7:
            expected_affected_percent = 60
            risk_level = "HIGH"
        elif forecast_kp >= 5:
            expected_affected_percent = 30
            risk_level = "MODERATE"
        elif forecast_kp >= 3:
            expected_affected_percent = 10
            risk_level = "LOW"
        else:
            expected_affected_percent = 5
            risk_level = "MINIMAL"

        risk_timeline.append({
            "timestamp": forecast_point["timestamp"],
            "hours_ahead": forecast_point["hours_ahead"],
            "forecast_kp": forecast_kp,
            "risk_level": risk_level,
            "expected_affected_percent": expected_affected_percent
        })

    return {
        "mental_state_category": request.mental_state_category,
        "forecast_horizon_hours": request.forecast_hours,
        "generated_at": datetime.utcnow().isoformat(),
        "risk_timeline": risk_timeline,
        "research_recommendations": {
            "increase_monitoring": any(r["risk_level"] in ["HIGH", "MODERATE"] for r in risk_timeline),
            "optimal_measurement_periods": [
                r["timestamp"] for r in risk_timeline
                if r["risk_level"] == "HIGH"
            ][:5],
            "expected_peak_effects": max(risk_timeline, key=lambda x: x["expected_affected_percent"])
        }
    }


@router.get("/alerts")
async def get_prediction_alerts(
    hours_ahead: int = Query(24, ge=1, le=72, description="Alert horizon in hours")
):
    """
    Generate alerts for upcoming high-risk periods

    Returns alerts when significant geomagnetic activity is forecasted
    """
    if not noaa_client:
        raise HTTPException(status_code=503, detail="NOAA client not initialized")

    # Get forecast
    forecast_response = await forecast_geomagnetic_activity(hours=hours_ahead)
    forecast = forecast_response["forecast"]

    # Generate alerts
    alerts = []

    for forecast_point in forecast:
        if forecast_point["forecast_kp"] >= 5:
            alerts.append({
                "timestamp": forecast_point["timestamp"],
                "hours_ahead": forecast_point["hours_ahead"],
                "alert_type": "geomagnetic_activity",
                "severity": "high" if forecast_point["forecast_kp"] >= 7 else "moderate",
                "forecast_kp": forecast_point["forecast_kp"],
                "message": f"Kp index forecasted at {forecast_point['forecast_kp']} - increased mental state monitoring recommended",
                "cme_impact": forecast_point.get("cme_impact_expected", False)
            })

    return {
        "alert_horizon_hours": hours_ahead,
        "generated_at": datetime.utcnow().isoformat(),
        "active_alerts": alerts,
        "alert_count": len(alerts),
        "max_severity": max([a["severity"] for a in alerts], default="none") if alerts else "none"
    }


@router.get("/research-planning")
async def research_planning_recommendations(
    days_ahead: int = Query(7, ge=1, le=30, description="Planning horizon in days")
):
    """
    Generate research planning recommendations

    Identifies optimal periods for:
    - Baseline data collection (quiet periods)
    - High-activity observation (storm periods)
    - Controlled studies
    """
    if not noaa_client:
        raise HTTPException(status_code=503, detail="NOAA client not initialized")

    # Get extended forecast
    forecast_response = await forecast_geomagnetic_activity(hours=days_ahead * 24)
    forecast = forecast_response["forecast"]

    # Identify optimal periods
    quiet_periods = []
    active_periods = []
    storm_periods = []

    current_period = None
    period_type = None

    for i, forecast_point in enumerate(forecast):
        kp = forecast_point["forecast_kp"]

        if kp < 3:
            new_type = "quiet"
        elif kp < 5:
            new_type = "active"
        else:
            new_type = "storm"

        if new_type != period_type:
            if current_period:
                # Save previous period
                target_list = {
                    "quiet": quiet_periods,
                    "active": active_periods,
                    "storm": storm_periods
                }[period_type]

                target_list.append({
                    "start": forecast[current_period]["timestamp"],
                    "end": forecast[i - 1]["timestamp"],
                    "duration_hours": i - current_period,
                    "avg_kp": sum(f["forecast_kp"] for f in forecast[current_period:i]) / (i - current_period)
                })

            current_period = i
            period_type = new_type

    return {
        "planning_horizon_days": days_ahead,
        "generated_at": datetime.utcnow().isoformat(),
        "periods": {
            "quiet": quiet_periods,
            "active": active_periods,
            "storm": storm_periods
        },
        "recommendations": {
            "baseline_data_collection": {
                "recommended_periods": quiet_periods[:3],
                "rationale": "Quiet geomagnetic conditions ideal for establishing baselines"
            },
            "correlation_studies": {
                "recommended_periods": storm_periods[:3],
                "rationale": "High geomagnetic activity provides strongest signal for correlation analysis"
            },
            "controlled_comparisons": {
                "quiet_control": quiet_periods[0] if quiet_periods else None,
                "active_test": storm_periods[0] if storm_periods else None,
                "rationale": "Compare mental states during quiet vs. storm conditions"
            }
        }
    }


def _generate_recommendations(max_risk: Dict, avg_risk: float, category: str) -> List[str]:
    """Generate personalized recommendations based on risk assessment"""
    recommendations = []

    if max_risk["risk_level"] == "HIGH":
        recommendations.append(f"HIGH RISK period forecasted at {max_risk['timestamp']}")
        recommendations.append(f"Consider increased monitoring for {category}")
        recommendations.append("Prepare coping strategies in advance")
        recommendations.append("Ensure medication compliance if applicable")

    elif max_risk["risk_level"] == "MODERATE":
        recommendations.append(f"MODERATE RISK period forecasted at {max_risk['timestamp']}")
        recommendations.append("Maintain awareness of mental state changes")
        recommendations.append("Use standard coping mechanisms if needed")

    elif avg_risk > 0.3:
        recommendations.append("Sustained elevated geomagnetic activity forecasted")
        recommendations.append("Regular self-monitoring recommended")

    else:
        recommendations.append("Low risk period forecasted")
        recommendations.append("Good opportunity for baseline data collection")

    return recommendations
