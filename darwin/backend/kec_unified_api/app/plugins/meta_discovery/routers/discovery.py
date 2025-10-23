"""
Meta-Discovery Plugin - Discovery Router
Endpoints for cross-domain discovery and system orchestration
"""

from fastapi import APIRouter, Depends, HTTPException, Query
from typing import List, Optional, Dict, Any
from ..models.meta_discovery_models import (
    Domain, MetaDiscoveryStatus, DiscoveryInsight, DiscoveryInsightsResponse,
    CrossDomainConnection, ConnectionDiscoveryRequest, ConnectionDiscoveryResponse
)
from ..services.plugin_connector import PluginConnector

router = APIRouter()

def get_plugin_connector():
    return PluginConnector()

@router.get("/status", response_model=MetaDiscoveryStatus, summary="Get Meta-Discovery System Status")
async def get_system_status(connector: PluginConnector = Depends(get_plugin_connector)):
    """
    Get the overall status of the Meta-Discovery system.
    
    This endpoint provides comprehensive information about:
    - System operational status
    - Connected plugins and their health
    - Total hypotheses generated
    - Active experiments
    - Cross-domain connections discovered
    - Last activity timestamp
    
    **System Status Levels:**
    - fully_operational: All plugins healthy
    - mostly_operational: 80%+ plugins healthy
    - partially_operational: 50%+ plugins healthy
    - degraded: Less than 50% plugins healthy
    """
    try:
        status = await connector.get_system_status()
        return status
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error getting system status: {str(e)}")

@router.post("/discover-connections", response_model=ConnectionDiscoveryResponse, summary="Discover Cross-Domain Connections")
async def discover_connections(
    target_domains: List[Domain] = Query(..., min_length=2, description="Domains to analyze for connections"),
    connection_types: Optional[List[str]] = Query(None, description="Types of connections to look for"),
    min_connection_strength: float = Query(0.3, ge=0.0, le=1.0, description="Minimum connection strength threshold"),
    max_connections: int = Query(10, ge=1, le=50, description="Maximum number of connections to return"),
    connector: PluginConnector = Depends(get_plugin_connector)
):
    """
    Discover cross-domain connections between scientific domains.
    
    This revolutionary endpoint analyzes multiple scientific domains to identify
    unexpected connections and potential research opportunities. It queries
    relevant plugins and analyzes their data to find novel cross-domain patterns.
    
    **Connection Types:**
    - material_chemistry: Biomaterial-chemical interactions
    - solar_mental_health: Solar activity effects on mental health
    - system_properties: Complex systems analysis of domain properties
    - general_correlation: Statistical correlations between domains
    - mechanistic_pathways: Causal mechanisms between domains
    
    **Example Discoveries:**
    - Solar activity affects biomaterial degradation rates
    - Philosophical reasoning improves psychiatric outcomes
    - Complex systems analysis predicts drug interactions
    - AI models enhance cross-domain hypothesis generation
    """
    try:
        if len(target_domains) < 2:
            raise HTTPException(status_code=400, detail="At least 2 domains are required for connection discovery")
        
        # Discover connections using plugin connector
        connections = await connector.discover_cross_domain_connections(target_domains, connection_types)
        
        # Filter by connection strength
        filtered_connections = [
            conn for conn in connections 
            if conn.get("connection_strength", 0) >= min_connection_strength
        ]
        
        # Limit results
        if len(filtered_connections) > max_connections:
            filtered_connections = filtered_connections[:max_connections]
        
        # Generate connection network representation
        connection_network = {
            "nodes": list(set([conn["domain_a"] for conn in filtered_connections] + 
                            [conn["domain_b"] for conn in filtered_connections])),
            "edges": [
                {
                    "source": conn["domain_a"],
                    "target": conn["domain_b"],
                    "strength": conn["connection_strength"],
                    "type": conn["connection_types"][0] if conn["connection_types"] else "general"
                }
                for conn in filtered_connections
            ],
            "total_connections": len(filtered_connections),
            "average_strength": sum(conn["connection_strength"] for conn in filtered_connections) / len(filtered_connections) if filtered_connections else 0
        }
        
        # Generate insights
        insights = [
            f"Discovered {len(filtered_connections)} cross-domain connections between {len(target_domains)} domains",
            f"Average connection strength: {connection_network['average_strength']:.2f}",
            f"Most connected domain: {max(connection_network['nodes'], key=lambda x: sum(1 for edge in connection_network['edges'] if edge['source'] == x or edge['target'] == x)) if connection_network['nodes'] else 'None'}"
        ]
        
        return ConnectionDiscoveryResponse(
            connections=filtered_connections,
            connection_network=connection_network,
            insights=insights
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error discovering connections: {str(e)}")

@router.post("/generate-insights", response_model=DiscoveryInsightsResponse, summary="Generate Discovery Insights")
async def generate_insights(
    domains: List[Domain] = Query(..., min_length=2, description="Domains to analyze for insights"),
    connector: PluginConnector = Depends(get_plugin_connector)
):
    """
    Generate insights from cross-domain analysis.
    
    This endpoint performs deep analysis across multiple domains to generate
    actionable insights for research and discovery. It combines data from
    multiple plugins to identify patterns, opportunities, and novel research directions.
    
    **Insight Types:**
    - cross_domain_connection: Direct connections between domains
    - multi_domain_analysis: Complex multi-domain interaction patterns
    - emergent_properties: Properties that emerge from domain interactions
    - research_opportunities: Identified gaps and opportunities
    - methodological_insights: Novel methodological approaches
    """
    try:
        if len(domains) < 2:
            raise HTTPException(status_code=400, detail="At least 2 domains are required for insight generation")
        
        # Discover connections first
        connections = await connector.discover_cross_domain_connections(domains)
        
        # Generate insights from connections
        insights = await connector.generate_cross_domain_insights(domains, connections)
        
        # Categorize insights
        insight_categories = {}
        for insight in insights:
            category = insight.insight_type
            if category not in insight_categories:
                insight_categories[category] = 0
            insight_categories[category] += 1
        
        # Get top insights by confidence
        top_insights = sorted(insights, key=lambda x: x.confidence, reverse=True)[:5]
        
        # Generate recommendations
        recommendations = [
            f"Focus on {domains[0].value} and {domains[1].value} connections for highest impact",
            "Consider multi-domain experimental designs to test cross-domain hypotheses",
            "Explore AI-assisted analysis for complex multi-domain patterns",
            "Develop interdisciplinary collaboration frameworks",
            "Investigate emergent properties in multi-domain systems"
        ]
        
        return DiscoveryInsightsResponse(
            insights=insights,
            insight_categories=insight_categories,
            top_insights=top_insights,
            recommendations=recommendations
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating insights: {str(e)}")

@router.post("/orchestrate-query", summary="Orchestrate Cross-Domain Query")
async def orchestrate_cross_domain_query(
    query: str = Query(..., min_length=10, description="Query to analyze across domains"),
    domains: List[Domain] = Query(..., min_length=2, description="Domains to query"),
    query_type: str = Query("analysis", description="Type of query: analysis, classification, generation"),
    connector: PluginConnector = Depends(get_plugin_connector)
):
    """
    Orchestrate a query across multiple scientific domains.
    
    This powerful endpoint distributes a single query across multiple domain-specific
    plugins and synthesizes the results to provide comprehensive cross-domain analysis.
    It's the core of the Meta-Discovery system's ability to generate novel insights.
    
    **Query Types:**
    - analysis: Deep analysis across domains
    - classification: Multi-domain classification
    - generation: Cross-domain content generation
    - synthesis: Literature and knowledge synthesis
    - prediction: Multi-domain prediction
    
    **Example Queries:**
    - "How do solar storms affect mental health and biomaterial properties?"
    - "What are the ethical implications of AI in psychiatric diagnosis?"
    - "How can complex systems theory improve drug interaction prediction?"
    """
    try:
        if not query.strip():
            raise HTTPException(status_code=400, detail="Query cannot be empty")
        
        if len(domains) < 2:
            raise HTTPException(status_code=400, detail="At least 2 domains are required for cross-domain query")
        
        # Orchestrate the query
        result = await connector.orchestrate_cross_domain_query(query, domains, query_type)
        
        return result
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error orchestrating cross-domain query: {str(e)}")

@router.get("/plugin-status", summary="Get Individual Plugin Status")
async def get_plugin_status(
    domain: Optional[Domain] = Query(None, description="Specific domain to check, or all if not specified"),
    connector: PluginConnector = Depends(get_plugin_connector)
):
    """
    Get detailed status information for individual plugins.
    
    Returns comprehensive status information including:
    - Connection status
    - Available endpoints
    - Last health check
    - Plugin capabilities
    - Error messages (if any)
    """
    try:
        if domain:
            # Get status for specific domain
            status = await connector.get_system_status()
            plugin_status = next(
                (p for p in status.connected_plugins if p.plugin_domain == domain),
                None
            )
            
            if not plugin_status:
                raise HTTPException(status_code=404, detail=f"Plugin for domain {domain.value} not found")
            
            return {
                "domain": domain.value,
                "status": plugin_status
            }
        else:
            # Get status for all plugins
            status = await connector.get_system_status()
            return {
                "all_plugins": status.connected_plugins,
                "system_status": status.system_status,
                "total_plugins": len(status.connected_plugins),
                "healthy_plugins": len([p for p in status.connected_plugins if p.connection_status == "healthy"])
            }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error getting plugin status: {str(e)}")

@router.get("/connection-templates", summary="Get Cross-Domain Connection Templates")
async def get_connection_templates():
    """
    Get available templates for cross-domain connections.
    
    Returns predefined templates that guide the discovery of connections
    between different scientific domains. These templates help identify
    common patterns and facilitate novel hypothesis generation.
    """
    try:
        templates = [
            {
                "domains": ["biomaterials", "chemistry"],
                "connection_type": "material_chemistry",
                "description": "Drug-biomaterial interactions and surface chemistry effects",
                "example_hypotheses": [
                    "Chemical surface modifications improve biomaterial biocompatibility",
                    "Drug release kinetics depend on biomaterial chemical composition"
                ]
            },
            {
                "domains": ["psychiatry", "heliobiology"],
                "connection_type": "solar_mental_health",
                "description": "Solar activity effects on mental health and behavior",
                "example_hypotheses": [
                    "Geomagnetic storms increase anxiety levels in vulnerable populations",
                    "Solar cycle variations affect seasonal affective disorder severity"
                ]
            },
            {
                "domains": ["philosophy", "psychiatry"],
                "connection_type": "ethical_mental_health",
                "description": "Ethical frameworks for mental health treatment and diagnosis",
                "example_hypotheses": [
                    "Philosophical reasoning training improves psychiatric treatment outcomes",
                    "Ethical frameworks enhance diagnostic accuracy in psychiatry"
                ]
            },
            {
                "domains": ["complex_systems", "biomaterials"],
                "connection_type": "system_properties",
                "description": "Complex systems analysis of biomaterial properties and behavior",
                "example_hypotheses": [
                    "Network analysis predicts biomaterial biocompatibility",
                    "Complex systems modeling optimizes scaffold architecture"
                ]
            },
            {
                "domains": ["huggingface", "psychiatry"],
                "connection_type": "ai_mental_health",
                "description": "AI and machine learning applications in mental health",
                "example_hypotheses": [
                    "AI-powered text analysis improves psychiatric diagnosis",
                    "Natural language processing enhances therapy conversation analysis"
                ]
            },
            {
                "domains": ["q1_scholar", "biomaterials"],
                "connection_type": "research_impact",
                "description": "Bibliometric analysis of biomaterials research impact",
                "example_hypotheses": [
                    "Citation network analysis reveals emerging biomaterials trends",
                    "Research impact metrics predict clinical translation success"
                ]
            }
        ]
        
        return {
            "templates": templates,
            "total_templates": len(templates),
            "usage": "These templates guide cross-domain connection discovery and hypothesis generation"
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving connection templates: {str(e)}")

@router.get("/health", summary="Discovery Service Health Check")
async def health_check():
    """
    Health check endpoint for the discovery service.
    """
    return {
        "status": "healthy",
        "service": "Discovery Service",
        "version": "1.0.0",
        "endpoints": [
            "/status",
            "/discover-connections",
            "/generate-insights",
            "/orchestrate-query",
            "/plugin-status",
            "/connection-templates"
        ],
        "capabilities": [
            "Cross-domain connection discovery",
            "Multi-domain insight generation",
            "Plugin orchestration",
            "System status monitoring",
            "Connection template management"
        ]
    }
