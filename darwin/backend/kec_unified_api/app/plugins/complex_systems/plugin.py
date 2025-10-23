"""
Complex Systems Plugin - Main Plugin Implementation
Comprehensive complex systems analysis including networks, dynamics, and fractals
"""

import logging
from fastapi import APIRouter
from typing import Dict, Any
from .routers import network, dynamics
from ..base import DarwinPlugin, PluginMetadata

logger = logging.getLogger(__name__)


class ComplexSystemsPlugin(DarwinPlugin):
    """Complex Systems Plugin for network analysis and dynamical systems"""
    
    def __init__(self):
        self.name = "complex_systems"
        self.version = "1.0.0"
        self.description = "Comprehensive complex systems analysis including networks, dynamics, and fractals"
        self.router = None
    
    def get_metadata(self) -> PluginMetadata:
        """Get plugin metadata"""
        return PluginMetadata(
            id="complex_systems",
            name=self.name,
            version=self.version,
            description=self.description,
            author="Agourakis",
            routes_prefix="/api/v1/plugins/complex_systems"
        )
    
    def get_router(self) -> APIRouter:
        """Get plugin router"""
        if self.router is None:
            self.router = APIRouter(
                prefix="/complex_systems",
                tags=["Complex Systems"]
            )
            # Include sub-routers
            self.router.include_router(network.router)
            self.router.include_router(dynamics.router)
        return self.router
    
    def get_endpoints(self) -> list:
        """Get plugin endpoints"""
        return [
            {
                "path": "/network/analyze",
                "method": "POST",
                "description": "Perform comprehensive network analysis"
            },
            {
                "path": "/network/centrality",
                "method": "POST",
                "description": "Calculate centrality measures for network nodes"
            },
            {
                "path": "/network/communities",
                "method": "POST",
                "description": "Detect communities in the network"
            },
            {
                "path": "/network/resilience",
                "method": "POST",
                "description": "Analyze network resilience to failures and attacks"
            },
            {
                "path": "/dynamics/simulate",
                "method": "POST",
                "description": "Simulate dynamical systems"
            },
            {
                "path": "/dynamics/analyze",
                "method": "POST",
                "description": "Analyze system dynamics and stability"
            },
            {
                "path": "/health",
                "method": "GET",
                "description": "Plugin health check"
            }
        ]


# Plugin instance
complex_systems_plugin = ComplexSystemsPlugin()