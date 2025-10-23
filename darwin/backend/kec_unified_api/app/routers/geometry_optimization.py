"""
Geometry Optimization API Router
REST endpoints for scaffold geometry optimization
"""

import asyncio
import logging
import uuid
from typing import Dict, List, Any, Optional
from datetime import datetime, timezone

from fastapi import APIRouter, HTTPException, BackgroundTasks, Depends
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

# Import services
from ..services.geometry_optimizer import get_geometry_optimizer, OptimizationResult
from ..services.scaffold_generator import get_scaffold_generator, ScaffoldParameters, GenerationResult
from ..services.mesh_modifier import get_mesh_modifier, MeshModificationResult
from ..services.kec_optimization_pipeline import get_kec_optimization_pipeline, OptimizationConfig, PipelineResult
from ..services.microct_kec_integrator import get_microct_kec_integrator, IntegrationResult

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v1/optimization", tags=["Geometry Optimization"])


# Request/Response Models
class GeometryOptimizationRequest(BaseModel):
    """Request for geometry optimization"""
    initial_geometry: Optional[List[List[float]]] = None
    target_kec: Dict[str, float] = Field(..., description="Target KEC parameters")
    constraints: List[Dict[str, Any]] = Field(default_factory=list, description="Optimization constraints")
    objectives: List[Dict[str, Any]] = Field(default_factory=list, description="Optimization objectives")
    algorithm: str = Field(default="nsga2", description="Optimization algorithm")
    max_iterations: int = Field(default=100, description="Maximum iterations")
    population_size: int = Field(default=50, description="Population size for evolutionary algorithms")
    convergence_tolerance: float = Field(default=1e-4, description="Convergence tolerance")


class ScaffoldGenerationRequest(BaseModel):
    """Request for scaffold generation"""
    type: str = Field(..., description="Scaffold type (tpms, voronoi, lattice, random_pores)")
    subtype: str = Field(default="gyroid", description="Subtype (gyroid, diamond, primitive, etc.)")
    parameters: Dict[str, Any] = Field(..., description="Generation parameters")
    export_format: str = Field(default="json", description="Export format")


class PipelineRequest(BaseModel):
    """Request for optimization pipeline"""
    microct_data: Dict[str, Any] = Field(..., description="MicroCT data")
    optimization_config: Dict[str, Any] = Field(..., description="Optimization configuration")
    max_iterations: int = Field(default=10, description="Maximum iterations")
    material_type: Optional[str] = Field(default=None, description="Material type")


class BatchOptimizationRequest(BaseModel):
    """Request for batch optimization"""
    geometries: List[List[List[float]]] = Field(..., description="List of geometries to optimize")
    optimization_config: Dict[str, Any] = Field(..., description="Optimization configuration")
    max_iterations: int = Field(default=10, description="Maximum iterations")
    parallel: bool = Field(default=True, description="Enable parallel processing")


class OptimizationResponse(BaseModel):
    """Response for optimization operations"""
    success: bool
    job_id: Optional[str] = None
    result: Optional[Dict[str, Any]] = None
    message: str
    execution_time: Optional[float] = None


class PipelineStatusResponse(BaseModel):
    """Response for pipeline status"""
    job_id: str
    status: str
    current_iteration: Optional[int] = None
    max_iterations: Optional[int] = None
    progress: Optional[float] = None
    start_time: Optional[datetime] = None
    elapsed_time: Optional[float] = None
    message: Optional[str] = None


# In-memory job storage (in production, use Redis or database)
active_jobs: Dict[str, Dict[str, Any]] = {}
completed_jobs: Dict[str, PipelineResult] = {}


@router.post("/geometry/optimize", response_model=OptimizationResponse)
async def optimize_geometry(request: GeometryOptimizationRequest):
    """
    Optimize scaffold geometry based on KEC parameters
    
    Args:
        request: Geometry optimization request
        
    Returns:
        OptimizationResponse with optimization result
    """
    try:
        logger.info("Starting geometry optimization")
        
        # Get geometry optimizer
        optimizer = get_geometry_optimizer()
        
        # Convert request to optimization parameters
        initial_geometry = None
        if request.initial_geometry:
            import numpy as np
            initial_geometry = np.array(request.initial_geometry)
        
        # Convert constraints and objectives
        from ..services.geometry_optimizer import OptimizationConstraint, OptimizationObjective
        
        constraints = []
        for const_data in request.constraints:
            constraints.append(OptimizationConstraint(
                name=const_data.get("name", ""),
                constraint_type=const_data.get("type", "bound"),
                lower_bound=const_data.get("lower"),
                upper_bound=const_data.get("upper")
            ))
        
        objectives = []
        for obj_data in request.objectives:
            objectives.append(OptimizationObjective(
                name=obj_data.get("name", ""),
                target_value=obj_data.get("target", 0.0),
                weight=obj_data.get("weight", 1.0),
                minimize=obj_data.get("minimize", True)
            ))
        
        # Run optimization
        result = await optimizer.optimize_kec_parameters(
            initial_geometry=initial_geometry,
            target_kec=request.target_kec,
            constraints=constraints,
            objectives=objectives
        )
        
        # Convert result to response format
        response_data = {
            "success": result.success,
            "optimal_parameters": result.optimal_parameters,
            "objective_values": result.objective_values,
            "iterations": result.iterations,
            "convergence_history": result.convergence_history,
            "message": result.message
        }
        
        logger.info(f"Geometry optimization completed: {result.success}")
        
        return OptimizationResponse(
            success=result.success,
            result=response_data,
            message=result.message,
            execution_time=result.execution_time
        )
        
    except Exception as e:
        logger.error(f"Geometry optimization failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/geometry/generate", response_model=OptimizationResponse)
async def generate_scaffold(request: ScaffoldGenerationRequest):
    """
    Generate scaffold geometry
    
    Args:
        request: Scaffold generation request
        
    Returns:
        OptimizationResponse with generated scaffold
    """
    try:
        logger.info(f"Generating scaffold: {request.type}/{request.subtype}")
        
        # Get scaffold generator
        generator = get_scaffold_generator()
        
        # Convert parameters to ScaffoldParameters
        scaffold_params = ScaffoldParameters(
            dimensions=tuple(request.parameters.get("dimensions", [64, 64, 64])),
            voxel_size=request.parameters.get("voxel_size", 1.0),
            target_porosity=request.parameters.get("target_porosity", 0.7),
            pore_size_mean=request.parameters.get("pore_size_mean", 200.0),
            pore_size_std=request.parameters.get("pore_size_std", 50.0),
            connectivity_target=request.parameters.get("connectivity_target", 0.8),
            strut_thickness=request.parameters.get("strut_thickness", 50.0),
            material_type=request.parameters.get("material_type", "PCL"),
            random_seed=request.parameters.get("random_seed")
        )
        
        # Generate scaffold based on type
        if request.type == "tpms":
            result = await generator.generate_tpms(request.subtype, scaffold_params)
        elif request.type == "voronoi":
            num_seeds = request.parameters.get("num_seeds")
            result = await generator.generate_voronoi(scaffold_params, num_seeds)
        elif request.type == "lattice":
            result = await generator.generate_lattice(request.subtype, scaffold_params)
        elif request.type == "random_pores":
            result = await generator.generate_random_pores(scaffold_params)
        else:
            raise HTTPException(status_code=400, detail=f"Unknown scaffold type: {request.type}")
        
        # Convert result to response format
        response_data = {
            "success": result.success,
            "mesh": {
                "vertices": result.mesh.vertices.tolist() if result.mesh else [],
                "faces": result.mesh.faces.tolist() if result.mesh else [],
                "normals": result.mesh.normals.tolist() if result.mesh and result.mesh.normals else None,
                "metadata": result.mesh.metadata if result.mesh else {}
            } if result.mesh else None,
            "parameters": result.parameters.__dict__,
            "metrics": result.metrics,
            "message": result.message
        }
        
        logger.info(f"Scaffold generation completed: {result.success}")
        
        return OptimizationResponse(
            success=result.success,
            result=response_data,
            message=result.message,
            execution_time=result.generation_time
        )
        
    except Exception as e:
        logger.error(f"Scaffold generation failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/pipeline/run", response_model=OptimizationResponse)
async def run_optimization_pipeline(
    request: PipelineRequest,
    background_tasks: BackgroundTasks
):
    """
    Run complete optimization pipeline
    
    Args:
        request: Pipeline request
        background_tasks: FastAPI background tasks
        
    Returns:
        OptimizationResponse with job ID
    """
    try:
        logger.info("Starting optimization pipeline")
        
        # Generate job ID
        job_id = str(uuid.uuid4())
        
        # Convert request data
        from ..services.microct_validation import MicroCTData
        
        microct_data = MicroCTData(
            sample_id=request.microct_data.get("sample_id", "unknown"),
            material_type=request.microct_data.get("material_type", "generic"),
            voxel_size_um=request.microct_data.get("voxel_size_um", 10.0),
            image_dimensions=tuple(request.microct_data.get("image_dimensions", [512, 512, 512])),
            bit_depth=request.microct_data.get("bit_depth", 16),
            threshold_method=request.microct_data.get("threshold_method", "Otsu"),
            porosity_percent=request.microct_data.get("porosity_percent"),
            porosity_sd=request.microct_data.get("porosity_sd"),
            pore_size_mean_um=request.microct_data.get("pore_size_mean_um"),
            pore_size_sd_um=request.microct_data.get("pore_size_sd_um"),
            connectivity_percent=request.microct_data.get("connectivity_percent"),
            connectivity_sd=request.microct_data.get("connectivity_sd"),
            tortuosity_mean=request.microct_data.get("tortuosity_mean"),
            tortuosity_sd=request.microct_data.get("tortuosity_sd"),
            anisotropy_ratio=request.microct_data.get("anisotropy_ratio"),
            aspect_ratio_mean=request.microct_data.get("aspect_ratio_mean"),
            sphericity_mean=request.microct_data.get("sphericity_mean"),
            mean_curvature_um=request.microct_data.get("mean_curvature_um"),
            gaussian_curvature_um2=request.microct_data.get("gaussian_curvature_um2"),
            curvature_anisotropy=request.microct_data.get("curvature_anisotropy"),
            structural_entropy=request.microct_data.get("structural_entropy"),
            pore_entropy=request.microct_data.get("pore_entropy"),
            connectivity_entropy=request.microct_data.get("connectivity_entropy"),
            entropy_uniformity=request.microct_data.get("entropy_uniformity"),
            structural_coherence=request.microct_data.get("structural_coherence"),
            pore_coherence=request.microct_data.get("pore_coherence"),
            spatial_coherence=request.microct_data.get("spatial_coherence"),
            coherence_consistency=request.microct_data.get("coherence_consistency")
        )
        
        optimization_config = OptimizationConfig(
            algorithm=request.optimization_config.get("algorithm", "nsga2"),
            max_iterations=request.optimization_config.get("max_iterations", 100),
            population_size=request.optimization_config.get("population_size", 50),
            convergence_tolerance=request.optimization_config.get("convergence_tolerance", 1e-4),
            target_kec=request.optimization_config.get("target_kec", {}),
            constraints=request.optimization_config.get("constraints", []),
            objectives=request.optimization_config.get("objectives", [])
        )
        
        # Store job info
        active_jobs[job_id] = {
            "status": "running",
            "start_time": datetime.now(timezone.utc),
            "current_iteration": 0,
            "max_iterations": request.max_iterations
        }
        
        # Run pipeline in background
        background_tasks.add_task(
            run_pipeline_background,
            job_id,
            microct_data,
            optimization_config,
            request.max_iterations
        )
        
        logger.info(f"Optimization pipeline started with job ID: {job_id}")
        
        return OptimizationResponse(
            success=True,
            job_id=job_id,
            message="Optimization pipeline started successfully"
        )
        
    except Exception as e:
        logger.error(f"Failed to start optimization pipeline: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/pipeline/{job_id}/status", response_model=PipelineStatusResponse)
async def get_pipeline_status(job_id: str):
    """
    Get optimization pipeline status
    
    Args:
        job_id: Job ID
        
    Returns:
        PipelineStatusResponse with job status
    """
    try:
        if job_id in active_jobs:
            job_info = active_jobs[job_id]
            elapsed_time = (datetime.now(timezone.utc) - job_info["start_time"]).total_seconds()
            
            return PipelineStatusResponse(
                job_id=job_id,
                status="running",
                current_iteration=job_info["current_iteration"],
                max_iterations=job_info["max_iterations"],
                progress=(job_info["current_iteration"] / job_info["max_iterations"]) * 100 if job_info["max_iterations"] > 0 else 0,
                start_time=job_info["start_time"],
                elapsed_time=elapsed_time
            )
        elif job_id in completed_jobs:
            result = completed_jobs[job_id]
            
            return PipelineStatusResponse(
                job_id=job_id,
                status="completed" if result.success else "failed",
                current_iteration=result.iterations_completed,
                max_iterations=result.iterations_completed,
                progress=100.0,
                message=result.message
            )
        else:
            raise HTTPException(status_code=404, detail="Job not found")
            
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get pipeline status: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/pipeline/{job_id}/result", response_model=OptimizationResponse)
async def get_pipeline_result(job_id: str):
    """
    Get optimization pipeline result
    
    Args:
        job_id: Job ID
        
    Returns:
        OptimizationResponse with pipeline result
    """
    try:
        if job_id in completed_jobs:
            result = completed_jobs[job_id]
            
            # Convert result to response format
            response_data = {
                "success": result.success,
                "final_geometry": result.final_geometry.tolist() if result.final_geometry is not None else None,
                "final_kec": result.final_kec.__dict__ if result.final_kec else None,
                "optimization_history": result.optimization_history,
                "convergence_metrics": result.convergence_metrics,
                "iterations_completed": result.iterations_completed,
                "message": result.message
            }
            
            return OptimizationResponse(
                success=result.success,
                result=response_data,
                message=result.message,
                execution_time=result.execution_time
            )
        else:
            raise HTTPException(status_code=404, detail="Job result not found")
            
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get pipeline result: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/pipeline/{job_id}/pause")
async def pause_pipeline(job_id: str):
    """
    Pause optimization pipeline
    
    Args:
        job_id: Job ID
        
    Returns:
        Success response
    """
    try:
        if job_id not in active_jobs:
            raise HTTPException(status_code=404, detail="Job not found")
        
        # Update job status
        active_jobs[job_id]["status"] = "paused"
        
        logger.info(f"Pipeline {job_id} paused")
        
        return {"success": True, "message": "Pipeline paused successfully"}
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to pause pipeline: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/pipeline/{job_id}/resume")
async def resume_pipeline(job_id: str):
    """
    Resume optimization pipeline
    
    Args:
        job_id: Job ID
        
    Returns:
        Success response
    """
    try:
        if job_id not in active_jobs:
            raise HTTPException(status_code=404, detail="Job not found")
        
        # Update job status
        active_jobs[job_id]["status"] = "running"
        
        logger.info(f"Pipeline {job_id} resumed")
        
        return {"success": True, "message": "Pipeline resumed successfully"}
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to resume pipeline: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/pipeline/{job_id}/stop")
async def stop_pipeline(job_id: str):
    """
    Stop optimization pipeline
    
    Args:
        job_id: Job ID
        
    Returns:
        Success response
    """
    try:
        if job_id in active_jobs:
            del active_jobs[job_id]
        
        logger.info(f"Pipeline {job_id} stopped")
        
        return {"success": True, "message": "Pipeline stopped successfully"}
        
    except Exception as e:
        logger.error(f"Failed to stop pipeline: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/batch", response_model=OptimizationResponse)
async def batch_optimize(request: BatchOptimizationRequest):
    """
    Run batch optimization for multiple geometries
    
    Args:
        request: Batch optimization request
        
    Returns:
        OptimizationResponse with batch results
    """
    try:
        logger.info(f"Starting batch optimization for {len(request.geometries)} geometries")
        
        # Get pipeline
        pipeline = get_kec_optimization_pipeline()
        
        # Convert geometries
        import numpy as np
        geometries = [np.array(geom) for geom in request.geometries]
        
        # Convert optimization config
        optimization_config = OptimizationConfig(
            algorithm=request.optimization_config.get("algorithm", "nsga2"),
            max_iterations=request.optimization_config.get("max_iterations", 100),
            population_size=request.optimization_config.get("population_size", 50),
            convergence_tolerance=request.optimization_config.get("convergence_tolerance", 1e-4),
            target_kec=request.optimization_config.get("target_kec", {}),
            constraints=request.optimization_config.get("constraints", []),
            objectives=request.optimization_config.get("objectives", [])
        )
        
        # Run batch optimization
        results = await pipeline.run_batch_pipeline(
            geometries,
            optimization_config,
            request.max_iterations
        )
        
        # Convert results to response format
        response_data = {
            "batch_size": len(results),
            "successful": sum(1 for r in results if r.success),
            "failed": sum(1 for r in results if not r.success),
            "results": [
                {
                    "success": result.success,
                    "iterations_completed": result.iterations_completed,
                    "execution_time": result.execution_time,
                    "message": result.message
                }
                for result in results
            ]
        }
        
        logger.info(f"Batch optimization completed: {response_data['successful']}/{response_data['batch_size']} successful")
        
        return OptimizationResponse(
            success=True,
            result=response_data,
            message=f"Batch optimization completed: {response_data['successful']}/{response_data['batch_size']} successful"
        )
        
    except Exception as e:
        logger.error(f"Batch optimization failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# Background task for pipeline execution
async def run_pipeline_background(
    job_id: str,
    microct_data,
    optimization_config: OptimizationConfig,
    max_iterations: int
):
    """
    Background task to run optimization pipeline
    
    Args:
        job_id: Job ID
        microct_data: MicroCT data
        optimization_config: Optimization configuration
        max_iterations: Maximum iterations
    """
    try:
        # Get pipeline
        pipeline = get_kec_optimization_pipeline()
        
        # Run pipeline
        result = await pipeline.run_full_pipeline(
            microct_data,
            optimization_config,
            max_iterations,
            job_id
        )
        
        # Store result
        completed_jobs[job_id] = result
        
        # Remove from active jobs
        if job_id in active_jobs:
            del active_jobs[job_id]
        
        logger.info(f"Pipeline {job_id} completed successfully")
        
    except Exception as e:
        logger.error(f"Pipeline {job_id} failed: {e}")
        
        # Create error result
        error_result = PipelineResult(
            success=False,
            job_id=job_id,
            final_geometry=None,
            final_kec=None,
            optimization_history=[],
            convergence_metrics={},
            execution_time=0.0,
            iterations_completed=0,
            message=str(e)
        )
        
        completed_jobs[job_id] = error_result
        
        # Remove from active jobs
        if job_id in active_jobs:
            del active_jobs[job_id]


@router.get("/health")
async def health_check():
    """
    Health check for optimization services
    
    Returns:
        Health status
    """
    try:
        # Check services
        optimizer = get_geometry_optimizer()
        generator = get_scaffold_generator()
        modifier = get_mesh_modifier()
        pipeline = get_kec_optimization_pipeline()
        integrator = get_microct_kec_integrator()
        
        return {
            "status": "healthy",
            "services": {
                "geometry_optimizer": "available",
                "scaffold_generator": "available",
                "mesh_modifier": "available",
                "optimization_pipeline": "available",
                "microct_kec_integrator": "available"
            },
            "active_jobs": len(active_jobs),
            "completed_jobs": len(completed_jobs),
            "timestamp": datetime.now(timezone.utc).isoformat()
        }
        
    except Exception as e:
        logger.error(f"Health check failed: {e}")
        return {
            "status": "unhealthy",
            "error": str(e),
            "timestamp": datetime.now(timezone.utc).isoformat()
        }
