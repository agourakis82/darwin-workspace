"""
PBPK Prospective Validation Framework
======================================

Rigorous prospective validation for PBPK models following EMA/FDA guidelines.

Modules:
--------
- pbpk_metrics: Comprehensive validation metrics (within N-fold, AFE, AAFE, etc.)
- prospective_validation_framework: Train/test splitting and k-fold cross-validation
- benchmark_comparisons: Comparison with literature benchmarks (Simcyp, GastroPlus)
- run_complete_validation: Complete validation pipeline

Quick Start:
------------
>>> from pbpk_validation import ProspectiveValidator, calculate_pbpk_metrics
>>> 
>>> validator = ProspectiveValidator(random_seed=42)
>>> results = validator.validate(data=drug_data, predict_fn=my_model, n_folds=5)
>>> validator.print_summary(results)

Author: Dr. Demetrios Chiuratto Agourakis
Date: October 21, 2025
Version: 1.0.0
"""

from .pbpk_metrics import (
    calculate_pbpk_metrics,
    print_metrics_report,
    PBPKMetrics,
    calculate_fold_errors,
    within_n_fold,
    calculate_afe,
    calculate_aafe,
    calculate_gmfe
)

from .prospective_validation_framework import (
    ProspectiveValidator,
    ValidationResult,
    ValidationSplit
)

from .benchmark_comparisons import (
    BenchmarkComparator,
    BenchmarkReference,
    print_non_inferiority_test,
    non_inferiority_test,
    LITERATURE_BENCHMARKS
)

__all__ = [
    # Metrics
    'calculate_pbpk_metrics',
    'print_metrics_report',
    'PBPKMetrics',
    'calculate_fold_errors',
    'within_n_fold',
    'calculate_afe',
    'calculate_aafe',
    'calculate_gmfe',
    
    # Validation Framework
    'ProspectiveValidator',
    'ValidationResult',
    'ValidationSplit',
    
    # Benchmarking
    'BenchmarkComparator',
    'BenchmarkReference',
    'print_non_inferiority_test',
    'non_inferiority_test',
    'LITERATURE_BENCHMARKS',
]

__version__ = '1.0.0'
__author__ = 'Dr. Demetrios Chiuratto Agourakis'


