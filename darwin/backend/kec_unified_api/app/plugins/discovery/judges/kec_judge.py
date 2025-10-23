"""
KEC Judge - Avalia hipóteses de scaffolds via métricas KEC

Wrapper sobre o KECCalculator existente do Darwin.
"""

import time
from typing import Dict, Any
from ....core.logging import get_logger
from ....services.kec_calculator import get_kec_service
from ..core.models import Hypothesis, JudgeReport

logger = get_logger("darwin.discovery.judges.kec")


class KECJudge:
    """
    Judge que avalia scaffolds biomateriais via métricas KEC.

    Wrapper sobre KECCalculator existente.
    """

    def __init__(self):
        self.name = "KECJudge"
        self.kec_service = get_kec_service()
        logger.info(f"✅ {self.name} initialized")

    async def evaluate(self, hypothesis: Hypothesis, context: Dict[str, Any]) -> JudgeReport:
        """
        Avalia hipótese via métricas KEC.

        Args:
            hypothesis: Hipótese com parameters (porosity, pore_size, connectivity, etc.)
            context: Contexto com sample_id, volume_path, weights

        Returns:
            JudgeReport com métricas e score agregado
        """
        start = time.time()

        try:
            # Extrair parâmetros da hipótese
            params = hypothesis.parameters

            # TODO: Integrar com KEC Calculator real
            # Por enquanto, mock baseado em heurísticas conhecidas
            metrics = self._mock_kec_evaluation(params)

            # Agregar score baseado em weights
            weights = context.get("weights", {
                "entropy": 0.3,
                "curvature": 0.3,
                "coherence": 0.2,
                "percolation": 0.2,
            })

            score = sum(metrics.get(k, 0) * v for k, v in weights.items())
            score = max(0.0, min(1.0, score))  # Clamp [0,1]

            elapsed_ms = (time.time() - start) * 1000

            return JudgeReport(
                judge_name=self.name,
                metrics=metrics,
                score=score,
                reasoning=f"KEC evaluation based on entropy, curvature, coherence, percolation",
                execution_time_ms=elapsed_ms,
                warnings=[],
            )

        except Exception as e:
            logger.error(f"KEC evaluation failed: {e}")
            return JudgeReport(
                judge_name=self.name,
                metrics={},
                score=0.0,
                reasoning=f"Evaluation failed: {e}",
                execution_time_ms=(time.time() - start) * 1000,
                warnings=[str(e)],
            )

    def _mock_kec_evaluation(self, params: Dict[str, Any]) -> Dict[str, float]:
        """Mock KEC evaluation (substituir por KECCalculator real)."""
        # Heurísticas baseadas em conhecimento de biomateriais
        porosity = params.get("porosity", 0.8)
        pore_size = params.get("pore_size_um", 100)
        connectivity = params.get("connectivity", 0.7)

        # Entropy: maior porosidade → maior entropy (até certo ponto)
        entropy = min(1.0, porosity * 1.2) if porosity < 0.95 else 0.5

        # Curvature: pore size ótimo ~100-300um
        curvature = 1.0 - abs(pore_size - 200) / 200 if 50 < pore_size < 500 else 0.3

        # Coherence: alta connectivity → alta coerência
        coherence = connectivity

        # Percolation: combinação de porosity e connectivity
        percolation = (porosity + connectivity) / 2

        return {
            "entropy": max(0.0, min(1.0, entropy)),
            "curvature": max(0.0, min(1.0, curvature)),
            "coherence": max(0.0, min(1.0, coherence)),
            "percolation": max(0.0, min(1.0, percolation)),
        }