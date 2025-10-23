"""
Heliobiology Plugin - Pydantic Models for Solar and Geomagnetic Data
"""

from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any, Union
from datetime import datetime
from enum import Enum


class SolarActivityLevel(str, Enum):
    """Solar activity levels"""
    MINIMAL = "minimal"
    LOW = "low"
    MODERATE = "moderate"
    HIGH = "high"
    SEVERE = "severe"
    EXTREME = "extreme"


class GeomagneticLevel(str, Enum):
    """Geomagnetic activity levels"""
    QUIET = "quiet"
    UNSETTLED = "unsettled"
    ACTIVE = "active"
    MINOR_STORM = "minor_storm"
    MODERATE_STORM = "moderate_storm"
    STRONG_STORM = "strong_storm"
    SEVERE_STORM = "severe_storm"
    EXTREME_STORM = "extreme_storm"


class SolarFlare(BaseModel):
    """Solar flare information"""
    flare_id: str = Field(..., description="Unique flare identifier")
    class_type: str = Field(..., description="Flare class (X, M, C, B, A)")
    magnitude: float = Field(..., description="Flare magnitude")
    begin_time: datetime = Field(..., description="Flare begin time")
    max_time: datetime = Field(..., description="Flare maximum time")
    end_time: Optional[datetime] = Field(None, description="Flare end time")
    source_location: str = Field(..., description="Source active region")
    peak_flux: float = Field(..., description="Peak X-ray flux")
    integrated_flux: float = Field(..., description="Integrated X-ray flux")


class Sunspot(BaseModel):
    """Sunspot information"""
    region_number: int = Field(..., description="Active region number")
    location: str = Field(..., description="Heliographic coordinates")
    area: float = Field(..., description="Sunspot area in millionths of solar hemisphere")
    classification: str = Field(..., description="McIntosh classification")
    magnetic_type: str = Field(..., description="Magnetic field type")
    spot_count: int = Field(..., description="Number of spots in group")
    penumbra_count: int = Field(..., description="Number of penumbra")
    observation_time: datetime = Field(..., description="Observation time")


class SolarWind(BaseModel):
    """Solar wind parameters"""
    speed: float = Field(..., description="Solar wind speed (km/s)")
    density: float = Field(..., description="Proton density (cm^-3)")
    temperature: float = Field(..., description="Proton temperature (K)")
    magnetic_field_strength: float = Field(..., description="Magnetic field strength (nT)")
    magnetic_field_phi: float = Field(..., description="Magnetic field phi angle (degrees)")
    magnetic_field_theta: float = Field(..., description="Magnetic field theta angle (degrees)")
    timestamp: datetime = Field(..., description="Measurement timestamp")


class GeomagneticIndex(BaseModel):
    """Geomagnetic index data"""
    kp_index: float = Field(..., ge=0.0, le=9.0, description="Kp index (0-9)")
    ap_index: int = Field(..., ge=0, description="Ap index")
    estimated_kp: float = Field(..., ge=0.0, le=9.0, description="Estimated Kp index")
    kp_3hour: List[float] = Field(..., description="3-hour Kp values")
    timestamp: datetime = Field(..., description="Index timestamp")


class SolarCycle(BaseModel):
    """Solar cycle information"""
    cycle_number: int = Field(..., description="Solar cycle number")
    start_date: datetime = Field(..., description="Cycle start date")
    end_date: Optional[datetime] = Field(None, description="Cycle end date")
    maximum_date: Optional[datetime] = Field(None, description="Cycle maximum date")
    minimum_date: Optional[datetime] = Field(None, description="Cycle minimum date")
    maximum_sunspot_number: Optional[float] = Field(None, description="Maximum sunspot number")
    minimum_sunspot_number: Optional[float] = Field(None, description="Minimum sunspot number")
    cycle_length: Optional[int] = Field(None, description="Cycle length in months")


class SolarActivity(BaseModel):
    """Current solar activity summary"""
    sunspot_number: float = Field(..., description="Daily sunspot number")
    solar_flux: float = Field(..., description="10.7 cm solar flux")
    xray_flux: float = Field(..., description="X-ray flux")
    proton_flux: float = Field(..., description="Proton flux")
    electron_flux: float = Field(..., description="Electron flux")
    activity_level: SolarActivityLevel = Field(..., description="Overall activity level")
    active_regions: int = Field(..., description="Number of active regions")
    flares_24h: int = Field(..., description="Number of flares in last 24 hours")
    timestamp: datetime = Field(..., description="Activity timestamp")


class GeomagneticActivity(BaseModel):
    """Current geomagnetic activity"""
    kp_index: float = Field(..., ge=0.0, le=9.0, description="Current Kp index")
    ap_index: int = Field(..., description="Current Ap index")
    activity_level: GeomagneticLevel = Field(..., description="Geomagnetic activity level")
    storm_probability: float = Field(..., ge=0.0, le=1.0, description="Storm probability")
    aurora_latitude: float = Field(..., description="Aurora visibility latitude")
    timestamp: datetime = Field(..., description="Activity timestamp")


class HealthCorrelation(BaseModel):
    """Health correlation with solar/geomagnetic activity"""
    health_metric: str = Field(..., description="Health metric name")
    correlation_coefficient: float = Field(..., ge=-1.0, le=1.0, description="Correlation coefficient")
    p_value: float = Field(..., ge=0.0, le=1.0, description="Statistical significance")
    sample_size: int = Field(..., description="Sample size")
    time_lag: int = Field(..., description="Time lag in hours")
    confidence_interval: List[float] = Field(..., description="95% confidence interval")
    interpretation: str = Field(..., description="Correlation interpretation")


class SolarForecast(BaseModel):
    """Solar activity forecast"""
    forecast_period: str = Field(..., description="Forecast period (3-day, 7-day, etc.)")
    sunspot_number_forecast: float = Field(..., description="Predicted sunspot number")
    solar_flux_forecast: float = Field(..., description="Predicted solar flux")
    flare_probability: float = Field(..., ge=0.0, le=1.0, description="Flare probability")
    geomagnetic_activity_forecast: GeomagneticLevel = Field(..., description="Predicted geomagnetic activity")
    confidence: float = Field(..., ge=0.0, le=1.0, description="Forecast confidence")
    forecast_date: datetime = Field(..., description="Forecast date")


class SolarDataRequest(BaseModel):
    """Request for solar data"""
    start_date: datetime = Field(..., description="Start date for data")
    end_date: datetime = Field(..., description="End date for data")
    data_types: List[str] = Field(..., description="Types of data requested")
    resolution: str = Field("daily", description="Data resolution (hourly, daily, monthly)")


class HealthCorrelationRequest(BaseModel):
    """Request for health correlation analysis"""
    health_data: List[Dict[str, Any]] = Field(..., description="Health data points")
    solar_data: List[Dict[str, Any]] = Field(..., description="Solar data points")
    correlation_type: str = Field("pearson", description="Correlation type (pearson, spearman)")
    max_lag: int = Field(72, ge=1, le=168, description="Maximum time lag in hours")


class SolarAnalysisRequest(BaseModel):
    """Request for solar analysis"""
    analysis_type: str = Field(..., description="Type of analysis requested")
    parameters: Dict[str, Any] = Field(default_factory=dict, description="Analysis parameters")
    time_range: Optional[Dict[str, datetime]] = Field(None, description="Time range for analysis")


class SolarCycleAnalysis(BaseModel):
    """Solar cycle analysis result"""
    current_cycle: SolarCycle = Field(..., description="Current solar cycle")
    cycle_phase: str = Field(..., description="Current cycle phase")
    phase_percentage: float = Field(..., ge=0.0, le=100.0, description="Phase completion percentage")
    predicted_maximum: Optional[datetime] = Field(None, description="Predicted cycle maximum")
    predicted_minimum: Optional[datetime] = Field(None, description="Predicted cycle minimum")
    historical_comparison: Dict[str, Any] = Field(..., description="Comparison with historical cycles")
    trend_analysis: str = Field(..., description="Trend analysis description")


class HeliobiologyReport(BaseModel):
    """Comprehensive heliobiology report"""
    report_date: datetime = Field(..., description="Report generation date")
    solar_activity: SolarActivity = Field(..., description="Current solar activity")
    geomagnetic_activity: GeomagneticActivity = Field(..., description="Current geomagnetic activity")
    solar_forecast: SolarForecast = Field(..., description="Solar activity forecast")
    health_correlations: List[HealthCorrelation] = Field(default_factory=list, description="Health correlations")
    cycle_analysis: SolarCycleAnalysis = Field(..., description="Solar cycle analysis")
    recommendations: List[str] = Field(default_factory=list, description="Health recommendations")
    alerts: List[str] = Field(default_factory=list, description="Health alerts")


class SpaceWeatherAlert(BaseModel):
    """Space weather alert"""
    alert_id: str = Field(..., description="Alert identifier")
    alert_type: str = Field(..., description="Alert type (flare, storm, etc.)")
    severity: str = Field(..., description="Alert severity")
    message: str = Field(..., description="Alert message")
    affected_systems: List[str] = Field(..., description="Affected systems")
    start_time: datetime = Field(..., description="Alert start time")
    end_time: Optional[datetime] = Field(None, description="Alert end time")
    issued_by: str = Field(..., description="Alert issuing authority")
