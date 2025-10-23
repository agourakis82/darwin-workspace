"""
Philosophy Plugin - Pydantic Models for Philosophical Analysis
"""

from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any, Union
from datetime import datetime
from enum import Enum


class ArgumentType(str, Enum):
    """Types of philosophical arguments"""
    DEDUCTIVE = "deductive"
    INDUCTIVE = "inductive"
    ABDUCTIVE = "abductive"
    ANALOGICAL = "analogical"
    CAUSAL = "causal"
    MORAL = "moral"
    EPISTEMIC = "epistemic"
    METAPHYSICAL = "metaphysical"


class LogicalOperator(str, Enum):
    """Logical operators"""
    AND = "and"
    OR = "or"
    NOT = "not"
    IMPLIES = "implies"
    IFF = "iff"
    FORALL = "forall"
    EXISTS = "exists"


class FallacyType(str, Enum):
    """Types of logical fallacies"""
    AD_HOMINEM = "ad_hominem"
    STRAW_MAN = "straw_man"
    FALSE_DILEMMA = "false_dilemma"
    SLIPPERY_SLOPE = "slippery_slope"
    APPEAL_TO_AUTHORITY = "appeal_to_authority"
    APPEAL_TO_EMOTION = "appeal_to_emotion"
    BEGGING_THE_QUESTION = "begging_the_question"
    HASTY_GENERALIZATION = "hasty_generalization"
    POST_HOC = "post_hoc"
    RED_HERRING = "red_herring"


class EthicalFramework(str, Enum):
    """Ethical frameworks"""
    DEONTOLOGY = "deontology"
    CONSEQUENTIALISM = "consequentialism"
    VIRTUE_ETHICS = "virtue_ethics"
    CARE_ETHICS = "care_ethics"
    CONTRACTUALISM = "contractualism"
    UTILITARIANISM = "utilitarianism"
    KANTIAN = "kantian"
    ARISTOTELIAN = "aristotelian"


class PhilosophicalDomain(str, Enum):
    """Philosophical domains"""
    METAPHYSICS = "metaphysics"
    EPISTEMOLOGY = "epistemology"
    ETHICS = "ethics"
    LOGIC = "logic"
    AESTHETICS = "aesthetics"
    POLITICAL_PHILOSOPHY = "political_philosophy"
    PHILOSOPHY_OF_MIND = "philosophy_of_mind"
    PHILOSOPHY_OF_SCIENCE = "philosophy_of_science"
    PHILOSOPHY_OF_LANGUAGE = "philosophy_of_language"
    PHILOSOPHY_OF_RELIGION = "philosophy_of_religion"


class ArgumentPremise(BaseModel):
    """Individual premise in an argument"""
    premise_id: str = Field(..., description="Unique premise identifier")
    text: str = Field(..., description="Premise text")
    type: str = Field(..., description="Type of premise (factual, normative, etc.)")
    confidence: float = Field(..., ge=0.0, le=1.0, description="Confidence in premise")
    source: Optional[str] = Field(None, description="Source of premise")
    assumptions: List[str] = Field(default_factory=list, description="Underlying assumptions")


class ArgumentConclusion(BaseModel):
    """Conclusion of an argument"""
    conclusion_id: str = Field(..., description="Unique conclusion identifier")
    text: str = Field(..., description="Conclusion text")
    strength: float = Field(..., ge=0.0, le=1.0, description="Argument strength")
    type: str = Field(..., description="Type of conclusion")
    implications: List[str] = Field(default_factory=list, description="Implications of conclusion")


class LogicalStructure(BaseModel):
    """Logical structure of an argument"""
    premises: List[ArgumentPremise] = Field(..., description="Argument premises")
    conclusion: ArgumentConclusion = Field(..., description="Argument conclusion")
    logical_form: str = Field(..., description="Logical form of the argument")
    argument_type: ArgumentType = Field(..., description="Type of argument")
    validity: Optional[bool] = Field(None, description="Logical validity")
    soundness: Optional[bool] = Field(None, description="Logical soundness")
    strength: float = Field(..., ge=0.0, le=1.0, description="Overall argument strength")


class FallacyDetection(BaseModel):
    """Fallacy detection result"""
    fallacy_type: FallacyType = Field(..., description="Type of fallacy detected")
    description: str = Field(..., description="Description of the fallacy")
    location: str = Field(..., description="Location in the argument where fallacy occurs")
    severity: str = Field(..., description="Severity of the fallacy")
    explanation: str = Field(..., description="Explanation of why it's a fallacy")
    correction_suggestion: str = Field(..., description="Suggestion for correction")


class ArgumentAnalysis(BaseModel):
    """Comprehensive argument analysis"""
    argument_text: str = Field(..., description="Original argument text")
    logical_structure: LogicalStructure = Field(..., description="Logical structure analysis")
    fallacies: List[FallacyDetection] = Field(default_factory=list, description="Detected fallacies")
    strengths: List[str] = Field(default_factory=list, description="Argument strengths")
    weaknesses: List[str] = Field(default_factory=list, description="Argument weaknesses")
    philosophical_domain: PhilosophicalDomain = Field(..., description="Relevant philosophical domain")
    overall_assessment: str = Field(..., description="Overall assessment of the argument")
    improvement_suggestions: List[str] = Field(default_factory=list, description="Suggestions for improvement")


class EthicalDilemma(BaseModel):
    """Ethical dilemma representation"""
    dilemma_id: str = Field(..., description="Unique dilemma identifier")
    title: str = Field(..., description="Dilemma title")
    description: str = Field(..., description="Detailed description of the dilemma")
    stakeholders: List[str] = Field(..., description="Affected stakeholders")
    ethical_issues: List[str] = Field(..., description="Ethical issues involved")
    relevant_frameworks: List[EthicalFramework] = Field(..., description="Relevant ethical frameworks")
    complexity_level: str = Field(..., description="Complexity level of the dilemma")


class EthicalAnalysis(BaseModel):
    """Ethical analysis result"""
    dilemma: EthicalDilemma = Field(..., description="The ethical dilemma")
    framework_analyses: Dict[str, Dict[str, Any]] = Field(..., description="Analysis from each framework")
    stakeholder_impacts: Dict[str, str] = Field(..., description="Impact on each stakeholder")
    moral_principles: List[str] = Field(..., description="Relevant moral principles")
    recommendations: List[str] = Field(..., description="Ethical recommendations")
    decision_framework: str = Field(..., description="Recommended decision framework")
    ethical_justification: str = Field(..., description="Ethical justification for recommendations")


class PhilosophicalConcept(BaseModel):
    """Philosophical concept representation"""
    concept_id: str = Field(..., description="Unique concept identifier")
    name: str = Field(..., description="Concept name")
    definition: str = Field(..., description="Concept definition")
    domain: PhilosophicalDomain = Field(..., description="Philosophical domain")
    related_concepts: List[str] = Field(default_factory=list, description="Related concepts")
    key_philosophers: List[str] = Field(default_factory=list, description="Key philosophers associated with concept")
    historical_context: str = Field(..., description="Historical context")
    contemporary_relevance: str = Field(..., description="Contemporary relevance")
    examples: List[str] = Field(default_factory=list, description="Examples of the concept")


class CriticalThinkingAnalysis(BaseModel):
    """Critical thinking analysis result"""
    text: str = Field(..., description="Text being analyzed")
    clarity_score: float = Field(..., ge=0.0, le=1.0, description="Clarity of expression")
    accuracy_score: float = Field(..., ge=0.0, le=1.0, description="Accuracy of claims")
    precision_score: float = Field(..., ge=0.0, le=1.0, description="Precision of language")
    relevance_score: float = Field(..., ge=0.0, le=1.0, description="Relevance of content")
    depth_score: float = Field(..., ge=0.0, le=1.0, description="Depth of analysis")
    breadth_score: float = Field(..., ge=0.0, le=1.0, description="Breadth of perspective")
    logic_score: float = Field(..., ge=0.0, le=1.0, description="Logical consistency")
    fairness_score: float = Field(..., ge=0.0, le=1.0, description="Fairness in presentation")
    overall_score: float = Field(..., ge=0.0, le=1.0, description="Overall critical thinking score")
    strengths: List[str] = Field(default_factory=list, description="Strengths identified")
    areas_for_improvement: List[str] = Field(default_factory=list, description="Areas for improvement")


class LogicValidation(BaseModel):
    """Logic validation result"""
    logical_expression: str = Field(..., description="Logical expression to validate")
    is_valid: bool = Field(..., description="Whether the expression is logically valid")
    is_satisfiable: bool = Field(..., description="Whether the expression is satisfiable")
    is_tautology: bool = Field(..., description="Whether the expression is a tautology")
    is_contradiction: bool = Field(..., description="Whether the expression is a contradiction")
    truth_table: Optional[Dict[str, bool]] = Field(None, description="Truth table for the expression")
    counterexamples: List[Dict[str, bool]] = Field(default_factory=list, description="Counterexamples if invalid")
    explanation: str = Field(..., description="Explanation of the validation result")


class ArgumentAnalysisRequest(BaseModel):
    """Request for argument analysis"""
    argument_text: str = Field(..., min_length=10, description="Text of the argument to analyze")
    analysis_type: str = Field("comprehensive", description="Type of analysis requested")
    philosophical_domain: Optional[PhilosophicalDomain] = Field(None, description="Specific philosophical domain")
    include_fallacy_detection: bool = Field(True, description="Include fallacy detection")
    include_logical_validation: bool = Field(True, description="Include logical validation")


class EthicalAnalysisRequest(BaseModel):
    """Request for ethical analysis"""
    dilemma_description: str = Field(..., min_length=20, description="Description of the ethical dilemma")
    stakeholders: List[str] = Field(..., description="List of affected stakeholders")
    ethical_frameworks: List[EthicalFramework] = Field(default_factory=list, description="Frameworks to use")
    include_recommendations: bool = Field(True, description="Include ethical recommendations")


class ConceptExplorationRequest(BaseModel):
    """Request for philosophical concept exploration"""
    concept_name: str = Field(..., min_length=2, description="Name of the concept to explore")
    domain: Optional[PhilosophicalDomain] = Field(None, description="Specific philosophical domain")
    include_historical_context: bool = Field(True, description="Include historical context")
    include_contemporary_relevance: bool = Field(True, description="Include contemporary relevance")


class CriticalThinkingRequest(BaseModel):
    """Request for critical thinking analysis"""
    text: str = Field(..., min_length=20, description="Text to analyze for critical thinking")
    analysis_depth: str = Field("standard", description="Depth of analysis (basic, standard, comprehensive)")
    include_suggestions: bool = Field(True, description="Include improvement suggestions")


class LogicValidationRequest(BaseModel):
    """Request for logic validation"""
    logical_expression: str = Field(..., description="Logical expression to validate")
    logic_system: str = Field("propositional", description="Logic system (propositional, predicate)")
    include_truth_table: bool = Field(True, description="Include truth table")
    include_counterexamples: bool = Field(True, description="Include counterexamples if invalid")


class PhilosophicalReport(BaseModel):
    """Comprehensive philosophical analysis report"""
    report_date: datetime = Field(..., description="Report generation date")
    analysis_type: str = Field(..., description="Type of analysis performed")
    argument_analysis: Optional[ArgumentAnalysis] = Field(None, description="Argument analysis results")
    ethical_analysis: Optional[EthicalAnalysis] = Field(None, description="Ethical analysis results")
    concept_exploration: Optional[PhilosophicalConcept] = Field(None, description="Concept exploration results")
    critical_thinking: Optional[CriticalThinkingAnalysis] = Field(None, description="Critical thinking analysis")
    logic_validation: Optional[LogicValidation] = Field(None, description="Logic validation results")
    philosophical_insights: List[str] = Field(default_factory=list, description="Key philosophical insights")
    recommendations: List[str] = Field(default_factory=list, description="Philosophical recommendations")
    further_reading: List[str] = Field(default_factory=list, description="Suggestions for further reading")
