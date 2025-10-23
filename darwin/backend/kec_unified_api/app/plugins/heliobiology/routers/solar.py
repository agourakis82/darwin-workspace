"""
Heliobiology Plugin - Solar Activity Router
FastAPI endpoints for solar activity data and forecasts
"""

import logging
from fastapi import APIRouter, HTTPException, Depends, Query
from typing import Dict, Any, List, Optional
from datetime import datetime, timedelta
from ..services.solar_data import SolarDataService
from ..models.solar_models import (
    SolarDataRequest, SolarForecast, SolarCycle, SolarActivity,
    SolarFlare, Sunspot, SolarWind, GeomagneticIndex
)

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/solar", tags=["Solar Activity"])

# Dependency injection
def get_solar_data_service() -> SolarDataService:
    return SolarDataService()


@router.get("/current-activity", response_model=SolarActivity)
async def get_current_solar_activity():
    """
    Get current solar activity data
    """
    try:
        service = get_solar_data_service()
        activity = service.get_current_solar_activity()
        return activity
        
    except Exception as e:
        logger.error(f"Error getting current solar activity: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")


@router.get("/forecast", response_model=SolarForecast)
async def get_solar_forecast(
    forecast_period: str = Query("3-day", description="Forecast period (3-day, 7-day)")
):
    """
    Get solar activity forecast
    """
    try:
        if forecast_period not in ["3-day", "7-day", "14-day"]:
            raise HTTPException(
                status_code=400,
                detail="Forecast period must be one of: 3-day, 7-day, 14-day"
            )
        
        service = get_solar_data_service()
        forecast = service.get_solar_forecast(forecast_period)
        return forecast
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting solar forecast: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")


@router.get("/flares", response_model=List[SolarFlare])
async def get_solar_flares(
    start_date: datetime = Query(..., description="Start date for flare data"),
    end_date: datetime = Query(..., description="End date for flare data")
):
    """
    Get solar flares for a date range
    """
    try:
        if start_date >= end_date:
            raise HTTPException(
                status_code=400,
                detail="Start date must be before end date"
            )
        
        if (end_date - start_date).days > 30:
            raise HTTPException(
                status_code=400,
                detail="Date range cannot exceed 30 days"
            )
        
        service = get_solar_data_service()
        flares = service.get_solar_flares(start_date, end_date)
        return flares
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting solar flares: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")


@router.get("/sunspots", response_model=List[Sunspot])
async def get_sunspots(
    date: datetime = Query(default_factory=datetime.now, description="Date for sunspot data")
):
    """
    Get sunspot data for a specific date
    """
    try:
        service = get_solar_data_service()
        sunspots = service.get_sunspots(date)
        return sunspots
        
    except Exception as e:
        logger.error(f"Error getting sunspots: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")


@router.get("/solar-wind", response_model=List[SolarWind])
async def get_solar_wind(
    start_date: datetime = Query(..., description="Start date for solar wind data"),
    end_date: datetime = Query(..., description="End date for solar wind data")
):
    """
    Get solar wind data for a date range
    """
    try:
        if start_date >= end_date:
            raise HTTPException(
                status_code=400,
                detail="Start date must be before end date"
            )
        
        if (end_date - start_date).days > 7:
            raise HTTPException(
                status_code=400,
                detail="Date range cannot exceed 7 days"
            )
        
        service = get_solar_data_service()
        solar_wind = service.get_solar_wind(start_date, end_date)
        return solar_wind
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting solar wind data: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")


@router.get("/geomagnetic", response_model=List[GeomagneticIndex])
async def get_geomagnetic_index(
    start_date: datetime = Query(..., description="Start date for geomagnetic data"),
    end_date: datetime = Query(..., description="End date for geomagnetic data")
):
    """
    Get geomagnetic index data for a date range
    """
    try:
        if start_date >= end_date:
            raise HTTPException(
                status_code=400,
                detail="Start date must be before end date"
            )
        
        if (end_date - start_date).days > 30:
            raise HTTPException(
                status_code=400,
                detail="Date range cannot exceed 30 days"
            )
        
        service = get_solar_data_service()
        geomagnetic_data = service.get_geomagnetic_index(start_date, end_date)
        return geomagnetic_data
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting geomagnetic index: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")


@router.get("/cycle/{cycle_number}", response_model=SolarCycle)
async def get_solar_cycle(cycle_number: int):
    """
    Get solar cycle information
    """
    try:
        if cycle_number < 1 or cycle_number > 25:
            raise HTTPException(
                status_code=400,
                detail="Solar cycle number must be between 1 and 25"
            )
        
        service = get_solar_data_service()
        cycle_info = service.get_solar_cycle_info(cycle_number)
        return cycle_info
        
    except HTTPException:
        raise
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        logger.error(f"Error getting solar cycle info: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")


@router.get("/alerts")
async def get_space_weather_alerts():
    """
    Get current space weather alerts
    """
    try:
        service = get_solar_data_service()
        alerts = service.get_space_weather_alerts()
        return {
            "alerts": alerts,
            "total_alerts": len(alerts),
            "active_alerts": len([a for a in alerts if a.get("end_time") is None or a["end_time"] > datetime.now()])
        }
        
    except Exception as e:
        logger.error(f"Error getting space weather alerts: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")


@router.get("/summary")
async def get_solar_activity_summary():
    """
    Get comprehensive solar activity summary
    """
    try:
        service = get_solar_data_service()
        
        # Get current activity
        current_activity = service.get_current_solar_activity()
        
        # Get 3-day forecast
        forecast = service.get_solar_forecast("3-day")
        
        # Get current cycle info
        current_cycle = service.get_solar_cycle_info(25)
        
        # Get recent flares (last 7 days)
        end_date = datetime.now()
        start_date = end_date - timedelta(days=7)
        recent_flares = service.get_solar_flares(start_date, end_date)
        
        # Get space weather alerts
        alerts = service.get_space_weather_alerts()
        
        return {
            "current_activity": current_activity.dict(),
            "forecast": forecast.dict(),
            "current_cycle": current_cycle.dict(),
            "recent_flares": {
                "total_flares": len(recent_flares),
                "significant_flares": len([f for f in recent_flares if f.class_type in ["M", "X"]]),
                "latest_flare": recent_flares[-1].dict() if recent_flares else None
            },
            "space_weather_alerts": {
                "total_alerts": len(alerts),
                "active_alerts": len([a for a in alerts if a.get("end_time") is None or a["end_time"] > datetime.now()]),
                "alerts": alerts
            },
            "summary_timestamp": datetime.now()
        }
        
    except Exception as e:
        logger.error(f"Error getting solar activity summary: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")


@router.get("/historical-data")
async def get_historical_solar_data(
    start_date: datetime = Query(..., description="Start date for historical data"),
    end_date: datetime = Query(..., description="End date for historical data"),
    data_type: str = Query("sunspot", description="Type of data (sunspot, solar_flux, kp_index)")
):
    """
    Get historical solar data
    """
    try:
        if start_date >= end_date:
            raise HTTPException(
                status_code=400,
                detail="Start date must be before end date"
            )
        
        if (end_date - start_date).days > 365:
            raise HTTPException(
                status_code=400,
                detail="Date range cannot exceed 1 year"
            )
        
        if data_type not in ["sunspot", "solar_flux", "kp_index", "geomagnetic"]:
            raise HTTPException(
                status_code=400,
                detail="Data type must be one of: sunspot, solar_flux, kp_index, geomagnetic"
            )
        
        service = get_solar_data_service()
        
        if data_type == "sunspot":
            # Get sunspot data for each day in range
            data_points = []
            current_date = start_date
            while current_date <= end_date:
                sunspots = service.get_sunspots(current_date)
                if sunspots:
                    data_points.append({
                        "date": current_date,
                        "sunspot_number": sum(s.area for s in sunspots) / len(sunspots) if sunspots else 0,
                        "active_regions": len(sunspots)
                    })
                current_date += timedelta(days=1)
        
        elif data_type == "solar_flux":
            # Simulate solar flux data
            data_points = []
            current_date = start_date
            while current_date <= end_date:
                # Simulate solar flux based on solar cycle
                cycle_progress = (current_date.year - 2019) / 11  # Approximate cycle length
                base_flux = 70 + (80 * abs(cycle_progress - 0.5) * 2)  # Peak around cycle maximum
                data_points.append({
                    "date": current_date,
                    "solar_flux": base_flux
                })
                current_date += timedelta(days=1)
        
        elif data_type in ["kp_index", "geomagnetic"]:
            # Get geomagnetic data
            geomagnetic_data = service.get_geomagnetic_index(start_date, end_date)
            data_points = [
                {
                    "date": g.timestamp,
                    "kp_index": g.kp_index,
                    "ap_index": g.ap_index
                }
                for g in geomagnetic_data
            ]

        return {
            "data_type": data_type,
            "start_date": start_date,
            "end_date": end_date,
            "data_points": data_points,
            "total_points": len(data_points)
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting historical solar data: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")