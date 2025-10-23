"""
Drug Repurposing Engine - Main orchestration class

Author: Dr. Demetrios Chiuratto Agourakis
Date: 2025-10-19
"""

from typing import List, Optional, Dict
import logging
from pathlib import Path

from .types import DrugCandidate, Disease, RepurposingResult
from .config import RepurposingConfig
from ..services.network_medicine import NetworkMedicineEngine
from ..services.signature_matching import SignatureMatchingEngine
from ..services.ml_predictor import MLRepurposingPredictor
from ..services.repurposing_orchestrator import RepurposingOrchestrator

logger = logging.getLogger(__name__)


class DrugRepurposingEngine:
    """
    Main engine for drug repurposing
    High-level interface combining all methods
    """
    
    def __init__(self, config: Optional[RepurposingConfig] = None):
        """
        Initialize Drug Repurposing Engine
        
        Args:
            config: Configuration object (optional)
        """
        self.config = config or RepurposingConfig()
        
        # Initialize sub-engines
        self.network_engine = NetworkMedicineEngine()
        self.signature_engine = SignatureMatchingEngine()
        self.ml_predictor = MLRepurposingPredictor()
        
        # Orchestrator
        self.orchestrator = RepurposingOrchestrator(
            network_engine=self.network_engine,
            signature_engine=self.signature_engine,
            ml_predictor=self.ml_predictor
        )
        
        logger.info("DrugRepurposingEngine initialized")
    
    def find_candidates(
        self,
        drug_id: str,
        drug_name: str,
        methods: Optional[List[str]] = None,
        top_k: int = 20
    ) -> RepurposingResult:
        """
        Find drug repurposing candidates
        
        Args:
            drug_id: Drug identifier (DrugBank ID)
            drug_name: Drug name
            methods: Methods to use (default: all)
            top_k: Number of candidates to return
        
        Returns:
            RepurposingResult with candidates
        """
        if methods is None:
            methods = ["network_medicine", "signature_matching", "ml_prediction"]
        
        results = self.orchestrator.find_repurposing_candidates(
            drug_id=drug_id,
            drug_name=drug_name,
            methods=methods,
            max_candidates=top_k
        )
        
        return RepurposingResult(**results)
    
    def load_model(self, model_path: Path):
        """Load pretrained ML model"""
        self.ml_predictor.load_pretrained_model(str(model_path))
        logger.info(f"Model loaded from {model_path}")



