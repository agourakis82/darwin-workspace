"""
Biomaterials Domain Adapter

Connects discovery engine to biomaterials-specific:
- Judges (KEC, mechanical properties, biocompatibility)
- Knowledge sources (PubMed RAG, patents)
- Parameter spaces (scaffold topology)
"""

from typing import Any, Dict
from .....core.logging import get_logger
from ...core.models import Hypothesis, EvaluationReport, JudgeReport, ResearchQuestion
from ...judges.kec_judge import KECJudge

logger = get_logger("darwin.discovery.domains.biomaterials")


class BiomaterialsDomainAdapter:
    """
    Domain adapter for biomaterials research.

    Provides:
    - Judges: KEC, mechanical, biocompatibility
    - Knowledge: PubMed RAG, patent DB
    - Parameter space: scaffold design
    """

    def __init__(self):
        self.name = "biomaterials"
        self.judges = [
            KECJudge(),
            # TODO: Add more judges (mechanical, biocompat)
        ]

        logger.info(f"🧬 BiomaterialsDomainAdapter initialized | judges={len(self.judges)}")

    async def evaluate(
        self,
        hypothesis: Hypothesis,
        question: ResearchQuestion,
    ) -> EvaluationReport:
        """
        Evaluate hypothesis using domain judges.

        Args:
            hypothesis: Hypothesis to evaluate
            question: Original research question (for context)

        Returns:
            EvaluationReport with all judge scores
        """
        logger.debug(f"Evaluating hypothesis {hypothesis.id} in biomaterials domain")

        # Run all judges
        judge_reports = []
        context = {
            "weights": question.context.get("kec_weights", {}),
            "sample_id": question.context.get("sample_id"),
            "volume_path": question.context.get("volume_path"),
        }

        for judge in self.judges:
            report = await judge.evaluate(hypothesis, context)
            judge_reports.append(report)

        # Aggregate scores (weighted average)
        weights = {"KECJudge": 1.0}  # TODO: configurável
        total_weight = sum(weights.values())
        aggregate_score = sum(
            report.score * weights.get(report.judge_name, 1.0)
            for report in judge_reports
        ) / total_weight

        # Detect conflicts
        conflicts = []
        scores = [r.score for r in judge_reports]
        if max(scores) - min(scores) > 0.3:
            conflicts.append(f"Large score variance: {scores}")

        return EvaluationReport(
            hypothesis_id=hypothesis.id,
            judge_reports=judge_reports,
            aggregate_score=aggregate_score,
            consensus=None,
            conflicts=conflicts,
        )