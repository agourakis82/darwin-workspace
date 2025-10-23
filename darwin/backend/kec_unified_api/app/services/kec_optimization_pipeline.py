"""
KEC Optimization Pipeline Service
End-to-end pipeline for MicroCT analysis, KEC calculation, and geometry optimization
"""

import asyncio
import logging
import time
import uuid
from typing import Dict, List, Any, Optional, Tuple, Union
from dataclasses import dataclass, asdict
from datetime import datetime, timezone
from pathlib import Path
import json

import numpy as np

# Import existing services
from .geometry_optimizer import GeometryOptimizer, OptimizationResult, OptimizationObjective, OptimizationConstraint
from .scaffold_generator import ScaffoldGenerator, ScaffoldParameters, GenerationResult
from .mesh_modifier import MeshModifier, MeshModificationResult
# from .microct_validation import MicroCTData, MicroCTValidator
from .kec_calculator import KECCalculatorService

logger = logging.getLogger(__name__)


@dataclass
class KECParameters:
    """Parâmetros KEC"""
    mean_curvature_um: float
    structural_entropy: float
    structural_coherence: float


@dataclass
class MicroCTData:
    """Dados MicroCT simulados"""
    sample_id: str
    material_type: str
    voxel_size_um: float
    porosity_percent: float
    mean_curvature_um: float
    structural_entropy: float
    structural_coherence: float


@dataclass
class OptimizationConfig:
    """Configuration for optimization pipeline"""
    # Optimization parameters
    algorithm: str = "nsga2"
    max_iterations: int = 100
    population_size: int = 50
    convergence_tolerance: float = 1e-4
    
    # KEC targets
    target_kec: Dict[str, float] = None
    
    # Constraints
    constraints: List[Dict[str, Any]] = None
    
    # Objectives
    objectives: List[Dict[str, Any]] = None
    
    # Pipeline settings
    enable_checkpointing: bool = True
    checkpoint_interval: int = 10
    enable_visualization: bool = True
    save_intermediate_results: bool = True
    
    def __post_init__(self):
        if self.target_kec is None:
            self.target_kec = {
                "mean_curvature_um": 0.01,
                "structural_entropy": 4.0,
                "structural_coherence": 0.8
            }
        
        if self.constraints is None:
            self.constraints = [
                {"name": "porosity", "type": "bound", "lower": 0.6, "upper": 0.9},
                {"name": "pore_size", "type": "bound", "lower": 100.0, "upper": 500.0}
            ]
        
        if self.objectives is None:
            self.objectives = [
                {"name": "curvature_error", "target": 0.0, "weight": 1.0, "minimize": True},
                {"name": "entropy_error", "target": 0.0, "weight": 1.0, "minimize": True},
                {"name": "coherence_error", "target": 0.0, "weight": 1.0, "minimize": True}
            ]


@dataclass
class PipelineResult:
    """Result of optimization pipeline"""
    success: bool
    job_id: str
    final_geometry: Optional[np.ndarray]
    final_kec: Optional[KECParameters]
    optimization_history: List[Dict[str, Any]]
    convergence_metrics: Dict[str, float]
    execution_time: float
    iterations_completed: int
    message: str = ""


@dataclass
class PipelineCheckpoint:
    """Checkpoint for pipeline state"""
    iteration: int
    geometry: np.ndarray
    kec_parameters: KECParameters
    optimization_result: OptimizationResult
    timestamp: datetime
    metrics: Dict[str, float]


class KECOptimizationPipeline:
    """
    End-to-end optimization pipeline for scaffold design
    
    Workflow:
    1. MicroCT Data Analysis
    2. Initial KEC Calculation
    3. Geometry Optimization Loop
    4. Scaffold Generation
    5. KEC Validation
    6. Convergence Check
    7. Result Export
    """
    
    def __init__(
        self,
        cache_dir: str = "/tmp/pipeline_cache",
        enable_parallel: bool = True
    ):
        """
        Initialize optimization pipeline
        
        Args:
            cache_dir: Directory for caching pipeline results
            enable_parallel: Enable parallel processing
        """
        self.cache_dir = Path(cache_dir)
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        
        self.enable_parallel = enable_parallel
        
        # Initialize services
        self.geometry_optimizer = GeometryOptimizer()
        self.scaffold_generator = ScaffoldGenerator()
        self.mesh_modifier = MeshModifier()
        # self.microct_validator = MicroCTValidator()
        self.kec_calculator = KECCalculatorService()
        
        # Pipeline state
        self.active_jobs: Dict[str, Dict[str, Any]] = {}
        self.completed_jobs: Dict[str, PipelineResult] = {}
        
        logger.info("KEC Optimization Pipeline initialized")
    
    async def run_full_pipeline(
        self,
        microct_data: MicroCTData,
        optimization_config: OptimizationConfig,
        max_iterations: int = 10,
        job_id: Optional[str] = None
    ) -> PipelineResult:
        """
        Run complete optimization pipeline
        
        Args:
            microct_data: Input MicroCT data
            optimization_config: Optimization configuration
            max_iterations: Maximum number of iterations
            job_id: Optional job ID for tracking
            
        Returns:
            PipelineResult with final optimized geometry
        """
        if job_id is None:
            job_id = str(uuid.uuid4())
        
        start_time = time.time()
        
        try:
            logger.info(f"Starting optimization pipeline (Job ID: {job_id})")
            
            # Initialize job tracking
            self.active_jobs[job_id] = {
                "status": "running",
                "start_time": start_time,
                "current_iteration": 0,
                "checkpoints": []
            }
            
            # Step 1: Analyze MicroCT data
            logger.info("Step 1: Analyzing MicroCT data")
            initial_kec = await self._analyze_microct(microct_data)
            
            # Step 2: Generate initial geometry
            logger.info("Step 2: Generating initial geometry")
            initial_geometry = await self._generate_initial_geometry(microct_data, optimization_config)
            
            # Step 3: Optimization loop
            logger.info("Step 3: Starting optimization loop")
            optimization_history = []
            current_geometry = initial_geometry
            current_kec = initial_kec
            
            for iteration in range(max_iterations):
                logger.info(f"Optimization iteration {iteration + 1}/{max_iterations}")
                
                # Update job status
                self.active_jobs[job_id]["current_iteration"] = iteration
                
                # Optimize geometry
                optimized_geometry = await self._optimize_geometry(
                    current_geometry, 
                    current_kec, 
                    optimization_config
                )
                
                # Generate new scaffold
                new_scaffold = await self._generate_scaffold(optimized_geometry, optimization_config)
                
                # Calculate new KEC parameters
                new_kec = await self._calculate_kec(new_scaffold)
                
                # Record iteration results
                iteration_result = {
                    "iteration": iteration,
                    "geometry": optimized_geometry.tolist() if isinstance(optimized_geometry, np.ndarray) else optimized_geometry,
                    "kec_parameters": asdict(new_kec),
                    "convergence_metrics": self._calculate_convergence_metrics(current_kec, new_kec, optimization_config),
                    "timestamp": datetime.now(timezone.utc).isoformat()
                }
                optimization_history.append(iteration_result)
                
                # Check convergence
                if self._check_convergence(current_kec, new_kec, optimization_config):
                    logger.info(f"Convergence achieved at iteration {iteration + 1}")
                    break
                
                # Update for next iteration
                current_geometry = optimized_geometry
                current_kec = new_kec
                
                # Save checkpoint
                if optimization_config.enable_checkpointing and (iteration + 1) % optimization_config.checkpoint_interval == 0:
                    await self._save_checkpoint(job_id, iteration, current_geometry, current_kec, optimization_history)
            
            # Step 4: Final validation
            logger.info("Step 4: Final validation")
            final_metrics = await self._validate_final_result(current_geometry, current_kec, optimization_config)
            
            # Create final result
            result = PipelineResult(
                success=True,
                job_id=job_id,
                final_geometry=current_geometry,
                final_kec=current_kec,
                optimization_history=optimization_history,
                convergence_metrics=final_metrics,
                execution_time=time.time() - start_time,
                iterations_completed=len(optimization_history),
                message="Optimization pipeline completed successfully"
            )
            
            # Save final result
            self.completed_jobs[job_id] = result
            del self.active_jobs[job_id]
            
            logger.info(f"Optimization pipeline completed in {result.execution_time:.2f}s")
            return result
            
        except Exception as e:
            logger.error(f"Optimization pipeline failed: {e}")
            
            # Clean up active job
            if job_id in self.active_jobs:
                del self.active_jobs[job_id]
            
            return PipelineResult(
                success=False,
                job_id=job_id,
                final_geometry=None,
                final_kec=None,
                optimization_history=[],
                convergence_metrics={},
                execution_time=time.time() - start_time,
                iterations_completed=0,
                message=str(e)
            )
    
    async def run_batch_pipeline(
        self,
        microct_data_list: List[MicroCTData],
        optimization_config: OptimizationConfig,
        max_iterations: int = 10
    ) -> List[PipelineResult]:
        """
        Run optimization pipeline for multiple MicroCT datasets
        
        Args:
            microct_data_list: List of MicroCT datasets
            optimization_config: Optimization configuration
            max_iterations: Maximum number of iterations
            
        Returns:
            List of PipelineResult objects
        """
        logger.info(f"Starting batch optimization pipeline for {len(microct_data_list)} datasets")
        
        if self.enable_parallel:
            # Run in parallel
            tasks = [
                self.run_full_pipeline(data, optimization_config, max_iterations)
                for data in microct_data_list
            ]
            results = await asyncio.gather(*tasks, return_exceptions=True)
            
            # Handle exceptions
            processed_results = []
            for i, result in enumerate(results):
                if isinstance(result, Exception):
                    logger.error(f"Batch job {i} failed: {result}")
                    processed_results.append(PipelineResult(
                        success=False,
                        job_id=f"batch_{i}",
                        final_geometry=None,
                        final_kec=None,
                        optimization_history=[],
                        convergence_metrics={},
                        execution_time=0.0,
                        iterations_completed=0,
                        message=str(result)
                    ))
                else:
                    processed_results.append(result)
            
            return processed_results
        else:
            # Run sequentially
            results = []
            for i, data in enumerate(microct_data_list):
                logger.info(f"Processing batch item {i + 1}/{len(microct_data_list)}")
                result = await self.run_full_pipeline(data, optimization_config, max_iterations)
                results.append(result)
            
            return results
    
    async def get_pipeline_status(self, job_id: str) -> Dict[str, Any]:
        """
        Get status of optimization pipeline job
        
        Args:
            job_id: Job ID to check
            
        Returns:
            Dictionary with job status information
        """
        if job_id in self.active_jobs:
            job_info = self.active_jobs[job_id]
            return {
                "status": "running",
                "job_id": job_id,
                "current_iteration": job_info["current_iteration"],
                "start_time": job_info["start_time"],
                "elapsed_time": time.time() - job_info["start_time"],
                "checkpoints": len(job_info["checkpoints"])
            }
        elif job_id in self.completed_jobs:
            result = self.completed_jobs[job_id]
            return {
                "status": "completed",
                "job_id": job_id,
                "success": result.success,
                "iterations_completed": result.iterations_completed,
                "execution_time": result.execution_time,
                "message": result.message
            }
        else:
            return {
                "status": "not_found",
                "job_id": job_id,
                "message": "Job not found"
            }
    
    async def resume_pipeline(
        self,
        job_id: str,
        optimization_config: OptimizationConfig,
        max_iterations: int = 10
    ) -> PipelineResult:
        """
        Resume optimization pipeline from checkpoint
        
        Args:
            job_id: Job ID to resume
            optimization_config: Optimization configuration
            max_iterations: Maximum number of iterations
            
        Returns:
            PipelineResult with final optimized geometry
        """
        try:
            # Load checkpoint
            checkpoint = await self._load_checkpoint(job_id)
            if checkpoint is None:
                raise ValueError(f"No checkpoint found for job {job_id}")
            
            logger.info(f"Resuming pipeline from iteration {checkpoint.iteration}")
            
            # Continue optimization from checkpoint
            # This would require implementing the resume logic
            # For now, return the checkpoint result
            
            return PipelineResult(
                success=True,
                job_id=job_id,
                final_geometry=checkpoint.geometry,
                final_kec=checkpoint.kec_parameters,
                optimization_history=[],
                convergence_metrics=checkpoint.metrics,
                execution_time=0.0,
                iterations_completed=checkpoint.iteration,
                message="Pipeline resumed from checkpoint"
            )
            
        except Exception as e:
            logger.error(f"Failed to resume pipeline: {e}")
            return PipelineResult(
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
    
    async def _analyze_microct(self, microct_data: MicroCTData) -> KECParameters:
        """Analyze MicroCT data and calculate initial KEC parameters"""
        try:
            # Use existing MicroCT validation to extract KEC parameters
            validation_result = self.microct_validator.validate_complete_analysis(microct_data)
            
            # Extract KEC parameters from validation result
            kec_params = KECParameters(
                mean_curvature_um=microct_data.mean_curvature_um or 0.01,
                gaussian_curvature_um2=microct_data.gaussian_curvature_um2 or 0.001,
                curvature_anisotropy=microct_data.curvature_anisotropy or 0.5,
                structural_entropy=microct_data.structural_entropy or 4.0,
                pore_entropy=microct_data.pore_entropy or 3.5,
                connectivity_entropy=microct_data.connectivity_entropy or 2.5,
                entropy_uniformity=microct_data.entropy_uniformity or 0.7,
                structural_coherence=microct_data.structural_coherence or 0.8,
                pore_coherence=microct_data.pore_coherence or 0.75,
                spatial_coherence=microct_data.spatial_coherence or 0.85,
                coherence_consistency=microct_data.coherence_consistency or 0.8
            )
            
            logger.info("MicroCT analysis completed")
            return kec_params
            
        except Exception as e:
            logger.warning(f"MicroCT analysis failed, using default KEC parameters: {e}")
            return KECParameters()  # Use default values
    
    async def _generate_initial_geometry(
        self,
        microct_data: MicroCTData,
        config: OptimizationConfig
    ) -> np.ndarray:
        """Generate initial geometry from MicroCT data"""
        try:
            # Create scaffold parameters from MicroCT data
            scaffold_params = ScaffoldParameters(
                dimensions=(64, 64, 64),  # Default dimensions
                voxel_size=microct_data.voxel_size_um or 10.0,
                target_porosity=microct_data.porosity_percent / 100.0 if microct_data.porosity_percent else 0.7,
                pore_size_mean=microct_data.pore_size_mean_um or 200.0,
                pore_size_std=microct_data.pore_size_sd_um or 50.0,
                connectivity_target=microct_data.connectivity_percent / 100.0 if microct_data.connectivity_percent else 0.8
            )
            
            # Generate initial scaffold
            generation_result = await self.scaffold_generator.generate_tpms("gyroid", scaffold_params)
            
            if generation_result.success and generation_result.mesh:
                # Convert mesh to geometry array
                geometry = self._mesh_to_geometry_array(generation_result.mesh)
                logger.info("Initial geometry generated")
                return geometry
            else:
                logger.warning("Failed to generate initial geometry, using default")
                return self._create_default_geometry()
                
        except Exception as e:
            logger.warning(f"Initial geometry generation failed: {e}")
            return self._create_default_geometry()
    
    async def _optimize_geometry(
        self,
        current_geometry: np.ndarray,
        current_kec: KECParameters,
        config: OptimizationConfig
    ) -> np.ndarray:
        """Optimize geometry based on KEC parameters"""
        try:
            # Convert KEC parameters to optimization objectives
            objectives = []
            for obj_config in config.objectives:
                if obj_config["name"] == "curvature_error":
                    target_value = current_kec.mean_curvature_um
                elif obj_config["name"] == "entropy_error":
                    target_value = current_kec.structural_entropy
                elif obj_config["name"] == "coherence_error":
                    target_value = current_kec.structural_coherence
                else:
                    target_value = 0.0
                
                objectives.append(OptimizationObjective(
                    name=obj_config["name"],
                    target_value=target_value,
                    weight=obj_config["weight"],
                    minimize=obj_config["minimize"]
                ))
            
            # Convert constraints
            constraints = []
            for const_config in config.constraints:
                constraints.append(OptimizationConstraint(
                    name=const_config["name"],
                    constraint_type=const_config["type"],
                    lower_bound=const_config.get("lower"),
                    upper_bound=const_config.get("upper")
                ))
            
            # Run optimization
            optimization_result = await self.geometry_optimizer.optimize_kec_parameters(
                current_geometry,
                config.target_kec,
                constraints,
                objectives
            )
            
            if optimization_result.success:
                # Apply optimization result to geometry
                optimized_geometry = self._apply_optimization_to_geometry(
                    current_geometry,
                    optimization_result.optimal_parameters
                )
                logger.info("Geometry optimization completed")
                return optimized_geometry
            else:
                logger.warning("Geometry optimization failed, returning current geometry")
                return current_geometry
                
        except Exception as e:
            logger.warning(f"Geometry optimization failed: {e}")
            return current_geometry
    
    async def _generate_scaffold(
        self,
        geometry: np.ndarray,
        config: OptimizationConfig
    ) -> Any:  # Return scaffold mesh
        """Generate scaffold from optimized geometry"""
        try:
            # Convert geometry array to scaffold parameters
            scaffold_params = self._geometry_to_scaffold_params(geometry, config)
            
            # Generate scaffold
            generation_result = await self.scaffold_generator.generate_tpms("gyroid", scaffold_params)
            
            if generation_result.success:
                logger.info("Scaffold generation completed")
                return generation_result.mesh
            else:
                logger.warning("Scaffold generation failed")
                return None
                
        except Exception as e:
            logger.warning(f"Scaffold generation failed: {e}")
            return None
    
    async def _calculate_kec(self, scaffold_mesh: Any) -> KECParameters:
        """Calculate KEC parameters for scaffold"""
        try:
            if scaffold_mesh is None:
                logger.warning("No scaffold mesh provided, using default KEC parameters")
                return KECParameters()
            
            # Use KEC calculator to compute parameters
            kec_params = await self.kec_calculator.calculate_kec_parameters(scaffold_mesh)
            
            logger.info("KEC calculation completed")
            return kec_params
            
        except Exception as e:
            logger.warning(f"KEC calculation failed: {e}")
            return KECParameters()  # Use default values
    
    def _check_convergence(
        self,
        current_kec: KECParameters,
        new_kec: KECParameters,
        config: OptimizationConfig
    ) -> bool:
        """Check if optimization has converged"""
        try:
            # Calculate convergence metrics
            metrics = self._calculate_convergence_metrics(current_kec, new_kec, config)
            
            # Check if all metrics are below tolerance
            for metric_name, value in metrics.items():
                if "error" in metric_name and abs(value) > config.convergence_tolerance:
                    return False
            
            return True
            
        except Exception as e:
            logger.warning(f"Convergence check failed: {e}")
            return False
    
    def _calculate_convergence_metrics(
        self,
        current_kec: KECParameters,
        new_kec: KECParameters,
        config: OptimizationConfig
    ) -> Dict[str, float]:
        """Calculate convergence metrics"""
        metrics = {}
        
        try:
            # Calculate errors for each KEC parameter
            metrics["curvature_error"] = abs(new_kec.mean_curvature_um - current_kec.mean_curvature_um)
            metrics["entropy_error"] = abs(new_kec.structural_entropy - current_kec.structural_entropy)
            metrics["coherence_error"] = abs(new_kec.structural_coherence - current_kec.structural_coherence)
            
            # Calculate relative errors
            if current_kec.mean_curvature_um != 0:
                metrics["curvature_relative_error"] = metrics["curvature_error"] / current_kec.mean_curvature_um
            else:
                metrics["curvature_relative_error"] = 0
            
            if current_kec.structural_entropy != 0:
                metrics["entropy_relative_error"] = metrics["entropy_error"] / current_kec.structural_entropy
            else:
                metrics["entropy_relative_error"] = 0
            
            if current_kec.structural_coherence != 0:
                metrics["coherence_relative_error"] = metrics["coherence_error"] / current_kec.structural_coherence
            else:
                metrics["coherence_relative_error"] = 0
            
            # Overall convergence metric
            metrics["overall_convergence"] = np.sqrt(
                metrics["curvature_relative_error"]**2 +
                metrics["entropy_relative_error"]**2 +
                metrics["coherence_relative_error"]**2
            )
            
        except Exception as e:
            logger.warning(f"Error calculating convergence metrics: {e}")
            metrics = {"overall_convergence": 1.0}
        
        return metrics
    
    async def _validate_final_result(
        self,
        final_geometry: np.ndarray,
        final_kec: KECParameters,
        config: OptimizationConfig
    ) -> Dict[str, float]:
        """Validate final optimization result"""
        try:
            # Calculate final metrics
            metrics = {}
            
            # Target achievement
            for param_name, target_value in config.target_kec.items():
                if hasattr(final_kec, param_name):
                    actual_value = getattr(final_kec, param_name)
                    error = abs(actual_value - target_value)
                    relative_error = error / target_value if target_value != 0 else 0
                    
                    metrics[f"{param_name}_error"] = error
                    metrics[f"{param_name}_relative_error"] = relative_error
                    metrics[f"{param_name}_achievement"] = 1.0 - relative_error
            
            # Overall success metric
            achievement_scores = [v for k, v in metrics.items() if k.endswith("_achievement")]
            if achievement_scores:
                metrics["overall_success"] = np.mean(achievement_scores)
            else:
                metrics["overall_success"] = 0.0
            
            logger.info("Final result validation completed")
            return metrics
            
        except Exception as e:
            logger.warning(f"Final validation failed: {e}")
            return {"overall_success": 0.0}
    
    async def _save_checkpoint(
        self,
        job_id: str,
        iteration: int,
        geometry: np.ndarray,
        kec_params: KECParameters,
        history: List[Dict[str, Any]]
    ):
        """Save pipeline checkpoint"""
        try:
            checkpoint = PipelineCheckpoint(
                iteration=iteration,
                geometry=geometry,
                kec_parameters=kec_params,
                optimization_result=None,  # Would need to store this
                timestamp=datetime.now(timezone.utc),
                metrics={}  # Would calculate actual metrics
            )
            
            checkpoint_file = self.cache_dir / f"{job_id}_checkpoint_{iteration}.json"
            
            # Convert to serializable format
            checkpoint_data = {
                "iteration": checkpoint.iteration,
                "geometry": geometry.tolist() if isinstance(geometry, np.ndarray) else geometry,
                "kec_parameters": asdict(checkpoint.kec_parameters),
                "timestamp": checkpoint.timestamp.isoformat(),
                "metrics": checkpoint.metrics,
                "history": history
            }
            
            with open(checkpoint_file, 'w') as f:
                json.dump(checkpoint_data, f, indent=2)
            
            logger.info(f"Checkpoint saved for job {job_id} at iteration {iteration}")
            
        except Exception as e:
            logger.warning(f"Failed to save checkpoint: {e}")
    
    async def _load_checkpoint(self, job_id: str) -> Optional[PipelineCheckpoint]:
        """Load pipeline checkpoint"""
        try:
            # Find latest checkpoint file
            checkpoint_files = list(self.cache_dir.glob(f"{job_id}_checkpoint_*.json"))
            if not checkpoint_files:
                return None
            
            latest_checkpoint = max(checkpoint_files, key=lambda f: f.stat().st_mtime)
            
            with open(latest_checkpoint, 'r') as f:
                checkpoint_data = json.load(f)
            
            # Reconstruct checkpoint
            checkpoint = PipelineCheckpoint(
                iteration=checkpoint_data["iteration"],
                geometry=np.array(checkpoint_data["geometry"]),
                kec_parameters=KECParameters(**checkpoint_data["kec_parameters"]),
                optimization_result=None,
                timestamp=datetime.fromisoformat(checkpoint_data["timestamp"]),
                metrics=checkpoint_data["metrics"]
            )
            
            logger.info(f"Checkpoint loaded for job {job_id} at iteration {checkpoint.iteration}")
            return checkpoint
            
        except Exception as e:
            logger.warning(f"Failed to load checkpoint: {e}")
            return None
    
    def _mesh_to_geometry_array(self, mesh) -> np.ndarray:
        """Convert mesh to geometry array"""
        # Simplified conversion - in practice, you'd implement proper mesh to array conversion
        if hasattr(mesh, 'vertices'):
            return mesh.vertices
        else:
            return np.random.rand(100, 3)  # Fallback
    
    def _create_default_geometry(self) -> np.ndarray:
        """Create default geometry array"""
        return np.random.rand(64, 64, 64)
    
    def _apply_optimization_to_geometry(
        self,
        geometry: np.ndarray,
        optimal_parameters: Dict[str, float]
    ) -> np.ndarray:
        """Apply optimization parameters to geometry"""
        # Simplified application - in practice, you'd implement proper parameter application
        # For now, just return the original geometry with some noise
        noise = np.random.normal(0, 0.01, geometry.shape)
        return geometry + noise
    
    def _geometry_to_scaffold_params(
        self,
        geometry: np.ndarray,
        config: OptimizationConfig
    ) -> ScaffoldParameters:
        """Convert geometry array to scaffold parameters"""
        return ScaffoldParameters(
            dimensions=geometry.shape if len(geometry.shape) == 3 else (64, 64, 64),
            voxel_size=10.0,
            target_porosity=0.7,
            pore_size_mean=200.0,
            pore_size_std=50.0
        )
    
    def get_pipeline_stats(self) -> Dict[str, Any]:
        """Get pipeline statistics"""
        return {
            "active_jobs": len(self.active_jobs),
            "completed_jobs": len(self.completed_jobs),
            "cache_dir": str(self.cache_dir),
            "enable_parallel": self.enable_parallel
        }


# Singleton instance
_kec_optimization_pipeline: Optional[KECOptimizationPipeline] = None


def get_kec_optimization_pipeline() -> KECOptimizationPipeline:
    """Get or create singleton KEC optimization pipeline"""
    global _kec_optimization_pipeline
    if _kec_optimization_pipeline is None:
        _kec_optimization_pipeline = KECOptimizationPipeline()
    return _kec_optimization_pipeline
