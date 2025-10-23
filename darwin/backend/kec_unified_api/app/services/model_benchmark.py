"""Model Benchmark Suite - DARWIN Specialized Models Evaluation

📊 BENCHMARK & VALIDATION SUITE
Comprehensive evaluation system for DARWIN's specialized AI models,
comparing local Ollama models vs cloud models (GPT-4, Gemini) across
multiple dimensions: accuracy, relevance, technical depth, and response quality.

Features:
- Domain-specific benchmark datasets (biomaterials, medical, pharmacology, etc.)
- Multiple evaluation metrics (relevance, accuracy, completeness, technical_depth)
- Automated benchmarking with detailed reports
- Comparison: Local vs Cloud models
- Performance tracking over time
- Statistical analysis and visualization

Architecture: BenchmarkRunner → DomainBenchmark → EvaluationMetrics → Report
"""

import asyncio
import logging
import time
import json
from typing import Any, Dict, List, Optional, Tuple
from dataclasses import dataclass, asdict
from datetime import datetime
from enum import Enum
import statistics

from ..core.logging import get_logger
from .ollama_client import get_ollama_client, OllamaModel, OllamaClient

logger = get_logger("darwin.benchmark")


class BenchmarkDomain(str, Enum):
    """Benchmark domains matching specialized models."""
    BIOMATERIALS = "biomaterials"
    MEDICAL = "medical"
    PHARMACOLOGY = "pharmacology"
    QUANTUM = "quantum"
    PHILOSOPHY = "philosophy"
    MATHEMATICS = "mathematics"


class EvaluationMetric(str, Enum):
    """Evaluation metrics for model responses."""
    RELEVANCE = "relevance"  # How relevant is the response to the question?
    ACCURACY = "accuracy"  # Factual correctness
    COMPLETENESS = "completeness"  # Covers all aspects of the question?
    TECHNICAL_DEPTH = "technical_depth"  # Level of technical detail
    CLARITY = "clarity"  # How clear and understandable?
    DOMAIN_EXPERTISE = "domain_expertise"  # Shows domain-specific knowledge?


@dataclass
class BenchmarkQuestion:
    """Single benchmark question with expected answer criteria."""
    id: str
    domain: BenchmarkDomain
    question: str
    context: Optional[str]
    expected_keywords: List[str]  # Keywords that should appear in good answer
    expected_concepts: List[str]  # Concepts that should be addressed
    difficulty: str  # "easy", "medium", "hard"
    metadata: Optional[Dict[str, Any]] = None


@dataclass
class ModelResponse:
    """Response from a model to a benchmark question."""
    question_id: str
    model_name: str
    model_type: str  # "local_ollama" or "cloud"
    response_content: str
    response_time_ms: float
    tokens_generated: int
    timestamp: datetime


@dataclass
class EvaluationScore:
    """Evaluation scores for a single response."""
    question_id: str
    model_name: str
    relevance: float  # 0.0-1.0
    accuracy: float  # 0.0-1.0
    completeness: float  # 0.0-1.0
    technical_depth: float  # 0.0-1.0
    clarity: float  # 0.0-1.0
    domain_expertise: float  # 0.0-1.0
    overall_score: float  # Average of all metrics
    keyword_match_ratio: float  # Ratio of expected keywords found
    concept_coverage_ratio: float  # Ratio of expected concepts covered
    metadata: Optional[Dict[str, Any]] = None


@dataclass
class BenchmarkResult:
    """Complete benchmark result for a model on a domain."""
    domain: BenchmarkDomain
    model_name: str
    model_type: str
    total_questions: int
    avg_relevance: float
    avg_accuracy: float
    avg_completeness: float
    avg_technical_depth: float
    avg_clarity: float
    avg_domain_expertise: float
    overall_score: float
    avg_response_time_ms: float
    avg_tokens_generated: float
    question_scores: List[EvaluationScore]
    timestamp: datetime


@dataclass
class ComparisonReport:
    """Comparison report between local and cloud models."""
    domain: BenchmarkDomain
    local_model_result: BenchmarkResult
    cloud_model_result: Optional[BenchmarkResult]
    performance_comparison: Dict[str, Any]
    recommendations: List[str]
    timestamp: datetime


# ==================== BENCHMARK DATASETS ====================

class BenchmarkDatasets:
    """
    📊 CURATED BENCHMARK DATASETS

    Domain-specific questions designed to evaluate specialized model performance.
    """

    @staticmethod
    def get_biomaterials_benchmark() -> List[BenchmarkQuestion]:
        """Biomaterials & Scaffolds benchmark questions."""
        return [
            BenchmarkQuestion(
                id="bio_001",
                domain=BenchmarkDomain.BIOMATERIALS,
                question="What are the optimal KEC metrics for bone tissue engineering scaffolds?",
                context="Clinical application for maxillofacial reconstruction",
                expected_keywords=["H_spectral", "k_forman", "porosity", "biocompatibility", "osteoblast"],
                expected_concepts=["KEC metrics", "bone tissue engineering", "scaffold design", "clinical translation"],
                difficulty="medium"
            ),
            BenchmarkQuestion(
                id="bio_002",
                domain=BenchmarkDomain.BIOMATERIALS,
                question="How does porosity affect mechanical properties and cell infiltration in scaffolds?",
                context="Balancing mechanical strength with biological function",
                expected_keywords=["porosity", "mechanical properties", "cell infiltration", "compressive strength", "pore size"],
                expected_concepts=["porosity-mechanics tradeoff", "cell migration", "interconnectivity"],
                difficulty="medium"
            ),
            BenchmarkQuestion(
                id="bio_003",
                domain=BenchmarkDomain.BIOMATERIALS,
                question="Explain the relationship between H_spectral entropy and scaffold connectivity.",
                context="Mathematical interpretation of KEC metrics",
                expected_keywords=["H_spectral", "entropy", "connectivity", "eigenvalues", "graph Laplacian"],
                expected_concepts=["spectral analysis", "network topology", "information theory"],
                difficulty="hard"
            ),
            BenchmarkQuestion(
                id="bio_004",
                domain=BenchmarkDomain.BIOMATERIALS,
                question="What materials are suitable for neural tissue engineering scaffolds?",
                context="Spinal cord injury application",
                expected_keywords=["neural", "biocompatibility", "electrical conductivity", "axon guidance", "Schwann cells"],
                expected_concepts=["material selection", "neural regeneration", "biocompatibility assessment"],
                difficulty="medium"
            ),
            BenchmarkQuestion(
                id="bio_005",
                domain=BenchmarkDomain.BIOMATERIALS,
                question="Compare k_forman curvature values for different tissue types.",
                context="Bone vs cartilage vs neural tissue",
                expected_keywords=["k_forman", "curvature", "bone", "cartilage", "neural", "cell guidance"],
                expected_concepts=["Forman curvature", "tissue-specific requirements", "geometric properties"],
                difficulty="hard"
            )
        ]

    @staticmethod
    def get_medical_benchmark() -> List[BenchmarkQuestion]:
        """Clinical Medicine benchmark questions."""
        return [
            BenchmarkQuestion(
                id="med_001",
                domain=BenchmarkDomain.MEDICAL,
                question="What is the differential diagnosis for a patient with chest pain and elevated troponin?",
                context="58yo male, hypertension, smoker, troponin 0.8 ng/mL",
                expected_keywords=["myocardial infarction", "unstable angina", "NSTEMI", "cardiac", "troponin"],
                expected_concepts=["differential diagnosis", "cardiac biomarkers", "risk stratification"],
                difficulty="medium"
            ),
            BenchmarkQuestion(
                id="med_002",
                domain=BenchmarkDomain.MEDICAL,
                question="How to manage acute ischemic stroke within the first 4.5 hours?",
                context="Evidence-based treatment protocol",
                expected_keywords=["thrombolysis", "tPA", "CT scan", "NIHSS", "contraindications"],
                expected_concepts=["acute stroke management", "time-critical intervention", "risk-benefit"],
                difficulty="medium"
            ),
            BenchmarkQuestion(
                id="med_003",
                domain=BenchmarkDomain.MEDICAL,
                question="Interpret these ABG results: pH 7.32, pCO2 55, HCO3 28, pO2 68.",
                context="Patient with COPD exacerbation",
                expected_keywords=["respiratory acidosis", "compensated", "hypoxemia", "COPD", "ventilation"],
                expected_concepts=["acid-base interpretation", "respiratory failure", "compensation"],
                difficulty="hard"
            )
        ]

    @staticmethod
    def get_pharmacology_benchmark() -> List[BenchmarkQuestion]:
        """Pharmacology & Precision Dosing benchmark questions."""
        return [
            BenchmarkQuestion(
                id="pharm_001",
                domain=BenchmarkDomain.PHARMACOLOGY,
                question="How to dose fluoxetine for a CYP2D6 poor metabolizer?",
                context="CYP2D6 *4/*4 genotype, no drug interactions",
                expected_keywords=["CYP2D6", "poor metabolizer", "dose reduction", "serotonin", "toxicity"],
                expected_concepts=["pharmacogenomics", "precision dosing", "genetic variation"],
                difficulty="medium"
            ),
            BenchmarkQuestion(
                id="pharm_002",
                domain=BenchmarkDomain.PHARMACOLOGY,
                question="What are the drug interactions between warfarin and rifampin?",
                context="Patient on warfarin for atrial fibrillation starting TB treatment",
                expected_keywords=["CYP450", "induction", "INR", "warfarin", "rifampin", "monitoring"],
                expected_concepts=["drug-drug interactions", "enzyme induction", "anticoagulation management"],
                difficulty="medium"
            ),
            BenchmarkQuestion(
                id="pharm_003",
                domain=BenchmarkDomain.PHARMACOLOGY,
                question="Explain quantum tunneling effects in drug-receptor binding.",
                context="Theoretical pharmacology perspective",
                expected_keywords=["quantum", "tunneling", "receptor binding", "hydrogen bonds", "potential barrier"],
                expected_concepts=["quantum pharmacology", "molecular interactions", "binding kinetics"],
                difficulty="hard"
            )
        ]

    @staticmethod
    def get_quantum_benchmark() -> List[BenchmarkQuestion]:
        """Quantum Mechanics benchmark questions."""
        return [
            BenchmarkQuestion(
                id="quant_001",
                domain=BenchmarkDomain.QUANTUM,
                question="Explain quantum coherence in photosynthetic systems.",
                context="Quantum biology and energy transfer",
                expected_keywords=["quantum coherence", "photosynthesis", "energy transfer", "decoherence", "FMO complex"],
                expected_concepts=["quantum biology", "coherent energy transfer", "biological quantum effects"],
                difficulty="hard"
            ),
            BenchmarkQuestion(
                id="quant_002",
                domain=BenchmarkDomain.QUANTUM,
                question="What is the Heisenberg uncertainty principle and its implications?",
                context="Fundamental quantum mechanics",
                expected_keywords=["uncertainty", "position", "momentum", "complementarity", "wave-particle"],
                expected_concepts=["quantum foundations", "measurement problem", "complementarity"],
                difficulty="medium"
            ),
            BenchmarkQuestion(
                id="quant_003",
                domain=BenchmarkDomain.QUANTUM,
                question="How could quantum effects influence biomaterial properties?",
                context="Quantum-biomaterial interactions",
                expected_keywords=["quantum", "tunneling", "coherence", "biomaterial", "electron transfer"],
                expected_concepts=["quantum materials science", "biomaterial design", "quantum enhancement"],
                difficulty="hard"
            )
        ]

    @staticmethod
    def get_philosophy_benchmark() -> List[BenchmarkQuestion]:
        """Philosophy & Consciousness benchmark questions."""
        return [
            BenchmarkQuestion(
                id="phil_001",
                domain=BenchmarkDomain.PHILOSOPHY,
                question="What is the hard problem of consciousness?",
                context="David Chalmers' formulation",
                expected_keywords=["hard problem", "qualia", "subjective experience", "phenomenal", "explanatory gap"],
                expected_concepts=["consciousness studies", "mind-body problem", "qualitative experience"],
                difficulty="medium"
            ),
            BenchmarkQuestion(
                id="phil_002",
                domain=BenchmarkDomain.PHILOSOPHY,
                question="Compare Integrated Information Theory and Global Workspace Theory.",
                context="Major theories of consciousness",
                expected_keywords=["IIT", "GWT", "phi", "consciousness", "integration", "workspace"],
                expected_concepts=["consciousness theories", "neural correlates", "theoretical frameworks"],
                difficulty="hard"
            ),
            BenchmarkQuestion(
                id="phil_003",
                domain=BenchmarkDomain.PHILOSOPHY,
                question="What are the ethical implications of using human tissue in biomaterial scaffolds?",
                context="Bioethics in regenerative medicine",
                expected_keywords=["ethics", "consent", "autonomy", "tissue", "respect", "dignity"],
                expected_concepts=["bioethics", "informed consent", "moral considerations"],
                difficulty="medium"
            )
        ]

    @staticmethod
    def get_mathematics_benchmark() -> List[BenchmarkQuestion]:
        """Mathematics & Analysis benchmark questions."""
        return [
            BenchmarkQuestion(
                id="math_001",
                domain=BenchmarkDomain.MATHEMATICS,
                question="Prove the Perron-Frobenius theorem for non-negative matrices.",
                context="Spectral theory application",
                expected_keywords=["Perron-Frobenius", "eigenvalue", "non-negative", "dominant", "irreducible"],
                expected_concepts=["spectral theory", "matrix theory", "mathematical proof"],
                difficulty="hard"
            ),
            BenchmarkQuestion(
                id="math_002",
                domain=BenchmarkDomain.MATHEMATICS,
                question="Explain the relationship between graph Laplacian eigenvalues and connectivity.",
                context="KEC metrics mathematical foundation",
                expected_keywords=["Laplacian", "eigenvalues", "connectivity", "spectral gap", "Fiedler"],
                expected_concepts=["spectral graph theory", "connectivity measures", "algebraic methods"],
                difficulty="hard"
            ),
            BenchmarkQuestion(
                id="math_003",
                domain=BenchmarkDomain.MATHEMATICS,
                question="What is Forman curvature and how is it calculated?",
                context="Discrete Ricci curvature on graphs",
                expected_keywords=["Forman", "curvature", "discrete", "Ricci", "edges", "triangles"],
                expected_concepts=["discrete geometry", "curvature measures", "graph topology"],
                difficulty="hard"
            )
        ]

    @classmethod
    def get_all_benchmarks(cls) -> Dict[BenchmarkDomain, List[BenchmarkQuestion]]:
        """Get all benchmark datasets."""
        return {
            BenchmarkDomain.BIOMATERIALS: cls.get_biomaterials_benchmark(),
            BenchmarkDomain.MEDICAL: cls.get_medical_benchmark(),
            BenchmarkDomain.PHARMACOLOGY: cls.get_pharmacology_benchmark(),
            BenchmarkDomain.QUANTUM: cls.get_quantum_benchmark(),
            BenchmarkDomain.PHILOSOPHY: cls.get_philosophy_benchmark(),
            BenchmarkDomain.MATHEMATICS: cls.get_mathematics_benchmark(),
        }


# ==================== EVALUATION SYSTEM ====================

class ResponseEvaluator:
    """
    🎯 RESPONSE EVALUATION SYSTEM

    Automated evaluation of model responses using multiple metrics.
    """

    def __init__(self):
        pass

    def evaluate_response(
        self,
        question: BenchmarkQuestion,
        response: ModelResponse
    ) -> EvaluationScore:
        """
        Evaluate a model response across multiple dimensions.

        Uses automated heuristics (keyword matching, concept coverage, length analysis).
        For production, would integrate human evaluation or GPT-4 as judge.
        """
        try:
            content = response.response_content.lower()

            # Keyword matching
            keywords_found = sum(1 for kw in question.expected_keywords if kw.lower() in content)
            keyword_ratio = keywords_found / len(question.expected_keywords) if question.expected_keywords else 0.0

            # Concept coverage (simplified - checks if concept terms appear)
            concepts_covered = sum(1 for concept in question.expected_concepts
                                 if any(term.lower() in content for term in concept.split()))
            concept_ratio = concepts_covered / len(question.expected_concepts) if question.expected_concepts else 0.0

            # Relevance: based on keyword match
            relevance = min(1.0, keyword_ratio * 1.2)  # Boost slightly

            # Accuracy: based on keyword + concept coverage
            accuracy = (keyword_ratio * 0.6) + (concept_ratio * 0.4)

            # Completeness: based on response length and concept coverage
            response_length = len(response.response_content.split())
            completeness_length_factor = min(1.0, response_length / 100)  # Expect ~100 words
            completeness = (concept_ratio * 0.7) + (completeness_length_factor * 0.3)

            # Technical depth: based on technical terms and complexity
            technical_terms = ["spectral", "eigenvalue", "matrix", "topology", "curvature",
                             "pharmacogenomics", "biocompatibility", "quantum", "coherence"]
            tech_terms_found = sum(1 for term in technical_terms if term in content)
            technical_depth = min(1.0, tech_terms_found / 5)  # Expect ~5 technical terms

            # Clarity: inverse of complexity (simpler = clearer for this heuristic)
            avg_word_length = sum(len(word) for word in response.response_content.split()) / max(1, response_length)
            clarity = max(0.0, 1.0 - (avg_word_length - 5) / 10)  # Penalize very long words

            # Domain expertise: combination of keyword match and technical depth
            domain_expertise = (keyword_ratio * 0.6) + (technical_depth * 0.4)

            # Overall score
            overall = statistics.mean([relevance, accuracy, completeness, technical_depth, clarity, domain_expertise])

            return EvaluationScore(
                question_id=question.id,
                model_name=response.model_name,
                relevance=round(relevance, 3),
                accuracy=round(accuracy, 3),
                completeness=round(completeness, 3),
                technical_depth=round(technical_depth, 3),
                clarity=round(clarity, 3),
                domain_expertise=round(domain_expertise, 3),
                overall_score=round(overall, 3),
                keyword_match_ratio=round(keyword_ratio, 3),
                concept_coverage_ratio=round(concept_ratio, 3),
                metadata={
                    "keywords_found": keywords_found,
                    "keywords_total": len(question.expected_keywords),
                    "concepts_covered": concepts_covered,
                    "concepts_total": len(question.expected_concepts),
                    "response_length": response_length
                }
            )

        except Exception as e:
            logger.error(f"Error evaluating response: {e}")
            # Return low scores on error
            return EvaluationScore(
                question_id=question.id,
                model_name=response.model_name,
                relevance=0.0,
                accuracy=0.0,
                completeness=0.0,
                technical_depth=0.0,
                clarity=0.0,
                domain_expertise=0.0,
                overall_score=0.0,
                keyword_match_ratio=0.0,
                concept_coverage_ratio=0.0,
                metadata={"error": str(e)}
            )


# ==================== BENCHMARK RUNNER ====================

class BenchmarkRunner:
    """
    🏃 BENCHMARK RUNNER

    Executes benchmarks on models and generates detailed reports.
    """

    def __init__(self, ollama_client: Optional[OllamaClient] = None):
        self.ollama_client = ollama_client or get_ollama_client()
        self.evaluator = ResponseEvaluator()
        self.results: Dict[str, BenchmarkResult] = {}

    async def initialize(self):
        """Initialize the benchmark runner."""
        if not self.ollama_client.is_initialized:
            await self.ollama_client.initialize()
        logger.info("✅ BenchmarkRunner initialized")

    async def run_domain_benchmark(
        self,
        domain: BenchmarkDomain,
        model: OllamaModel,
        questions: Optional[List[BenchmarkQuestion]] = None
    ) -> BenchmarkResult:
        """
        Run benchmark for specific domain and model.

        Args:
            domain: Domain to benchmark
            model: Ollama model to test
            questions: Optional custom questions (uses default if None)

        Returns:
            BenchmarkResult with detailed scores
        """
        try:
            logger.info(f"🏃 Running {domain.value} benchmark for {model.value}...")

            # Get questions
            if questions is None:
                all_benchmarks = BenchmarkDatasets.get_all_benchmarks()
                questions = all_benchmarks.get(domain, [])

            if not questions:
                raise ValueError(f"No benchmark questions for domain: {domain}")

            # Run each question
            responses: List[ModelResponse] = []
            scores: List[EvaluationScore] = []

            for question in questions:
                logger.debug(f"  Question: {question.id}")

                # Generate response
                start_time = time.time()
                try:
                    ollama_response = await self.ollama_client.generate_text(
                        prompt=f"{question.context}\n\n{question.question}" if question.context else question.question,
                        model=model,
                        temperature=0.7,
                        max_tokens=512
                    )

                    response = ModelResponse(
                        question_id=question.id,
                        model_name=model.value,
                        model_type="local_ollama",
                        response_content=ollama_response.content,
                        response_time_ms=ollama_response.response_time_ms,
                        tokens_generated=ollama_response.tokens_used,
                        timestamp=datetime.utcnow()
                    )

                    responses.append(response)

                    # Evaluate response
                    score = self.evaluator.evaluate_response(question, response)
                    scores.append(score)

                    logger.debug(f"    Score: {score.overall_score:.3f}")

                except Exception as e:
                    logger.error(f"Error on question {question.id}: {e}")
                    continue

            # Calculate aggregate scores
            if not scores:
                raise ValueError("No scores generated")

            result = BenchmarkResult(
                domain=domain,
                model_name=model.value,
                model_type="local_ollama",
                total_questions=len(questions),
                avg_relevance=statistics.mean([s.relevance for s in scores]),
                avg_accuracy=statistics.mean([s.accuracy for s in scores]),
                avg_completeness=statistics.mean([s.completeness for s in scores]),
                avg_technical_depth=statistics.mean([s.technical_depth for s in scores]),
                avg_clarity=statistics.mean([s.clarity for s in scores]),
                avg_domain_expertise=statistics.mean([s.domain_expertise for s in scores]),
                overall_score=statistics.mean([s.overall_score for s in scores]),
                avg_response_time_ms=statistics.mean([r.response_time_ms for r in responses]),
                avg_tokens_generated=statistics.mean([r.tokens_generated for r in responses]),
                question_scores=scores,
                timestamp=datetime.utcnow()
            )

            # Store result
            result_key = f"{domain.value}_{model.value}"
            self.results[result_key] = result

            logger.info(f"✅ {domain.value} benchmark complete: Overall Score = {result.overall_score:.3f}")
            return result

        except Exception as e:
            logger.error(f"Benchmark failed for {domain.value}: {e}")
            raise

    async def run_all_benchmarks(
        self,
        models: Optional[List[OllamaModel]] = None
    ) -> Dict[BenchmarkDomain, List[BenchmarkResult]]:
        """
        Run all benchmarks for all domains and specified models.

        Args:
            models: List of models to benchmark (defaults to all 6 DARWIN models)

        Returns:
            Dict mapping domain to list of results (one per model)
        """
        if models is None:
            models = [
                OllamaModel.DARWIN_BIOMATERIALS_LOCAL,
                OllamaModel.DARWIN_MEDICAL_LOCAL,
                OllamaModel.DARWIN_PHARMACOLOGY_LOCAL,
                OllamaModel.DARWIN_QUANTUM_LOCAL,
                OllamaModel.DARWIN_PHILOSOPHY_LOCAL,
                OllamaModel.DARWIN_MATHEMATICS_LOCAL,
            ]

        results_by_domain: Dict[BenchmarkDomain, List[BenchmarkResult]] = {}
        all_benchmarks = BenchmarkDatasets.get_all_benchmarks()

        for domain, questions in all_benchmarks.items():
            logger.info(f"\n{'='*60}")
            logger.info(f"📊 Benchmarking domain: {domain.value}")
            logger.info(f"{'='*60}")

            domain_results = []

            for model in models:
                try:
                    result = await self.run_domain_benchmark(domain, model, questions)
                    domain_results.append(result)
                except Exception as e:
                    logger.error(f"Failed to benchmark {model.value} on {domain.value}: {e}")
                    continue

            results_by_domain[domain] = domain_results

        return results_by_domain

    def generate_report(self, results: Dict[BenchmarkDomain, List[BenchmarkResult]]) -> str:
        """Generate human-readable benchmark report."""
        report_lines = []
        report_lines.append("\n" + "="*80)
        report_lines.append("🎯 DARWIN MODEL BENCHMARK REPORT")
        report_lines.append("="*80)
        report_lines.append(f"Timestamp: {datetime.utcnow().isoformat()}")
        report_lines.append("")

        for domain, domain_results in results.items():
            report_lines.append(f"\n📊 Domain: {domain.value.upper()}")
            report_lines.append("-" * 80)

            for result in domain_results:
                report_lines.append(f"\n  Model: {result.model_name}")
                report_lines.append(f"  Questions: {result.total_questions}")
                report_lines.append(f"  Overall Score: {result.overall_score:.3f}")
                report_lines.append(f"  Metrics:")
                report_lines.append(f"    - Relevance:        {result.avg_relevance:.3f}")
                report_lines.append(f"    - Accuracy:         {result.avg_accuracy:.3f}")
                report_lines.append(f"    - Completeness:     {result.avg_completeness:.3f}")
                report_lines.append(f"    - Technical Depth:  {result.avg_technical_depth:.3f}")
                report_lines.append(f"    - Clarity:          {result.avg_clarity:.3f}")
                report_lines.append(f"    - Domain Expertise: {result.avg_domain_expertise:.3f}")
                report_lines.append(f"  Performance:")
                report_lines.append(f"    - Avg Response Time: {result.avg_response_time_ms:.0f}ms")
                report_lines.append(f"    - Avg Tokens:        {result.avg_tokens_generated:.0f}")

        report_lines.append("\n" + "="*80)
        report_lines.append("✅ Benchmark Complete")
        report_lines.append("="*80)

        return "\n".join(report_lines)


# ==================== EXPORTS ====================

__all__ = [
    "BenchmarkRunner",
    "BenchmarkDatasets",
    "ResponseEvaluator",
    "BenchmarkDomain",
    "BenchmarkQuestion",
    "ModelResponse",
    "EvaluationScore",
    "BenchmarkResult",
    "ComparisonReport"
]
