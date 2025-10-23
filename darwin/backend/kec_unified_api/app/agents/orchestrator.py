"""
Scientific Agent Orchestrator
Main orchestrator for scientific agent workflow
"""

import asyncio
import logging
from typing import Dict, List, Optional, Any
from datetime import datetime, timezone

from .models import (
    Hypothesis, ExperimentPlan, ExecutionResult, CriticReport, 
    ResearchReport, HypothesisRequest, AgentConfig, ExperimentConstraints
)
from .scientific_planner import ScientificPUCTPlanner
from .symbolic_memory import SymbolicMemory
from .rag_memory import RAGMemoryAdapter
from .critic import ScientificCritic
from .logger import ReproducibleLogger, Environment

logger = logging.getLogger(__name__)


class BaseExecutor:
    """Abstract base class for all executors"""
    
    def __init__(self, name: str):
        self.name = name
    
    async def execute(self, task: Dict[str, Any], params: Dict[str, Any]) -> ExecutionResult:
        """Execute a task"""
        raise NotImplementedError
    
    def validate_inputs(self, params: Dict[str, Any]) -> bool:
        """Validate input parameters"""
        raise NotImplementedError
    
    def estimate_cost(self, task: Dict[str, Any]) -> float:
        """Estimate computational cost"""
        raise NotImplementedError


class MockExecutor(BaseExecutor):
    """Mock executor for testing"""
    
    def __init__(self, name: str, success_rate: float = 0.8):
        super().__init__(name)
        self.success_rate = success_rate
    
    async def execute(self, task: Dict[str, Any], params: Dict[str, Any]) -> ExecutionResult:
        """Mock execution"""
        import random
        import time
        
        # Simulate execution time
        duration = random.uniform(0.1, 2.0)
        await asyncio.sleep(duration)
        
        success = random.random() < self.success_rate
        
        if success:
            # Generate mock results
            results = {
                "correlation": random.uniform(-0.8, 0.8),
                "p_value": random.uniform(0.001, 0.1),
                "sample_size": params.get('sample_size', 100),
                "effect_size": random.uniform(0.1, 0.5)
            }
            
            metrics = {
                "confidence": random.uniform(0.6, 0.95),
                "effect_size": results["effect_size"],
                "statistical_power": random.uniform(0.5, 0.9)
            }
            
            error_message = None
        else:
            results = {}
            metrics = {}
            error_message = "Mock execution failed"
        
        return ExecutionResult(
            experiment_id=f"mock_{task.get('type', 'unknown')}_{datetime.now().timestamp()}",
            success=success,
            results=results,
            metrics=metrics,
            duration_seconds=duration,
            cost=random.uniform(5.0, 50.0),
            error_message=error_message,
            artifacts={}
        )
    
    def validate_inputs(self, params: Dict[str, Any]) -> bool:
        """Validate mock inputs"""
        return True
    
    def estimate_cost(self, task: Dict[str, Any]) -> float:
        """Estimate mock cost"""
        return 10.0


class ScientificAgentOrchestrator:
    """
    Main orchestrator for scientific agent workflow.
    
    Coordinates all components:
    - PUCT Planner for experiment planning
    - Symbolic Memory for knowledge storage
    - RAG++ Memory for experiment results
    - Executors for experiment execution
    - Critic for quality evaluation
    - Logger for reproducibility
    """
    
    def __init__(
        self,
        planner: Optional[ScientificPUCTPlanner] = None,
        memory: Optional[SymbolicMemory] = None,
        rag: Optional[RAGMemoryAdapter] = None,
        executors: Optional[Dict[str, BaseExecutor]] = None,
        critic: Optional[ScientificCritic] = None,
        logger: Optional[ReproducibleLogger] = None,
        config: Optional[AgentConfig] = None
    ):
        """
        Initialize the scientific agent orchestrator.
        
        Args:
            planner: PUCT planner instance
            memory: Symbolic memory instance
            rag: RAG++ memory adapter
            executors: Dictionary of available executors
            critic: Scientific critic instance
            logger: Reproducible logger instance
            config: Agent configuration
        """
        self.planner = planner or ScientificPUCTPlanner()
        self.memory = memory or SymbolicMemory()
        self.rag = rag or RAGMemoryAdapter()
        self.critic = critic or ScientificCritic()
        self.logger = logger or ReproducibleLogger(Path("/tmp/scientific_agents"))
        self.config = config or AgentConfig()
        
        # Initialize executors
        if executors:
            self.executors = executors
        else:
            self.executors = {
                "statistical_analyzer": MockExecutor("statistical_analyzer", 0.9),
                "simulation_executor": MockExecutor("simulation_executor", 0.8),
                "data_collector": MockExecutor("data_collector", 0.85),
                "machine_learning": MockExecutor("machine_learning", 0.75)
            }
        
        self.active_hypotheses: List[Hypothesis] = []
        self.experiment_history: List[ExperimentPlan] = []
        self.results_history: List[ExecutionResult] = []
        
        logger.info("🧠 Scientific Agent Orchestrator initialized")
    
    async def run_research_cycle(
        self,
        initial_hypothesis: Hypothesis,
        max_iterations: int = 100,
        min_confidence: float = 0.95
    ) -> ResearchReport:
        """
        Run complete research cycle: hypothesis → experiment → analyze → iterate.
        
        Workflow:
        1. Generate hypothesis (or refine existing)
        2. Plan experiment using PUCT
        3. Execute experiment
        4. Analyze results with critic
        5. Update beliefs
        6. Repeat until confidence threshold or max iterations
        
        Args:
            initial_hypothesis: Starting hypothesis
            max_iterations: Maximum number of iterations
            min_confidence: Minimum confidence threshold for stopping
            
        Returns:
            ResearchReport with complete cycle results
        """
        logger.info(f"🔬 Starting research cycle for hypothesis: {initial_hypothesis.statement}")
        
        iteration = 0
        current_hyp = initial_hypothesis
        evidence = {}
        
        # Store initial hypothesis
        self.active_hypotheses.append(current_hyp)
        
        # Capture initial environment
        environment = await self._capture_environment()
        
        # Store hypothesis context in RAG++
        await self.rag.store_hypothesis_context(current_hyp, {
            "research_cycle_start": datetime.now(timezone.utc).isoformat(),
            "max_iterations": max_iterations,
            "min_confidence": min_confidence
        })
        
        experiments = []
        results = []
        critiques = []
        
        while iteration < max_iterations:
            logger.info(f"🔄 Research iteration {iteration + 1}/{max_iterations}")
            
            try:
                # 1. Plan next experiment
                experiment_plan = await self.planner.plan_next_experiment(
                    [current_hyp],
                    evidence,
                    self._get_constraints()
                )
                
                experiments.append(experiment_plan)
                self.experiment_history.append(experiment_plan)
                
                # 2. Execute experiment
                executor = self.executors.get(experiment_plan.executor_type)
                if not executor:
                    logger.error(f"❌ Executor {experiment_plan.executor_type} not found")
                    break
                
                execution_result = await executor.execute(
                    experiment_plan.task,
                    experiment_plan.parameters
                )
                
                results.append(execution_result)
                self.results_history.append(execution_result)
                
                # 3. Critique results
                if self.config.enable_critic:
                    critique = await self.critic.evaluate_experiment(
                        experiment_plan,
                        execution_result
                    )
                    critiques.append(critique)
                else:
                    # Create minimal critique
                    critique = CriticReport(
                        experiment_id=experiment_plan.id,
                        power_analysis={},
                        biases=[],
                        reproducibility_score=0.8,
                        novelty_score=0.5,
                        quality_score=0.7 if execution_result.success else 0.3,
                        suggestions=[],
                        suggests_refinement=False
                    )
                    critiques.append(critique)
                
                # 4. Log for reproducibility
                if self.config.enable_logging:
                    exp_id = await self.logger.log_experiment(
                        experiment_plan,
                        environment,
                        execution_result
                    )
                    logger.info(f"📝 Logged experiment {exp_id}")
                
                # 5. Update memory
                await self.memory.store_hypothesis(current_hyp, execution_result)
                await self.rag.store_experiment_result(experiment_plan, execution_result, critique)
                
                # 6. Update beliefs with Bayesian update
                evidence = self._bayesian_update(evidence, execution_result, critique)
                
                # 7. Check stopping criteria
                if self._should_stop(evidence, min_confidence, current_hyp):
                    logger.info(f"✅ Stopping criteria met at iteration {iteration + 1}")
                    break
                
                # 8. Refine hypothesis if needed
                if critique.suggests_refinement:
                    current_hyp = await self.planner.refine_hypothesis(
                        current_hyp,
                        critique.suggestions
                    )
                    logger.info(f"🔄 Refined hypothesis: {current_hyp.id}")
                
                iteration += 1
                
            except Exception as e:
                logger.error(f"❌ Error in research iteration {iteration + 1}: {e}")
                break
        
        # Generate final report
        final_report = self._generate_report(current_hyp, evidence, iteration, experiments, results, critiques)
        
        logger.info(f"🎯 Research cycle completed: {iteration} iterations, final confidence: {final_report.final_confidence:.3f}")
        return final_report
    
    async def _capture_environment(self) -> Environment:
        """Capture current environment for reproducibility"""
        import sys
        import subprocess
        
        # Get git commit
        try:
            result = subprocess.run(['git', 'rev-parse', 'HEAD'], capture_output=True, text=True, timeout=10)
            git_commit = result.stdout.strip() if result.returncode == 0 else "unknown"
        except Exception:
            git_commit = "unknown"
        
        # Get dependencies
        try:
            result = subprocess.run([sys.executable, '-m', 'pip', 'list', '--format=json'], 
                                  capture_output=True, text=True, timeout=30)
            if result.returncode == 0:
                packages = json.loads(result.stdout)
                dependencies = {pkg['name']: pkg['version'] for pkg in packages}
            else:
                dependencies = {}
        except Exception:
            dependencies = {}
        
        return Environment(
            python_version=sys.version,
            dependencies=dependencies,
            git_commit=git_commit,
            seed=42,  # Would be configurable
            system_info={
                "platform": platform.platform(),
                "architecture": platform.architecture()
            }
        )
    
    def _get_constraints(self) -> ExperimentConstraints:
        """Get experiment constraints from config"""
        return ExperimentConstraints(
            max_duration_hours=self.config.max_parallel_experiments * 2.0,
            max_computational_cost=100.0,
            required_domains=[],
            excluded_methods=[],
            min_sample_size=10,
            max_sample_size=1000
        )
    
    def _bayesian_update(
        self,
        evidence: Dict[str, float],
        result: ExecutionResult,
        critique: CriticReport
    ) -> Dict[str, float]:
        """
        Update beliefs using Bayesian inference.
        
        Args:
            evidence: Current evidence
            result: Experiment result
            critique: Critic evaluation
            
        Returns:
            Updated evidence
        """
        # Simple Bayesian update (in practice, would use proper Bayesian inference)
        if result.success:
            # Positive evidence
            quality_weight = critique.quality_score
            power_weight = critique.power_analysis.get('power', 0.5) if critique.power_analysis else 0.5
            
            # Update evidence for hypothesis
            hypothesis_id = result.experiment_id.split('_')[1] if '_' in result.experiment_id else "unknown"
            
            if hypothesis_id not in evidence:
                evidence[hypothesis_id] = 0.5  # Prior
            
            # Bayesian update: P(H|E) = P(E|H) * P(H) / P(E)
            likelihood = quality_weight * power_weight
            prior = evidence[hypothesis_id]
            
            # Simplified update (proper Bayesian would normalize)
            posterior = prior + (likelihood - 0.5) * 0.1
            evidence[hypothesis_id] = max(0.0, min(1.0, posterior))
        
        return evidence
    
    def _should_stop(
        self,
        evidence: Dict[str, float],
        min_confidence: float,
        hypothesis: Hypothesis
    ) -> bool:
        """Check if stopping criteria are met"""
        # Check confidence threshold
        if hypothesis.confidence >= min_confidence:
            return True
        
        # Check evidence accumulation
        if evidence:
            max_evidence = max(evidence.values())
            if max_evidence >= min_confidence:
                return True
        
        # Check if we have enough experiments
        if len(self.experiment_history) >= 20:  # Arbitrary limit
            return True
        
        return False
    
    def _generate_report(
        self,
        final_hypothesis: Hypothesis,
        evidence: Dict[str, float],
        iterations: int,
        experiments: List[ExperimentPlan],
        results: List[ExecutionResult],
        critiques: List[CriticReport]
    ) -> ResearchReport:
        """Generate final research report"""
        
        # Calculate final confidence
        final_confidence = final_hypothesis.confidence
        if evidence:
            final_confidence = max(final_confidence, max(evidence.values()))
        
        # Generate conclusions
        conclusions = []
        if final_confidence > 0.8:
            conclusions.append(f"Strong evidence supports the hypothesis with {final_confidence:.1%} confidence")
        elif final_confidence > 0.6:
            conclusions.append(f"Moderate evidence supports the hypothesis with {final_confidence:.1%} confidence")
        else:
            conclusions.append(f"Weak evidence for the hypothesis with {final_confidence:.1%} confidence")
        
        # Add conclusions based on experiments
        successful_experiments = sum(1 for r in results if r.success)
        conclusions.append(f"Completed {successful_experiments}/{len(experiments)} successful experiments")
        
        # Generate recommendations
        recommendations = []
        if final_confidence < 0.8:
            recommendations.append("Increase sample size for more reliable results")
            recommendations.append("Consider additional experimental approaches")
        
        if any(c.suggests_refinement for c in critiques):
            recommendations.append("Refine hypothesis based on experimental feedback")
        
        recommendations.append("Conduct follow-up studies to validate findings")
        
        return ResearchReport(
            hypothesis_id=final_hypothesis.id,
            iterations_completed=iterations,
            final_confidence=final_confidence,
            evidence_summary=evidence,
            experiments=experiments,
            results=results,
            critiques=critiques,
            conclusions=conclusions,
            recommendations=recommendations
        )
    
    async def explore_hypothesis(self, request: HypothesisRequest) -> ResearchReport:
        """
        Explore a hypothesis using the scientific agent system.
        
        Args:
            request: Hypothesis exploration request
            
        Returns:
            Research report
        """
        # Create hypothesis from request
        hypothesis = Hypothesis(
            id=f"hyp_{datetime.now().timestamp()}",
            statement=request.statement,
            type="correlational",  # Default type
            domains=request.domains,
            novelty_level="moderate",  # Default
            feasibility_level="medium",  # Default
            confidence=0.5
        )
        
        # Run research cycle
        return await self.run_research_cycle(
            hypothesis,
            max_iterations=request.max_iterations,
            min_confidence=request.min_confidence
        )
    
    def get_agent_status(self) -> Dict[str, Any]:
        """Get current status of the scientific agent system"""
        return {
            "active_hypotheses": len(self.active_hypotheses),
            "total_experiments": len(self.experiment_history),
            "total_results": len(self.results_history),
            "available_executors": list(self.executors.keys()),
            "planner_status": "operational",
            "memory_status": "operational",
            "rag_status": "operational",
            "critic_status": "operational",
            "logger_status": "operational",
            "config": self.config.dict() if hasattr(self.config, 'dict') else {}
        }
    
    async def get_experiment_details(self, experiment_id: str) -> Optional[Dict[str, Any]]:
        """Get details of a specific experiment"""
        # Find experiment in history
        experiment = next((e for e in self.experiment_history if e.id == experiment_id), None)
        if not experiment:
            return None
        
        # Find corresponding result
        result = next((r for r in self.results_history if r.experiment_id == experiment_id), None)
        
        # Get from logger if available
        if self.config.enable_logging:
            log_data = await self.logger.get_experiment_log(experiment_id)
        else:
            log_data = None
        
        return {
            "experiment": experiment.dict() if hasattr(experiment, 'dict') else experiment.__dict__,
            "result": result.dict() if hasattr(result, 'dict') else result.__dict__ if result else None,
            "log_data": log_data
        }
    
    async def reproduce_experiment(
        self,
        experiment_id: str,
        variations: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """Attempt to reproduce a past experiment"""
        if not self.config.enable_logging:
            return {"error": "Logging not enabled, cannot reproduce experiment"}
        
        return await self.logger.reproduce_experiment(experiment_id, variations)
