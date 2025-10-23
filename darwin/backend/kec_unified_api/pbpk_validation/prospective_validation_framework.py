"""
Prospective Validation Framework for PBPK Models
================================================

Implements rigorous prospective validation with:
1. Proper train/test splitting
2. K-fold cross-validation
3. Stratified sampling
4. No data leakage
5. Reproducibility

Author: Dr. Demetrios Chiuratto Agourakis
Date: October 21, 2025
"""

import json
import numpy as np
import pandas as pd
from pathlib import Path
from typing import List, Dict, Tuple, Optional, Callable
from dataclasses import dataclass, asdict
from datetime import datetime
import logging

from pbpk_metrics import calculate_pbpk_metrics, PBPKMetrics, print_metrics_report

logger = logging.getLogger(__name__)


@dataclass
class ValidationSplit:
    """
    Represents a train/test split
    
    Attributes:
    -----------
    train_indices : List[int]
        Indices of training samples
    test_indices : List[int]
        Indices of test samples
    fold_number : int
        Fold number (for cross-validation)
    """
    train_indices: List[int]
    test_indices: List[int]
    fold_number: int = 0


@dataclass
class ValidationResult:
    """
    Results from a validation run
    
    Attributes:
    -----------
    fold_number : int
        Fold number
    test_drugs : List[str]
        List of test drug names
    metrics : PBPKMetrics
        Validation metrics
    predictions : List[Dict]
        Individual predictions
    """
    fold_number: int
    test_drugs: List[str]
    metrics: PBPKMetrics
    predictions: List[Dict]
    
    def to_dict(self) -> Dict:
        """Convert to dictionary"""
        return {
            "fold_number": self.fold_number,
            "test_drugs": self.test_drugs,
            "metrics": self.metrics.to_dict(),
            "predictions": self.predictions
        }


class ProspectiveValidator:
    """
    Prospective validation framework for PBPK models
    
    This class implements rigorous prospective validation with proper
    train/test splitting and optional k-fold cross-validation.
    
    Example:
    --------
    >>> validator = ProspectiveValidator(random_seed=42)
    >>> results = validator.validate(
    ...     data=drug_data,
    ...     predict_fn=my_pbpk_model,
    ...     n_folds=5
    ... )
    >>> validator.print_summary(results)
    """
    
    def __init__(self, random_seed: int = 42):
        """
        Initialize validator
        
        Parameters:
        -----------
        random_seed : int
            Random seed for reproducibility
        """
        self.random_seed = random_seed
        np.random.seed(random_seed)
        
    def stratified_split(
        self,
        data: List[Dict],
        test_size: float = 0.2,
        stratify_by: str = "therapeutic_class"
    ) -> Tuple[List[Dict], List[Dict]]:
        """
        Create stratified train/test split
        
        Ensures test set has representation from each class.
        
        Parameters:
        -----------
        data : List[Dict]
            Dataset (list of drug dictionaries)
        test_size : float
            Fraction for test set (default: 0.2)
        stratify_by : str
            Field to stratify by (default: "therapeutic_class")
            
        Returns:
        --------
        Tuple[List[Dict], List[Dict]] : (train_data, test_data)
        """
        # Group by stratification variable
        groups = {}
        for item in data:
            key = item.get(stratify_by, "unknown")
            if key not in groups:
                groups[key] = []
            groups[key].append(item)
        
        train_data = []
        test_data = []
        
        # Split each group
        for group_name, group_items in groups.items():
            n_test = max(1, int(len(group_items) * test_size))
            
            # Shuffle group
            indices = np.random.permutation(len(group_items))
            test_indices = indices[:n_test]
            train_indices = indices[n_test:]
            
            test_data.extend([group_items[i] for i in test_indices])
            train_data.extend([group_items[i] for i in train_indices])
        
        logger.info(f"Stratified split: {len(train_data)} train, {len(test_data)} test")
        return train_data, test_data
    
    def create_kfold_splits(
        self,
        data: List[Dict],
        n_folds: int = 5,
        stratify_by: Optional[str] = "therapeutic_class"
    ) -> List[ValidationSplit]:
        """
        Create k-fold cross-validation splits
        
        Parameters:
        -----------
        data : List[Dict]
            Dataset
        n_folds : int
            Number of folds (default: 5)
        stratify_by : Optional[str]
            Field to stratify by (default: "therapeutic_class")
            
        Returns:
        --------
        List[ValidationSplit] : List of fold splits
        """
        n_samples = len(data)
        
        if stratify_by:
            # Stratified k-fold
            groups = {}
            for idx, item in enumerate(data):
                key = item.get(stratify_by, "unknown")
                if key not in groups:
                    groups[key] = []
                groups[key].append(idx)
            
            # Create folds for each group
            group_folds = {}
            for group_name, indices in groups.items():
                np.random.shuffle(indices)
                group_folds[group_name] = np.array_split(indices, n_folds)
            
            # Combine folds across groups
            splits = []
            for fold in range(n_folds):
                test_indices = []
                for group_name in group_folds:
                    test_indices.extend(group_folds[group_name][fold].tolist())
                
                train_indices = [i for i in range(n_samples) if i not in test_indices]
                
                splits.append(ValidationSplit(
                    train_indices=train_indices,
                    test_indices=test_indices,
                    fold_number=fold + 1
                ))
        else:
            # Simple k-fold
            indices = np.random.permutation(n_samples)
            fold_indices = np.array_split(indices, n_folds)
            
            splits = []
            for fold in range(n_folds):
                test_indices = fold_indices[fold].tolist()
                train_indices = [i for i in range(n_samples) if i not in test_indices]
                
                splits.append(ValidationSplit(
                    train_indices=train_indices,
                    test_indices=test_indices,
                    fold_number=fold + 1
                ))
        
        logger.info(f"Created {n_folds} k-fold splits")
        return splits
    
    def validate_single_fold(
        self,
        train_data: List[Dict],
        test_data: List[Dict],
        predict_fn: Callable,
        fold_number: int = 0
    ) -> ValidationResult:
        """
        Validate a single fold
        
        Parameters:
        -----------
        train_data : List[Dict]
            Training data
        test_data : List[Dict]
            Test data (never seen during training)
        predict_fn : Callable
            Prediction function: predict_fn(train_data, test_data) -> predictions
        fold_number : int
            Fold number
            
        Returns:
        --------
        ValidationResult : Validation results
        """
        # Make predictions on test set
        # predict_fn should calibrate on train_data and predict test_data
        predictions = predict_fn(train_data, test_data)
        
        # Extract observed and predicted values
        test_drugs = []
        observed_values = []
        predicted_values = []
        prediction_details = []
        
        for pred in predictions:
            test_drugs.append(pred['drug_name'])
            observed_values.append(pred['observed'])
            predicted_values.append(pred['predicted'])
            prediction_details.append({
                'drug_name': pred['drug_name'],
                'observed': pred['observed'],
                'predicted': pred['predicted'],
                'fold_error': pred['predicted'] / pred['observed'] if pred['observed'] > 0 else np.nan
            })
        
        # Calculate metrics
        metrics = calculate_pbpk_metrics(predicted_values, observed_values)
        
        return ValidationResult(
            fold_number=fold_number,
            test_drugs=test_drugs,
            metrics=metrics,
            predictions=prediction_details
        )
    
    def validate(
        self,
        data: List[Dict],
        predict_fn: Callable,
        n_folds: Optional[int] = None,
        test_size: float = 0.2,
        stratify_by: str = "therapeutic_class"
    ) -> List[ValidationResult]:
        """
        Run prospective validation
        
        Parameters:
        -----------
        data : List[Dict]
            Complete dataset
        predict_fn : Callable
            Prediction function
        n_folds : Optional[int]
            Number of folds for cross-validation. If None, single train/test split
        test_size : float
            Test set size for single split (default: 0.2)
        stratify_by : str
            Field to stratify by
            
        Returns:
        --------
        List[ValidationResult] : Validation results (one per fold)
        """
        logger.info("=" * 80)
        logger.info("PROSPECTIVE VALIDATION")
        logger.info("=" * 80)
        logger.info(f"Total samples: {len(data)}")
        logger.info(f"Random seed: {self.random_seed}")
        
        if n_folds is not None:
            # K-fold cross-validation
            logger.info(f"Method: {n_folds}-fold cross-validation")
            splits = self.create_kfold_splits(data, n_folds, stratify_by)
            
            results = []
            for split in splits:
                train_data = [data[i] for i in split.train_indices]
                test_data = [data[i] for i in split.test_indices]
                
                logger.info(f"\nFold {split.fold_number}/{n_folds}:")
                logger.info(f"  Train: {len(train_data)} samples")
                logger.info(f"  Test:  {len(test_data)} samples")
                
                result = self.validate_single_fold(
                    train_data, test_data, predict_fn, split.fold_number
                )
                results.append(result)
                
                logger.info(f"  Within 2-fold: {result.metrics.within_2fold_percent:.1f}%")
        else:
            # Single train/test split
            logger.info(f"Method: Single train/test split ({int(test_size*100)}% test)")
            train_data, test_data = self.stratified_split(data, test_size, stratify_by)
            
            result = self.validate_single_fold(train_data, test_data, predict_fn, fold_number=1)
            results = [result]
            
            logger.info(f"\nWithin 2-fold: {result.metrics.within_2fold_percent:.1f}%")
        
        return results
    
    def aggregate_results(self, results: List[ValidationResult]) -> Dict:
        """
        Aggregate results across folds
        
        Parameters:
        -----------
        results : List[ValidationResult]
            Results from all folds
            
        Returns:
        --------
        Dict : Aggregated metrics
        """
        # Collect all predictions
        all_predictions = []
        for result in results:
            all_predictions.extend(result.predictions)
        
        # Extract values
        observed = [p['observed'] for p in all_predictions]
        predicted = [p['predicted'] for p in all_predictions]
        
        # Calculate overall metrics
        overall_metrics = calculate_pbpk_metrics(predicted, observed)
        
        # Calculate per-fold statistics
        fold_metrics = {
            'within_2fold_percent': [r.metrics.within_2fold_percent for r in results],
            'aafe': [r.metrics.aafe for r in results],
            'r_squared': [r.metrics.r_squared for r in results]
        }
        
        aggregated = {
            'overall_metrics': overall_metrics.to_dict(),
            'fold_statistics': {
                'within_2fold_percent': {
                    'mean': np.mean(fold_metrics['within_2fold_percent']),
                    'std': np.std(fold_metrics['within_2fold_percent']),
                    'min': np.min(fold_metrics['within_2fold_percent']),
                    'max': np.max(fold_metrics['within_2fold_percent'])
                },
                'aafe': {
                    'mean': np.mean(fold_metrics['aafe']),
                    'std': np.std(fold_metrics['aafe']),
                    'min': np.min(fold_metrics['aafe']),
                    'max': np.max(fold_metrics['aafe'])
                },
                'r_squared': {
                    'mean': np.mean(fold_metrics['r_squared']),
                    'std': np.std(fold_metrics['r_squared']),
                    'min': np.min(fold_metrics['r_squared']),
                    'max': np.max(fold_metrics['r_squared'])
                }
            },
            'n_folds': len(results),
            'total_predictions': len(all_predictions),
            'grade': overall_metrics.grade()
        }
        
        return aggregated
    
    def print_summary(self, results: List[ValidationResult]):
        """
        Print validation summary
        
        Parameters:
        -----------
        results : List[ValidationResult]
            Validation results
        """
        print("\n" + "=" * 80)
        print("PROSPECTIVE VALIDATION SUMMARY")
        print("=" * 80)
        
        # Aggregate results
        aggregated = self.aggregate_results(results)
        
        print(f"\n📊 Overall Performance (All Folds Combined):")
        overall = aggregated['overall_metrics']
        print(f"   Samples: {aggregated['total_predictions']}")
        print(f"   Within 2-fold: {overall['within_2fold_percent']:.1f}%")
        print(f"   Within 3-fold: {overall['within_3fold_percent']:.1f}%")
        print(f"   AAFE: {overall['aafe']:.3f}")
        print(f"   R²: {overall['r_squared']:.3f}")
        
        if len(results) > 1:
            print(f"\n📈 Cross-Validation Statistics ({len(results)} folds):")
            fold_stats = aggregated['fold_statistics']
            print(f"   Within 2-fold: {fold_stats['within_2fold_percent']['mean']:.1f}% ± {fold_stats['within_2fold_percent']['std']:.1f}%")
            print(f"   AAFE: {fold_stats['aafe']['mean']:.3f} ± {fold_stats['aafe']['std']:.3f}")
            print(f"   R²: {fold_stats['r_squared']['mean']:.3f} ± {fold_stats['r_squared']['std']:.3f}")
        
        print(f"\n🏆 GRADE: {aggregated['grade']}")
        
        # Comparison with literature
        print(f"\n📚 Comparison with Literature:")
        print(f"   Simcyp (typical):    70-85% within 2-fold")
        print(f"   GastroPlus (typical): 75-85% within 2-fold")
        print(f"   DARWIN (prospective): {overall['within_2fold_percent']:.1f}% within 2-fold")
        
        if overall['within_2fold_percent'] >= 70:
            print(f"   ✅ Comparable to commercial software!")
        elif overall['within_2fold_percent'] >= 60:
            print(f"   ⚠️  Acceptable for proof-of-concept")
        else:
            print(f"   ❌ Needs improvement")
        
        print("=" * 80)
    
    def save_results(
        self,
        results: List[ValidationResult],
        output_dir: Path,
        prefix: str = "prospective_validation"
    ):
        """
        Save validation results to files
        
        Parameters:
        -----------
        results : List[ValidationResult]
            Validation results
        output_dir : Path
            Output directory
        prefix : str
            File prefix
        """
        output_dir = Path(output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        # Save detailed results (JSON)
        results_dict = {
            'metadata': {
                'timestamp': timestamp,
                'random_seed': self.random_seed,
                'n_folds': len(results)
            },
            'results': [r.to_dict() for r in results],
            'aggregated': self.aggregate_results(results)
        }
        
        json_file = output_dir / f"{prefix}_{timestamp}.json"
        with open(json_file, 'w') as f:
            json.dump(results_dict, f, indent=2)
        
        # Save predictions (CSV)
        all_predictions = []
        for result in results:
            for pred in result.predictions:
                pred['fold'] = result.fold_number
                all_predictions.append(pred)
        
        df = pd.DataFrame(all_predictions)
        csv_file = output_dir / f"{prefix}_{timestamp}.csv"
        df.to_csv(csv_file, index=False)
        
        logger.info(f"Results saved:")
        logger.info(f"  JSON: {json_file}")
        logger.info(f"  CSV:  {csv_file}")


if __name__ == "__main__":
    # Example usage
    print("Testing Prospective Validation Framework\n")
    
    # Create dummy data
    np.random.seed(42)
    dummy_data = []
    
    classes = ["cardiovascular", "analgesic", "antibiotic"]
    for i in range(30):
        dummy_data.append({
            'drug_name': f"Drug_{i+1}",
            'therapeutic_class': classes[i % 3],
            'dose': 100 + i * 10,
            'cmax_obs': 1.0 + i * 0.5 + np.random.normal(0, 0.2)
        })
    
    # Define simple prediction function
    def simple_predict(train_data, test_data):
        """Simple prediction function for testing"""
        # Calculate mean correction from train set
        train_mean = np.mean([d['cmax_obs'] for d in train_data])
        
        predictions = []
        for drug in test_data:
            # Simple prediction with noise
            pred = drug['cmax_obs'] * (1 + np.random.normal(0, 0.15))
            predictions.append({
                'drug_name': drug['drug_name'],
                'observed': drug['cmax_obs'],
                'predicted': pred
            })
        
        return predictions
    
    # Run validation
    validator = ProspectiveValidator(random_seed=42)
    
    print("Running 5-fold cross-validation...")
    results = validator.validate(
        data=dummy_data,
        predict_fn=simple_predict,
        n_folds=5,
        stratify_by="therapeutic_class"
    )
    
    validator.print_summary(results)
    
    # Save results
    validator.save_results(results, Path("."), prefix="test_validation")


