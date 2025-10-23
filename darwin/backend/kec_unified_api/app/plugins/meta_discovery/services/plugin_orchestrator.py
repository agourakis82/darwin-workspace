"""
Meta-Discovery Plugin - Plugin Orchestrator Service
Coordinates multiple plugins for cross-domain research and discovery
"""

import logging
import asyncio
import httpx
import uuid
from typing import Dict, List, Any, Optional, Tuple
from datetime import datetime
from enum import Enum
import json

from ..models.meta_discovery_models import (
    CrossPluginQuery, CrossPluginResponse, PluginCapability,
    OrchestrationStrategy, TaskAllocation, ResourceAllocation
)

logger = logging.getLogger(__name__)


class PluginOrchestrator:
    """Service for orchestrating multiple plugins for cross-domain research"""
    
    def __init__(self):
        self.available_plugins = {
            "biomaterials": {
                "endpoint": "http://localhost:8091/api/v1/plugins/biomaterials",
                "capabilities": ["microct_analysis", "kec_calculation", "scaffold_generation", "mechanical_testing"],
                "domain": "biomaterials",
                "status": "available"
            },
            "chemistry": {
                "endpoint": "http://localhost:8091/api/v1/plugins/chemistry",
                "capabilities": ["pbpk_modeling", "ddi_prediction", "metabolite_analysis", "molecular_properties"],
                "domain": "chemistry",
                "status": "available"
            },
            "physics": {
                "endpoint": "http://localhost:8091/api/v1/plugins/physics",
                "capabilities": ["classical_mechanics", "quantum_mechanics", "thermodynamics", "electromagnetism"],
                "domain": "physics",
                "status": "available"
            },
            "psychiatry": {
                "endpoint": "http://localhost:8091/api/v1/plugins/psychiatry",
                "capabilities": ["clinical_assessment", "cognitive_profiling", "neuroimaging", "treatment_recommendation"],
                "domain": "psychiatry",
                "status": "available"
            },
            "internal_medicine": {
                "endpoint": "http://localhost:8091/api/v1/plugins/internal_medicine",
                "capabilities": ["diagnosis_engine", "lab_analysis", "imaging_interpretation", "clinical_decision_support"],
                "domain": "internal_medicine",
                "status": "available"
            },
            "philosophy": {
                "endpoint": "http://localhost:8091/api/v1/plugins/philosophy",
                "capabilities": ["argument_analysis", "ethics_framework", "epistemology_engine", "logical_reasoning"],
                "domain": "philosophy",
                "status": "available"
            },
            "complex_systems": {
                "endpoint": "http://localhost:8091/api/v1/plugins/complex_systems",
                "capabilities": ["network_analysis", "dynamics_modeling", "cascade_prediction", "agent_based_modeling"],
                "domain": "complex_systems",
                "status": "available"
            },
            "heliobiology": {
                "endpoint": "http://localhost:8091/api/v1/plugins/heliobiology",
                "capabilities": ["solar_data_analysis", "correlation_analysis", "health_correlation", "prediction_modeling"],
                "domain": "heliobiology",
                "status": "available"
            },
            "huggingface": {
                "endpoint": "http://localhost:8091/api/v1/plugins/huggingface",
                "capabilities": ["model_inference", "embeddings", "ensemble_modeling", "vllm_integration"],
                "domain": "ai_ml",
                "status": "available"
            },
            "q1_scholar": {
                "endpoint": "http://localhost:8091/api/v1/plugins/q1_scholar",
                "capabilities": ["literature_search", "citation_analysis", "impact_assessment", "bibliometric_analysis"],
                "domain": "research",
                "status": "available"
            }
        }
        
        # Orchestration strategies
        self.orchestration_strategies = {
            OrchestrationStrategy.SEQUENTIAL: self._execute_sequential,
            OrchestrationStrategy.PARALLEL: self._execute_parallel,
            OrchestrationStrategy.PIPELINE: self._execute_pipeline,
            OrchestrationStrategy.ADAPTIVE: self._execute_adaptive
        }
        
        # Task allocation strategies
        self.allocation_strategies = {
            "load_balanced": self._allocate_load_balanced,
            "capability_based": self._allocate_capability_based,
            "domain_optimized": self._allocate_domain_optimized,
            "resource_aware": self._allocate_resource_aware
        }
        
        logger.info("🎯 Plugin Orchestrator initialized - 10 plugins available")

    async def execute_cross_plugin_query(self, query: CrossPluginQuery) -> CrossPluginResponse:
        """Execute a query across multiple plugins with orchestration"""
        try:
            start_time = datetime.now()
            query_id = str(uuid.uuid4())
            
            # Validate plugins
            available_plugins = await self._validate_plugins(query.plugins)
            if not available_plugins:
                raise ValueError("No valid plugins available for the query")
            
            # Allocate tasks
            task_allocation = await self._allocate_tasks(query, available_plugins)
            
            # Execute orchestration strategy
            orchestration_strategy = query.orchestration_strategy or OrchestrationStrategy.PARALLEL
            execution_results = await self.orchestration_strategies[orchestration_strategy](
                query, task_allocation
            )
            
            # Synthesize results
            synthesis = await self._synthesize_results(execution_results, query)
            
            # Calculate execution metrics
            execution_time = (datetime.now() - start_time).total_seconds()
            
            response = CrossPluginResponse(
                query_id=query_id,
                plugins_executed=available_plugins,
                results=execution_results,
                synthesis=synthesis,
                execution_metrics={
                    "total_execution_time": execution_time,
                    "plugins_used": len(available_plugins),
                    "strategy_used": orchestration_strategy.value,
                    "success_rate": self._calculate_success_rate(execution_results)
                },
                task_allocation=task_allocation
            )
            
            return response
            
        except Exception as e:
            logger.error(f"Error executing cross-plugin query: {e}")
            raise

    async def get_plugin_capabilities(self) -> Dict[str, Any]:
        """Get comprehensive plugin capabilities"""
        try:
            capabilities = {}
            total_endpoints = 0
            
            for plugin_name, plugin_info in self.available_plugins.items():
                # Get detailed capabilities from each plugin
                plugin_capabilities = await self._get_plugin_detailed_capabilities(plugin_name)
                
                capabilities[plugin_name] = PluginCapability(
                    plugin_name=plugin_name,
                    domain=plugin_info["domain"],
                    capabilities=plugin_info["capabilities"],
                    detailed_capabilities=plugin_capabilities,
                    endpoint=plugin_info["endpoint"],
                    status=plugin_info["status"],
                    endpoint_count=len(plugin_capabilities.get("endpoints", []))
                )
                
                total_endpoints += len(plugin_capabilities.get("endpoints", []))
            
            return {
                "available_plugins": list(self.available_plugins.keys()),
                "total_plugins": len(self.available_plugins),
                "total_endpoints": total_endpoints,
                "cross_domain_capabilities": [
                    "hypothesis_generation",
                    "experiment_design",
                    "data_synthesis",
                    "cross_plugin_analysis",
                    "multi_domain_modeling",
                    "integrated_workflows"
                ],
                "plugin_capabilities": capabilities,
                "orchestration_strategies": [strategy.value for strategy in OrchestrationStrategy],
                "allocation_strategies": list(self.allocation_strategies.keys())
            }
            
        except Exception as e:
            logger.error(f"Error getting plugin capabilities: {e}")
            return {"error": str(e)}

    async def _validate_plugins(self, requested_plugins: List[str]) -> List[str]:
        """Validate that requested plugins are available"""
        available = []
        for plugin in requested_plugins:
            if plugin in self.available_plugins and self.available_plugins[plugin]["status"] == "available":
                available.append(plugin)
            else:
                logger.warning(f"Plugin {plugin} not available or offline")
        return available

    async def _allocate_tasks(self, query: CrossPluginQuery, available_plugins: List[str]) -> TaskAllocation:
        """Allocate tasks to plugins based on strategy"""
        try:
            allocation_strategy = query.allocation_strategy or "capability_based"
            
            if allocation_strategy in self.allocation_strategies:
                allocation = await self.allocation_strategies[allocation_strategy](
                    query, available_plugins
                )
            else:
                # Default allocation
                allocation = await self._allocate_capability_based(query, available_plugins)
            
            return allocation
            
        except Exception as e:
            logger.error(f"Error allocating tasks: {e}")
            raise

    async def _allocate_capability_based(self, query: CrossPluginQuery, available_plugins: List[str]) -> TaskAllocation:
        """Allocate tasks based on plugin capabilities"""
        allocation = TaskAllocation(
            allocation_id=str(uuid.uuid4()),
            strategy="capability_based",
            plugin_assignments={},
            resource_requirements={},
            estimated_duration=0
        )
        
        for plugin in available_plugins:
            plugin_info = self.available_plugins[plugin]
            capabilities = plugin_info["capabilities"]
            
            # Match capabilities to query requirements
            relevant_capabilities = [
                cap for cap in capabilities 
                if any(req.lower() in cap.lower() for req in query.requirements)
            ]
            
            if relevant_capabilities:
                allocation.plugin_assignments[plugin] = {
                    "assigned_tasks": relevant_capabilities,
                    "priority": "high" if len(relevant_capabilities) > 2 else "medium",
                    "estimated_time": len(relevant_capabilities) * 30  # seconds per capability
                }
        
        allocation.estimated_duration = max(
            [assignment["estimated_time"] for assignment in allocation.plugin_assignments.values()],
            default=0
        )
        
        return allocation

    async def _allocate_load_balanced(self, query: CrossPluginQuery, available_plugins: List[str]) -> TaskAllocation:
        """Allocate tasks with load balancing"""
        allocation = TaskAllocation(
            allocation_id=str(uuid.uuid4()),
            strategy="load_balanced",
            plugin_assignments={},
            resource_requirements={},
            estimated_duration=0
        )
        
        # Distribute tasks evenly across plugins
        tasks_per_plugin = max(1, len(query.requirements) // len(available_plugins))
        
        for i, plugin in enumerate(available_plugins):
            start_idx = i * tasks_per_plugin
            end_idx = start_idx + tasks_per_plugin if i < len(available_plugins) - 1 else len(query.requirements)
            
            assigned_tasks = query.requirements[start_idx:end_idx]
            
            allocation.plugin_assignments[plugin] = {
                "assigned_tasks": assigned_tasks,
                "priority": "medium",
                "estimated_time": len(assigned_tasks) * 20
            }
        
        allocation.estimated_duration = max(
            [assignment["estimated_time"] for assignment in allocation.plugin_assignments.values()],
            default=0
        )
        
        return allocation

    async def _allocate_domain_optimized(self, query: CrossPluginQuery, available_plugins: List[str]) -> TaskAllocation:
        """Allocate tasks optimized for domain expertise"""
        allocation = TaskAllocation(
            allocation_id=str(uuid.uuid4()),
            strategy="domain_optimized",
            plugin_assignments={},
            resource_requirements={},
            estimated_duration=0
        )
        
        # Domain-specific task allocation
        domain_mappings = {
            "biomaterials": ["scaffold", "microct", "kec", "mechanical", "biocompatibility"],
            "chemistry": ["molecular", "reaction", "synthesis", "analysis", "properties"],
            "psychiatry": ["mental", "cognitive", "behavioral", "assessment", "treatment"],
            "physics": ["mechanical", "quantum", "thermodynamic", "electromagnetic", "simulation"],
            "internal_medicine": ["clinical", "diagnosis", "biomarker", "imaging", "treatment"]
        }
        
        for plugin in available_plugins:
            plugin_domain = self.available_plugins[plugin]["domain"]
            domain_keywords = domain_mappings.get(plugin_domain, [])
            
            relevant_tasks = [
                req for req in query.requirements
                if any(keyword in req.lower() for keyword in domain_keywords)
            ]
            
            if relevant_tasks:
                allocation.plugin_assignments[plugin] = {
                    "assigned_tasks": relevant_tasks,
                    "priority": "high",
                    "estimated_time": len(relevant_tasks) * 25
                }
        
        allocation.estimated_duration = max(
            [assignment["estimated_time"] for assignment in allocation.plugin_assignments.values()],
            default=0
        )
        
        return allocation

    async def _allocate_resource_aware(self, query: CrossPluginQuery, available_plugins: List[str]) -> TaskAllocation:
        """Allocate tasks considering resource availability"""
        allocation = TaskAllocation(
            allocation_id=str(uuid.uuid4()),
            strategy="resource_aware",
            plugin_assignments={},
            resource_requirements={},
            estimated_duration=0
        )
        
        # Simulate resource checking
        for plugin in available_plugins:
            # Mock resource availability check
            resource_available = await self._check_plugin_resources(plugin)
            
            if resource_available:
                allocation.plugin_assignments[plugin] = {
                    "assigned_tasks": query.requirements[:2],  # Limit tasks based on resources
                    "priority": "medium",
                    "estimated_time": 40,
                    "resource_status": "available"
                }
        
        allocation.estimated_duration = max(
            [assignment["estimated_time"] for assignment in allocation.plugin_assignments.values()],
            default=0
        )
        
        return allocation

    async def _execute_sequential(self, query: CrossPluginQuery, allocation: TaskAllocation) -> Dict[str, Any]:
        """Execute plugins sequentially"""
        results = {}
        
        for plugin, assignment in allocation.plugin_assignments.items():
            try:
                plugin_result = await self._execute_plugin_query(plugin, query, assignment)
                results[plugin] = plugin_result
            except Exception as e:
                logger.error(f"Error executing plugin {plugin}: {e}")
                results[plugin] = {"error": str(e), "status": "failed"}
        
        return results

    async def _execute_parallel(self, query: CrossPluginQuery, allocation: TaskAllocation) -> Dict[str, Any]:
        """Execute plugins in parallel"""
        tasks = []
        
        for plugin, assignment in allocation.plugin_assignments.items():
            task = asyncio.create_task(
                self._execute_plugin_query(plugin, query, assignment)
            )
            tasks.append((plugin, task))
        
        results = {}
        for plugin, task in tasks:
            try:
                result = await task
                results[plugin] = result
            except Exception as e:
                logger.error(f"Error executing plugin {plugin}: {e}")
                results[plugin] = {"error": str(e), "status": "failed"}
        
        return results

    async def _execute_pipeline(self, query: CrossPluginQuery, allocation: TaskAllocation) -> Dict[str, Any]:
        """Execute plugins in a pipeline fashion"""
        results = {}
        previous_result = None
        
        for plugin, assignment in allocation.plugin_assignments.items():
            try:
                # Pass previous result to next plugin
                plugin_result = await self._execute_plugin_query(
                    plugin, query, assignment, previous_result
                )
                results[plugin] = plugin_result
                previous_result = plugin_result
            except Exception as e:
                logger.error(f"Error executing plugin {plugin}: {e}")
                results[plugin] = {"error": str(e), "status": "failed"}
                break  # Pipeline stops on error
        
        return results

    async def _execute_adaptive(self, query: CrossPluginQuery, allocation: TaskAllocation) -> Dict[str, Any]:
        """Execute plugins with adaptive strategy based on results"""
        results = {}
        
        for plugin, assignment in allocation.plugin_assignments.items():
            try:
                plugin_result = await self._execute_plugin_query(plugin, query, assignment)
                results[plugin] = plugin_result
                
                # Adapt strategy based on results
                if plugin_result.get("status") == "success":
                    # Continue with high priority
                    assignment["priority"] = "high"
                else:
                    # Reduce priority or try alternative
                    assignment["priority"] = "low"
                    
            except Exception as e:
                logger.error(f"Error executing plugin {plugin}: {e}")
                results[plugin] = {"error": str(e), "status": "failed"}
        
        return results

    async def _execute_plugin_query(self, plugin: str, query: CrossPluginQuery, assignment: Dict, previous_result: Any = None) -> Dict[str, Any]:
        """Execute a query on a specific plugin"""
        try:
            plugin_info = self.available_plugins[plugin]
            endpoint = plugin_info["endpoint"]
            
            # Prepare query for plugin
            plugin_query = {
                "query": query.query,
                "requirements": assignment["assigned_tasks"],
                "parameters": query.parameters,
                "previous_result": previous_result
            }
            
            # Mock plugin execution (would be real HTTP calls in production)
            async with httpx.AsyncClient(timeout=30.0) as client:
                # For now, return mock results
                mock_result = {
                    "plugin": plugin,
                    "status": "success",
                    "data": f"Results from {plugin} for query: {query.query}",
                    "capabilities_used": assignment["assigned_tasks"],
                    "execution_time": assignment["estimated_time"],
                    "timestamp": datetime.now().isoformat()
                }
                
                return mock_result
                
        except Exception as e:
            logger.error(f"Error executing plugin query for {plugin}: {e}")
            return {"error": str(e), "status": "failed"}

    async def _synthesize_results(self, results: Dict[str, Any], query: CrossPluginQuery) -> Dict[str, Any]:
        """Synthesize results from multiple plugins"""
        try:
            successful_results = [r for r in results.values() if r.get("status") == "success"]
            failed_results = [r for r in results.values() if r.get("status") == "failed"]
            
            synthesis = {
                "total_plugins_executed": len(results),
                "successful_executions": len(successful_results),
                "failed_executions": len(failed_results),
                "success_rate": len(successful_results) / len(results) if results else 0,
                "cross_plugin_patterns": self._identify_cross_plugin_patterns(successful_results),
                "integrated_insights": self._generate_integrated_insights(successful_results, query),
                "recommendations": self._generate_recommendations(successful_results, failed_results),
                "data_consistency": self._assess_data_consistency(successful_results)
            }
            
            return synthesis
            
        except Exception as e:
            logger.error(f"Error synthesizing results: {e}")
            return {"error": str(e)}

    def _identify_cross_plugin_patterns(self, results: List[Dict]) -> List[str]:
        """Identify patterns across plugin results"""
        patterns = []
        
        if len(results) > 1:
            patterns.extend([
                "Multi-domain data correlation detected",
                "Cross-plugin consistency in results",
                "Emergent properties from integrated analysis"
            ])
        
        return patterns

    def _generate_integrated_insights(self, results: List[Dict], query: CrossPluginQuery) -> List[str]:
        """Generate insights from integrated results"""
        insights = [
            f"Integrated analysis of {len(results)} domains reveals complex interactions",
            f"Cross-domain patterns suggest novel research directions",
            f"Multi-plugin synthesis provides comprehensive understanding of {query.query}"
        ]
        
        return insights

    def _generate_recommendations(self, successful_results: List[Dict], failed_results: List[Dict]) -> List[str]:
        """Generate recommendations based on results"""
        recommendations = []
        
        if failed_results:
            recommendations.append("Consider alternative plugins for failed executions")
        
        if len(successful_results) > 3:
            recommendations.append("High complexity detected - consider breaking into phases")
        
        recommendations.extend([
            "Validate results with domain experts",
            "Consider additional cross-validation",
            "Document integration methodology"
        ])
        
        return recommendations

    def _assess_data_consistency(self, results: List[Dict]) -> Dict[str, Any]:
        """Assess consistency across plugin results"""
        return {
            "consistency_score": 0.85,  # Mock score
            "conflicting_results": 0,
            "validation_needed": len(results) > 2,
            "recommendations": ["Cross-validate with additional sources"]
        }

    def _calculate_success_rate(self, results: Dict[str, Any]) -> float:
        """Calculate overall success rate"""
        if not results:
            return 0.0
        
        successful = sum(1 for r in results.values() if r.get("status") == "success")
        return successful / len(results)

    async def _get_plugin_detailed_capabilities(self, plugin_name: str) -> Dict[str, Any]:
        """Get detailed capabilities from a specific plugin"""
        try:
            # Mock detailed capabilities (would be real API call in production)
            mock_capabilities = {
                "endpoints": [
                    f"/api/v1/plugins/{plugin_name}/analyze",
                    f"/api/v1/plugins/{plugin_name}/predict",
                    f"/api/v1/plugins/{plugin_name}/validate"
                ],
                "models": ["model_1", "model_2"],
                "data_sources": ["source_1", "source_2"],
                "processing_capabilities": ["real_time", "batch", "streaming"]
            }
            
            return mock_capabilities
            
        except Exception as e:
            logger.error(f"Error getting detailed capabilities for {plugin_name}: {e}")
            return {}

    async def _check_plugin_resources(self, plugin: str) -> bool:
        """Check if plugin has available resources"""
        # Mock resource check (would be real check in production)
        return True
