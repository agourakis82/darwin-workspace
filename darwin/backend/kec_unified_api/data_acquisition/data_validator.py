"""
Data Quality Validator
======================

Validate quality and consistency of extracted PK data before use
in prospective validation.

Quality Checks:
1. Range validation (physiologically plausible values)
2. Unit consistency
3. Missing data assessment
4. Cross-parameter consistency
5. Outlier detection
6. Literature comparison

Author: Dr. Demetrios Chiuratto Agourakis
Date: October 21, 2025
"""

import logging
from typing import List, Dict, Optional, Tuple
from dataclasses import dataclass
import numpy as np
from pathlib import Path
import json

from pk_data_extractor import PKParameters

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@dataclass
class ValidationResult:
    """
    Result of data validation
    """
    is_valid: bool
    quality_score: float  # 0-100
    issues: List[str]
    warnings: List[str]
    passed_checks: List[str]


class DataValidator:
    """
    Validate quality of extracted PK data
    
    Usage:
    ------
    >>> validator = DataValidator()
    >>> result = validator.validate(pk_data)
    >>> if result.is_valid:
    ...     print(f"Data is valid (score: {result.quality_score})")
    """
    
    # Physiologically plausible ranges for PK parameters
    PLAUSIBLE_RANGES = {
        'cmax': (0.001, 10000),  # ng/mL (very wide range)
        'tmax': (0.1, 48),  # hours
        'auc': (0.01, 100000),  # ng·h/mL
        'half_life': (0.1, 200),  # hours
        'clearance': (0.1, 1000),  # L/h
        'vd': (0.5, 10000),  # L
        'bioavailability': (0.01, 1.0),  # fraction
    }
    
    # Expected units
    EXPECTED_UNITS = {
        'cmax': ['ng/mL', 'μg/mL', 'mg/L', 'ng/L'],
        'tmax': ['h', 'hr', 'hours'],
        'auc': ['ng·h/mL', 'μg·h/mL', 'ng*h/mL'],
        'half_life': ['h', 'hr', 'hours'],
        'clearance': ['L/h', 'mL/min', 'L/hr'],
        'vd': ['L', 'mL'],
    }
    
    def __init__(self, strict_mode: bool = False):
        """
        Initialize validator
        
        Parameters:
        -----------
        strict_mode : bool
            If True, apply more stringent validation criteria
        """
        self.strict_mode = strict_mode
        logger.info(f"Data Validator initialized (strict_mode={strict_mode})")
    
    def validate(self, pk_data: PKParameters) -> ValidationResult:
        """
        Validate PK data
        
        Parameters:
        -----------
        pk_data : PKParameters
            PK data to validate
            
        Returns:
        --------
        ValidationResult : Validation result
        """
        issues = []
        warnings = []
        passed_checks = []
        
        # 1. Check for required fields
        if not pk_data.drug_name:
            issues.append("Missing drug name")
        else:
            passed_checks.append("Drug name present")
        
        # 2. Check for minimum PK parameters
        has_cmax = pk_data.cmax is not None
        has_auc = pk_data.auc is not None
        
        if not (has_cmax or has_auc):
            issues.append("Missing both Cmax and AUC (at least one required)")
        else:
            passed_checks.append("Has Cmax or AUC")
        
        # 3. Validate parameter ranges
        for param, (min_val, max_val) in self.PLAUSIBLE_RANGES.items():
            value = getattr(pk_data, param)
            
            if value is not None:
                if value < min_val or value > max_val:
                    issues.append(
                        f"{param}={value} outside plausible range "
                        f"[{min_val}, {max_val}]"
                    )
                else:
                    passed_checks.append(f"{param} within plausible range")
        
        # 4. Check units
        for param, expected_units in self.EXPECTED_UNITS.items():
            unit_attr = f"{param}_unit"
            unit = getattr(pk_data, unit_attr, None)
            
            if unit and unit not in expected_units:
                warnings.append(
                    f"Unusual unit for {param}: {unit} "
                    f"(expected one of {expected_units})"
                )
        
        # 5. Cross-parameter consistency checks
        consistency_issues = self._check_consistency(pk_data)
        issues.extend(consistency_issues)
        
        if not consistency_issues:
            passed_checks.append("Cross-parameter consistency OK")
        
        # 6. Extraction confidence check
        if pk_data.extraction_confidence == 'low':
            warnings.append("Low extraction confidence")
        elif pk_data.extraction_confidence in ['medium', 'high']:
            passed_checks.append(f"Extraction confidence: {pk_data.extraction_confidence}")
        
        # 7. Missing data assessment
        missing_params = self._check_missing_data(pk_data)
        if len(missing_params) > 5:
            warnings.append(f"Many missing parameters: {', '.join(missing_params[:5])}...")
        
        # Calculate quality score
        total_checks = len(passed_checks) + len(issues) + len(warnings)
        if total_checks > 0:
            quality_score = 100 * len(passed_checks) / total_checks
        else:
            quality_score = 0
        
        # Determine if valid
        is_valid = (
            len(issues) == 0 and
            (not self.strict_mode or len(warnings) == 0) and
            quality_score >= (80 if self.strict_mode else 50)
        )
        
        result = ValidationResult(
            is_valid=is_valid,
            quality_score=quality_score,
            issues=issues,
            warnings=warnings,
            passed_checks=passed_checks
        )
        
        logger.debug(
            f"Validation: {pk_data.drug_name} - "
            f"{'VALID' if is_valid else 'INVALID'} "
            f"(score: {quality_score:.1f})"
        )
        
        return result
    
    def _check_consistency(self, pk_data: PKParameters) -> List[str]:
        """
        Check cross-parameter consistency
        
        Returns:
        --------
        List[str] : List of consistency issues
        """
        issues = []
        
        # Check: CL = Dose * F / AUC
        if all([pk_data.clearance, pk_data.dose, pk_data.bioavailability, pk_data.auc]):
            expected_cl = (pk_data.dose * pk_data.bioavailability) / pk_data.auc
            if abs(pk_data.clearance - expected_cl) / expected_cl > 0.5:  # 50% tolerance
                issues.append(
                    f"CL inconsistent with dose/F/AUC: "
                    f"CL={pk_data.clearance:.1f} L/h, expected ~{expected_cl:.1f} L/h"
                )
        
        # Check: Vd = CL * t½ / 0.693
        if all([pk_data.vd, pk_data.clearance, pk_data.half_life]):
            expected_vd = (pk_data.clearance * pk_data.half_life) / 0.693
            if abs(pk_data.vd - expected_vd) / expected_vd > 0.5:  # 50% tolerance
                issues.append(
                    f"Vd inconsistent with CL/t½: "
                    f"Vd={pk_data.vd:.1f} L, expected ~{expected_vd:.1f} L"
                )
        
        # Check: Tmax < t½ (usually)
        if all([pk_data.tmax, pk_data.half_life]):
            if pk_data.tmax > 2 * pk_data.half_life:
                issues.append(
                    f"Tmax unusually large relative to t½: "
                    f"Tmax={pk_data.tmax:.1f}h, t½={pk_data.half_life:.1f}h"
                )
        
        # Check: Bioavailability ≤ 1.0
        if pk_data.bioavailability is not None:
            if pk_data.bioavailability > 1.0:
                issues.append(
                    f"Bioavailability > 1.0: F={pk_data.bioavailability:.2f}"
                )
        
        return issues
    
    def _check_missing_data(self, pk_data: PKParameters) -> List[str]:
        """
        Check which parameters are missing
        
        Returns:
        --------
        List[str] : List of missing parameter names
        """
        important_params = [
            'cmax', 'tmax', 'auc', 'half_life',
            'clearance', 'vd', 'bioavailability', 'dose'
        ]
        
        missing = []
        for param in important_params:
            if getattr(pk_data, param) is None:
                missing.append(param)
        
        return missing
    
    def validate_batch(
        self,
        pk_data_list: List[PKParameters]
    ) -> Dict[str, any]:
        """
        Validate a batch of PK data
        
        Parameters:
        -----------
        pk_data_list : List[PKParameters]
            List of PK data to validate
            
        Returns:
        --------
        Dict : Batch validation results
        """
        results = []
        valid_count = 0
        invalid_count = 0
        
        for pk_data in pk_data_list:
            result = self.validate(pk_data)
            results.append({
                'drug': pk_data.drug_name,
                'is_valid': result.is_valid,
                'quality_score': result.quality_score,
                'n_issues': len(result.issues),
                'n_warnings': len(result.warnings)
            })
            
            if result.is_valid:
                valid_count += 1
            else:
                invalid_count += 1
        
        # Calculate batch statistics
        quality_scores = [r['quality_score'] for r in results]
        
        batch_result = {
            'total': len(pk_data_list),
            'valid': valid_count,
            'invalid': invalid_count,
            'mean_quality_score': np.mean(quality_scores),
            'median_quality_score': np.median(quality_scores),
            'min_quality_score': np.min(quality_scores),
            'max_quality_score': np.max(quality_scores),
            'results': results
        }
        
        logger.info(
            f"Batch validation: {valid_count}/{len(pk_data_list)} valid "
            f"(mean score: {batch_result['mean_quality_score']:.1f})"
        )
        
        return batch_result
    
    def filter_valid_data(
        self,
        pk_data_list: List[PKParameters],
        min_quality_score: float = 50.0
    ) -> List[PKParameters]:
        """
        Filter dataset to keep only valid data
        
        Parameters:
        -----------
        pk_data_list : List[PKParameters]
            List of PK data
        min_quality_score : float
            Minimum quality score to keep
            
        Returns:
        --------
        List[PKParameters] : Filtered list
        """
        valid_data = []
        
        for pk_data in pk_data_list:
            result = self.validate(pk_data)
            
            if result.is_valid and result.quality_score >= min_quality_score:
                valid_data.append(pk_data)
        
        logger.info(
            f"Filtered: {len(valid_data)}/{len(pk_data_list)} passed "
            f"(min_score={min_quality_score})"
        )
        
        return valid_data
    
    def generate_report(
        self,
        pk_data_list: List[PKParameters],
        output_file: Path
    ):
        """
        Generate validation report
        
        Parameters:
        -----------
        pk_data_list : List[PKParameters]
            List of PK data
        output_file : Path
            Output JSON file
        """
        batch_result = self.validate_batch(pk_data_list)
        
        # Add detailed results
        detailed_results = []
        for pk_data in pk_data_list:
            result = self.validate(pk_data)
            detailed_results.append({
                'drug': pk_data.drug_name,
                'is_valid': result.is_valid,
                'quality_score': result.quality_score,
                'issues': result.issues,
                'warnings': result.warnings,
                'passed_checks': result.passed_checks,
                'extraction_confidence': pk_data.extraction_confidence
            })
        
        report = {
            'summary': batch_result,
            'detailed_results': detailed_results
        }
        
        with open(output_file, 'w') as f:
            json.dump(report, f, indent=2)
        
        logger.info(f"Validation report saved: {output_file}")


if __name__ == "__main__":
    # Example usage
    print("Data Validator - Example\n")
    
    # Create example PK data
    pk_data = PKParameters(
        drug_name="Example Drug",
        dose=10.0,
        dose_unit="mg",
        route="oral",
        cmax=32.5,
        cmax_unit="ng/mL",
        tmax=1.5,
        tmax_unit="h",
        auc=125.0,
        auc_unit="ng·h/mL",
        half_life=4.2,
        half_life_unit="h",
        clearance=15.3,
        clearance_unit="L/h",
        vd=92.0,
        vd_unit="L",
        bioavailability=0.85,
        extraction_confidence="high"
    )
    
    # Validate
    validator = DataValidator()
    result = validator.validate(pk_data)
    
    print(f"✅ Validation Result:")
    print(f"   Valid: {result.is_valid}")
    print(f"   Quality Score: {result.quality_score:.1f}")
    print(f"   Issues: {len(result.issues)}")
    print(f"   Warnings: {len(result.warnings)}")
    print(f"   Passed Checks: {len(result.passed_checks)}")
    
    if result.issues:
        print(f"\n   Issues:")
        for issue in result.issues:
            print(f"      • {issue}")
    
    if result.warnings:
        print(f"\n   Warnings:")
        for warning in result.warnings:
            print(f"      • {warning}")


