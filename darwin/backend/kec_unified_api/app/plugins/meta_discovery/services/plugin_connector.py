"""
Meta-Discovery Plugin - Plugin Connector Service
Manages connections to all other plugins and orchestrates cross-domain queries
"""

import logging
import asyncio
import httpx
from typing import List, Dict, Any, Optional, Tuple
from datetime import datetime
import json

from ..models.meta_discovery_models import (
    Domain, PluginConnection, MetaDiscoveryStatus, DiscoveryInsight
)

logger = logging.getLogger(__name__)


class PluginConnector:
    """Service for connecting to and orchestrating all DARWIN plugins"""
    
    def __init__(self):
        self.plugin_configs = {
            Domain.BIOMATERIALS: {
                "name": "Biomaterials",
                "base_url": "http://localhost:8091/api/v1/plugins/biomaterials",
                "endpoints": [
                    "/scaffold/analyze",
                    "/scaffold/optimize",
                    "/biocompatibility/assess",
                    "/tissue/integration",
                    "/health"
                ],
                "capabilities": [
                    "scaffold_analysis",
                    "biocompatibility_assessment",
                    "tissue_integration_modeling",
                    "mechanical_property_optimization"
                ]
            },
            Domain.CHEMISTRY: {
                "name": "Chemistry",
                "base_url": "http://localhost:8091/api/v1/plugins/chemistry",
                "endpoints": [
                    "/molecule/analyze",
                    "/reaction/predict",
                    "/synthesis/design",
                    "/property/calculate",
                    "/health"
                ],
                "capabilities": [
                    "molecular_analysis",
                    "reaction_prediction",
                    "synthesis_design",
                    "property_calculation"
                ]
            },
            Domain.PHYSICS: {
                "name": "Physics",
                "base_url": "http://localhost:8091/api/v1/plugins/physics",
                "endpoints": [
                    "/simulation/run",
                    "/property/calculate",
                    "/model/optimize",
                    "/analysis/perform",
                    "/health"
                ],
                "capabilities": [
                    "physics_simulation",
                    "property_calculation",
                    "model_optimization",
                    "data_analysis"
                ]
            },
            Domain.PSYCHIATRY: {
                "name": "Psychiatry",
                "base_url": "http://localhost:8091/api/v1/plugins/psychiatry",
                "endpoints": [
                    "/clinical/phq9",
                    "/clinical/gad7",
                    "/diagnostics/suggest",
                    "/nlp/sentiment",
                    "/health"
                ],
                "capabilities": [
                    "clinical_assessment",
                    "diagnostic_support",
                    "mental_health_nlp",
                    "symptom_analysis"
                ]
            },
            Domain.INTERNAL_MEDICINE: {
                "name": "Internal Medicine",
                "base_url": "http://localhost:8091/api/v1/plugins/internal_medicine",
                "endpoints": [
                    "/diagnosis/suggest",
                    "/clinical/lab/interpret",
                    "/clinical/drug/interactions",
                    "/clinical/vitals/assess",
                    "/health"
                ],
                "capabilities": [
                    "differential_diagnosis",
                    "lab_interpretation",
                    "drug_interaction_checking",
                    "vital_signs_assessment"
                ]
            },
            Domain.PHILOSOPHY: {
                "name": "Philosophy",
                "base_url": "http://localhost:8091/api/v1/plugins/philosophy",
                "endpoints": [
                    "/argument/analyze",
                    "/logical-reasoning",
                    "/validate-statement",
                    "/ethics/analyze-dilemma",
                    "/health"
                ],
                "capabilities": [
                    "argument_analysis",
                    "logical_reasoning",
                    "ethical_evaluation",
                    "fallacy_detection"
                ]
            },
            Domain.COMPLEX_SYSTEMS: {
                "name": "Complex Systems",
                "base_url": "http://localhost:8091/api/v1/plugins/complex_systems",
                "endpoints": [
                    "/network/analyze",
                    "/network/centrality",
                    "/network/community",
                    "/dynamics/simulate/lorenz",
                    "/health"
                ],
                "capabilities": [
                    "network_analysis",
                    "centrality_calculation",
                    "community_detection",
                    "dynamics_simulation"
                ]
            },
            Domain.HELIOBIOLOGY: {
                "name": "Heliobiology",
                "base_url": "http://localhost:8091/api/v1/plugins/heliobiology",
                "endpoints": [
                    "/solar/current-activity",
                    "/solar/forecast",
                    "/correlations/mental-health",
                    "/correlations/cardiovascular",
                    "/health"
                ],
                "capabilities": [
                    "solar_activity_monitoring",
                    "health_correlation_analysis",
                    "geomagnetic_effects",
                    "solar_forecasting"
                ]
            },
            Domain.HUGGINGFACE: {
                "name": "HuggingFace",
                "base_url": "http://localhost:8091/api/v1/plugins/huggingface",
                "endpoints": [
                    "/models/search",
                    "/inference/text-generation",
                    "/inference/text-classification",
                    "/inference/embeddings",
                    "/health"
                ],
                "capabilities": [
                    "model_discovery",
                    "text_generation",
                    "text_classification",
                    "embedding_generation"
                ]
            },
            Domain.Q1_SCHOLAR: {
                "name": "Q1 Scholar",
                "base_url": "http://localhost:8091/api/v1/plugins/q1_scholar",
                "endpoints": [
                    "/journals/search",
                    "/papers/search",
                    "/metrics/impact",
                    "/trends/analyze",
                    "/health"
                ],
                "capabilities": [
                    "journal_search",
                    "paper_discovery",
                    "impact_metrics",
                    "trend_analysis"
                ]
            }
        }
        
        self.connected_plugins = {}
        self.last_health_check = {}

    async def get_system_status(self) -> MetaDiscoveryStatus:
        """Get the overall status of the Meta-Discovery system"""
        try:
            # Check health of all plugins
            plugin_connections = []
            total_hypotheses = 0
            active_experiments = 0
            cross_domain_connections = 0
            
            for domain, config in self.plugin_configs.items():
                connection = await self._check_plugin_health(domain, config)
                plugin_connections.append(connection)
                
                if connection.connection_status == "healthy":
                    # Get plugin-specific metrics
                    metrics = await self._get_plugin_metrics(domain, config)
                    total_hypotheses += metrics.get("hypotheses_generated", 0)
                    active_experiments += metrics.get("active_experiments", 0)
                    cross_domain_connections += metrics.get("cross_domain_connections", 0)
            
            # Determine overall system status
            healthy_plugins = sum(1 for conn in plugin_connections if conn.connection_status == "healthy")
            total_plugins = len(plugin_connections)
            
            if healthy_plugins == total_plugins:
                system_status = "fully_operational"
            elif healthy_plugins >= total_plugins * 0.8:
                system_status = "mostly_operational"
            elif healthy_plugins >= total_plugins * 0.5:
                system_status = "partially_operational"
            else:
                system_status = "degraded"
            
            return MetaDiscoveryStatus(
                system_status=system_status,
                connected_plugins=plugin_connections,
                total_hypotheses_generated=total_hypotheses,
                active_experiments=active_experiments,
                cross_domain_connections=cross_domain_connections,
                last_activity=datetime.now()
            )
            
        except Exception as e:
            logger.error(f"Error getting system status: {e}")
            raise

    async def _check_plugin_health(self, domain: Domain, config: Dict[str, Any]) -> PluginConnection:
        """Check the health of a specific plugin"""
        try:
            async with httpx.AsyncClient(timeout=5.0) as client:
                response = await client.get(f"{config['base_url']}/health")
                response.raise_for_status()
                health_data = response.json()
                
                self.last_health_check[domain] = datetime.now()
                
                return PluginConnection(
                    plugin_name=config["name"],
                    plugin_domain=domain,
                    connection_status="healthy",
                    available_endpoints=config["endpoints"],
                    last_health_check=datetime.now(),
                    capabilities=config["capabilities"]
                )
                
        except Exception as e:
            logger.warning(f"Plugin {config['name']} health check failed: {e}")
            return PluginConnection(
                plugin_name=config["name"],
                plugin_domain=domain,
                connection_status="unhealthy",
                available_endpoints=[],
                last_health_check=datetime.now(),
                capabilities=[]
            )

    async def _get_plugin_metrics(self, domain: Domain, config: Dict[str, Any]) -> Dict[str, Any]:
        """Get metrics from a specific plugin"""
        try:
            # This would typically call plugin-specific metrics endpoints
            # For now, return mock data
            return {
                "hypotheses_generated": 0,
                "active_experiments": 0,
                "cross_domain_connections": 0
            }
            
        except Exception as e:
            logger.error(f"Error getting metrics for {config['name']}: {e}")
            return {}

    async def query_plugin(
        self,
        domain: Domain,
        endpoint: str,
        method: str = "GET",
        data: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """Query a specific plugin endpoint"""
        try:
            if domain not in self.plugin_configs:
                raise ValueError(f"Unknown domain: {domain}")
            
            config = self.plugin_configs[domain]
            url = f"{config['base_url']}{endpoint}"
            
            async with httpx.AsyncClient(timeout=30.0) as client:
                if method.upper() == "GET":
                    response = await client.get(url, params=data)
                elif method.upper() == "POST":
                    response = await client.post(url, json=data)
                else:
                    raise ValueError(f"Unsupported method: {method}")
                
                response.raise_for_status()
                return response.json()
                
        except Exception as e:
            logger.error(f"Error querying plugin {domain.value}: {e}")
            raise

    async def query_multiple_plugins(
        self,
        queries: List[Tuple[Domain, str, str, Optional[Dict[str, Any]]]]
    ) -> Dict[Domain, Dict[str, Any]]:
        """Query multiple plugins in parallel"""
        try:
            tasks = []
            for domain, endpoint, method, data in queries:
                task = self.query_plugin(domain, endpoint, method, data)
                tasks.append((domain, task))
            
            results = {}
            for domain, task in tasks:
                try:
                    result = await task
                    results[domain] = result
                except Exception as e:
                    logger.error(f"Error querying {domain.value}: {e}")
                    results[domain] = {"error": str(e)}
            
            return results
            
        except Exception as e:
            logger.error(f"Error querying multiple plugins: {e}")
            raise

    async def discover_cross_domain_connections(
        self,
        domains: List[Domain],
        connection_types: Optional[List[str]] = None
    ) -> List[Dict[str, Any]]:
        """Discover connections between domains by querying relevant plugins"""
        try:
            connections = []
            
            # Query each domain for relevant data
            domain_data = {}
            for domain in domains:
                try:
                    # Get domain-specific data that might reveal connections
                    if domain == Domain.BIOMATERIALS:
                        data = await self.query_plugin(domain, "/scaffold/analyze", "GET")
                    elif domain == Domain.CHEMISTRY:
                        data = await self.query_plugin(domain, "/molecule/analyze", "GET")
                    elif domain == Domain.PSYCHIATRY:
                        data = await self.query_plugin(domain, "/clinical/phq9", "GET")
                    elif domain == Domain.HELIOBIOLOGY:
                        data = await self.query_plugin(domain, "/solar/current-activity", "GET")
                    else:
                        data = await self.query_plugin(domain, "/health", "GET")
                    
                    domain_data[domain] = data
                    
                except Exception as e:
                    logger.warning(f"Could not get data from {domain.value}: {e}")
                    domain_data[domain] = {"error": str(e)}
            
            # Analyze data for cross-domain connections
            for i, domain_a in enumerate(domains):
                for domain_b in domains[i+1:]:
                    connection = await self._analyze_domain_connection(
                        domain_a, domain_b, domain_data.get(domain_a), domain_data.get(domain_b)
                    )
                    if connection:
                        connections.append(connection)
            
            return connections
            
        except Exception as e:
            logger.error(f"Error discovering cross-domain connections: {e}")
            raise

    async def _analyze_domain_connection(
        self,
        domain_a: Domain,
        domain_b: Domain,
        data_a: Dict[str, Any],
        data_b: Dict[str, Any]
    ) -> Optional[Dict[str, Any]]:
        """Analyze potential connections between two domains"""
        try:
            # Simple heuristic-based connection analysis
            connection_types = []
            connection_strength = 0.0
            
            # Check for common keywords or concepts
            if "error" not in data_a and "error" not in data_b:
                # Analyze data for potential connections
                if domain_a == Domain.BIOMATERIALS and domain_b == Domain.CHEMISTRY:
                    connection_types.append("material_chemistry")
                    connection_strength = 0.8
                elif domain_a == Domain.PSYCHIATRY and domain_b == Domain.HELIOBIOLOGY:
                    connection_types.append("solar_mental_health")
                    connection_strength = 0.7
                elif domain_a == Domain.COMPLEX_SYSTEMS and domain_b in [Domain.BIOMATERIALS, Domain.CHEMISTRY]:
                    connection_types.append("system_properties")
                    connection_strength = 0.6
                else:
                    connection_types.append("general_correlation")
                    connection_strength = 0.5
            
            if connection_types:
                return {
                    "domain_a": domain_a.value,
                    "domain_b": domain_b.value,
                    "connection_types": connection_types,
                    "connection_strength": connection_strength,
                    "evidence": {
                        "data_a": data_a,
                        "data_b": data_b
                    },
                    "description": f"Connection between {domain_a.value} and {domain_b.value} through {', '.join(connection_types)}"
                }
            
            return None
            
        except Exception as e:
            logger.error(f"Error analyzing domain connection: {e}")
            return None

    async def generate_cross_domain_insights(
        self,
        domains: List[Domain],
        connection_data: List[Dict[str, Any]]
    ) -> List[DiscoveryInsight]:
        """Generate insights from cross-domain analysis"""
        try:
            insights = []
            
            # Analyze connections for insights
            for connection in connection_data:
                if connection["connection_strength"] > 0.6:
                    insight = DiscoveryInsight(
                        insight_id=f"insight_{len(insights) + 1}",
                        insight_type="cross_domain_connection",
                        description=connection["description"],
                        domains_involved=[Domain(connection["domain_a"]), Domain(connection["domain_b"])],
                        confidence=connection["connection_strength"],
                        supporting_evidence=[connection["evidence"]],
                        potential_impact=f"High potential for cross-domain research in {connection['domain_a']} and {connection['domain_b']}"
                    )
                    insights.append(insight)
            
            # Generate domain-specific insights
            if len(domains) >= 3:
                insight = DiscoveryInsight(
                    insight_id=f"insight_{len(insights) + 1}",
                    insight_type="multi_domain_analysis",
                    description=f"Multi-domain analysis of {len(domains)} domains reveals complex interaction patterns",
                    domains_involved=domains,
                    confidence=0.7,
                    supporting_evidence=connection_data,
                    potential_impact="Potential for novel multi-domain research approaches"
                )
                insights.append(insight)
            
            return insights
            
        except Exception as e:
            logger.error(f"Error generating cross-domain insights: {e}")
            return []

    async def orchestrate_cross_domain_query(
        self,
        query: str,
        domains: List[Domain],
        query_type: str = "analysis"
    ) -> Dict[str, Any]:
        """Orchestrate a query across multiple domains"""
        try:
            # Prepare queries for each domain
            domain_queries = []
            for domain in domains:
                if domain == Domain.HUGGINGFACE:
                    # Use HuggingFace for text analysis
                    domain_queries.append((
                        domain,
                        "/inference/text-classification",
                        "POST",
                        {"text": query, "model_id": "distilbert-base-uncased-finetuned-sst-2-english"}
                    ))
                elif domain == Domain.PHILOSOPHY:
                    # Use Philosophy for argument analysis
                    domain_queries.append((
                        domain,
                        "/argument/analyze",
                        "POST",
                        {"argument_text": query}
                    ))
                else:
                    # Use health endpoint as fallback
                    domain_queries.append((domain, "/health", "GET", None))
            
            # Execute queries in parallel
            results = await self.query_multiple_plugins(domain_queries)
            
            # Synthesize results
            synthesis = {
                "query": query,
                "domains_queried": [d.value for d in domains],
                "query_type": query_type,
                "results": results,
                "synthesis": await self._synthesize_cross_domain_results(results, query),
                "timestamp": datetime.now().isoformat()
            }
            
            return synthesis
            
        except Exception as e:
            logger.error(f"Error orchestrating cross-domain query: {e}")
            raise

    async def _synthesize_cross_domain_results(
        self,
        results: Dict[Domain, Dict[str, Any]],
        original_query: str
    ) -> Dict[str, Any]:
        """Synthesize results from multiple domains"""
        try:
            synthesis = {
                "summary": f"Cross-domain analysis of '{original_query}' across {len(results)} domains",
                "key_findings": [],
                "domain_contributions": {},
                "cross_domain_patterns": [],
                "recommendations": []
            }
            
            # Analyze each domain's contribution
            for domain, result in results.items():
                if "error" not in result:
                    synthesis["domain_contributions"][domain.value] = {
                        "status": "successful",
                        "key_insights": [f"{domain.value} analysis completed successfully"],
                        "data_quality": "good"
                    }
                else:
                    synthesis["domain_contributions"][domain.value] = {
                        "status": "failed",
                        "error": result["error"],
                        "data_quality": "poor"
                    }
            
            # Identify cross-domain patterns
            successful_domains = [d for d, r in results.items() if "error" not in r]
            if len(successful_domains) >= 2:
                synthesis["cross_domain_patterns"].append(
                    f"Successful analysis across {len(successful_domains)} domains"
                )
            
            # Generate recommendations
            synthesis["recommendations"] = [
                "Consider deeper analysis of successful domain connections",
                "Investigate failed domain queries for system improvements",
                "Explore novel combinations of successful domains"
            ]
            
            return synthesis
            
        except Exception as e:
            logger.error(f"Error synthesizing cross-domain results: {e}")
            return {"error": str(e)}
