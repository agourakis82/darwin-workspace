"""
Integration tests for Drug Repurposing module
Tests end-to-end workflows

Author: Dr. Demetrios Chiuratto Agourakis
Date: 2025-10-19
"""

import pytest
import sys
from pathlib import Path

# Add parent directory to path
sys.path.append(str(Path(__file__).parent.parent))

from app.plugins.drug_repurposing.services.network_medicine import NetworkMedicineEngine
from app.plugins.drug_repurposing.services.signature_matching import SignatureMatchingEngine
from app.plugins.drug_repurposing.services.ml_predictor import MLRepurposingPredictor
from app.plugins.drug_repurposing.services.repurposing_orchestrator import RepurposingOrchestrator
from app.plugins.drug_repurposing.omics.multi_omics_integrator import MultiOmicsIntegrator
from app.plugins.drug_repurposing.rwe.evidence_miner import (
    FAERSMiner, PubMedMiner, ClinicalTrialsMiner, RealWorldEvidenceAggregator
)
from app.plugins.drug_repurposing.validation.repurposing_validator import (
    RepurposingValidator, BenchmarkComparison
)


class TestNetworkMedicineIntegration:
    """Test Network Medicine engine"""
    
    def test_network_proximity_calculation(self):
        engine = NetworkMedicineEngine()
        
        # Mock drug and disease targets
        drug_targets = ["TP53", "BRCA1", "KRAS"]
        disease_genes = ["EGFR", "BRCA2", "TP53"]
        
        result = engine.calculate_network_proximity(drug_targets, disease_genes)
        
        assert result is not None
        assert 'proximity_score' in result
        assert 0 <= result['proximity_score'] <= 1
        assert 'shared_targets' in result
    
    def test_random_walk_with_restart(self):
        engine = NetworkMedicineEngine()
        
        seed_genes = ["TP53", "BRCA1"]
        result = engine.random_walk_with_restart(seed_genes, alpha=0.85, max_iter=100)
        
        assert result is not None
        assert len(result) > 0
        assert all(0 <= score <= 1 for score in result.values())


class TestSignatureMatchingIntegration:
    """Test Signature Matching engine"""
    
    def test_connectivity_map_score(self):
        engine = SignatureMatchingEngine()
        
        # Mock gene signatures
        disease_signature = {"TP53": 2.5, "BRCA1": -1.8, "KRAS": 3.2}
        drug_signature = {"TP53": -2.3, "BRCA1": 1.5, "KRAS": -2.8}
        
        result = engine.compute_connectivity_score(disease_signature, drug_signature)
        
        assert result is not None
        assert 'connectivity_score' in result
        assert -1 <= result['connectivity_score'] <= 1
    
    def test_signature_search(self):
        engine = SignatureMatchingEngine()
        
        disease_signature = {"GENE_1": 2.0, "GENE_2": -1.5}
        results = engine.search_similar_signatures(disease_signature, top_k=10)
        
        assert results is not None
        assert len(results) <= 10


class TestMLPredictorIntegration:
    """Test ML/DL predictor"""
    
    def test_ml_prediction(self):
        predictor = MLRepurposingPredictor()
        
        result = predictor.predict(
            drug_id="DB00215",
            disease_id="alzheimers_disease"
        )
        
        assert result is not None
        assert hasattr(result, 'probability')
        assert 0 <= result.probability <= 1
        assert hasattr(result, 'confidence_interval')


class TestOrchestratorIntegration:
    """Test complete orchestrator workflow"""
    
    def test_find_repurposing_candidates(self):
        # Initialize engines
        network_engine = NetworkMedicineEngine()
        signature_engine = SignatureMatchingEngine()
        ml_predictor = MLRepurposingPredictor()
        
        # Orchestrator
        orchestrator = RepurposingOrchestrator(
            network_engine=network_engine,
            signature_engine=signature_engine,
            ml_predictor=ml_predictor
        )
        
        # Find candidates
        results = orchestrator.find_repurposing_candidates(
            drug_id="DB00215",
            drug_name="Citalopram",
            methods=["network_medicine", "ml_prediction"],
            min_score=0.3,
            max_candidates=10
        )
        
        assert results is not None
        assert 'drug_name' in results
        assert 'candidates' in results
        assert len(results['candidates']) <= 10
        
        # Check candidate structure
        if len(results['candidates']) > 0:
            candidate = results['candidates'][0]
            assert 'disease' in candidate
            assert 'score' in candidate
            assert 'evidence_level' in candidate
            assert candidate['evidence_level'] in ['strong', 'moderate', 'weak']


class TestMultiOmicsIntegration:
    """Test multi-omics integration"""
    
    def test_early_integration(self):
        integrator = MultiOmicsIntegrator(integration_strategy="early")
        
        result = integrator.integrate_omics("alzheimers_disease")
        
        assert result is not None
        assert result['integration_type'] == 'early'
        assert 'features' in result
        assert len(result['features']) > 0
    
    def test_intermediate_integration(self):
        integrator = MultiOmicsIntegrator(integration_strategy="intermediate")
        
        result = integrator.integrate_omics("parkinsons_disease")
        
        assert result is not None
        assert result['integration_type'] == 'intermediate'
        assert 'embeddings' in result
        assert 'fused_embedding' in result
    
    def test_pathway_enrichment(self):
        integrator = MultiOmicsIntegrator()
        
        genes = ["TP53", "BRCA1", "KRAS", "EGFR"]
        result = integrator.pathway_enrichment_analysis(genes)
        
        assert result is not None
        assert 'enriched_pathways' in result
        assert 'query_genes' in result


class TestRealWorldEvidenceIntegration:
    """Test RWE mining"""
    
    def test_faers_mining(self):
        miner = FAERSMiner()
        
        evidences = miner.find_off_label_uses("Aspirin", min_reports=5)
        
        assert evidences is not None
        assert isinstance(evidences, list)
        
        if len(evidences) > 0:
            evidence = evidences[0]
            assert hasattr(evidence, 'source')
            assert evidence.source == "FAERS"
            assert hasattr(evidence, 'confidence')
    
    def test_pubmed_mining(self):
        miner = PubMedMiner()
        
        evidences = miner.search_drug_disease("Metformin", "Cancer", max_results=10)
        
        assert evidences is not None
        assert len(evidences) <= 10
        
        if len(evidences) > 0:
            evidence = evidences[0]
            assert evidence.source == "PubMed"
    
    def test_clinical_trials_mining(self):
        miner = ClinicalTrialsMiner()
        
        evidences = miner.search_trials("Aspirin", "Alzheimer's Disease")
        
        assert evidences is not None
        
        if len(evidences) > 0:
            evidence = evidences[0]
            assert evidence.source == "ClinicalTrials"
    
    def test_rwe_aggregator(self):
        aggregator = RealWorldEvidenceAggregator()
        
        all_evidence = aggregator.gather_all_evidence("Citalopram", "Alzheimer's Disease")
        
        assert all_evidence is not None
        assert 'faers' in all_evidence
        assert 'pubmed' in all_evidence
        assert 'clinical_trials' in all_evidence
        
        # Calculate evidence score
        score = aggregator.calculate_evidence_score(all_evidence)
        assert 0 <= score <= 1


class TestValidationIntegration:
    """Test validation framework"""
    
    def test_retrospective_validation(self):
        validator = RepurposingValidator()
        
        # Mock predictions
        predictions = [
            {
                'drug_id': f'DB{str(i).zfill(5)}',
                'disease_id': f'Disease_{i % 50}',
                'score': 0.5 + (i % 50) / 100
            }
            for i in range(100)
        ]
        
        results = validator.retrospective_validation(predictions, known_cutoff_year=2020)
        
        assert results is not None
        assert hasattr(results, 'auc_roc')
        assert hasattr(results, 'precision_at_10')
        assert 0 <= results.auc_roc <= 1
    
    def test_novel_candidate_identification(self):
        validator = RepurposingValidator()
        
        predictions = [
            {
                'drug_id': f'DB{str(i).zfill(5)}',
                'disease_id': f'Disease_{i}',
                'score': 0.8
            }
            for i in range(50)
        ]
        
        novel = validator.identify_novel_candidates(predictions, min_score=0.7)
        
        assert novel is not None
        assert isinstance(novel, list)
    
    def test_benchmark_comparison(self):
        validator = RepurposingValidator()
        benchmark = BenchmarkComparison()
        
        # Mock validation result
        from app.plugins.drug_repurposing.validation.repurposing_validator import ValidationResult
        
        darwin_results = ValidationResult(
            dataset_name="test",
            num_predictions=100,
            num_true_positives=30,
            num_false_positives=70,
            auc_roc=0.85,
            auc_pr=0.78,
            precision_at_10=0.7,
            precision_at_50=0.6,
            recall_at_50=0.5,
            f1_score=0.65
        )
        
        comparison = benchmark.compare_to_random(darwin_results, num_simulations=10)
        
        assert comparison is not None
        assert 'darwin_auc' in comparison
        assert 'random_mean_auc' in comparison
        assert 'p_value' in comparison


class TestEndToEndWorkflow:
    """Test complete end-to-end workflow"""
    
    def test_complete_drug_repurposing_workflow(self):
        """
        Test complete workflow:
        1. Network Medicine
        2. Signature Matching
        3. ML Prediction
        4. Multi-Omics
        5. RWE
        6. Validation
        """
        # 1. Initialize all engines
        network_engine = NetworkMedicineEngine()
        signature_engine = SignatureMatchingEngine()
        ml_predictor = MLRepurposingPredictor()
        orchestrator = RepurposingOrchestrator(
            network_engine=network_engine,
            signature_engine=signature_engine,
            ml_predictor=ml_predictor
        )
        
        # 2. Find candidates
        candidates = orchestrator.find_repurposing_candidates(
            drug_id="DB00215",
            drug_name="Citalopram",
            methods=["network_medicine", "ml_prediction"],
            max_candidates=20
        )
        
        assert candidates is not None
        assert len(candidates['candidates']) <= 20
        
        # 3. Enrich with multi-omics (top candidate)
        if len(candidates['candidates']) > 0:
            omics_integrator = MultiOmicsIntegrator()
            top_candidate = candidates['candidates'][0]
            disease_id = top_candidate['disease']['disease_id']
            
            omics_result = omics_integrator.integrate_omics(disease_id)
            assert omics_result is not None
        
        # 4. Gather RWE
        rwe_aggregator = RealWorldEvidenceAggregator()
        evidence = rwe_aggregator.gather_all_evidence("Citalopram", "Alzheimer's Disease")
        assert evidence is not None
        
        # 5. Validate
        validator = RepurposingValidator()
        predictions = [
            {
                'drug_id': c['drug']['drug_id'],
                'disease_id': c['disease']['disease_id'],
                'score': c['score']
            }
            for c in candidates['candidates']
        ]
        
        validation_results = validator.retrospective_validation(predictions)
        assert validation_results is not None


# Performance benchmarks
class TestPerformanceBenchmarks:
    """Benchmark tests for performance"""
    
    @pytest.mark.benchmark
    def test_orchestrator_performance(self, benchmark):
        """Benchmark orchestrator prediction speed"""
        network_engine = NetworkMedicineEngine()
        signature_engine = SignatureMatchingEngine()
        ml_predictor = MLRepurposingPredictor()
        orchestrator = RepurposingOrchestrator(
            network_engine=network_engine,
            signature_engine=signature_engine,
            ml_predictor=ml_predictor
        )
        
        result = benchmark(
            orchestrator.find_repurposing_candidates,
            drug_id="DB00215",
            drug_name="Citalopram",
            methods=["network_medicine"],
            max_candidates=10
        )
        
        assert result is not None


if __name__ == "__main__":
    pytest.main([__file__, "-v", "-s"])



