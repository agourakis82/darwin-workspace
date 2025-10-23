"""
Batch Processor Service
Asynchronous batch processing for multiple scaffold optimizations
"""

import asyncio
import logging
import time
import uuid
from typing import Dict, List, Any, Optional, Tuple, Union
from dataclasses import dataclass, asdict
from datetime import datetime, timezone
from enum import Enum
from pathlib import Path
import json

import numpy as np

# Import services
from .geometry_optimizer import GeometryOptimizer, OptimizationResult
from .scaffold_generator import ScaffoldGenerator, ScaffoldParameters, GenerationResult
from .mesh_modifier import MeshModifier, MeshModificationResult
from .kec_optimization_pipeline import KECOptimizationPipeline, OptimizationConfig, PipelineResult
# from .microct_validation import MicroCTData
# from .kec_calculator import KECParameters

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


class JobStatus(Enum):
    """Job status enumeration"""
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"
    PAUSED = "paused"


class JobPriority(Enum):
    """Job priority enumeration"""
    LOW = 1
    NORMAL = 2
    HIGH = 3
    URGENT = 4


@dataclass
class BatchJob:
    """Batch job definition"""
    job_id: str
    batch_id: str
    geometry: np.ndarray
    optimization_config: OptimizationConfig
    priority: JobPriority = JobPriority.NORMAL
    status: JobStatus = JobStatus.PENDING
    created_at: datetime = None
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    result: Optional[OptimizationResult] = None
    error_message: Optional[str] = None
    retry_count: int = 0
    max_retries: int = 3
    
    def __post_init__(self):
        if self.created_at is None:
            self.created_at = datetime.now(timezone.utc)
    
    def __lt__(self, other):
        """Less than comparison for priority queue"""
        return self.priority.value < other.priority.value
    
    def __eq__(self, other):
        """Equality comparison"""
        return self.job_id == other.job_id
    
    def __hash__(self):
        """Hash for use in sets"""
        return hash(self.job_id)


@dataclass
class BatchStatus:
    """Batch processing status"""
    batch_id: str
    total_jobs: int
    pending_jobs: int
    running_jobs: int
    completed_jobs: int
    failed_jobs: int
    cancelled_jobs: int
    progress: float
    estimated_completion: Optional[datetime] = None
    created_at: datetime = None
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    
    def __post_init__(self):
        if self.created_at is None:
            self.created_at = datetime.now(timezone.utc)


@dataclass
class BatchResult:
    """Batch processing result"""
    batch_id: str
    success: bool
    total_jobs: int
    successful_jobs: int
    failed_jobs: int
    results: List[OptimizationResult]
    execution_time: float
    message: str = ""


class BatchProcessor:
    """
    Batch processor for multiple scaffold optimizations
    
    Features:
    - Asynchronous job queue
    - Priority-based scheduling
    - Parallel processing
    - Retry logic
    - Progress tracking
    - Resource management
    - Checkpointing and resumption
    """
    
    def __init__(
        self,
        max_workers: int = 4,
        queue_size: int = 1000,
        cache_dir: str = "/tmp/batch_cache"
    ):
        """
        Initialize batch processor
        
        Args:
            max_workers: Maximum number of parallel workers
            queue_size: Maximum queue size
            cache_dir: Directory for caching batch results
        """
        self.max_workers = max_workers
        self.queue_size = queue_size
        self.cache_dir = Path(cache_dir)
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        
        # Job management
        self.job_queue: asyncio.PriorityQueue = asyncio.PriorityQueue(maxsize=queue_size)
        self.active_jobs: Dict[str, BatchJob] = {}
        self.completed_jobs: Dict[str, BatchJob] = {}
        self.batch_status: Dict[str, BatchStatus] = {}
        
        # Worker management
        self.workers: List[asyncio.Task] = []
        self.is_running = False
        self.shutdown_event = asyncio.Event()
        
        # Statistics
        self.total_jobs_processed = 0
        self.total_batches_processed = 0
        self.start_time = None
        
        logger.info(f"Batch Processor initialized with {max_workers} workers")
    
    async def start(self):
        """Start batch processor workers"""
        if self.is_running:
            logger.warning("Batch processor is already running")
            return
        
        self.is_running = True
        self.start_time = datetime.now(timezone.utc)
        
        # Start worker tasks
        for i in range(self.max_workers):
            worker = asyncio.create_task(self._worker(f"worker-{i}"))
            self.workers.append(worker)
        
        logger.info(f"Batch processor started with {self.max_workers} workers")
    
    async def stop(self):
        """Stop batch processor workers"""
        if not self.is_running:
            logger.warning("Batch processor is not running")
            return
        
        self.is_running = False
        self.shutdown_event.set()
        
        # Wait for workers to complete
        if self.workers:
            await asyncio.gather(*self.workers, return_exceptions=True)
            self.workers.clear()
        
        logger.info("Batch processor stopped")
    
    async def submit_batch(
        self,
        geometries: List[np.ndarray],
        optimization_config: OptimizationConfig,
        batch_id: Optional[str] = None,
        priority: JobPriority = JobPriority.NORMAL
    ) -> str:
        """
        Submit batch of geometries for optimization
        
        Args:
            geometries: List of geometries to optimize
            optimization_config: Optimization configuration
            batch_id: Optional batch ID
            priority: Job priority
            
        Returns:
            Batch ID
        """
        if batch_id is None:
            batch_id = str(uuid.uuid4())
        
        logger.info(f"Submitting batch {batch_id} with {len(geometries)} geometries")
        
        # Create batch status
        batch_status = BatchStatus(
            batch_id=batch_id,
            total_jobs=len(geometries),
            pending_jobs=len(geometries),
            running_jobs=0,
            completed_jobs=0,
            failed_jobs=0,
            cancelled_jobs=0,
            progress=0.0
        )
        self.batch_status[batch_id] = batch_status
        
        # Create jobs
        for i, geometry in enumerate(geometries):
            job_id = f"{batch_id}_{i}"
            
            job = BatchJob(
                job_id=job_id,
                batch_id=batch_id,
                geometry=geometry,
                optimization_config=optimization_config,
                priority=priority
            )
            
            # Add to queue with priority
            priority_value = priority.value
            await self.job_queue.put((priority_value, job))
        
        logger.info(f"Batch {batch_id} submitted with {len(geometries)} jobs")
        return batch_id
    
    async def get_batch_status(self, batch_id: str) -> Optional[BatchStatus]:
        """
        Get batch processing status
        
        Args:
            batch_id: Batch ID
            
        Returns:
            Batch status or None if not found
        """
        return self.batch_status.get(batch_id)
    
    async def get_batch_results(self, batch_id: str) -> Optional[BatchResult]:
        """
        Get batch processing results
        
        Args:
            batch_id: Batch ID
            
        Returns:
            Batch result or None if not found
        """
        if batch_id not in self.batch_status:
            return None
        
        batch_status = self.batch_status[batch_id]
        
        # Get all jobs for this batch
        batch_jobs = [
            job for job in self.completed_jobs.values()
            if job.batch_id == batch_id
        ]
        
        # Get results
        results = []
        successful_jobs = 0
        failed_jobs = 0
        
        for job in batch_jobs:
            if job.result:
                results.append(job.result)
                if job.result.success:
                    successful_jobs += 1
                else:
                    failed_jobs += 1
        
        # Calculate execution time
        execution_time = 0.0
        if batch_status.started_at and batch_status.completed_at:
            execution_time = (batch_status.completed_at - batch_status.started_at).total_seconds()
        
        return BatchResult(
            batch_id=batch_id,
            success=failed_jobs == 0,
            total_jobs=batch_status.total_jobs,
            successful_jobs=successful_jobs,
            failed_jobs=failed_jobs,
            results=results,
            execution_time=execution_time,
            message=f"Batch completed: {successful_jobs}/{batch_status.total_jobs} successful"
        )
    
    async def cancel_batch(self, batch_id: str) -> bool:
        """
        Cancel batch processing
        
        Args:
            batch_id: Batch ID
            
        Returns:
            True if batch was cancelled
        """
        if batch_id not in self.batch_status:
            return False
        
        batch_status = self.batch_status[batch_id]
        
        # Cancel pending jobs
        cancelled_count = 0
        for job in list(self.active_jobs.values()):
            if job.batch_id == batch_id and job.status == JobStatus.PENDING:
                job.status = JobStatus.CANCELLED
                cancelled_count += 1
        
        # Update batch status
        batch_status.cancelled_jobs += cancelled_count
        batch_status.pending_jobs -= cancelled_count
        
        logger.info(f"Batch {batch_id} cancelled: {cancelled_count} jobs")
        return True
    
    async def pause_batch(self, batch_id: str) -> bool:
        """
        Pause batch processing
        
        Args:
            batch_id: Batch ID
            
        Returns:
            True if batch was paused
        """
        if batch_id not in self.batch_status:
            return False
        
        # Pause running jobs
        paused_count = 0
        for job in list(self.active_jobs.values()):
            if job.batch_id == batch_id and job.status == JobStatus.RUNNING:
                job.status = JobStatus.PAUSED
                paused_count += 1
        
        logger.info(f"Batch {batch_id} paused: {paused_count} jobs")
        return True
    
    async def resume_batch(self, batch_id: str) -> bool:
        """
        Resume batch processing
        
        Args:
            batch_id: Batch ID
            
        Returns:
            True if batch was resumed
        """
        if batch_id not in self.batch_status:
            return False
        
        # Resume paused jobs
        resumed_count = 0
        for job in list(self.active_jobs.values()):
            if job.batch_id == batch_id and job.status == JobStatus.PAUSED:
                job.status = JobStatus.PENDING
                resumed_count += 1
        
        logger.info(f"Batch {batch_id} resumed: {resumed_count} jobs")
        return True
    
    async def _worker(self, worker_name: str):
        """
        Worker coroutine for processing jobs
        
        Args:
            worker_name: Worker name for logging
        """
        logger.info(f"Worker {worker_name} started")
        
        while self.is_running:
            try:
                # Get job from queue with timeout
                try:
                    priority, job = await asyncio.wait_for(
                        self.job_queue.get(),
                        timeout=1.0
                    )
                except asyncio.TimeoutError:
                    continue
                
                # Check if job is cancelled
                if job.status == JobStatus.CANCELLED:
                    continue
                
                # Process job
                await self._process_job(job, worker_name)
                
            except Exception as e:
                logger.error(f"Worker {worker_name} error: {e}")
                await asyncio.sleep(1.0)
        
        logger.info(f"Worker {worker_name} stopped")
    
    async def _process_job(self, job: BatchJob, worker_name: str):
        """
        Process individual job
        
        Args:
            job: Job to process
            worker_name: Worker name for logging
        """
        try:
            logger.info(f"Worker {worker_name} processing job {job.job_id}")
            
            # Update job status
            job.status = JobStatus.RUNNING
            job.started_at = datetime.now(timezone.utc)
            self.active_jobs[job.job_id] = job
            
            # Update batch status
            batch_status = self.batch_status[job.batch_id]
            batch_status.running_jobs += 1
            batch_status.pending_jobs -= 1
            
            if batch_status.started_at is None:
                batch_status.started_at = datetime.now(timezone.utc)
            
            # Process job
            result = await self._optimize_geometry(job)
            
            # Update job with result
            job.result = result
            job.completed_at = datetime.now(timezone.utc)
            job.status = JobStatus.COMPLETED if result.success else JobStatus.FAILED
            
            # Move to completed jobs
            self.completed_jobs[job.job_id] = job
            if job.job_id in self.active_jobs:
                del self.active_jobs[job.job_id]
            
            # Update batch status
            batch_status.running_jobs -= 1
            if result.success:
                batch_status.completed_jobs += 1
            else:
                batch_status.failed_jobs += 1
            
            # Calculate progress
            total_processed = batch_status.completed_jobs + batch_status.failed_jobs + batch_status.cancelled_jobs
            batch_status.progress = (total_processed / batch_status.total_jobs) * 100
            
            # Check if batch is complete
            if total_processed >= batch_status.total_jobs:
                batch_status.completed_at = datetime.now(timezone.utc)
                self.total_batches_processed += 1
            
            self.total_jobs_processed += 1
            
            logger.info(f"Job {job.job_id} completed: {result.success}")
            
        except Exception as e:
            logger.error(f"Error processing job {job.job_id}: {e}")
            
            # Handle job failure
            job.status = JobStatus.FAILED
            job.error_message = str(e)
            job.completed_at = datetime.now(timezone.utc)
            
            # Retry logic
            if job.retry_count < job.max_retries:
                job.retry_count += 1
                job.status = JobStatus.PENDING
                await self.job_queue.put((job.priority.value, job))
                logger.info(f"Job {job.job_id} retry {job.retry_count}/{job.max_retries}")
            else:
                # Move to completed jobs
                self.completed_jobs[job.job_id] = job
                if job.job_id in self.active_jobs:
                    del self.active_jobs[job.job_id]
                
                # Update batch status
                batch_status = self.batch_status[job.batch_id]
                batch_status.running_jobs -= 1
                batch_status.failed_jobs += 1
    
    async def _optimize_geometry(self, job: BatchJob) -> OptimizationResult:
        """
        Optimize geometry for a job
        
        Args:
            job: Job containing geometry and configuration
            
        Returns:
            Optimization result
        """
        try:
            # Get geometry optimizer
            optimizer = GeometryOptimizer(
                algorithm=job.optimization_config.algorithm,
                max_iterations=job.optimization_config.max_iterations,
                population_size=job.optimization_config.population_size,
                convergence_tolerance=job.optimization_config.convergence_tolerance
            )
            
            # Convert constraints and objectives
            from .geometry_optimizer import OptimizationConstraint, OptimizationObjective
            
            constraints = []
            for const_data in job.optimization_config.constraints:
                constraints.append(OptimizationConstraint(
                    name=const_data.get("name", ""),
                    constraint_type=const_data.get("type", "bound"),
                    lower_bound=const_data.get("lower"),
                    upper_bound=const_data.get("upper")
                ))
            
            objectives = []
            for obj_data in job.optimization_config.objectives:
                objectives.append(OptimizationObjective(
                    name=obj_data.get("name", ""),
                    target_value=obj_data.get("target", 0.0),
                    weight=obj_data.get("weight", 1.0),
                    minimize=obj_data.get("minimize", True)
                ))
            
            # Run optimization
            result = await optimizer.optimize_kec_parameters(
                initial_geometry=job.geometry,
                target_kec=job.optimization_config.target_kec,
                constraints=constraints,
                objectives=objectives
            )
            
            return result
            
        except Exception as e:
            logger.error(f"Geometry optimization failed for job {job.job_id}: {e}")
            
            # Return failed result
            return OptimizationResult(
                success=False,
                optimal_parameters={},
                objective_values={},
                iterations=0,
                execution_time=0.0,
                convergence_history=[],
                message=str(e)
            )
    
    async def save_checkpoint(self, batch_id: str):
        """
        Save batch checkpoint
        
        Args:
            batch_id: Batch ID
        """
        try:
            checkpoint_file = self.cache_dir / f"{batch_id}_checkpoint.json"
            
            checkpoint_data = {
                "batch_id": batch_id,
                "batch_status": asdict(self.batch_status.get(batch_id)),
                "jobs": {
                    job_id: asdict(job) for job in self.active_jobs.values()
                    if job.batch_id == batch_id
                },
                "completed_jobs": {
                    job_id: asdict(job) for job in self.completed_jobs.values()
                    if job.batch_id == batch_id
                },
                "timestamp": datetime.now(timezone.utc).isoformat()
            }
            
            with open(checkpoint_file, 'w') as f:
                json.dump(checkpoint_data, f, indent=2, default=str)
            
            logger.info(f"Checkpoint saved for batch {batch_id}")
            
        except Exception as e:
            logger.error(f"Failed to save checkpoint for batch {batch_id}: {e}")
    
    async def load_checkpoint(self, batch_id: str) -> bool:
        """
        Load batch checkpoint
        
        Args:
            batch_id: Batch ID
            
        Returns:
            True if checkpoint was loaded
        """
        try:
            checkpoint_file = self.cache_dir / f"{batch_id}_checkpoint.json"
            
            if not checkpoint_file.exists():
                return False
            
            with open(checkpoint_file, 'r') as f:
                checkpoint_data = json.load(f)
            
            # Restore batch status
            if "batch_status" in checkpoint_data:
                batch_status_data = checkpoint_data["batch_status"]
                batch_status = BatchStatus(
                    batch_id=batch_status_data["batch_id"],
                    total_jobs=batch_status_data["total_jobs"],
                    pending_jobs=batch_status_data["pending_jobs"],
                    running_jobs=batch_status_data["running_jobs"],
                    completed_jobs=batch_status_data["completed_jobs"],
                    failed_jobs=batch_status_data["failed_jobs"],
                    cancelled_jobs=batch_status_data["cancelled_jobs"],
                    progress=batch_status_data["progress"],
                    created_at=datetime.fromisoformat(batch_status_data["created_at"]),
                    started_at=datetime.fromisoformat(batch_status_data["started_at"]) if batch_status_data["started_at"] else None,
                    completed_at=datetime.fromisoformat(batch_status_data["completed_at"]) if batch_status_data["completed_at"] else None
                )
                self.batch_status[batch_id] = batch_status
            
            logger.info(f"Checkpoint loaded for batch {batch_id}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to load checkpoint for batch {batch_id}: {e}")
            return False
    
    def get_processor_stats(self) -> Dict[str, Any]:
        """
        Get processor statistics
        
        Returns:
            Processor statistics
        """
        uptime = 0.0
        if self.start_time:
            uptime = (datetime.now(timezone.utc) - self.start_time).total_seconds()
        
        return {
            "is_running": self.is_running,
            "max_workers": self.max_workers,
            "active_workers": len(self.workers),
            "queue_size": self.job_queue.qsize(),
            "active_jobs": len(self.active_jobs),
            "completed_jobs": len(self.completed_jobs),
            "total_jobs_processed": self.total_jobs_processed,
            "total_batches_processed": self.total_batches_processed,
            "uptime_seconds": uptime,
            "batches": len(self.batch_status)
        }


# Singleton instance
_batch_processor: Optional[BatchProcessor] = None


def get_batch_processor() -> BatchProcessor:
    """Get or create singleton batch processor"""
    global _batch_processor
    if _batch_processor is None:
        _batch_processor = BatchProcessor()
    return _batch_processor
