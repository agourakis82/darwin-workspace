"""
Internal Medicine Plugin - Main Plugin Implementation
Comprehensive internal medicine assessment and clinical decision support
"""

import logging
from fastapi import APIRouter
from typing import Dict, Any
from .routers import clinical, diagnosis
from ..base import DarwinPlugin, PluginMetadata

logger = logging.getLogger(__name__)


class InternalMedicinePlugin(DarwinPlugin):
    """Internal Medicine Plugin for comprehensive clinical assessment"""
    
    def __init__(self):
        self.name = "internal_medicine"
        self.version = "1.0.0"
        self.description = "Comprehensive internal medicine assessment and clinical decision support"
        self.router = None
    
    def get_metadata(self) -> PluginMetadata:
        """Get plugin metadata"""
        return PluginMetadata(
            id="internal_medicine",
            name=self.name,
            version=self.version,
            description=self.description,
            author="Agourakis",
            routes_prefix="/api/v1/plugins/internal_medicine"
        )
    
    def get_router(self) -> APIRouter:
        """Get FastAPI router"""
        if self.router is None:
            self.router = APIRouter()
            self.router.include_router(clinical.router)
            self.router.include_router(diagnosis.router)
        return self.router
    
    def get_endpoints(self) -> list:
        """Get plugin endpoints"""
        return [
            {
                "path": "/diagnosis/suggest",
                "method": "POST",
                "description": "Suggest clinical diagnosis based on symptoms and findings"
            },
            {
                "path": "/diagnosis/differential",
                "method": "POST",
                "description": "Generate differential diagnosis list"
            },
            {
                "path": "/clinical/assess",
                "method": "POST",
                "description": "Perform comprehensive clinical assessment"
            },
            {
                "path": "/clinical/labs",
                "method": "POST",
                "description": "Interpret laboratory results"
            },
            {
                "path": "/drugs/interactions",
                "method": "POST",
                "description": "Check drug interactions and contraindications"
            },
            {
                "path": "/health",
                "method": "GET",
                "description": "Plugin health check"
            }
        ]


# Plugin instance
internal_medicine_plugin = InternalMedicinePlugin()