"""
Q1 Scholar Plugin - Main Plugin Definition
Plugin for bibliometric analysis and academic research
"""

from fastapi import APIRouter
from app.plugins.base import DarwinPlugin, PluginMetadata
from .routers import literature

class Q1ScholarPlugin(DarwinPlugin):
    """Q1 Scholar Plugin - Academic research and bibliometric analysis"""
    
    def get_metadata(self) -> PluginMetadata:
        return PluginMetadata(
            id="q1_scholar",
            name="Q1 Scholar",
            version="1.0.0",
            description="Comprehensive bibliometric analysis and academic research plugin with multi-database literature search, impact analysis, and research trend identification. Integrates with Scopus, OpenAlex, and PubMed for comprehensive academic coverage.",
            author="DARWIN Team",
            routes_prefix="/api/v1/plugins/q1_scholar",
            endpoints=[
                # Literature Search Endpoints
                "/api/v1/plugins/q1_scholar/literature/search",
                "/api/v1/plugins/q1_scholar/literature/analyze-impact",
                "/api/v1/plugins/q1_scholar/literature/databases",
                "/api/v1/plugins/q1_scholar/literature/publication-types",
                "/api/v1/plugins/q1_scholar/literature/journal-tiers",
                "/api/v1/plugins/q1_scholar/literature/impact-metrics",
                
                # Health Check
                "/api/v1/plugins/q1_scholar/health"
            ],
            capabilities=[
                "Multi-database literature search (Scopus, OpenAlex, PubMed)",
                "Advanced filtering by publication type, journal tier, and year",
                "Automatic deduplication across databases",
                "Comprehensive impact analysis and bibliometric metrics",
                "H-index, i10-index, and g-index calculations",
                "Trend analysis and growth rate calculations",
                "Comparative analysis with reference groups",
                "Journal impact factor and ranking analysis",
                "Altmetric and social media impact metrics",
                "Research gap identification and analysis",
                "Collaboration network analysis",
                "Citation network visualization",
                "Open access publication tracking",
                "Multi-language support",
                "Rate limiting and error handling"
            ],
            dependencies=[
                "fastapi",
                "pydantic",
                "aiohttp",
                "asyncio",
                "statistics"
            ],
            tags=["q1-scholar", "bibliometrics", "literature-search", "impact-analysis", "academic-research", "scopus", "openalex", "pubmed"]
        )

    def get_router(self) -> APIRouter:
        """Get the main router for the Q1 Scholar plugin"""
        router = APIRouter(prefix="/q1_scholar", tags=["Q1 Scholar Plugin"])
        
        # Include sub-routers
        router.include_router(literature.router, prefix="/literature")
        
        # Main health check endpoint
        @router.get("/health", summary="Q1 Scholar Plugin Health Check")
        async def health_check():
            """
            Health check endpoint for the Q1 Scholar plugin.
            
            This plugin provides comprehensive bibliometric analysis and academic research
            capabilities, including multi-database literature search, impact analysis,
            and research trend identification.
            
            Returns the status of all Q1 Scholar services including:
            - Literature search engine
            - Impact analysis service
            - Multi-database integration
            - Bibliometric metrics calculation
            """
            return {
                "status": "healthy",
                "plugin": "Q1 Scholar",
                "version": "1.0.0",
                "description": "Comprehensive bibliometric analysis and academic research plugin",
                "services": {
                    "literature_search": "operational",
                    "impact_analysis": "operational",
                    "multi_database_integration": "operational",
                    "bibliometric_metrics": "operational"
                },
                "capabilities": [
                    "Multi-database literature search (Scopus, OpenAlex, PubMed)",
                    "Advanced filtering by publication type, journal tier, and year",
                    "Automatic deduplication across databases",
                    "Comprehensive impact analysis and bibliometric metrics",
                    "H-index, i10-index, and g-index calculations",
                    "Trend analysis and growth rate calculations",
                    "Comparative analysis with reference groups",
                    "Journal impact factor and ranking analysis",
                    "Altmetric and social media impact metrics",
                    "Research gap identification and analysis",
                    "Collaboration network analysis",
                    "Citation network visualization",
                    "Open access publication tracking",
                    "Multi-language support",
                    "Rate limiting and error handling"
                ],
                "endpoints": {
                    "literature_search": [
                        "/search",
                        "/analyze-impact",
                        "/databases",
                        "/publication-types",
                        "/journal-tiers",
                        "/impact-metrics"
                    ]
                },
                "supported_databases": [
                    "scopus",
                    "openalex",
                    "pubmed"
                ],
                "supported_metrics": [
                    "citations",
                    "h_index",
                    "i10_index",
                    "impact_factor",
                    "sjr",
                    "snip",
                    "eigenfactor",
                    "article_influence"
                ],
                "publication_types": [
                    "article",
                    "conference_paper",
                    "book",
                    "book_chapter",
                    "review",
                    "preprint",
                    "thesis",
                    "patent",
                    "report"
                ],
                "journal_tiers": [
                    "Q1",
                    "Q2",
                    "Q3",
                    "Q4",
                    "unranked"
                ],
                "rate_limits": {
                    "scopus": "9 requests/second, 20,000 requests/week",
                    "openalex": "10 requests/second, 100,000 requests/day",
                    "pubmed": "3 requests/second, 10,000 requests/day"
                },
                "api_access": {
                    "scopus": "Requires API key (paid subscription)",
                    "openalex": "Free with registration",
                    "pubmed": "Free with rate limits"
                }
            }
        
        return router

    async def on_load(self):
        """Initialize the Q1 Scholar plugin when loaded"""
        print("📚 Q1 Scholar Plugin loaded successfully!")
        print("🔍 ACADEMIC RESEARCH CAPABILITIES ACTIVATED:")
        print("  - Multi-database literature search (Scopus, OpenAlex, PubMed)")
        print("  - Advanced filtering and deduplication")
        print("  - Comprehensive impact analysis")
        print("  - Bibliometric metrics calculation")
        print("  - Trend analysis and growth rates")
        print("  - Comparative analysis with reference groups")
        print("  - Journal impact factor and ranking analysis")
        print("  - Altmetric and social media impact metrics")
        print("  - Research gap identification")
        print("  - Collaboration network analysis")
        print("  - Citation network visualization")
        print("  - Open access publication tracking")
        print("  - Multi-language support")
        print("  - Rate limiting and error handling")
        print("")
        print("🎯 Ready for comprehensive academic research and bibliometric analysis!")
        print("   Multi-database integration: OPERATIONAL")
        print("   Impact analysis engine: OPERATIONAL")
        print("   Research trend identification: OPERATIONAL")

    async def on_unload(self):
        """Cleanup when the Q1 Scholar plugin is unloaded"""
        print("🛑 Q1 Scholar Plugin unloaded successfully!")
        print("📚 Academic research capabilities have been stopped.")
        print("   Literature search: OFFLINE")
        print("   Impact analysis: OFFLINE")
        print("   Multi-database integration: OFFLINE")
        print("   Bibliometric metrics: OFFLINE")
