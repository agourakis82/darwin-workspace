"""
DARWIN Drug Repurposing - End-to-End Pipeline
Complete workflow from data loading to validation

Author: Dr. Demetrios Chiuratto Agourakis
Date: 2025-10-19

Usage:
    # Full pipeline
    python scripts/run_drug_repurposing_pipeline.py --mode full
    
    # Training only
    python scripts/run_drug_repurposing_pipeline.py --mode train --model graphsage --epochs 100
    
    # Prediction + validation
    python scripts/run_drug_repurposing_pipeline.py --mode predict --drug "Citalopram" --top-k 100
"""

import argparse
import logging
from pathlib import Path
import sys
import json
from datetime import datetime
import torch

# Add parent directory to path
sys.path.append(str(Path(__file__).parent.parent))

from app.plugins.drug_repurposing.services.network_medicine import NetworkMedicineEngine
from app.plugins.drug_repurposing.services.signature_matching import SignatureMatchingEngine
from app.plugins.drug_repurposing.services.ml_predictor import MLRepurposingPredictor
from app.plugins.drug_repurposing.services.repurposing_orchestrator import RepurposingOrchestrator
from app.plugins.drug_repurposing.ml.train_gnn import GNNTrainer, DrugDiseaseDataset
from app.plugins.drug_repurposing.omics.multi_omics_integrator import MultiOmicsIntegrator
from app.plugins.drug_repurposing.rwe.evidence_miner import RealWorldEvidenceAggregator
from app.plugins.drug_repurposing.validation.repurposing_validator import RepurposingValidator

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class DrugRepurposingPipeline:
    """
    End-to-end drug repurposing pipeline
    
    Phases:
    1. Data loading
    2. GNN training (if needed)
    3. Prediction
    4. Validation
    5. Report generation
    """
    
    def __init__(
        self,
        data_dir: Path = Path("/mnt/e/datasets/drug-repurposing"),
        model_dir: Path = Path("/mnt/e/ml-models/drug-repurposing"),
        output_dir: Path = Path("/mnt/e/results/drug-repurposing")
    ):
        self.data_dir = Path(data_dir)
        self.model_dir = Path(model_dir)
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        # Initialize engines
        self.network_engine = NetworkMedicineEngine()
        self.signature_engine = SignatureMatchingEngine()
        self.ml_predictor = MLRepurposingPredictor()
        self.orchestrator = RepurposingOrchestrator(
            network_engine=self.network_engine,
            signature_engine=self.signature_engine,
            ml_predictor=self.ml_predictor
        )
        self.omics_integrator = MultiOmicsIntegrator(data_dir=self.data_dir / "omics")
        self.rwe_aggregator = RealWorldEvidenceAggregator()
        self.validator = RepurposingValidator(validation_data_path=self.data_dir / "validation")
        
        logger.info("Pipeline initialized")
    
    def train_gnn_model(
        self,
        model_type: str = "graphsage",
        num_epochs: int = 100,
        batch_size: int = 512,
        force_retrain: bool = False
    ):
        """
        Train GNN model for drug-disease prediction
        
        Args:
            model_type: "graphsage" | "rgcn" | "gat"
            num_epochs: Training epochs
            force_retrain: Retrain even if checkpoint exists
        """
        logger.info(f"Starting GNN training: {model_type}")
        
        # Check if model already trained
        checkpoint_path = self.model_dir / f"{model_type}_best.pt"
        
        if checkpoint_path.exists() and not force_retrain:
            logger.info(f"Model already trained: {checkpoint_path}")
            logger.info("Loading existing checkpoint...")
            self.ml_predictor.load_pretrained_model(str(checkpoint_path))
            return
        
        # Load datasets
        train_dataset = DrugDiseaseDataset(self.data_dir, split="train")
        val_dataset = DrugDiseaseDataset(self.data_dir, split="val")
        
        # Initialize trainer
        trainer = GNNTrainer(
            model_type=model_type,
            hidden_dim=256,
            num_layers=3,
            learning_rate=0.001,
            batch_size=batch_size,
            num_epochs=num_epochs,
            device="cuda" if torch.cuda.is_available() else "cpu",
            checkpoint_dir=self.model_dir
        )
        
        # Train
        logger.info(f"Training on device: {trainer.device}")
        trainer.train(train_dataset, val_dataset, early_stopping_patience=20)
        
        # Load best model
        self.ml_predictor.load_pretrained_model(str(checkpoint_path))
        logger.info("Training complete!")
    
    def predict_candidates(
        self,
        drug_name: str,
        drug_id: str = None,
        methods: list = None,
        top_k: int = 100,
        include_omics: bool = True,
        include_rwe: bool = True
    ) -> list:
        """
        Predict drug repurposing candidates
        
        Args:
            drug_name: Drug name (e.g., "Citalopram")
            drug_id: Optional DrugBank ID
            methods: Which methods to use (default: all)
            top_k: Number of candidates to return
            include_omics: Include multi-omics analysis
            include_rwe: Include real-world evidence
        
        Returns:
            List of candidate predictions
        """
        logger.info(f"Predicting repurposing candidates for {drug_name}")
        
        if methods is None:
            methods = ["network_medicine", "signature_matching", "ml_prediction"]
        
        # Use orchestrator to aggregate predictions
        results = self.orchestrator.find_repurposing_candidates(
            drug_id=drug_id or f"DB_{drug_name}",
            drug_name=drug_name,
            methods=methods,
            min_score=0.5,
            max_candidates=top_k,
            include_pbpk=False,  # Can enable if needed
            include_toxicity=True
        )
        
        candidates = results.get('candidates', [])
        
        # Enrich with omics if requested
        if include_omics:
            logger.info("Enriching predictions with multi-omics data...")
            for candidate in candidates[:10]:  # Top 10 only (expensive)
                disease_id = candidate['disease']['disease_id']
                omics_result = self.omics_integrator.integrate_omics(disease_id, drug_id)
                candidate['omics_score'] = omics_result.get('fused_embedding', [0])[0] if 'fused_embedding' in omics_result else 0.5
        
        # Enrich with RWE if requested
        if include_rwe:
            logger.info("Enriching predictions with real-world evidence...")
            for candidate in candidates[:20]:  # Top 20 only
                disease_name = candidate['disease']['name']
                evidence = self.rwe_aggregator.gather_all_evidence(drug_name, disease_name)
                rwe_score = self.rwe_aggregator.calculate_evidence_score(evidence)
                candidate['rwe_score'] = rwe_score
                candidate['rwe_evidence_count'] = sum(len(v) for v in evidence.values())
        
        logger.info(f"Found {len(candidates)} candidates")
        return candidates
    
    def validate_predictions(
        self,
        predictions: list,
        validation_type: str = "retrospective"
    ):
        """
        Validate predictions
        
        Args:
            predictions: List of predictions from predict_candidates()
            validation_type: "retrospective" | "literature" | "clinical_trials" | "all"
        """
        logger.info(f"Validating predictions: {validation_type}")
        
        results = {}
        
        if validation_type in ["retrospective", "all"]:
            logger.info("Running retrospective validation...")
            retrospective_results = self.validator.retrospective_validation(
                predictions,
                known_cutoff_year=2020
            )
            results['retrospective'] = retrospective_results
            
            logger.info(
                f"Retrospective: AUC-ROC={retrospective_results.auc_roc:.3f}, "
                f"P@10={retrospective_results.precision_at_10:.3f}"
            )
        
        if validation_type in ["literature", "all"]:
            logger.info("Running literature validation...")
            literature_results = self.validator.literature_validation(
                predictions,
                self.rwe_aggregator.pubmed_miner,
                top_k=100
            )
            results['literature'] = literature_results
            
            logger.info(
                f"Literature: {literature_results.num_literature_validated}/100 validated"
            )
        
        if validation_type in ["clinical_trials", "all"]:
            logger.info("Running clinical trials validation...")
            trial_results = self.validator.clinical_trial_validation(
                predictions,
                self.rwe_aggregator.trials_miner,
                top_k=100
            )
            results['clinical_trials'] = trial_results
            
            logger.info(
                f"Clinical Trials: {trial_results.num_clinical_trial_validated}/100 validated"
            )
        
        return results
    
    def identify_novel_discoveries(self, predictions: list, min_score: float = 0.7):
        """
        Identify high-confidence novel candidates
        """
        logger.info(f"Identifying novel candidates (score > {min_score})")
        
        novel = self.validator.identify_novel_candidates(
            predictions,
            min_score=min_score,
            exclude_known=True
        )
        
        logger.info(f"Found {len(novel)} novel high-confidence candidates")
        return novel
    
    def generate_report(
        self,
        predictions: list,
        validation_results: dict,
        novel_candidates: list,
        drug_name: str
    ):
        """
        Generate comprehensive report
        """
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        report_dir = self.output_dir / f"report_{drug_name}_{timestamp}"
        report_dir.mkdir(parents=True, exist_ok=True)
        
        # Save predictions
        pred_file = report_dir / "predictions.json"
        with open(pred_file, 'w') as f:
            json.dump(predictions, f, indent=2, default=str)
        
        # Save validation results
        val_file = report_dir / "validation_results.json"
        with open(val_file, 'w') as f:
            json.dump(validation_results, f, indent=2, default=str)
        
        # Save novel candidates
        novel_file = report_dir / "novel_candidates.json"
        with open(novel_file, 'w') as f:
            json.dump(novel_candidates, f, indent=2, default=str)
        
        # Generate summary
        summary = {
            "drug_name": drug_name,
            "timestamp": timestamp,
            "num_predictions": len(predictions),
            "num_novel_candidates": len(novel_candidates),
            "validation_summary": {
                k: {
                    "auc_roc": v.auc_roc if hasattr(v, 'auc_roc') else 0,
                    "precision_at_10": v.precision_at_10 if hasattr(v, 'precision_at_10') else 0
                }
                for k, v in validation_results.items()
            },
            "top_10_novel": novel_candidates[:10]
        }
        
        summary_file = report_dir / "summary.json"
        with open(summary_file, 'w') as f:
            json.dump(summary, f, indent=2, default=str)
        
        logger.info(f"Report generated: {report_dir}")
        return report_dir
    
    def run_full_pipeline(
        self,
        drug_name: str,
        train_model: bool = False,
        model_type: str = "graphsage"
    ):
        """
        Run complete end-to-end pipeline
        """
        logger.info("="*60)
        logger.info(f"DRUG REPURPOSING PIPELINE: {drug_name}")
        logger.info("="*60)
        
        # Phase 1: Training (if needed)
        if train_model:
            self.train_gnn_model(model_type=model_type)
        
        # Phase 2: Prediction
        logger.info("\nPhase 2: Prediction")
        predictions = self.predict_candidates(
            drug_name=drug_name,
            top_k=200,
            include_omics=True,
            include_rwe=True
        )
        
        # Phase 3: Validation
        logger.info("\nPhase 3: Validation")
        validation_results = self.validate_predictions(predictions, validation_type="all")
        
        # Phase 4: Novel discoveries
        logger.info("\nPhase 4: Novel Discovery Identification")
        novel_candidates = self.identify_novel_discoveries(predictions, min_score=0.7)
        
        # Phase 5: Report generation
        logger.info("\nPhase 5: Report Generation")
        report_dir = self.generate_report(
            predictions,
            validation_results,
            novel_candidates,
            drug_name
        )
        
        logger.info("="*60)
        logger.info("PIPELINE COMPLETE!")
        logger.info(f"Report: {report_dir}")
        logger.info("="*60)


def main():
    parser = argparse.ArgumentParser(description="DARWIN Drug Repurposing Pipeline")
    parser.add_argument("--mode", type=str, default="full",
                       choices=["full", "train", "predict", "validate"],
                       help="Pipeline mode")
    parser.add_argument("--drug", type=str, default="Citalopram",
                       help="Drug name for prediction")
    parser.add_argument("--model", type=str, default="graphsage",
                       choices=["graphsage", "rgcn", "gat"],
                       help="GNN model type")
    parser.add_argument("--epochs", type=int, default=100,
                       help="Training epochs")
    parser.add_argument("--top-k", type=int, default=100,
                       help="Number of candidates to predict")
    parser.add_argument("--data-dir", type=str,
                       default="/mnt/f/datasets/drug-repurposing",  # Will be /mnt/e after NVMe
                       help="Data directory")
    parser.add_argument("--model-dir", type=str,
                       default="/mnt/f/ml-models/drug-repurposing",
                       help="Model directory")
    parser.add_argument("--output-dir", type=str,
                       default="/mnt/f/results/drug-repurposing",
                       help="Output directory")
    
    args = parser.parse_args()
    
    # Initialize pipeline
    pipeline = DrugRepurposingPipeline(
        data_dir=Path(args.data_dir),
        model_dir=Path(args.model_dir),
        output_dir=Path(args.output_dir)
    )
    
    if args.mode == "full":
        pipeline.run_full_pipeline(args.drug, train_model=True, model_type=args.model)
    elif args.mode == "train":
        pipeline.train_gnn_model(args.model, args.epochs)
    elif args.mode == "predict":
        predictions = pipeline.predict_candidates(args.drug, top_k=args.top_k)
        print(json.dumps(predictions[:10], indent=2, default=str))
    elif args.mode == "validate":
        # Load predictions from file
        logger.info("Validation mode requires existing predictions")


if __name__ == "__main__":
    main()



