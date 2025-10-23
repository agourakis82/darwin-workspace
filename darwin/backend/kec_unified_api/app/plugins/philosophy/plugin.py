"""
Philosophy Plugin - Main Plugin Definition
Integrates argument analysis, logical reasoning, and ethical evaluation
"""

from fastapi import APIRouter
from kec_unified_api.app.plugins.base_plugin import DarwinPlugin, PluginMetadata
from .routers import argument, ethics

class PhilosophyPlugin(DarwinPlugin):
    """Philosophy Plugin for argument analysis, logical reasoning, and ethical evaluation"""
    
    def get_metadata(self) -> PluginMetadata:
        return PluginMetadata(
            name="Philosophy",
            version="1.0.0",
            description="Advanced philosophical analysis tools including argument analysis, logical reasoning, fallacy detection, and ethical evaluation using multiple frameworks.",
            endpoints=[
                # Argument Analysis Endpoints
                "/api/v1/plugins/philosophy/argument/analyze",
                "/api/v1/plugins/philosophy/argument/logical-reasoning",
                "/api/v1/plugins/philosophy/argument/validate-statement",
                "/api/v1/plugins/philosophy/argument/fallacy-types",
                "/api/v1/plugins/philosophy/argument/argument-types",
                "/api/v1/plugins/philosophy/argument/philosophical-domains",
                "/api/v1/plugins/philosophy/argument/logical-rules",
                
                # Ethics Analysis Endpoints
                "/api/v1/plugins/philosophy/ethics/analyze-dilemma",
                "/api/v1/plugins/philosophy/ethics/evaluate-decision",
                "/api/v1/plugins/philosophy/ethics/frameworks",
                "/api/v1/plugins/philosophy/ethics/principles",
                "/api/v1/plugins/philosophy/ethics/values",
                "/api/v1/plugins/philosophy/ethics/stakeholder-types",
                "/api/v1/plugins/philosophy/ethics/conflict-types",
                
                # Health Check
                "/api/v1/plugins/philosophy/health"
            ],
            capabilities=[
                "Argument structure analysis",
                "Logical fallacy detection",
                "Logical reasoning validation",
                "Ethical dilemma analysis",
                "Multi-framework ethical evaluation",
                "Stakeholder analysis",
                "Ethical conflict identification",
                "Philosophical domain classification",
                "Logical proof generation",
                "Ethical recommendation generation"
            ],
            dependencies=[
                "fastapi",
                "pydantic",
                "python-multipart"
            ],
            tags=["philosophy", "ethics", "logic", "argumentation", "reasoning"]
        )

    def get_router(self) -> APIRouter:
        """Get the main router for the Philosophy plugin"""
        router = APIRouter(prefix="/philosophy", tags=["Philosophy Plugin"])
        
        # Include sub-routers
        router.include_router(argument.router, prefix="/argument")
        router.include_router(ethics.router, prefix="/ethics")
        
        # Main health check endpoint
        @router.get("/health", summary="Philosophy Plugin Health Check")
        async def health_check():
            """
            Health check endpoint for the Philosophy plugin.
            
            Returns the status of all Philosophy plugin services including:
            - Argument analysis service
            - Logical reasoning engine
            - Ethics framework service
            """
            return {
                "status": "healthy",
                "plugin": "Philosophy",
                "version": "1.0.0",
                "services": {
                    "argument_analysis": "operational",
                    "logical_reasoning": "operational",
                    "ethics_framework": "operational"
                },
                "capabilities": [
                    "Argument structure analysis",
                    "Logical fallacy detection",
                    "Logical reasoning validation",
                    "Ethical dilemma analysis",
                    "Multi-framework ethical evaluation",
                    "Stakeholder analysis",
                    "Ethical conflict identification",
                    "Philosophical domain classification",
                    "Logical proof generation",
                    "Ethical recommendation generation"
                ],
                "endpoints": {
                    "argument_analysis": [
                        "/analyze",
                        "/logical-reasoning",
                        "/validate-statement",
                        "/fallacy-types",
                        "/argument-types",
                        "/philosophical-domains",
                        "/logical-rules"
                    ],
                    "ethics_analysis": [
                        "/analyze-dilemma",
                        "/evaluate-decision",
                        "/frameworks",
                        "/principles",
                        "/values",
                        "/stakeholder-types",
                        "/conflict-types"
                    ]
                }
            }
        
        return router

    async def on_load(self):
        """Initialize the Philosophy plugin when loaded"""
        print("Philosophy Plugin loaded successfully!")
        print("Available services:")
        print("  - Argument Analysis: Logical structure, fallacy detection, reasoning validation")
        print("  - Ethics Framework: Multi-framework ethical analysis and evaluation")
        print("  - Logical Engine: Statement validation, proof generation, error detection")
        print("  - Stakeholder Analysis: Ethical stakeholder identification and analysis")
        print("  - Conflict Resolution: Ethical conflict identification and resolution suggestions")

    async def on_unload(self):
        """Cleanup when the Philosophy plugin is unloaded"""
        print("Philosophy Plugin unloaded successfully!")
        print("All philosophical analysis services have been stopped.")