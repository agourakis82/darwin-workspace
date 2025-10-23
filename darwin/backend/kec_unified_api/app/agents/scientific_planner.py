"""
Scientific PUCT Planner
Extends existing PUCT algorithm for scientific hypothesis exploration
"""

import asyncio
import logging
from typing import Dict, List, Optional, Any, Tuple
from datetime import datetime, timezone

from ..services.puct_algorithm import PUCTAlgorithm, PUCTConfig
from ..services.tree_search_engine import TreeSearchEngine
from ..models.tree_search_models import SearchAlgorithm
from .models import (
    Hypothesis, ExperimentPlan, ExperimentConstraints, 
    HypothesisType, ExperimentType, NoveltyLevel, FeasibilityLevel
)

logger = logging.getLogger(__name__)


class ScientificPUCTPlanner:
    """
    PUCT planner for scientific hypothesis exploration.
    
    Extends the existing PUCT infrastructure to plan scientific experiments
    by balancing exploration vs exploitation of hypothesis space.
    """
    
    def __init__(self, base_puct: Optional[PUCTAlgorithm] = None):
        """
        Initialize the scientific PUCT planner.
        
        Args:
            base_puct: Existing PUCT algorithm instance (optional)
        """
        self.hypothesis_tree: Dict[str, Hypothesis] = {}
        self.experiment_history: Dict[str, List[ExperimentPlan]] = {}
        self.evidence_accumulation: Dict[str, Dict[str, float]] = {}
        self.exploration_budget = 1000  # iterations
        
        # Initialize PUCT if not provided
        if base_puct is None:
            self.puct = self._create_puct_algorithm()
        else:
            self.puct = base_puct
            
        logger.info("🧠 Scientific PUCT Planner initialized")
    
    def _create_puct_algorithm(self) -> PUCTAlgorithm:
        """Create PUCT algorithm with scientific-specific configuration"""
        from ..services.puct_algorithm import PUCTConfig
        
        config = PUCTConfig(
            c_puct=1.0,  # Exploration vs exploitation balance
            temperature=1.0,  # Temperature for selection
            max_depth=50,  # Maximum search depth
            use_virtual_loss=True,  # Enable parallel search
            backup_operator="average"  # Average backup for scientific evidence
        )
        
        # Create a simple state evaluator for scientific contexts
        from ..services.puct_algorithm import StateEvaluator
        
        class ScientificStateEvaluator(StateEvaluator):
            """State evaluator for scientific hypothesis states"""
            
            async def evaluate(self, state: str) -> float:
                """
                Evaluate a scientific hypothesis state.
                
                Args:
                    state: Hypothesis ID or state representation
                    
                Returns:
                    Evaluation score (0.0 to 1.0)
                """
                # Extract hypothesis ID from state
                if isinstance(state, dict):
                    hypothesis_id = state.get("hypothesis_id", "")
                else:
                    hypothesis_id = str(state)
                
                # Get hypothesis from tree
                hypothesis = self.hypothesis_tree.get(hypothesis_id)
                if not hypothesis:
                    return 0.5  # Neutral score for unknown states
                
                # Calculate score based on:
                # 1. Current confidence
                # 2. Novelty level
                # 3. Feasibility
                # 4. Evidence accumulation
                
                confidence_score = hypothesis.confidence
                
                # Novelty bonus (higher novelty = higher exploration value)
                novelty_bonus = {
                    NoveltyLevel.INCREMENTAL: 0.1,
                    NoveltyLevel.MODERATE: 0.3,
                    NoveltyLevel.HIGH: 0.6,
                    NoveltyLevel.REVOLUTIONARY: 1.0
                }.get(hypothesis.novelty_level, 0.1)
                
                # Feasibility penalty (lower feasibility = lower score)
                feasibility_penalty = {
                    FeasibilityLevel.LOW: -0.3,
                    FeasibilityLevel.MEDIUM: -0.1,
                    FeasibilityLevel.HIGH: 0.0,
                    FeasibilityLevel.IMMEDIATE: 0.1
                }.get(hypothesis.feasibility_level, 0.0)
                
                # Evidence accumulation bonus
                evidence_bonus = min(0.2, len(hypothesis.evidence) * 0.05)
                
                # Combine scores
                total_score = (
                    confidence_score * 0.4 +
                    novelty_bonus * 0.3 +
                    feasibility_penalty * 0.2 +
                    evidence_bonus * 0.1
                )
                
                return max(0.0, min(1.0, total_score))
        
        evaluator = ScientificStateEvaluator()
        return PUCTAlgorithm(evaluator, config, SearchAlgorithm.PUCT)
    
    async def plan_next_experiment(
        self,
        current_hypotheses: List[Hypothesis],
        evidence_accumulated: Dict[str, float],
        constraints: ExperimentConstraints
    ) -> ExperimentPlan:
        """
        Plan the next experiment using PUCT algorithm.
        
        Balances:
        - Exploitation: hypotheses with high prior evidence
        - Exploration: hypotheses with high uncertainty/novelty
        
        Args:
            current_hypotheses: List of current hypotheses
            evidence_accumulated: Accumulated evidence for each hypothesis
            constraints: Experiment constraints
            
        Returns:
            ExperimentPlan for the next experiment
        """
        logger.info(f"🔬 Planning next experiment for {len(current_hypotheses)} hypotheses")
        
        # Update hypothesis tree with current hypotheses
        for hyp in current_hypotheses:
            self.hypothesis_tree[hyp.id] = hyp
            self.evidence_accumulation[hyp.id] = evidence_accumulated.get(hyp.id, {})
        
        # Generate possible experiment actions
        possible_experiments = await self._generate_experiment_actions(
            current_hypotheses, constraints
        )
        
        # Use PUCT to select best experiment
        best_experiment = await self._select_experiment_with_puct(
            current_hypotheses, possible_experiments
        )
        
        # Store experiment in history
        for hyp in current_hypotheses:
            if hyp.id not in self.experiment_history:
                self.experiment_history[hyp.id] = []
            self.experiment_history[hyp.id].append(best_experiment)
        
        logger.info(f"✅ Selected experiment: {best_experiment.experiment_type} for hypothesis {best_experiment.hypothesis_id}")
        return best_experiment
    
    async def _generate_experiment_actions(
        self,
        hypotheses: List[Hypothesis],
        constraints: ExperimentConstraints
    ) -> List[ExperimentPlan]:
        """
        Generate possible experiment actions for given hypotheses.
        
        Args:
            hypotheses: List of hypotheses to generate experiments for
            constraints: Experiment constraints
            
        Returns:
            List of possible experiment plans
        """
        experiments = []
        
        for hypothesis in hypotheses:
            # Generate experiments based on hypothesis type and domains
            if hypothesis.type == HypothesisType.CORRELATIONAL:
                experiments.extend(await self._generate_correlation_experiments(hypothesis, constraints))
            elif hypothesis.type == HypothesisType.CAUSAL:
                experiments.extend(await self._generate_causal_experiments(hypothesis, constraints))
            elif hypothesis.type == HypothesisType.MECHANISTIC:
                experiments.extend(await self._generate_mechanistic_experiments(hypothesis, constraints))
            elif hypothesis.type == HypothesisType.CROSS_DOMAIN:
                experiments.extend(await self._generate_cross_domain_experiments(hypothesis, constraints))
            else:
                # Default experiments
                experiments.extend(await self._generate_default_experiments(hypothesis, constraints))
        
        return experiments
    
    async def _generate_correlation_experiments(
        self, hypothesis: Hypothesis, constraints: ExperimentConstraints
    ) -> List[ExperimentPlan]:
        """Generate correlation analysis experiments"""
        experiments = []
        
        # Statistical correlation analysis
        experiments.append(ExperimentPlan(
            id=f"corr_{hypothesis.id}_{datetime.now().timestamp()}",
            hypothesis_id=hypothesis.id,
            experiment_type=ExperimentType.STATISTICAL_TEST,
            executor_type="statistical_analyzer",
            task={
                "type": "correlation_analysis",
                "method": "pearson",
                "domains": hypothesis.domains
            },
            parameters={
                "sample_size": min(constraints.max_sample_size, 1000),
                "significance_level": 0.05,
                "correction": "bonferroni"
            },
            expected_duration=0.5,
            expected_cost=10.0,
            success_criteria={
                "min_correlation": 0.3,
                "max_p_value": 0.05
            }
        ))
        
        return experiments
    
    async def _generate_causal_experiments(
        self, hypothesis: Hypothesis, constraints: ExperimentConstraints
    ) -> List[ExperimentPlan]:
        """Generate causal inference experiments"""
        experiments = []
        
        # Causal discovery using causal inference methods
        experiments.append(ExperimentPlan(
            id=f"causal_{hypothesis.id}_{datetime.now().timestamp()}",
            hypothesis_id=hypothesis.id,
            experiment_type=ExperimentType.STATISTICAL_TEST,
            executor_type="statistical_analyzer",
            task={
                "type": "causal_inference",
                "method": "instrumental_variables",
                "domains": hypothesis.domains
            },
            parameters={
                "sample_size": min(constraints.max_sample_size, 2000),
                "confidence_level": 0.95,
                "bootstrap_samples": 1000
            },
            expected_duration=1.0,
            expected_cost=25.0,
            success_criteria={
                "min_effect_size": 0.2,
                "max_confidence_interval_width": 0.5
            }
        ))
        
        return experiments
    
    async def _generate_mechanistic_experiments(
        self, hypothesis: Hypothesis, constraints: ExperimentConstraints
    ) -> List[ExperimentPlan]:
        """Generate mechanistic modeling experiments"""
        experiments = []
        
        # Mechanistic model simulation
        experiments.append(ExperimentPlan(
            id=f"mech_{hypothesis.id}_{datetime.now().timestamp()}",
            hypothesis_id=hypothesis.id,
            experiment_type=ExperimentType.SIMULATION,
            executor_type="simulation_executor",
            task={
                "type": "mechanistic_modeling",
                "model_type": "differential_equations",
                "domains": hypothesis.domains
            },
            parameters={
                "simulation_time": 100.0,
                "time_step": 0.01,
                "initial_conditions": "default"
            },
            expected_duration=2.0,
            expected_cost=50.0,
            success_criteria={
                "convergence_tolerance": 1e-6,
                "stability_check": True
            }
        ))
        
        return experiments
    
    async def _generate_cross_domain_experiments(
        self, hypothesis: Hypothesis, constraints: ExperimentConstraints
    ) -> List[ExperimentPlan]:
        """Generate cross-domain integration experiments"""
        experiments = []
        
        # Cross-domain data integration
        experiments.append(ExperimentPlan(
            id=f"cross_{hypothesis.id}_{datetime.now().timestamp()}",
            hypothesis_id=hypothesis.id,
            experiment_type=ExperimentType.DATA_ANALYSIS,
            executor_type="data_collector",
            task={
                "type": "cross_domain_integration",
                "domains": hypothesis.domains,
                "integration_method": "multi_modal"
            },
            parameters={
                "data_sources": hypothesis.domains,
                "alignment_method": "canonical_correlation",
                "fusion_strategy": "late_fusion"
            },
            expected_duration=3.0,
            expected_cost=75.0,
            success_criteria={
                "min_cross_domain_correlation": 0.4,
                "integration_quality_score": 0.7
            }
        ))
        
        return experiments
    
    async def _generate_default_experiments(
        self, hypothesis: Hypothesis, constraints: ExperimentConstraints
    ) -> List[ExperimentPlan]:
        """Generate default experiments for any hypothesis type"""
        experiments = []
        
        # Literature review experiment
        experiments.append(ExperimentPlan(
            id=f"lit_{hypothesis.id}_{datetime.now().timestamp()}",
            hypothesis_id=hypothesis.id,
            experiment_type=ExperimentType.LITERATURE_REVIEW,
            executor_type="data_collector",
            task={
                "type": "literature_synthesis",
                "domains": hypothesis.domains,
                "search_strategy": "systematic"
            },
            parameters={
                "databases": ["pubmed", "arxiv", "scopus"],
                "max_papers": 100,
                "time_range": "last_5_years"
            },
            expected_duration=1.0,
            expected_cost=5.0,
            success_criteria={
                "min_papers_found": 10,
                "relevance_score": 0.6
            }
        ))
        
        return experiments
    
    async def _select_experiment_with_puct(
        self,
        hypotheses: List[Hypothesis],
        experiments: List[ExperimentPlan]
    ) -> ExperimentPlan:
        """
        Use PUCT algorithm to select the best experiment.
        
        Args:
            hypotheses: Current hypotheses
            experiments: Possible experiments
            
        Returns:
            Selected experiment plan
        """
        if not experiments:
            raise ValueError("No experiments available for selection")
        
        # For now, use a simple heuristic selection
        # TODO: Implement full PUCT integration with experiment states
        
        # Score experiments based on:
        # 1. Hypothesis confidence
        # 2. Experiment feasibility
        # 3. Expected information gain
        # 4. Resource constraints
        
        best_experiment = None
        best_score = -1.0
        
        for experiment in experiments:
            hypothesis = next((h for h in hypotheses if h.id == experiment.hypothesis_id), None)
            if not hypothesis:
                continue
            
            # Calculate experiment score
            confidence_score = hypothesis.confidence * 0.3
            feasibility_score = self._get_feasibility_score(experiment) * 0.3
            novelty_score = self._get_novelty_score(hypothesis) * 0.2
            cost_efficiency = (1.0 / max(experiment.expected_cost, 1.0)) * 0.2
            
            total_score = confidence_score + feasibility_score + novelty_score + cost_efficiency
            
            if total_score > best_score:
                best_score = total_score
                best_experiment = experiment
        
        return best_experiment or experiments[0]
    
    def _get_feasibility_score(self, experiment: ExperimentPlan) -> float:
        """Calculate feasibility score for an experiment"""
        # Simple heuristic based on expected duration and cost
        duration_score = max(0.0, 1.0 - experiment.expected_duration / 10.0)
        cost_score = max(0.0, 1.0 - experiment.expected_cost / 100.0)
        return (duration_score + cost_score) / 2.0
    
    def _get_novelty_score(self, hypothesis: Hypothesis) -> float:
        """Calculate novelty score for a hypothesis"""
        novelty_scores = {
            NoveltyLevel.INCREMENTAL: 0.2,
            NoveltyLevel.MODERATE: 0.5,
            NoveltyLevel.HIGH: 0.8,
            NoveltyLevel.REVOLUTIONARY: 1.0
        }
        return novelty_scores.get(hypothesis.novelty_level, 0.5)
    
    def get_hypothesis_tree(self) -> Dict[str, Hypothesis]:
        """Get the current hypothesis tree"""
        return self.hypothesis_tree.copy()
    
    def get_experiment_history(self, hypothesis_id: str) -> List[ExperimentPlan]:
        """Get experiment history for a hypothesis"""
        return self.experiment_history.get(hypothesis_id, [])
    
    def update_hypothesis_confidence(
        self, 
        hypothesis_id: str, 
        new_confidence: float,
        evidence: Dict[str, float]
    ):
        """Update hypothesis confidence based on new evidence"""
        if hypothesis_id in self.hypothesis_tree:
            hypothesis = self.hypothesis_tree[hypothesis_id]
            hypothesis.confidence = new_confidence
            hypothesis.evidence.update(evidence)
            hypothesis.updated_at = datetime.now(timezone.utc)
            
            # Update evidence accumulation
            if hypothesis_id not in self.evidence_accumulation:
                self.evidence_accumulation[hypothesis_id] = {}
            self.evidence_accumulation[hypothesis_id].update(evidence)
            
            logger.info(f"📊 Updated hypothesis {hypothesis_id} confidence to {new_confidence:.3f}")
    
    async def refine_hypothesis(
        self, 
        hypothesis: Hypothesis, 
        critique_suggestions: List[str]
    ) -> Hypothesis:
        """
        Refine a hypothesis based on critique suggestions.
        
        Args:
            hypothesis: Original hypothesis
            critique_suggestions: Suggestions from scientific critic
            
        Returns:
            Refined hypothesis
        """
        # Create refined version
        refined = hypothesis.copy()
        refined.version = f"{float(hypothesis.version) + 0.1:.1f}"
        refined.id = f"{hypothesis.id}_v{refined.version}"
        refined.updated_at = datetime.now(timezone.utc)
        
        # Apply refinements based on suggestions
        for suggestion in critique_suggestions:
            if "increase sample size" in suggestion.lower():
                # Adjust feasibility based on sample size requirements
                if refined.feasibility_level == FeasibilityLevel.IMMEDIATE:
                    refined.feasibility_level = FeasibilityLevel.HIGH
                elif refined.feasibility_level == FeasibilityLevel.HIGH:
                    refined.feasibility_level = FeasibilityLevel.MEDIUM
            
            elif "add control" in suggestion.lower():
                # Add control group considerations
                refined.statement += " (with appropriate control groups)"
            
            elif "cross-validation" in suggestion.lower():
                # Add cross-validation requirements
                refined.statement += " (with cross-validation)"
        
        # Store refined hypothesis
        self.hypothesis_tree[refined.id] = refined
        
        logger.info(f"🔄 Refined hypothesis {hypothesis.id} -> {refined.id}")
        return refined
