"""
Meta-Discovery Plugin - Data Models
Pydantic models for cross-domain hypothesis generation and discovery
"""

from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any, Union
from enum import Enum
from datetime import datetime

class HypothesisType(str, Enum):
    """Types of hypotheses that can be generated"""
    CROSS_DOMAIN = "cross_domain"
    MECHANISTIC = "mechanistic"
    CORRELATIONAL = "correlational"
    CAUSAL = "causal"
    INTERVENTION = "intervention"
    PREDICTIVE = "predictive"
    EXPLANATORY = "explanatory"

class Domain(str, Enum):
    """Scientific domains available for cross-domain connections"""
    BIOMATERIALS = "biomaterials"
    CHEMISTRY = "chemistry"
    PHYSICS = "physics"
    PSYCHIATRY = "psychiatry"
    INTERNAL_MEDICINE = "internal_medicine"
    PHILOSOPHY = "philosophy"
    COMPLEX_SYSTEMS = "complex_systems"
    HELIOBIOLOGY = "heliobiology"
    HUGGINGFACE = "huggingface"
    Q1_SCHOLAR = "q1_scholar"

class NoveltyLevel(str, Enum):
    """Levels of hypothesis novelty"""
    INCREMENTAL = "incremental"
    MODERATE = "moderate"
    HIGH = "high"
    REVOLUTIONARY = "revolutionary"

class FeasibilityLevel(str, Enum):
    """Levels of experimental feasibility"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    IMMEDIATE = "immediate"

class Hypothesis(BaseModel):
    """A scientific hypothesis with cross-domain connections"""
    hypothesis_id: str = Field(..., description="Unique hypothesis identifier")
    title: str = Field(..., description="Hypothesis title")
    description: str = Field(..., description="Detailed hypothesis description")
    domains: List[Domain] = Field(..., description="Scientific domains involved")
    hypothesis_type: HypothesisType = Field(..., description="Type of hypothesis")
    novelty_level: NoveltyLevel = Field(..., description="Novelty assessment")
    feasibility_level: FeasibilityLevel = Field(..., description="Feasibility assessment")
    confidence_score: float = Field(..., ge=0.0, le=1.0, description="Confidence in hypothesis")
    evidence_strength: float = Field(..., ge=0.0, le=1.0, description="Strength of supporting evidence")
    cross_domain_connections: List[Dict[str, Any]] = Field(default_factory=list, description="Cross-domain connections")
    testable_predictions: List[str] = Field(default_factory=list, description="Testable predictions")
    experimental_design: Optional[Dict[str, Any]] = Field(None, description="Proposed experimental design")
    literature_support: List[Dict[str, Any]] = Field(default_factory=list, description="Supporting literature")
    created_at: datetime = Field(default_factory=datetime.now, description="Creation timestamp")
    updated_at: datetime = Field(default_factory=datetime.now, description="Last update timestamp")

class HypothesisGenerationRequest(BaseModel):
    """Request for generating new hypotheses"""
    domains: List[Domain] = Field(..., min_length=2, description="Domains to connect")
    hypothesis_type: Optional[HypothesisType] = Field(None, description="Preferred hypothesis type")
    novelty_preference: Optional[NoveltyLevel] = Field(None, description="Preferred novelty level")
    max_hypotheses: int = Field(5, ge=1, le=20, description="Maximum number of hypotheses to generate")
    include_literature: bool = Field(True, description="Include literature search")
    include_experimental_design: bool = Field(True, description="Include experimental design suggestions")

class HypothesisGenerationResponse(BaseModel):
    """Response containing generated hypotheses"""
    request_id: str = Field(..., description="Request identifier")
    hypotheses: List[Hypothesis] = Field(..., description="Generated hypotheses")
    generation_metadata: Dict[str, Any] = Field(..., description="Metadata about generation process")
    cross_domain_insights: List[str] = Field(default_factory=list, description="Key cross-domain insights")
    total_generation_time: float = Field(..., description="Total generation time in seconds")

class HypothesisRankingRequest(BaseModel):
    """Request for ranking hypotheses"""
    hypotheses: List[Hypothesis] = Field(..., min_length=1, description="Hypotheses to rank")
    ranking_criteria: List[str] = Field(
        default=["novelty", "feasibility", "impact", "evidence_strength"],
        description="Criteria for ranking"
    )
    weights: Optional[Dict[str, float]] = Field(None, description="Weights for ranking criteria")

class HypothesisRankingResponse(BaseModel):
    """Response containing ranked hypotheses"""
    ranked_hypotheses: List[Hypothesis] = Field(..., description="Hypotheses ranked by criteria")
    ranking_scores: Dict[str, Dict[str, float]] = Field(..., description="Detailed ranking scores")
    ranking_explanation: str = Field(..., description="Explanation of ranking methodology")

class CrossDomainConnection(BaseModel):
    """A connection between two scientific domains"""
    connection_id: str = Field(..., description="Unique connection identifier")
    domain_a: Domain = Field(..., description="First domain")
    domain_b: Domain = Field(..., description="Second domain")
    connection_type: str = Field(..., description="Type of connection")
    connection_strength: float = Field(..., ge=0.0, le=1.0, description="Strength of connection")
    description: str = Field(..., description="Description of the connection")
    evidence: List[Dict[str, Any]] = Field(default_factory=list, description="Supporting evidence")
    potential_hypotheses: List[str] = Field(default_factory=list, description="Potential hypotheses from this connection")

class ConnectionDiscoveryRequest(BaseModel):
    """Request for discovering cross-domain connections"""
    target_domains: List[Domain] = Field(..., min_length=2, description="Domains to analyze")
    connection_types: Optional[List[str]] = Field(None, description="Types of connections to look for")
    min_connection_strength: float = Field(0.3, ge=0.0, le=1.0, description="Minimum connection strength")
    max_connections: int = Field(10, ge=1, le=50, description="Maximum number of connections to return")

class ConnectionDiscoveryResponse(BaseModel):
    """Response containing discovered connections"""
    connections: List[CrossDomainConnection] = Field(..., description="Discovered connections")
    connection_network: Dict[str, Any] = Field(..., description="Network representation of connections")
    insights: List[str] = Field(default_factory=list, description="Key insights from connection analysis")

class ExperimentDesign(BaseModel):
    """Design for validating a hypothesis"""
    experiment_id: str = Field(..., description="Unique experiment identifier")
    hypothesis_id: str = Field(..., description="Associated hypothesis ID")
    experiment_type: str = Field(..., description="Type of experiment")
    methodology: str = Field(..., description="Experimental methodology")
    variables: Dict[str, Any] = Field(..., description="Experimental variables")
    controls: List[str] = Field(default_factory=list, description="Control conditions")
    expected_outcomes: List[str] = Field(default_factory=list, description="Expected outcomes")
    feasibility_assessment: Dict[str, Any] = Field(..., description="Feasibility assessment")
    resource_requirements: Dict[str, Any] = Field(..., description="Resource requirements")
    timeline: Dict[str, Any] = Field(..., description="Proposed timeline")
    ethical_considerations: List[str] = Field(default_factory=list, description="Ethical considerations")

class ExperimentDesignRequest(BaseModel):
    """Request for designing experiments"""
    hypothesis: Hypothesis = Field(..., description="Hypothesis to design experiment for")
    experiment_types: Optional[List[str]] = Field(None, description="Preferred experiment types")
    resource_constraints: Optional[Dict[str, Any]] = Field(None, description="Resource constraints")
    timeline_constraints: Optional[Dict[str, Any]] = Field(None, description="Timeline constraints")

class ExperimentDesignResponse(BaseModel):
    """Response containing experiment designs"""
    designs: List[ExperimentDesign] = Field(..., description="Proposed experiment designs")
    design_ranking: List[str] = Field(..., description="Designs ranked by feasibility")
    recommendations: List[str] = Field(default_factory=list, description="Design recommendations")

class LiteratureSynthesis(BaseModel):
    """Synthesis of literature across domains"""
    synthesis_id: str = Field(..., description="Unique synthesis identifier")
    domains: List[Domain] = Field(..., description="Domains covered")
    key_findings: List[str] = Field(..., description="Key findings from literature")
    knowledge_gaps: List[str] = Field(default_factory=list, description="Identified knowledge gaps")
    cross_domain_patterns: List[str] = Field(default_factory=list, description="Cross-domain patterns")
    emerging_themes: List[str] = Field(default_factory=list, description="Emerging themes")
    citations: List[Dict[str, Any]] = Field(default_factory=list, description="Literature citations")
    synthesis_quality: float = Field(..., ge=0.0, le=1.0, description="Quality of synthesis")

class LiteratureSynthesisRequest(BaseModel):
    """Request for literature synthesis"""
    domains: List[Domain] = Field(..., min_length=2, description="Domains to synthesize")
    keywords: Optional[List[str]] = Field(None, description="Keywords to focus on")
    time_range: Optional[Dict[str, str]] = Field(None, description="Time range for literature")
    max_papers: int = Field(100, ge=10, le=1000, description="Maximum papers to analyze")

class LiteratureSynthesisResponse(BaseModel):
    """Response containing literature synthesis"""
    synthesis: LiteratureSynthesis = Field(..., description="Literature synthesis")
    synthesis_metadata: Dict[str, Any] = Field(..., description="Synthesis metadata")
    recommendations: List[str] = Field(default_factory=list, description="Research recommendations")

class NoveltyAssessment(BaseModel):
    """Assessment of hypothesis novelty"""
    hypothesis_id: str = Field(..., description="Hypothesis identifier")
    novelty_score: float = Field(..., ge=0.0, le=1.0, description="Novelty score")
    novelty_level: NoveltyLevel = Field(..., description="Novelty level")
    novelty_factors: List[str] = Field(..., description="Factors contributing to novelty")
    comparison_with_existing: List[Dict[str, Any]] = Field(default_factory=list, description="Comparison with existing work")
    uniqueness_indicators: List[str] = Field(default_factory=list, description="Uniqueness indicators")

class FeasibilityAssessment(BaseModel):
    """Assessment of experimental feasibility"""
    hypothesis_id: str = Field(..., description="Hypothesis identifier")
    feasibility_score: float = Field(..., ge=0.0, le=1.0, description="Feasibility score")
    feasibility_level: FeasibilityLevel = Field(..., description="Feasibility level")
    feasibility_factors: List[str] = Field(..., description="Factors affecting feasibility")
    resource_requirements: Dict[str, Any] = Field(..., description="Resource requirements")
    technical_challenges: List[str] = Field(default_factory=list, description="Technical challenges")
    timeline_estimate: Dict[str, Any] = Field(..., description="Timeline estimate")

class PluginConnection(BaseModel):
    """Connection to a specific plugin"""
    plugin_name: str = Field(..., description="Plugin name")
    plugin_domain: Domain = Field(..., description="Plugin domain")
    connection_status: str = Field(..., description="Connection status")
    available_endpoints: List[str] = Field(default_factory=list, description="Available endpoints")
    last_health_check: Optional[datetime] = Field(None, description="Last health check")
    capabilities: List[str] = Field(default_factory=list, description="Plugin capabilities")

class MetaDiscoveryStatus(BaseModel):
    """Status of the Meta-Discovery system"""
    system_status: str = Field(..., description="Overall system status")
    connected_plugins: List[PluginConnection] = Field(..., description="Connected plugins")
    total_hypotheses_generated: int = Field(0, description="Total hypotheses generated")
    active_experiments: int = Field(0, description="Active experiments")
    cross_domain_connections: int = Field(0, description="Cross-domain connections discovered")
    last_activity: Optional[datetime] = Field(None, description="Last activity timestamp")

class DiscoveryInsight(BaseModel):
    """Insight from cross-domain discovery"""
    insight_id: str = Field(..., description="Unique insight identifier")
    insight_type: str = Field(..., description="Type of insight")
    description: str = Field(..., description="Insight description")
    domains_involved: List[Domain] = Field(..., description="Domains involved")
    confidence: float = Field(..., ge=0.0, le=1.0, description="Confidence in insight")
    supporting_evidence: List[Dict[str, Any]] = Field(default_factory=list, description="Supporting evidence")
    potential_impact: str = Field(..., description="Potential impact")
    created_at: datetime = Field(default_factory=datetime.now, description="Creation timestamp")

class DiscoveryInsightsResponse(BaseModel):
    """Response containing discovery insights"""
    insights: List[DiscoveryInsight] = Field(..., description="Discovery insights")
    insight_categories: Dict[str, int] = Field(..., description="Insight categories and counts")
    top_insights: List[DiscoveryInsight] = Field(..., description="Top insights by confidence")
    recommendations: List[str] = Field(default_factory=list, description="Research recommendations")
