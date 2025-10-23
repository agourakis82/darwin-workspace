"""
Scientific Agents API Router
Endpoints for autonomous scientific discovery agents
"""

import logging
from typing import List, Optional, Dict, Any
from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from datetime import datetime, timezone

from ..agents.orchestrator import ScientificAgentOrchestrator
from ..agents.models import (
    HypothesisRequest, ResearchReport, AgentConfig, 
    ExperimentPlan, ExecutionResult, CriticReport
)

logger = logging.getLogger(__name__)

# Create router
router = APIRouter(prefix="/api/v1/scientific-agents", tags=["Scientific Agents"])

# Global orchestrator instance
_orchestrator: Optional[ScientificAgentOrchestrator] = None


def get_orchestrator() -> ScientificAgentOrchestrator:
    """Get or create the scientific agent orchestrator"""
    global _orchestrator
    
    if _orchestrator is None:
        _orchestrator = ScientificAgentOrchestrator()
        logger.info("🧠 Scientific Agent Orchestrator initialized")
    
    return _orchestrator


@router.post("/hypothesis/explore", response_model=ResearchReport, summary="Explore Scientific Hypothesis")
async def explore_hypothesis(
    request: HypothesisRequest,
    background_tasks: BackgroundTasks,
    orchestrator: ScientificAgentOrchestrator = Depends(get_orchestrator)
) -> ResearchReport:
    """
    Start autonomous exploration of a scientific hypothesis.
    
    This endpoint initiates a complete research cycle where the scientific agent:
    1. Plans experiments using PUCT algorithm
    2. Executes experiments with appropriate executors
    3. Evaluates results with scientific critic
    4. Updates beliefs and refines hypothesis
    5. Continues until confidence threshold or max iterations
    
    Args:
        request: Hypothesis exploration request with statement, domains, and constraints
        background_tasks: FastAPI background tasks for async processing
        orchestrator: Scientific agent orchestrator
        
    Returns:
        ResearchReport with complete cycle results
        
    Example:
        ```json
        {
            "statement": "Higher curvature in biomaterials improves cellular integration",
            "domains": ["biomaterials", "physics"],
            "max_iterations": 50,
            "min_confidence": 0.9,
            "constraints": {
                "max_duration_hours": 2.0,
                "max_computational_cost": 50.0
            }
        }
        ```
    """
    try:
        logger.info(f"🔬 Starting hypothesis exploration: {request.statement}")
        
        # Run research cycle
        report = await orchestrator.explore_hypothesis(request)
        
        logger.info(f"✅ Hypothesis exploration completed: {report.iterations_completed} iterations, confidence: {report.final_confidence:.3f}")
        return report
        
    except Exception as e:
        logger.error(f"❌ Hypothesis exploration failed: {e}")
        raise HTTPException(status_code=500, detail=f"Hypothesis exploration failed: {str(e)}")


@router.get("/experiments/{experiment_id}", summary="Get Experiment Details")
async def get_experiment(
    experiment_id: str,
    orchestrator: ScientificAgentOrchestrator = Depends(get_orchestrator)
) -> Dict[str, Any]:
    """
    Retrieve details of a past experiment.
    
    Args:
        experiment_id: Unique experiment identifier
        orchestrator: Scientific agent orchestrator
        
    Returns:
        Experiment details including plan, results, and logs
        
    Raises:
        HTTPException: If experiment not found
    """
    try:
        details = await orchestrator.get_experiment_details(experiment_id)
        
        if not details:
            raise HTTPException(status_code=404, detail=f"Experiment {experiment_id} not found")
        
        return details
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"❌ Failed to get experiment details: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to retrieve experiment: {str(e)}")


@router.post("/experiments/{experiment_id}/reproduce", summary="Reproduce Experiment")
async def reproduce_experiment(
    experiment_id: str,
    variations: Optional[Dict[str, Any]] = None,
    orchestrator: ScientificAgentOrchestrator = Depends(get_orchestrator)
) -> Dict[str, Any]:
    """
    Attempt to reproduce a past experiment.
    
    This endpoint analyzes the reproducibility of a past experiment by:
    1. Comparing current environment with original environment
    2. Checking dependency compatibility
    3. Assessing reproducibility factors
    4. Providing recommendations for successful reproduction
    
    Args:
        experiment_id: Experiment ID to reproduce
        variations: Optional parameter variations for reproduction
        orchestrator: Scientific agent orchestrator
        
    Returns:
        Reproduction report with analysis and recommendations
        
    Example:
        ```json
        {
            "variations": {
                "sample_size": 200,
                "random_seed": 12345
            }
        }
        ```
    """
    try:
        logger.info(f"🔄 Attempting to reproduce experiment {experiment_id}")
        
        reproduction_report = await orchestrator.reproduce_experiment(experiment_id, variations)
        
        logger.info(f"✅ Reproduction analysis completed: {reproduction_report.get('reproduction_status', 'unknown')}")
        return reproduction_report
        
    except Exception as e:
        logger.error(f"❌ Experiment reproduction failed: {e}")
        raise HTTPException(status_code=500, detail=f"Reproduction failed: {str(e)}")


@router.get("/hypotheses/tree", summary="Get Hypothesis Evolution Tree")
async def get_hypothesis_tree(
    orchestrator: ScientificAgentOrchestrator = Depends(get_orchestrator)
) -> Dict[str, Any]:
    """
    Get visualization of hypothesis evolution tree.
    
    Shows the evolution of hypotheses through the research cycle,
    including refinements, evidence accumulation, and confidence changes.
    
    Args:
        orchestrator: Scientific agent orchestrator
        
    Returns:
        Hypothesis tree structure for visualization
    """
    try:
        # Get hypothesis tree from planner
        hypothesis_tree = orchestrator.planner.get_hypothesis_tree()
        
        # Get experiment history
        experiment_history = orchestrator.experiment_history
        
        # Build tree structure
        tree_data = {
            "nodes": [],
            "edges": [],
            "metadata": {
                "total_hypotheses": len(hypothesis_tree),
                "total_experiments": len(experiment_history),
                "generated_at": datetime.now(timezone.utc).isoformat()
            }
        }
        
        # Add hypothesis nodes
        for hyp_id, hypothesis in hypothesis_tree.items():
            node = {
                "id": hyp_id,
                "type": "hypothesis",
                "label": hypothesis.statement[:100] + "..." if len(hypothesis.statement) > 100 else hypothesis.statement,
                "confidence": hypothesis.confidence,
                "novelty_level": hypothesis.novelty_level,
                "feasibility_level": hypothesis.feasibility_level,
                "domains": hypothesis.domains,
                "created_at": hypothesis.created_at.isoformat(),
                "updated_at": hypothesis.updated_at.isoformat()
            }
            tree_data["nodes"].append(node)
        
        # Add experiment nodes and edges
        for experiment in experiment_history:
            exp_node = {
                "id": experiment.id,
                "type": "experiment",
                "label": f"{experiment.experiment_type} - {experiment.executor_type}",
                "experiment_type": experiment.experiment_type,
                "executor_type": experiment.executor_type,
                "created_at": experiment.created_at.isoformat()
            }
            tree_data["nodes"].append(exp_node)
            
            # Add edge from hypothesis to experiment
            edge = {
                "source": experiment.hypothesis_id,
                "target": experiment.id,
                "type": "generates"
            }
            tree_data["edges"].append(edge)
        
        return tree_data
        
    except Exception as e:
        logger.error(f"❌ Failed to get hypothesis tree: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to retrieve hypothesis tree: {str(e)}")


@router.get("/status", summary="Get Agent System Status")
async def get_agent_status(
    orchestrator: ScientificAgentOrchestrator = Depends(get_orchestrator)
) -> Dict[str, Any]:
    """
    Get current status of the scientific agent system.
    
    Returns information about:
    - Active hypotheses
    - Completed experiments
    - Available executors
    - System health
    
    Args:
        orchestrator: Scientific agent orchestrator
        
    Returns:
        System status information
    """
    try:
        status = orchestrator.get_agent_status()
        
        # Add additional status information
        status.update({
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "system_health": "operational",
            "memory_stats": orchestrator.memory.get_knowledge_summary(),
            "rag_stats": orchestrator.rag.get_memory_stats(),
            "logger_stats": orchestrator.logger.get_storage_stats()
        })
        
        return status
        
    except Exception as e:
        logger.error(f"❌ Failed to get agent status: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to retrieve status: {str(e)}")


@router.get("/experiments", summary="List Experiments")
async def list_experiments(
    hypothesis_id: Optional[str] = None,
    experiment_type: Optional[str] = None,
    limit: int = 100,
    orchestrator: ScientificAgentOrchestrator = Depends(get_orchestrator)
) -> List[Dict[str, Any]]:
    """
    List experiments with optional filters.
    
    Args:
        hypothesis_id: Filter by hypothesis ID
        experiment_type: Filter by experiment type
        limit: Maximum number of results
        orchestrator: Scientific agent orchestrator
        
    Returns:
        List of experiment summaries
    """
    try:
        experiments = []
        
        for experiment in orchestrator.experiment_history:
            # Apply filters
            if hypothesis_id and experiment.hypothesis_id != hypothesis_id:
                continue
            
            if experiment_type and experiment.experiment_type != experiment_type:
                continue
            
            # Find corresponding result
            result = next((r for r in orchestrator.results_history if r.experiment_id == experiment.id), None)
            
            exp_summary = {
                "experiment_id": experiment.id,
                "hypothesis_id": experiment.hypothesis_id,
                "experiment_type": experiment.experiment_type,
                "executor_type": experiment.executor_type,
                "success": result.success if result else False,
                "duration_seconds": result.duration_seconds if result else 0,
                "cost": result.cost if result else 0,
                "created_at": experiment.created_at.isoformat(),
                "executed_at": result.executed_at.isoformat() if result else None
            }
            
            experiments.append(exp_summary)
            
            if len(experiments) >= limit:
                break
        
        # Sort by creation time
        experiments.sort(key=lambda x: x["created_at"], reverse=True)
        
        return experiments
        
    except Exception as e:
        logger.error(f"❌ Failed to list experiments: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to list experiments: {str(e)}")


@router.post("/config/update", summary="Update Agent Configuration")
async def update_agent_config(
    config: AgentConfig,
    orchestrator: ScientificAgentOrchestrator = Depends(get_orchestrator)
) -> Dict[str, Any]:
    """
    Update scientific agent configuration.
    
    Args:
        config: New agent configuration
        orchestrator: Scientific agent orchestrator
        
    Returns:
        Updated configuration confirmation
    """
    try:
        # Update configuration
        orchestrator.config = config
        
        logger.info(f"⚙️ Updated agent configuration: {config.dict() if hasattr(config, 'dict') else config}")
        
        return {
            "status": "success",
            "message": "Agent configuration updated successfully",
            "config": config.dict() if hasattr(config, 'dict') else config,
            "timestamp": datetime.now(timezone.utc).isoformat()
        }
        
    except Exception as e:
        logger.error(f"❌ Failed to update agent configuration: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to update configuration: {str(e)}")


@router.get("/health", summary="Scientific Agents Health Check")
async def health_check(
    orchestrator: ScientificAgentOrchestrator = Depends(get_orchestrator)
) -> Dict[str, Any]:
    """
    Health check endpoint for scientific agents system.
    
    Returns:
        Health status of all components
    """
    try:
        status = orchestrator.get_agent_status()
        
        # Check component health
        health_status = {
            "status": "healthy",
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "components": {
                "planner": "operational" if orchestrator.planner else "error",
                "memory": "operational" if orchestrator.memory else "error",
                "rag": "operational" if orchestrator.rag else "error",
                "critic": "operational" if orchestrator.critic else "error",
                "logger": "operational" if orchestrator.logger else "error",
                "executors": "operational" if orchestrator.executors else "error"
            },
            "statistics": {
                "active_hypotheses": status.get("active_hypotheses", 0),
                "total_experiments": status.get("total_experiments", 0),
                "available_executors": len(status.get("available_executors", []))
            }
        }
        
        # Determine overall health
        component_statuses = health_status["components"].values()
        if all(status == "operational" for status in component_statuses):
            health_status["status"] = "healthy"
        else:
            health_status["status"] = "degraded"
        
        return health_status
        
    except Exception as e:
        logger.error(f"❌ Health check failed: {e}")
        return {
            "status": "unhealthy",
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "error": str(e)
        }
