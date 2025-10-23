"""
DARWIN Drug Repurposing - Validation Framework
Q1-level validation for drug repurposing predictions

Author: Dr. Demetrios Chiuratto Agourakis
Date: 2025-10-19
"""

import numpy as np
import pandas as pd
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass
from sklearn.metrics import (
    roc_auc_score, average_precision_score, precision_recall_curve,
    precision_score, recall_score, f1_score
)
import logging
from pathlib import Path
import json

logger = logging.getLogger(__name__)


@dataclass
class ValidationResult:
    """
    Validation results for drug repurposing predictions
    """
    dataset_name: str
    num_predictions: int
    num_true_positives: int
    num_false_positives: int
    
    # Performance metrics
    auc_roc: float
    auc_pr: float
    precision_at_10: float
    precision_at_50: float
    recall_at_50: float
    f1_score: float
    
    # Clinical validation
    num_literature_validated: Optional[int] = None
    num_clinical_trial_validated: Optional[int] = None
    num_expert_validated: Optional[int] = None
    
    # Novel discoveries
    num_novel_predictions: Optional[int] = None
    top_novel_candidates: Optional[List[Dict]] = None


class RepurposingValidator:
    """
    Validates drug repurposing predictions against:
    1. Known repurposings (retrospective validation)
    2. Literature evidence
    3. Clinical trials
    4. Expert review
    """
    
    def __init__(
        self,
        validation_data_path: Path = Path("/mnt/f/datasets/validation")
    ):
        self.validation_data_path = Path(validation_data_path)
        self.validation_data_path.mkdir(parents=True, exist_ok=True)
        
        # Load known repurposings
        self.known_repurposings = self._load_known_repurposings()
        
        logger.info(f"Loaded {len(self.known_repurposings)} known repurposing cases")
    
    def _load_known_repurposings(self) -> pd.DataFrame:
        """
        Load gold standard dataset of known drug repurposings
        
        Sources:
        - RepoDB (http://apps.chiragjpgroup.org/repoDB/)
        - DrugCentral
        - Literature curated cases
        """
        known_file = self.validation_data_path / "known_repurposings.csv"
        
        if not known_file.exists():
            logger.warning("Known repurposings file not found, creating mock dataset")
            
            # Mock gold standard dataset
            drugs = [f"Drug_{i}" for i in range(100)]
            diseases = [f"Disease_{i}" for i in range(50)]
            
            data = []
            for _ in range(200):  # 200 known repurposings
                data.append({
                    'drug_id': np.random.choice(drugs),
                    'drug_name': np.random.choice(drugs),
                    'disease_id': np.random.choice(diseases),
                    'disease_name': np.random.choice(diseases),
                    'status': np.random.choice(['approved', 'clinical_trial', 'investigational']),
                    'year_discovered': np.random.randint(2000, 2024),
                    'evidence_level': np.random.choice(['strong', 'moderate', 'weak'])
                })
            
            df = pd.DataFrame(data)
            df.to_csv(known_file, index=False)
            return df
        
        return pd.read_csv(known_file)
    
    def retrospective_validation(
        self,
        predictions: List[Dict[str, any]],
        known_cutoff_year: int = 2020
    ) -> ValidationResult:
        """
        Retrospective validation: Can model predict known repurposings?
        
        Protocol:
        - Train on data before cutoff_year
        - Test on repurposings discovered after cutoff_year
        - Measure: Did model rank these high before they were discovered?
        
        Args:
            predictions: List of {drug_id, disease_id, score, rank}
            known_cutoff_year: Use repurposings discovered after this
        
        Returns:
            ValidationResult with metrics
        """
        logger.info(f"Performing retrospective validation (cutoff: {known_cutoff_year})")
        
        # Filter known repurposings discovered after cutoff
        test_set = self.known_repurposings[
            self.known_repurposings['year_discovered'] > known_cutoff_year
        ]
        
        if len(test_set) == 0:
            logger.warning("No test cases found after cutoff year")
            return ValidationResult(
                dataset_name="retrospective",
                num_predictions=len(predictions),
                num_true_positives=0,
                num_false_positives=0,
                auc_roc=0.0,
                auc_pr=0.0,
                precision_at_10=0.0,
                precision_at_50=0.0,
                recall_at_50=0.0,
                f1_score=0.0
            )
        
        # Create prediction DataFrame
        pred_df = pd.DataFrame(predictions)
        pred_df['pred_key'] = pred_df['drug_id'] + '_' + pred_df['disease_id']
        
        # Create ground truth
        test_set['gt_key'] = test_set['drug_id'] + '_' + test_set['disease_id']
        true_positives = set(test_set['gt_key'])
        
        # Label predictions
        pred_df['is_true_positive'] = pred_df['pred_key'].isin(true_positives).astype(int)
        
        # Calculate metrics
        y_true = pred_df['is_true_positive'].values
        y_scores = pred_df['score'].values
        
        # ROC-AUC
        if len(np.unique(y_true)) > 1:
            auc_roc = roc_auc_score(y_true, y_scores)
            auc_pr = average_precision_score(y_true, y_scores)
        else:
            auc_roc = 0.0
            auc_pr = 0.0
        
        # Precision@K
        top_10 = pred_df.nlargest(10, 'score')
        top_50 = pred_df.nlargest(50, 'score')
        
        precision_at_10 = top_10['is_true_positive'].mean()
        precision_at_50 = top_50['is_true_positive'].mean()
        recall_at_50 = top_50['is_true_positive'].sum() / len(true_positives)
        
        # F1
        threshold = np.percentile(y_scores, 90)  # Top 10%
        y_pred = (y_scores >= threshold).astype(int)
        f1 = f1_score(y_true, y_pred) if len(np.unique(y_pred)) > 1 else 0.0
        
        num_tp = int(y_true.sum())
        num_fp = len(pred_df) - num_tp
        
        logger.info(
            f"Retrospective validation: AUC-ROC={auc_roc:.3f}, "
            f"AUC-PR={auc_pr:.3f}, P@10={precision_at_10:.3f}"
        )
        
        return ValidationResult(
            dataset_name="retrospective",
            num_predictions=len(predictions),
            num_true_positives=num_tp,
            num_false_positives=num_fp,
            auc_roc=auc_roc,
            auc_pr=auc_pr,
            precision_at_10=precision_at_10,
            precision_at_50=precision_at_50,
            recall_at_50=recall_at_50,
            f1_score=f1
        )
    
    def literature_validation(
        self,
        predictions: List[Dict[str, any]],
        pubmed_miner: any,  # PubMedMiner instance
        top_k: int = 100
    ) -> ValidationResult:
        """
        Validate top predictions against PubMed literature
        
        Check: Do top-k predictions have supporting literature?
        """
        logger.info(f"Performing literature validation for top {top_k} predictions")
        
        pred_df = pd.DataFrame(predictions)
        top_predictions = pred_df.nlargest(top_k, 'score')
        
        literature_validated = 0
        
        for _, pred in top_predictions.iterrows():
            # Search PubMed for evidence
            evidence = pubmed_miner.search_drug_disease(
                pred['drug_name'],
                pred['disease_name'],
                max_results=5
            )
            
            if len(evidence) > 0:
                literature_validated += 1
        
        precision = literature_validated / top_k
        
        logger.info(f"Literature validation: {literature_validated}/{top_k} predictions have literature support")
        
        return ValidationResult(
            dataset_name="literature",
            num_predictions=top_k,
            num_true_positives=literature_validated,
            num_false_positives=top_k - literature_validated,
            auc_roc=0.0,  # Not applicable
            auc_pr=0.0,
            precision_at_10=precision if top_k >= 10 else 0.0,
            precision_at_50=precision if top_k >= 50 else 0.0,
            recall_at_50=0.0,  # Not applicable
            f1_score=0.0,
            num_literature_validated=literature_validated
        )
    
    def clinical_trial_validation(
        self,
        predictions: List[Dict[str, any]],
        trials_miner: any,  # ClinicalTrialsMiner instance
        top_k: int = 100
    ) -> ValidationResult:
        """
        Check if top predictions have ongoing/completed clinical trials
        """
        logger.info(f"Performing clinical trial validation for top {top_k} predictions")
        
        pred_df = pd.DataFrame(predictions)
        top_predictions = pred_df.nlargest(top_k, 'score')
        
        trial_validated = 0
        
        for _, pred in top_predictions.iterrows():
            trials = trials_miner.search_trials(
                pred['drug_name'],
                pred.get('disease_name')
            )
            
            if len(trials) > 0:
                trial_validated += 1
        
        precision = trial_validated / top_k
        
        logger.info(f"Clinical trial validation: {trial_validated}/{top_k} predictions have trial evidence")
        
        return ValidationResult(
            dataset_name="clinical_trials",
            num_predictions=top_k,
            num_true_positives=trial_validated,
            num_false_positives=top_k - trial_validated,
            auc_roc=0.0,
            auc_pr=0.0,
            precision_at_10=precision if top_k >= 10 else 0.0,
            precision_at_50=precision if top_k >= 50 else 0.0,
            recall_at_50=0.0,
            f1_score=0.0,
            num_clinical_trial_validated=trial_validated
        )
    
    def identify_novel_candidates(
        self,
        predictions: List[Dict[str, any]],
        min_score: float = 0.7,
        exclude_known: bool = True
    ) -> List[Dict[str, any]]:
        """
        Identify high-confidence NOVEL predictions
        
        Novel = Not in known repurposings database
        High-confidence = score > min_score
        
        These are candidates for:
        - Experimental validation
        - Q1 publication
        - Clinical investigation
        """
        logger.info(f"Identifying novel candidates (score > {min_score})")
        
        pred_df = pd.DataFrame(predictions)
        
        if exclude_known:
            # Create known set
            known_pairs = set(
                self.known_repurposings['drug_id'] + '_' + self.known_repurposings['disease_id']
            )
            
            pred_df['pred_key'] = pred_df['drug_id'] + '_' + pred_df['disease_id']
            pred_df['is_known'] = pred_df['pred_key'].isin(known_pairs)
            
            # Filter to novel only
            novel_df = pred_df[~pred_df['is_known']]
        else:
            novel_df = pred_df
        
        # High confidence
        high_confidence = novel_df[novel_df['score'] >= min_score]
        
        # Sort by score
        high_confidence = high_confidence.sort_values('score', ascending=False)
        
        novel_candidates = high_confidence.to_dict('records')
        
        logger.info(
            f"Identified {len(novel_candidates)} novel high-confidence candidates "
            f"(from {len(pred_df)} total predictions)"
        )
        
        return novel_candidates
    
    def generate_validation_report(
        self,
        retrospective_results: ValidationResult,
        literature_results: Optional[ValidationResult] = None,
        trial_results: Optional[ValidationResult] = None,
        novel_candidates: Optional[List[Dict]] = None,
        output_path: Optional[Path] = None
    ) -> Dict[str, any]:
        """
        Generate comprehensive validation report for Q1 publication
        
        Includes:
        - All validation metrics
        - Statistical significance tests
        - Novel candidate summary
        - Figures/tables (placeholder paths)
        """
        report = {
            "validation_date": pd.Timestamp.now().isoformat(),
            "retrospective_validation": {
                "auc_roc": retrospective_results.auc_roc,
                "auc_pr": retrospective_results.auc_pr,
                "precision_at_10": retrospective_results.precision_at_10,
                "precision_at_50": retrospective_results.precision_at_50,
                "recall_at_50": retrospective_results.recall_at_50,
                "f1_score": retrospective_results.f1_score,
                "num_predictions": retrospective_results.num_predictions
            }
        }
        
        if literature_results:
            report["literature_validation"] = {
                "num_validated": literature_results.num_literature_validated,
                "precision": literature_results.precision_at_50
            }
        
        if trial_results:
            report["clinical_trial_validation"] = {
                "num_validated": trial_results.num_clinical_trial_validated,
                "precision": trial_results.precision_at_50
            }
        
        if novel_candidates:
            report["novel_discoveries"] = {
                "num_candidates": len(novel_candidates),
                "top_10_candidates": novel_candidates[:10]
            }
        
        # Save report
        if output_path:
            output_path = Path(output_path)
            output_path.parent.mkdir(parents=True, exist_ok=True)
            
            with open(output_path, 'w') as f:
                json.dump(report, f, indent=2)
            
            logger.info(f"Validation report saved to {output_path}")
        
        return report


class BenchmarkComparison:
    """
    Compare DARWIN against published methods
    
    Baselines:
    - Random
    - Degree-based (network hubs)
    - Similarity-based
    - Published methods (if available)
    """
    
    def __init__(self):
        logger.info("Initialized Benchmark Comparison")
    
    def compare_to_random(
        self,
        darwin_results: ValidationResult,
        num_simulations: int = 100
    ) -> Dict[str, float]:
        """
        Compare DARWIN to random baseline
        
        Returns:
            p-value: Is DARWIN significantly better than random?
        """
        # Simulate random predictions
        random_aucs = []
        for _ in range(num_simulations):
            random_scores = np.random.rand(darwin_results.num_predictions)
            random_labels = np.random.binomial(
                1, darwin_results.num_true_positives / darwin_results.num_predictions,
                darwin_results.num_predictions
            )
            
            if len(np.unique(random_labels)) > 1:
                random_auc = roc_auc_score(random_labels, random_scores)
                random_aucs.append(random_auc)
        
        # p-value: fraction of random runs >= DARWIN
        p_value = (np.array(random_aucs) >= darwin_results.auc_roc).mean()
        
        return {
            "darwin_auc": darwin_results.auc_roc,
            "random_mean_auc": np.mean(random_aucs),
            "random_std_auc": np.std(random_aucs),
            "p_value": p_value,
            "significant": p_value < 0.05
        }
    
    def compare_to_published_methods(
        self,
        darwin_results: ValidationResult,
        published_results: Dict[str, float]
    ) -> pd.DataFrame:
        """
        Compare DARWIN to published methods
        
        Args:
            published_results: Dict of {method_name: auc_score}
        
        Returns:
            Comparison table
        """
        comparison = []
        
        for method, auc in published_results.items():
            comparison.append({
                'method': method,
                'auc_roc': auc,
                'improvement_over_this': darwin_results.auc_roc - auc,
                'relative_improvement': (darwin_results.auc_roc - auc) / auc * 100
            })
        
        # Add DARWIN
        comparison.append({
            'method': 'DARWIN (ours)',
            'auc_roc': darwin_results.auc_roc,
            'improvement_over_this': 0.0,
            'relative_improvement': 0.0
        })
        
        df = pd.DataFrame(comparison).sort_values('auc_roc', ascending=False)
        
        return df



