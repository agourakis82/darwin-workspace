"""
Psychiatry Plugin - Main Plugin Implementation
Comprehensive psychiatric assessment and diagnostic support
"""

import logging
from fastapi import APIRouter
from typing import Dict, Any
from .routers import clinical, diagnostics
from ..base import DarwinPlugin, PluginMetadata

logger = logging.getLogger(__name__)


class PsychiatryPlugin(DarwinPlugin):
    """Psychiatry Plugin for comprehensive mental health assessment"""
    
    def __init__(self):
        self.name = "psychiatry"
        self.version = "1.0.0"
        self.description = "Comprehensive psychiatric assessment and diagnostic support"
        self.router = None
    
    def get_metadata(self) -> PluginMetadata:
        """Get plugin metadata"""
        return PluginMetadata(
            id="psychiatry",
            name=self.name,
            version=self.version,
            description=self.description,
            author="Agourakis",
            routes_prefix="/api/v1/plugins/psychiatry"
        )
    
    def get_router(self) -> APIRouter:
        """Get FastAPI router"""
        if self.router is None:
            self.router = APIRouter()
            self.router.include_router(clinical.router)
            self.router.include_router(diagnostics.router)
        return self.router
    
    def get_endpoints(self) -> list:
        """Get plugin endpoints"""
        return [
            {
                "path": "/clinical/assess",
                "method": "POST",
                "description": "Perform clinical assessment (PHQ-9, GAD-7, MADRS)"
            },
            {
                "path": "/clinical/score",
                "method": "POST",
                "description": "Score assessment questionnaires"
            },
            {
                "path": "/clinical/track",
                "method": "POST",
                "description": "Track patient progress over time"
            },
            {
                "path": "/diagnostics/suggest",
                "method": "POST",
                "description": "Suggest psychiatric diagnoses based on symptoms"
            },
            {
                "path": "/diagnostics/dsm5",
                "method": "POST",
                "description": "Check DSM-5 diagnostic criteria"
            },
            {
                "path": "/health",
                "method": "GET",
                "description": "Plugin health check"
            }
        ]


# Plugin instance
psychiatry_plugin = PsychiatryPlugin()