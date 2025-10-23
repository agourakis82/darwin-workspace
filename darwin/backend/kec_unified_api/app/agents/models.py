"""
Scientific Agents - Data Models
Pydantic models for hypothesis, experiments, and research cycles
"""

from typing import Dict, List, Optional, Any, Union
from pydantic import BaseModel, Field
from datetime import datetime, timezone
from enum import Enum


class HypothesisType(str, Enum):
    """Types of scientific hypotheses"""
    CROSS_DOMAIN = "cross_domain"
    MECHANISTIC = "mechanistic"
    CORRELATIONAL = "correlational"
    CAUSAL = "causal"
    INTERVENTION = "intervention"
    PREDICTIVE = "predictive"
    EXPLANATORY = "explanatory"


class ExperimentType(str, Enum):
    """Types of experiments"""
    SIMULATION = "simulation"
    DATA_ANALYSIS = "data_analysis"
    LITERATURE_REVIEW = "literature_review"
    STATISTICAL_TEST = "statistical_test"
    MACHINE_LEARNING = "machine_learning"
    PHYSICAL_EXPERIMENT = "physical_experiment"


class NoveltyLevel(str, Enum):
    """Novelty levels for hypotheses"""
    INCREMENTAL = "incremental"
    MODERATE = "moderate"
    HIGH = "high"
    REVOLUTIONARY = "revolutionary"


class FeasibilityLevel(str, Enum):
    """Feasibility levels for experiments"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    IMMEDIATE = "immediate"


class Hypothesis(BaseModel):
    """Scientific hypothesis model"""
    id: str = Field(..., description="Unique hypothesis ID")
    version: str = Field("1.0", description="Hypothesis version")
    statement: str = Field(..., description="Hypothesis statement")
    type: HypothesisType = Field(..., description="Type of hypothesis")
    domains: List[str] = Field(..., description="Scientific domains involved")
    novelty_level: NoveltyLevel = Field(..., description="Novelty assessment")
    feasibility_level: FeasibilityLevel = Field(..., description="Feasibility assessment")
    confidence: float = Field(0.5, ge=0.0, le=1.0, description="Current confidence level")
    evidence: Dict[str, float] = Field(default_factory=dict, description="Evidence accumulation")
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class ExperimentConstraints(BaseModel):
    """Constraints for experiment planning"""
    max_duration_hours: float = Field(1.0, description="Maximum experiment duration")
    max_computational_cost: float = Field(100.0, description="Maximum computational cost")
    required_domains: List[str] = Field(default_factory=list, description="Required domains")
    excluded_methods: List[str] = Field(default_factory=list, description="Excluded methods")
    min_sample_size: int = Field(10, description="Minimum sample size")
    max_sample_size: int = Field(10000, description="Maximum sample size")


class ExperimentPlan(BaseModel):
    """Plan for a scientific experiment"""
    id: str = Field(..., description="Unique experiment ID")
    hypothesis_id: str = Field(..., description="Related hypothesis ID")
    experiment_type: ExperimentType = Field(..., description="Type of experiment")
    executor_type: str = Field(..., description="Executor to use")
    task: Dict[str, Any] = Field(..., description="Task definition")
    parameters: Dict[str, Any] = Field(..., description="Experiment parameters")
    expected_duration: float = Field(..., description="Expected duration in hours")
    expected_cost: float = Field(..., description="Expected computational cost")
    success_criteria: Dict[str, Any] = Field(..., description="Success criteria")
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class ExecutionResult(BaseModel):
    """Result of experiment execution"""
    experiment_id: str = Field(..., description="Experiment ID")
    success: bool = Field(..., description="Execution success")
    results: Dict[str, Any] = Field(..., description="Raw results")
    metrics: Dict[str, float] = Field(default_factory=dict, description="Computed metrics")
    duration_seconds: float = Field(..., description="Actual duration")
    cost: float = Field(..., description="Actual cost")
    error_message: Optional[str] = Field(None, description="Error message if failed")
    artifacts: Dict[str, str] = Field(default_factory=dict, description="Generated artifacts")
    executed_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class CriticReport(BaseModel):
    """Report from scientific critic"""
    experiment_id: str = Field(..., description="Experiment ID")
    power_analysis: Dict[str, Any] = Field(..., description="Statistical power analysis")
    biases: List[Dict[str, Any]] = Field(default_factory=list, description="Detected biases")
    reproducibility_score: float = Field(..., ge=0.0, le=1.0, description="Reproducibility score")
    novelty_score: float = Field(..., ge=0.0, le=1.0, description="Novelty score")
    quality_score: float = Field(..., ge=0.0, le=1.0, description="Overall quality score")
    suggestions: List[str] = Field(default_factory=list, description="Improvement suggestions")
    suggests_refinement: bool = Field(False, description="Whether hypothesis needs refinement")
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class ResearchReport(BaseModel):
    """Final research report"""
    hypothesis_id: str = Field(..., description="Final hypothesis ID")
    iterations_completed: int = Field(..., description="Number of iterations")
    final_confidence: float = Field(..., ge=0.0, le=1.0, description="Final confidence")
    evidence_summary: Dict[str, Any] = Field(..., description="Evidence summary")
    experiments: List[ExperimentPlan] = Field(..., description="All experiments conducted")
    results: List[ExecutionResult] = Field(..., description="All execution results")
    critiques: List[CriticReport] = Field(..., description="All critic reports")
    conclusions: List[str] = Field(..., description="Research conclusions")
    recommendations: List[str] = Field(..., description="Future research recommendations")
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class ResourceEstimate(BaseModel):
    """Resource estimate for experiment"""
    cpu_hours: float = Field(0.0, description="CPU hours required")
    memory_gb: float = Field(0.0, description="Memory in GB required")
    gpu_hours: float = Field(0.0, description="GPU hours required")
    storage_gb: float = Field(0.0, description="Storage in GB required")
    network_bandwidth_mb: float = Field(0.0, description="Network bandwidth in MB")
    estimated_cost: float = Field(0.0, description="Estimated monetary cost")


class Environment(BaseModel):
    """Environment snapshot for reproducibility"""
    python_version: str = Field(..., description="Python version")
    dependencies: Dict[str, str] = Field(..., description="Package versions")
    git_commit: str = Field(..., description="Git commit hash")
    seed: int = Field(..., description="Random seed")
    system_info: Dict[str, Any] = Field(..., description="System information")
    captured_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class HypothesisRequest(BaseModel):
    """Request to explore a hypothesis"""
    statement: str = Field(..., description="Hypothesis statement")
    domains: List[str] = Field(..., description="Scientific domains")
    max_iterations: int = Field(100, description="Maximum iterations")
    min_confidence: float = Field(0.95, description="Minimum confidence threshold")
    constraints: ExperimentConstraints = Field(default_factory=ExperimentConstraints)


class AgentConfig(BaseModel):
    """Configuration for scientific agents"""
    exploration_budget: int = Field(1000, description="PUCT exploration budget")
    max_parallel_experiments: int = Field(3, description="Maximum parallel experiments")
    memory_retention_days: int = Field(30, description="Memory retention period")
    auto_consolidation: bool = Field(True, description="Auto-consolidate memory")
    enable_critic: bool = Field(True, description="Enable scientific critic")
    enable_logging: bool = Field(True, description="Enable reproducible logging")
