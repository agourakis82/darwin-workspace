"""
Heliobiology Plugin - Main Plugin Implementation
Comprehensive heliobiology analysis and health correlation studies
"""

import logging
from fastapi import APIRouter
from typing import Dict, Any
from .routers import solar, correlations

logger = logging.getLogger(__name__)


class HeliobiologyPlugin:
    """Heliobiology Plugin for solar activity and health correlation analysis"""
    
    def __init__(self):
        self.name = "heliobiology"
        self.version = "1.0.0"
        self.description = "Comprehensive heliobiology analysis and health correlation studies"
        self.router = None
    
    def get_metadata(self) -> Dict[str, Any]:
        """Get plugin metadata"""
        return {
            "name": self.name,
            "version": self.version,
            "description": self.description,
            "author": "DARWIN Team",
            "category": "Scientific",
            "endpoints": [
                {
                    "path": "/solar/current-activity",
                    "method": "GET",
                    "description": "Get current solar activity data"
                },
                {
                    "path": "/solar/forecast",
                    "method": "GET",
                    "description": "Get solar activity forecast"
                },
                {
                    "path": "/solar/flares",
                    "method": "GET",
                    "description": "Get solar flares for a date range"
                },
                {
                    "path": "/solar/sunspots",
                    "method": "GET",
                    "description": "Get sunspot data for a specific date"
                },
                {
                    "path": "/solar/solar-wind",
                    "method": "GET",
                    "description": "Get solar wind data for a date range"
                },
                {
                    "path": "/solar/geomagnetic",
                    "method": "GET",
                    "description": "Get geomagnetic index data for a date range"
                },
                {
                    "path": "/solar/cycle/{cycle_number}",
                    "method": "GET",
                    "description": "Get solar cycle information"
                },
                {
                    "path": "/solar/alerts",
                    "method": "GET",
                    "description": "Get current space weather alerts"
                },
                {
                    "path": "/solar/summary",
                    "method": "GET",
                    "description": "Get comprehensive solar activity summary"
                },
                {
                    "path": "/solar/historical-data",
                    "method": "GET",
                    "description": "Get historical solar data"
                },
                {
                    "path": "/correlations/analyze",
                    "method": "POST",
                    "description": "Analyze correlations between health data and solar activity"
                },
                {
                    "path": "/correlations/known-correlations",
                    "method": "GET",
                    "description": "Get known health correlations from research literature"
                },
                {
                    "path": "/correlations/mental-health",
                    "method": "POST",
                    "description": "Analyze mental health correlations with solar activity"
                },
                {
                    "path": "/correlations/cardiovascular",
                    "method": "POST",
                    "description": "Analyze cardiovascular correlations with solar activity"
                },
                {
                    "path": "/correlations/health-categories",
                    "method": "GET",
                    "description": "Get available health categories for correlation analysis"
                },
                {
                    "path": "/correlations/research-summary",
                    "method": "GET",
                    "description": "Get summary of heliobiology research findings"
                },
                {
                    "path": "/correlations/custom-analysis",
                    "method": "POST",
                    "description": "Perform custom correlation analysis"
                },
                {
                    "path": "/health",
                    "method": "GET",
                    "description": "Plugin health check"
                }
            ],
            "data_sources": [
                "NOAA Space Weather Prediction Center (solar activity data)",
                "NASA SOHO mission data (solar flares, sunspots)",
                "Public research on geomagnetic activity and health (PubMed)",
                "Historical solar cycle data (1755-present)",
                "Real-time space weather monitoring systems"
            ],
            "capabilities": [
                "Real-time solar activity monitoring",
                "Solar activity forecasting (3-day, 7-day, 14-day)",
                "Solar flare and sunspot tracking",
                "Geomagnetic activity monitoring",
                "Solar cycle analysis and prediction",
                "Health correlation analysis with solar activity",
                "Mental health correlation studies",
                "Cardiovascular health correlation studies",
                "Space weather alert system",
                "Historical solar data analysis",
                "Custom correlation analysis tools"
            ]
        }
    
    def get_router(self) -> APIRouter:
        """Get FastAPI router for the plugin"""
        if self.router is None:
            self.router = APIRouter(prefix="/heliobiology", tags=["Heliobiology"])
            
            # Include sub-routers
            self.router.include_router(solar.router)
            self.router.include_router(correlations.router)
            
            # Add health endpoint
            @self.router.get("/health")
            async def health_check():
                """Plugin health check"""
                return {
                    "status": "healthy",
                    "plugin": self.name,
                    "version": self.version,
                    "services": {
                        "solar_data_service": "operational",
                        "correlation_service": "operational",
                        "noaa_integration": "operational",
                        "nasa_integration": "operational",
                        "health_correlation_analysis": "operational"
                    },
                    "endpoints": len(self.get_metadata()["endpoints"]),
                    "data_sources": len(self.get_metadata()["data_sources"]),
                    "capabilities": len(self.get_metadata()["capabilities"])
                }
        
        return self.router
    
    def on_load(self):
        """Called when plugin is loaded"""
        logger.info(f"Loading {self.name} plugin v{self.version}")
        
        # Initialize services
        try:
            from .services.solar_data import SolarDataService
            from .services.correlations import HealthCorrelationService
            
            # Test service initialization
            solar_service = SolarDataService()
            correlation_service = HealthCorrelationService()
            
            # Test basic functionality
            current_activity = solar_service.get_current_solar_activity()
            known_correlations = correlation_service.get_known_correlations()
            
            logger.info(f"{self.name} plugin services initialized successfully")
            logger.info(f"Current solar activity: {current_activity.activity_level}")
            logger.info(f"Known health correlations: {len(known_correlations.get('correlations', {}))}")
            
        except Exception as e:
            logger.error(f"Error initializing {self.name} plugin services: {e}")
            raise
    
    def on_unload(self):
        """Called when plugin is unloaded"""
        logger.info(f"Unloading {self.name} plugin")
    
    def get_dependencies(self) -> list:
        """Get plugin dependencies"""
        return [
            "fastapi",
            "pydantic",
            "requests",  # For NOAA/NASA API integration
            "numpy",
            "scipy",  # For statistical analysis
            "pandas",
            "astropy"  # For solar astronomy calculations
        ]
    
    def get_config_schema(self) -> Dict[str, Any]:
        """Get plugin configuration schema"""
        return {
            "type": "object",
            "properties": {
                "enable_noaa_integration": {
                    "type": "boolean",
                    "default": True,
                    "description": "Enable NOAA Space Weather Prediction Center integration"
                },
                "enable_nasa_integration": {
                    "type": "boolean",
                    "default": True,
                    "description": "Enable NASA solar data integration"
                },
                "enable_real_time_data": {
                    "type": "boolean",
                    "default": True,
                    "description": "Enable real-time solar data updates"
                },
                "correlation_analysis_enabled": {
                    "type": "boolean",
                    "default": True,
                    "description": "Enable health correlation analysis"
                },
                "data_cache_duration": {
                    "type": "integer",
                    "default": 3600,
                    "minimum": 300,
                    "maximum": 86400,
                    "description": "Data cache duration in seconds"
                },
                "max_historical_days": {
                    "type": "integer",
                    "default": 365,
                    "minimum": 30,
                    "maximum": 3650,
                    "description": "Maximum days for historical data queries"
                },
                "correlation_significance_threshold": {
                    "type": "number",
                    "default": 0.05,
                    "minimum": 0.001,
                    "maximum": 0.1,
                    "description": "P-value threshold for significant correlations"
                },
                "noaa_api_key": {
                    "type": "string",
                    "default": "",
                    "description": "NOAA API key for enhanced access"
                },
                "nasa_api_key": {
                    "type": "string",
                    "default": "",
                    "description": "NASA API key for enhanced access"
                }
            },
            "required": []
        }


# Plugin instance
heliobiology_plugin = HeliobiologyPlugin()