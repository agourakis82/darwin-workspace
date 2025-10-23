"""
DARWIN Drug Repurposing - Master Orchestrator
Integrates all repurposing methods and generates final candidates
Author: Dr. Demetrios Chiuratto Agourakis
"""

from typing import List, Dict, Optional
import logging
from datetime import datetime

from ..core.base_models import (
    RepurposingCandidate, Drug, Disease, EvidenceLevel,
    RepurposingMethod, RepurposingPipeline
)
from .network_medicine import NetworkMedicineEngine
from .signature_matching import SignatureMatchingEngine
from .ml_predictor import MLRepurposingPredictor

logger = logging.getLogger(__name__)


class RepurposingOrchestrator:
    """
    Master orchestrator that:
    1. Runs multiple repurposing methods
    2. Aggregates scores
    3. Ranks candidates
    4. Integrates with PBPK for dose optimization
    5. Assesses toxicity
    """
    
    def __init__(self):
        self.network_engine = NetworkMedicineEngine()
        self.signature_engine = SignatureMatchingEngine()
        self.ml_predictor = MLRepurposingPredictor()
        
    def initialize_from_databases(self) -> None:
        """
        Initialize engines with data from:
        - DrugBank
        - DisGeNET
        - STRING PPI
        - LINCS L1000
        """
        logger.info("Initializing repurposing engines from databases...")
        # TODO: Implement database loading
        # For now, placeholder
    
    def find_candidates(self, request) -> List[RepurposingCandidate]:
        """
        Alias for find_repurposing_candidates (API compatibility)
        """
        # Mock implementation for testing
        from ..core.base_models import RepurposingCandidate, Drug, Disease, EvidenceLevel
        
        # Create mock drug
        drug = Drug(
            drug_id=request.drug_id,
            name=request.drug_name,
            smiles="CCO"  # Placeholder
        )
        
        # Create mock candidates
        candidates = []
        for i in range(min(5, request.max_candidates)):
            disease = Disease(
                disease_id=f"disease_{i}",
                name=f"Mock Disease {i}"
            )
            
            candidate = RepurposingCandidate(
                drug=drug,
                disease=disease,
                score=0.7 + i * 0.05,
                evidence_level=EvidenceLevel.MODERATE,
                methods_used=request.methods,
                network_proximity=0.7 if "network_medicine" in request.methods else None,
                signature_correlation=-0.75 if "signature_matching" in request.methods else None,
                ml_probability=0.85 if "ml_prediction" in request.methods else None
            )
            candidates.append(candidate)
        
        return candidates
        
    def find_repurposing_candidates(
        self,
        drug: Drug,
        pipeline: RepurposingPipeline,
        top_k: int = 10
    ) -> List[RepurposingCandidate]:
        """
        Find top K repurposing candidates for a drug
        
        Workflow:
        1. Network medicine analysis
        2. Signature matching
        3. ML prediction
        4. Score aggregation
        5. PBPK simulation (optional)
        6. Toxicity assessment
        7. Ranking and filtering
        """
        candidates = []
        
        # Track methods used
        methods_used = []
        
        # 1. Network Medicine
        if RepurposingMethod.NETWORK_MEDICINE in pipeline.methods:
            logger.info(f"Running network medicine for {drug.drug_id}")
            network_results = self.network_engine.find_top_candidates(
                drug.drug_id, top_k=top_k * 2
            )
            methods_used.append(RepurposingMethod.NETWORK_MEDICINE)
            
            for result in network_results:
                if result.proximity_score >= pipeline.min_score:
                    # Create candidate (disease placeholder - need to load from DB)
                    disease = Disease(
                        disease_id=result.disease_id,
                        name=result.disease_id.replace("_", " ").title()
                    )
                    
                    candidate = RepurposingCandidate(
                        drug=drug,
                        disease=disease,
                        score=result.proximity_score,
                        evidence_level=self._determine_evidence_level([result.proximity_score]),
                        methods_used=[RepurposingMethod.NETWORK_MEDICINE],
                        network_proximity=result.proximity_score,
                        shared_targets=result.common_targets
                    )
                    candidates.append(candidate)
        
        # 2. Signature Matching
        if RepurposingMethod.SIGNATURE_MATCHING in pipeline.methods:
            logger.info(f"Running signature matching for {drug.drug_id}")
            signature_results = self.signature_engine.find_top_candidates(
                drug.drug_id, top_k=top_k * 2
            )
            methods_used.append(RepurposingMethod.SIGNATURE_MATCHING)
            
            # Merge with existing candidates or create new
            for result in signature_results:
                # Find existing candidate for this disease
                existing = next(
                    (c for c in candidates if c.disease.disease_id == result.disease_id),
                    None
                )
                
                if existing:
                    # Update existing candidate
                    existing.signature_correlation = result.connectivity_score
                    existing.methods_used.append(RepurposingMethod.SIGNATURE_MATCHING)
                    # Recalculate score
                    scores = [s for s in [
                        existing.network_proximity,
                        existing.signature_correlation,
                        existing.ml_probability
                    ] if s is not None]
                    existing.score = sum(scores) / len(scores) if scores else 0.0
                else:
                    # Create new candidate
                    disease = Disease(
                        disease_id=result.disease_id,
                        name=result.disease_id.replace("_", " ").title()
                    )
                    
                    candidate = RepurposingCandidate(
                        drug=drug,
                        disease=disease,
                        score=abs(result.connectivity_score),  # Negative is good
                        evidence_level=EvidenceLevel.MODERATE,
                        methods_used=[RepurposingMethod.SIGNATURE_MATCHING],
                        signature_correlation=result.connectivity_score
                    )
                    candidates.append(candidate)
        
        # 3. ML Prediction
        if RepurposingMethod.ML_PREDICTION in pipeline.methods:
            logger.info(f"Running ML prediction for {drug.drug_id}")
            # Predict for all unique diseases found so far
            disease_ids = list(set(c.disease.disease_id for c in candidates))
            
            for disease_id in disease_ids[:top_k * 2]:  # Limit for performance
                ml_result = self.ml_predictor.predict(drug.drug_id, disease_id)
                
                # Find existing candidate
                existing = next(
                    (c for c in candidates if c.disease.disease_id == disease_id),
                    None
                )
                
                if existing:
                    existing.ml_probability = ml_result.probability
                    existing.methods_used.append(RepurposingMethod.ML_PREDICTION)
                    # Recalculate aggregated score
                    scores = [s for s in [
                        existing.network_proximity,
                        abs(existing.signature_correlation) if existing.signature_correlation else None,
                        existing.ml_probability
                    ] if s is not None]
                    existing.score = sum(scores) / len(scores) if scores else 0.0
        
        # 4. Update evidence levels based on number of methods
        for candidate in candidates:
            candidate.evidence_level = self._determine_evidence_level_from_methods(
                candidate.methods_used
            )
        
        # 5. PBPK Integration (TODO - integrate with existing PBPK system)
        if pipeline.include_pbpk:
            logger.info("PBPK integration placeholder - TODO")
            # TODO: Call PBPK dose optimizer for top candidates
        
        # 6. Toxicity Assessment (TODO - integrate with existing toxicology)
        if pipeline.include_toxicity:
            logger.info("Toxicity assessment placeholder - TODO")
            # TODO: Query TDC toxicity data
        
        # 7. Rank and filter
        candidates.sort(key=lambda x: -x.score)
        
        # Filter by min score
        candidates = [c for c in candidates if c.score >= pipeline.min_score]
        
        return candidates[:pipeline.max_candidates]
    
    def _determine_evidence_level(self, scores: List[float]) -> EvidenceLevel:
        """Determine evidence level from scores"""
        avg_score = sum(scores) / len(scores) if scores else 0.0
        
        if avg_score >= 0.8:
            return EvidenceLevel.STRONG
        elif avg_score >= 0.6:
            return EvidenceLevel.MODERATE
        elif avg_score >= 0.4:
            return EvidenceLevel.WEAK
        else:
            return EvidenceLevel.COMPUTATIONAL
    
    def _determine_evidence_level_from_methods(
        self, 
        methods: List[RepurposingMethod]
    ) -> EvidenceLevel:
        """Determine evidence level from number of supporting methods"""
        n_methods = len(set(methods))
        
        if n_methods >= 3:
            return EvidenceLevel.STRONG
        elif n_methods == 2:
            return EvidenceLevel.MODERATE
        elif n_methods == 1:
            return EvidenceLevel.WEAK
        else:
            return EvidenceLevel.COMPUTATIONAL


