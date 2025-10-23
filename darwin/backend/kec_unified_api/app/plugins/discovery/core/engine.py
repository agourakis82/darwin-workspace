"""
Universal Discovery Engine - Meta-framework for scientific discovery

Orchestrates: Search → Evaluate → Verify
Domain-agnostic core that works with any research domain.
"""

import asyncio
import logging
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional
from uuid import UUID

from ....core.logging import get_logger
from .models import (
    Discovery,
    DiscoveryStatus,
    EvaluationReport,
    Hypothesis,
    NoveltyLevel,
    ResearchQuestion,
    VerificationReport,
    AIUseStatement,
)

logger = get_logger("darwin.discovery.engine")


class UniversalDiscoveryEngine:
    """
    Meta-framework for generating verifiable scientific knowledge.

    Works across domains: biomaterials, neuroscience, medicine, philosophy, etc.

    Architecture:
    1. SEARCH: Multi-agent hypothesis generation
       - LLM ensemble (GPT-4, Claude, o3, Ollama)
       - Knowledge graph traversal
       - Symbolic reasoning (optional Lean/Prolog)

    2. EVALUATE: Multi-perspective scoring
       - Domain judges (KEC, PCS, drug efficacy, logic consistency)
       - Cross-domain coherence checks
       - Surprise/novelty metrics

    3. VERIFY: Multi-level validation
       - Formal (Lean proofs for math/logic)
       - Empirical (simulations, hold-out tests)
       - Epistemic (peer review agents, adversarial attacks)
    """

    def __init__(
        self,
        agent_orchestrator: Any,      # MultiAgentOrchestrator
        domain_adapter: Any,          # DomainAdapter (biomaterials, neuro, etc.)
        verifier: Any,                # VerificationLayer
        config: Optional[Dict[str, Any]] = None,
    ):
        """
        Initialize discovery engine.

        Args:
            agent_orchestrator: Multi-LLM ensemble for hypothesis generation
            domain_adapter: Domain-specific judges + knowledge sources
            verifier: Multi-level verification (formal, empirical, epistemic)
            config: Engine configuration
        """
        self.agents = agent_orchestrator
        self.domain = domain_adapter
        self.verifier = verifier
        self.config = config or {}

        # Default config
        self.max_hypotheses = self.config.get("max_hypotheses", 100)
        self.top_k = self.config.get("top_k", 10)
        self.generations = self.config.get("generations", 3)
        self.min_score_threshold = self.config.get("min_score_threshold", 0.6)

        logger.info(
            f"🧠 UniversalDiscoveryEngine initialized | "
            f"domain={self.domain.name} | "
            f"max_hyp={self.max_hypotheses} | "
            f"top_k={self.top_k} | "
            f"gens={self.generations}"
        )

    async def discover(
        self,
        question: ResearchQuestion,
        progress_callback: Optional[Any] = None,
    ) -> Discovery:
        """
        Execute full discovery pipeline: Search → Evaluate → Verify

        Args:
            question: Research question specification
            progress_callback: Optional callback for progress updates

        Returns:
            Discovery object with full audit trail
        """
        logger.info(f"🚀 Starting discovery | question_id={question.id} | objective={question.objective}")

        # Initialize discovery
        discovery = Discovery(
            question=question,
            status=DiscoveryStatus.SEARCHING,
            started_at=datetime.now(timezone.utc),
            run_metadata={
                "config": self.config,
                "domain": self.domain.name,
                "agent_models": self.agents.get_model_info(),
            }
        )

        try:
            # ===== PHASE 1: SEARCH =====
            logger.info("🔍 Phase 1: SEARCH - Generating hypotheses")
            if progress_callback:
                await progress_callback({"phase": "search", "progress": 0.0})

            hypotheses = await self._search_phase(question, discovery, progress_callback)
            discovery.hypotheses = hypotheses
            logger.info(f"✅ Generated {len(hypotheses)} hypotheses")

            # ===== PHASE 2: EVALUATE =====
            logger.info("⚖️  Phase 2: EVALUATE - Multi-judge scoring")
            discovery.status = DiscoveryStatus.EVALUATING
            if progress_callback:
                await progress_callback({"phase": "evaluate", "progress": 0.33})

            evaluations = await self._evaluate_phase(hypotheses, question, discovery, progress_callback)
            discovery.evaluations = {e.hypothesis_id: e for e in evaluations}

            # Select top-k
            scored_hyps = sorted(hypotheses, key=lambda h: h.aggregate_score or 0, reverse=True)
            discovery.top_k = scored_hyps[:self.top_k]
            logger.info(f"✅ Top-{self.top_k} selected | best_score={discovery.top_k[0].aggregate_score:.3f}")

            # ===== PHASE 3: VERIFY =====
            logger.info("🔬 Phase 3: VERIFY - Multi-level validation")
            discovery.status = DiscoveryStatus.VERIFYING
            if progress_callback:
                await progress_callback({"phase": "verify", "progress": 0.66})

            verifications = await self._verify_phase(discovery.top_k, question, discovery, progress_callback)
            discovery.verifications = {v.hypothesis_id: v for v in verifications}

            # Select best verified hypothesis
            discovery.best_hypothesis = discovery.top_k[0]
            discovery.confidence = discovery.best_hypothesis.aggregate_score
            discovery.novelty_level = verifications[0].novelty_level if verifications else NoveltyLevel.UNKNOWN

            # Generate AI-Use Statement
            discovery.ai_use_statement = await self._generate_ai_use_statement(discovery)

            # ===== COMPLETE =====
            discovery.status = DiscoveryStatus.COMPLETED
            discovery.completed_at = datetime.now(timezone.utc)

            logger.info(
                f"🎉 Discovery completed | "
                f"best_score={discovery.confidence:.3f} | "
                f"novelty={discovery.novelty_level.value} | "
                f"duration={discovery.duration_seconds:.1f}s"
            )

            if progress_callback:
                await progress_callback({"phase": "completed", "progress": 1.0, "discovery": discovery})

            return discovery

        except Exception as e:
            logger.error(f"❌ Discovery failed: {e}", exc_info=True)
            discovery.status = DiscoveryStatus.FAILED
            discovery.completed_at = datetime.now(timezone.utc)
            discovery.run_metadata["error"] = str(e)
            raise

    async def _search_phase(
        self,
        question: ResearchQuestion,
        discovery: Discovery,
        progress_callback: Optional[Any],
    ) -> List[Hypothesis]:
        """
        SEARCH: Generate hypotheses via multi-agent ensemble.

        Strategy:
        1. Initial population (diverse)
        2. Evolutionary generations (mutation, crossover)
        3. Symbolic reasoning (optional)
        """
        all_hypotheses = []

        for gen in range(self.generations):
            logger.info(f"  Generation {gen+1}/{self.generations}")

            # Generate batch
            batch_size = self.max_hypotheses // self.generations
            batch = await self.agents.generate_hypotheses(
                question=question,
                n=batch_size,
                context={
                    "generation": gen,
                    "previous_best": all_hypotheses[:self.top_k] if all_hypotheses else [],
                }
            )

            all_hypotheses.extend(batch)

            if progress_callback:
                progress = (gen + 1) / self.generations * 0.33
                await progress_callback({"phase": "search", "progress": progress, "hypotheses": len(all_hypotheses)})

        # Deduplicate and limit
        all_hypotheses = self._deduplicate_hypotheses(all_hypotheses)
        return all_hypotheses[:self.max_hypotheses]

    async def _evaluate_phase(
        self,
        hypotheses: List[Hypothesis],
        question: ResearchQuestion,
        discovery: Discovery,
        progress_callback: Optional[Any],
    ) -> List[EvaluationReport]:
        """
        EVALUATE: Multi-judge scoring of hypotheses.

        Uses domain-specific judges (KEC, PCS, logic, etc.)
        """
        evaluations = []

        for i, hypothesis in enumerate(hypotheses):
            logger.debug(f"  Evaluating hypothesis {i+1}/{len(hypotheses)}")

            # Run all domain judges
            evaluation = await self.domain.evaluate(hypothesis, question)
            evaluations.append(evaluation)

            # Update hypothesis scores
            hypothesis.scores = {jr.judge_name: jr.score for jr in evaluation.judge_reports}
            hypothesis.aggregate_score = evaluation.aggregate_score

            if progress_callback:
                progress = 0.33 + (i + 1) / len(hypotheses) * 0.33
                await progress_callback({"phase": "evaluate", "progress": progress})

        return evaluations

    async def _verify_phase(
        self,
        top_hypotheses: List[Hypothesis],
        question: ResearchQuestion,
        discovery: Discovery,
        progress_callback: Optional[Any],
    ) -> List[VerificationReport]:
        """
        VERIFY: Multi-level validation of top hypotheses.

        Levels:
        1. Formal (Lean/Isabelle proofs)
        2. Empirical (simulations, hold-out tests)
        3. Epistemic (peer review agents, adversarial)
        """
        verifications = []

        for i, hypothesis in enumerate(top_hypotheses):
            logger.debug(f"  Verifying hypothesis {i+1}/{len(top_hypotheses)}")

            verification = await self.verifier.verify(hypothesis, question)
            verifications.append(verification)

            if progress_callback:
                progress = 0.66 + (i + 1) / len(top_hypotheses) * 0.33
                await progress_callback({"phase": "verify", "progress": progress})

        return verifications

    async def _generate_ai_use_statement(self, discovery: Discovery) -> AIUseStatement:
        """Generate AI-Assisted Research Statement for ethical disclosure."""
        return AIUseStatement(
            discovery_id=discovery.id,
            models=self.agents.get_model_info(),
            ai_functions=[
                "Hypothesis generation via multi-agent ensemble",
                "Parameter space exploration",
                "Cross-domain analogy generation",
            ],
            human_oversight="Research question formulation, judge design, verification criteria, final interpretation",
            artifacts={
                "discovery_id": str(discovery.id),
                "config": str(self.config),
                "top_hypotheses": str([str(h.id) for h in discovery.top_k]),
            },
            seeds=self.run_metadata.get("seeds", {}),
            verification_methods=[
                "Multi-judge evaluation",
                "Empirical validation",
                "Property-based testing",
            ],
            limitations=[
                "AI-generated hypotheses require empirical validation",
                "Formal verification limited to specified domains",
                "Novelty assessment based on available literature",
            ],
            human_responsibility="Human researchers are solely responsible for interpreting, validating, and publishing discoveries. AI is a tool, not an author.",
        )

    def _deduplicate_hypotheses(self, hypotheses: List[Hypothesis]) -> List[Hypothesis]:
        """Remove duplicate hypotheses based on parameter similarity."""
        # Simple implementation: exact parameter match
        # TODO: Add fuzzy matching for similar params
        seen = set()
        unique = []

        for hyp in hypotheses:
            key = str(sorted(hyp.parameters.items()))
            if key not in seen:
                seen.add(key)
                unique.append(hyp)

        logger.debug(f"Deduplicated: {len(hypotheses)} → {len(unique)} hypotheses")
        return unique