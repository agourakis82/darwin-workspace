"""
Validation module for scientific rigor.

Provides:
- Null models (Maslov-Sneppen)
- Bootstrap confidence intervals
- Statistical significance testing
- OpenPNM transport validation (optional)
"""
from .null_models import (
    maslov_sneppen_null,
    generate_null_ensemble,
    bootstrap_metric,
    z_score_vs_null,
    validate_kec_vs_nulls
)

__all__ = [
    'maslov_sneppen_null',
    'generate_null_ensemble',
    'bootstrap_metric',
    'z_score_vs_null',
    'validate_kec_vs_nulls'
]

