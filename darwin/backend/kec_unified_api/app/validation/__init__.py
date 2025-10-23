"""
Scientific Validation Framework
Q1 Nature/Science Standard Validation

This module provides comprehensive validation for:
- PBPK models (experimental validation, simulator benchmarks)
- ML models (GNN, Transformer benchmarks)
- DDI predictions (clinical validation)
- Statistical analysis (power analysis, multiple testing correction)
- All 8 specialized plugins

Validation follows:
- EMA PBPK guidelines
- FDA guidance documents
- Nature/Science publication standards
- CONSORT/STROBE reporting guidelines
"""

from .experimental_validation import ExperimentalValidator
from .statistical_metrics import StatisticalMetrics
from .simulator_benchmarks import SimulatorBenchmarks
from .sensitivity_analysis import SensitivityAnalyzer

__all__ = [
    'ExperimentalValidator',
    'StatisticalMetrics',
    'SimulatorBenchmarks',
    'SensitivityAnalyzer'
]

