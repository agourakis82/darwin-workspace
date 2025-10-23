"""
Plugin Orchestrator

Central orchestrator for coordinating multiple plugins, managing dependencies,
resource allocation, and error handling across the plugin ecosystem.
"""

import asyncio
import logging
from typing import Dict, List, Any, Optional, Set, Callable
from dataclasses import dataclass, field
from enum import Enum
from datetime import datetime
import networkx as nx

logger = logging.getLogger(__name__)

class PluginStatus(Enum):
    """Plugin execution status"""
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"
    TIMEOUT = "timeout"

class ExecutionStrategy(Enum):
    """Execution strategies for plugin orchestration"""
    SEQUENTIAL = "sequential"
    PARALLEL = "parallel"
    PIPELINE = "pipeline"
    ADAPTIVE = "adaptive"

@dataclass
class PluginTask:
    """Task to be executed by a plugin"""
    id: str
    plugin_name: str
    operation: str
    parameters: Dict[str, Any]
    dependencies: List[str] = field(default_factory=list)
    priority: int = 0
    timeout: Optional[float] = None
    retry_count: int = 0
    max_retries: int = 3
    status: PluginStatus = PluginStatus.PENDING
    result: Optional[Any] = None
    error: Optional[str] = None
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None

@dataclass
class PluginDescriptor:
    """Plugin metadata and capabilities"""
    name: str
    version: str
    capabilities: List[str]
    dependencies: List[str] = field(default_factory=list)
    resource_requirements: Dict[str, Any] = field(default_factory=dict)
    status: str = "inactive"
    health: float = 1.0

@dataclass
class OrchestrationPlan:
    """Orchestration execution plan"""
    tasks: List[PluginTask]
    execution_order: List[str]
    strategy: ExecutionStrategy
    estimated_duration: float
    resource_allocation: Dict[str, Dict[str, Any]]

class PluginOrchestrator:
    """
    Central orchestrator for managing plugin interactions
    
    Features:
    - Dependency resolution
    - Resource allocation
    - Error handling and fallback
    - Task scheduling and execution
    - Cross-plugin communication
    """
    
    def __init__(self):
        self.plugins: Dict[str, PluginDescriptor] = {}
        self.tasks: Dict[str, PluginTask] = {}
        self.dependency_graph = nx.DiGraph()
        self.running_tasks: Set[str] = set()
        self.completed_tasks: Set[str] = set()
        self.failed_tasks: Set[str] = set()
        
        # Resource management
        self.available_resources = {
            "cpu": 1.0,
            "memory": 1.0,
            "gpu": 1.0
        }
        
        # Callbacks
        self.on_task_completed: Optional[Callable] = None
        self.on_task_failed: Optional[Callable] = None
        
        logger.info("Plugin Orchestrator initialized")
    
    def register_plugin(self, plugin: PluginDescriptor):
        """Register a plugin with the orchestrator"""
        self.plugins[plugin.name] = plugin
        self.dependency_graph.add_node(plugin.name)
        
        # Add dependency edges
        for dep in plugin.dependencies:
            if dep in self.plugins:
                self.dependency_graph.add_edge(dep, plugin.name)
        
        logger.info(f"Plugin registered: {plugin.name} v{plugin.version}")
    
    def create_task(
        self,
        plugin_name: str,
        operation: str,
        parameters: Dict[str, Any],
        task_id: Optional[str] = None,
        **kwargs
    ) -> PluginTask:
        """Create a new plugin task"""
        if plugin_name not in self.plugins:
            raise ValueError(f"Plugin not registered: {plugin_name}")
        
        if task_id is None:
            task_id = f"{plugin_name}_{operation}_{datetime.now().timestamp()}"
        
        task = PluginTask(
            id=task_id,
            plugin_name=plugin_name,
            operation=operation,
            parameters=parameters,
            **kwargs
        )
        
        self.tasks[task_id] = task
        return task
    
    def create_orchestration_plan(
        self,
        tasks: List[PluginTask],
        strategy: ExecutionStrategy = ExecutionStrategy.ADAPTIVE
    ) -> OrchestrationPlan:
        """
        Create an execution plan for a set of tasks
        
        Args:
            tasks: List of tasks to orchestrate
            strategy: Execution strategy
            
        Returns:
            OrchestrationPlan with execution order and resource allocation
        """
        # Build task dependency graph
        task_graph = nx.DiGraph()
        for task in tasks:
            task_graph.add_node(task.id, task=task)
            for dep_id in task.dependencies:
                if dep_id in [t.id for t in tasks]:
                    task_graph.add_edge(dep_id, task.id)
        
        # Check for cycles
        if not nx.is_directed_acyclic_graph(task_graph):
            raise ValueError("Task dependencies contain cycles")
        
        # Determine execution order based on strategy
        if strategy == ExecutionStrategy.SEQUENTIAL:
            execution_order = list(nx.topological_sort(task_graph))
        elif strategy == ExecutionStrategy.PARALLEL:
            # Group tasks by dependency level
            execution_order = self._get_parallel_execution_order(task_graph)
        elif strategy == ExecutionStrategy.PIPELINE:
            # Pipeline execution order
            execution_order = self._get_pipeline_execution_order(task_graph)
        elif strategy == ExecutionStrategy.ADAPTIVE:
            # Choose best strategy based on task characteristics
            execution_order = self._get_adaptive_execution_order(task_graph)
        else:
            execution_order = list(nx.topological_sort(task_graph))
        
        # Allocate resources
        resource_allocation = self._allocate_resources(tasks)
        
        # Estimate duration
        estimated_duration = self._estimate_duration(tasks, strategy)
        
        return OrchestrationPlan(
            tasks=tasks,
            execution_order=execution_order,
            strategy=strategy,
            estimated_duration=estimated_duration,
            resource_allocation=resource_allocation
        )
    
    async def execute_plan(
        self,
        plan: OrchestrationPlan,
        progress_callback: Optional[Callable] = None
    ) -> Dict[str, Any]:
        """
        Execute an orchestration plan
        
        Args:
            plan: Orchestration plan to execute
            progress_callback: Optional callback for progress updates
            
        Returns:
            Dictionary with execution results
        """
        results = {}
        
        try:
            if plan.strategy == ExecutionStrategy.SEQUENTIAL:
                results = await self._execute_sequential(plan, progress_callback)
            elif plan.strategy == ExecutionStrategy.PARALLEL:
                results = await self._execute_parallel(plan, progress_callback)
            elif plan.strategy == ExecutionStrategy.PIPELINE:
                results = await self._execute_pipeline(plan, progress_callback)
            elif plan.strategy == ExecutionStrategy.ADAPTIVE:
                results = await self._execute_adaptive(plan, progress_callback)
            
            return {
                "status": "completed",
                "results": results,
                "completed_tasks": len(self.completed_tasks),
                "failed_tasks": len(self.failed_tasks),
                "total_tasks": len(plan.tasks)
            }
            
        except Exception as e:
            logger.error(f"Error executing plan: {e}")
            return {
                "status": "failed",
                "error": str(e),
                "results": results,
                "completed_tasks": len(self.completed_tasks),
                "failed_tasks": len(self.failed_tasks)
            }
    
    async def _execute_sequential(
        self,
        plan: OrchestrationPlan,
        progress_callback: Optional[Callable]
    ) -> Dict[str, Any]:
        """Execute tasks sequentially"""
        results = {}
        
        for i, task_id in enumerate(plan.execution_order):
            task = next(t for t in plan.tasks if t.id == task_id)
            
            if progress_callback:
                await progress_callback({
                    "current_task": i + 1,
                    "total_tasks": len(plan.tasks),
                    "task_id": task_id,
                    "plugin": task.plugin_name
                })
            
            result = await self._execute_task(task)
            results[task_id] = result
        
        return results
    
    async def _execute_parallel(
        self,
        plan: OrchestrationPlan,
        progress_callback: Optional[Callable]
    ) -> Dict[str, Any]:
        """Execute tasks in parallel where possible"""
        results = {}
        
        # Group tasks by dependency level
        levels = self._group_tasks_by_level(plan.tasks)
        
        for level_idx, level_tasks in enumerate(levels):
            if progress_callback:
                await progress_callback({
                    "level": level_idx + 1,
                    "total_levels": len(levels),
                    "tasks_in_level": len(level_tasks)
                })
            
            # Execute all tasks in this level in parallel
            task_results = await asyncio.gather(
                *[self._execute_task(task) for task in level_tasks],
                return_exceptions=True
            )
            
            for task, result in zip(level_tasks, task_results):
                results[task.id] = result
        
        return results
    
    async def _execute_pipeline(
        self,
        plan: OrchestrationPlan,
        progress_callback: Optional[Callable]
    ) -> Dict[str, Any]:
        """Execute tasks in pipeline mode"""
        results = {}
        
        # Execute tasks in pipeline fashion
        for i, task_id in enumerate(plan.execution_order):
            task = next(t for t in plan.tasks if t.id == task_id)
            
            # Get results from dependencies
            dep_results = {dep_id: results.get(dep_id) for dep_id in task.dependencies}
            
            # Inject dependency results into task parameters
            task.parameters["dependency_results"] = dep_results
            
            if progress_callback:
                await progress_callback({
                    "current_task": i + 1,
                    "total_tasks": len(plan.tasks),
                    "task_id": task_id
                })
            
            result = await self._execute_task(task)
            results[task_id] = result
        
        return results
    
    async def _execute_adaptive(
        self,
        plan: OrchestrationPlan,
        progress_callback: Optional[Callable]
    ) -> Dict[str, Any]:
        """Execute tasks with adaptive strategy"""
        # Analyze task characteristics and choose best approach
        if len(plan.tasks) < 3:
            return await self._execute_sequential(plan, progress_callback)
        
        # Check for parallelizable tasks
        levels = self._group_tasks_by_level(plan.tasks)
        if len(levels) > 1 and max(len(level) for level in levels) > 1:
            return await self._execute_parallel(plan, progress_callback)
        
        # Default to pipeline
        return await self._execute_pipeline(plan, progress_callback)
    
    async def _execute_task(self, task: PluginTask) -> Any:
        """
        Execute a single plugin task
        
        Args:
            task: Task to execute
            
        Returns:
            Task execution result
        """
        task.status = PluginStatus.RUNNING
        task.started_at = datetime.now()
        self.running_tasks.add(task.id)
        
        try:
            # Check resource availability
            if not self._check_resource_availability(task):
                raise RuntimeError("Insufficient resources")
            
            # Allocate resources
            self._allocate_task_resources(task)
            
            # Execute task with timeout
            if task.timeout:
                result = await asyncio.wait_for(
                    self._call_plugin(task),
                    timeout=task.timeout
                )
            else:
                result = await self._call_plugin(task)
            
            # Mark as completed
            task.status = PluginStatus.COMPLETED
            task.result = result
            task.completed_at = datetime.now()
            
            self.running_tasks.remove(task.id)
            self.completed_tasks.add(task.id)
            
            if self.on_task_completed:
                await self.on_task_completed(task)
            
            logger.info(f"Task completed: {task.id}")
            return result
            
        except asyncio.TimeoutError:
            task.status = PluginStatus.TIMEOUT
            task.error = "Task timeout"
            logger.error(f"Task timeout: {task.id}")
            
            # Retry logic
            if task.retry_count < task.max_retries:
                task.retry_count += 1
                logger.info(f"Retrying task: {task.id} (attempt {task.retry_count})")
                return await self._execute_task(task)
            
            self.running_tasks.remove(task.id)
            self.failed_tasks.add(task.id)
            raise
            
        except Exception as e:
            task.status = PluginStatus.FAILED
            task.error = str(e)
            task.completed_at = datetime.now()
            
            self.running_tasks.remove(task.id)
            self.failed_tasks.add(task.id)
            
            if self.on_task_failed:
                await self.on_task_failed(task)
            
            logger.error(f"Task failed: {task.id} - {e}")
            
            # Retry logic
            if task.retry_count < task.max_retries:
                task.retry_count += 1
                logger.info(f"Retrying task: {task.id} (attempt {task.retry_count})")
                return await self._execute_task(task)
            
            raise
            
        finally:
            # Release resources
            self._release_task_resources(task)
    
    async def _call_plugin(self, task: PluginTask) -> Any:
        """
        Call a plugin operation
        
        Args:
            task: Task with plugin details
            
        Returns:
            Plugin operation result
        """
        # This would integrate with actual plugin execution
        # For now, return a mock result
        plugin = self.plugins.get(task.plugin_name)
        if not plugin:
            raise ValueError(f"Plugin not found: {task.plugin_name}")
        
        logger.info(f"Executing {task.plugin_name}.{task.operation}")
        
        # Simulate async operation
        await asyncio.sleep(0.1)
        
        return {
            "plugin": task.plugin_name,
            "operation": task.operation,
            "status": "success",
            "data": task.parameters
        }
    
    def _check_resource_availability(self, task: PluginTask) -> bool:
        """Check if resources are available for task"""
        plugin = self.plugins.get(task.plugin_name)
        if not plugin:
            return True
        
        requirements = plugin.resource_requirements
        
        for resource, amount in requirements.items():
            if self.available_resources.get(resource, 0) < amount:
                return False
        
        return True
    
    def _allocate_task_resources(self, task: PluginTask):
        """Allocate resources for task execution"""
        plugin = self.plugins.get(task.plugin_name)
        if not plugin:
            return
        
        for resource, amount in plugin.resource_requirements.items():
            if resource in self.available_resources:
                self.available_resources[resource] -= amount
    
    def _release_task_resources(self, task: PluginTask):
        """Release task resources"""
        plugin = self.plugins.get(task.plugin_name)
        if not plugin:
            return
        
        for resource, amount in plugin.resource_requirements.items():
            if resource in self.available_resources:
                self.available_resources[resource] += amount
    
    def _get_parallel_execution_order(self, task_graph: nx.DiGraph) -> List[str]:
        """Get execution order for parallel strategy"""
        return list(nx.topological_sort(task_graph))
    
    def _get_pipeline_execution_order(self, task_graph: nx.DiGraph) -> List[str]:
        """Get execution order for pipeline strategy"""
        return list(nx.topological_sort(task_graph))
    
    def _get_adaptive_execution_order(self, task_graph: nx.DiGraph) -> List[str]:
        """Get execution order for adaptive strategy"""
        return list(nx.topological_sort(task_graph))
    
    def _allocate_resources(self, tasks: List[PluginTask]) -> Dict[str, Dict[str, Any]]:
        """Allocate resources to tasks"""
        allocation = {}
        
        for task in tasks:
            plugin = self.plugins.get(task.plugin_name)
            if plugin:
                allocation[task.id] = plugin.resource_requirements.copy()
            else:
                allocation[task.id] = {}
        
        return allocation
    
    def _estimate_duration(
        self,
        tasks: List[PluginTask],
        strategy: ExecutionStrategy
    ) -> float:
        """Estimate execution duration"""
        if strategy == ExecutionStrategy.SEQUENTIAL:
            return sum(task.timeout or 10.0 for task in tasks)
        elif strategy == ExecutionStrategy.PARALLEL:
            levels = self._group_tasks_by_level(tasks)
            return sum(max((t.timeout or 10.0 for t in level), default=0) for level in levels)
        else:
            return sum(task.timeout or 10.0 for task in tasks) * 0.7
    
    def _group_tasks_by_level(self, tasks: List[PluginTask]) -> List[List[PluginTask]]:
        """Group tasks by dependency level"""
        levels = []
        remaining = tasks.copy()
        completed_ids = set()
        
        while remaining:
            # Find tasks with no unfulfilled dependencies
            level_tasks = [
                task for task in remaining
                if all(dep in completed_ids for dep in task.dependencies)
            ]
            
            if not level_tasks:
                break
            
            levels.append(level_tasks)
            completed_ids.update(task.id for task in level_tasks)
            remaining = [task for task in remaining if task not in level_tasks]
        
        return levels
    
    def get_plugin_status(self, plugin_name: str) -> Optional[PluginDescriptor]:
        """Get status of a plugin"""
        return self.plugins.get(plugin_name)
    
    def get_task_status(self, task_id: str) -> Optional[PluginTask]:
        """Get status of a task"""
        return self.tasks.get(task_id)
    
    def get_orchestration_status(self) -> Dict[str, Any]:
        """Get overall orchestration status"""
        return {
            "registered_plugins": len(self.plugins),
            "total_tasks": len(self.tasks),
            "running_tasks": len(self.running_tasks),
            "completed_tasks": len(self.completed_tasks),
            "failed_tasks": len(self.failed_tasks),
            "available_resources": self.available_resources.copy(),
            "plugins": {
                name: {
                    "status": plugin.status,
                    "health": plugin.health,
                    "capabilities": plugin.capabilities
                }
                for name, plugin in self.plugins.items()
            }
        }



