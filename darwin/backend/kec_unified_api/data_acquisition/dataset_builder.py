"""
Dataset Builder
===============

Build standardized validation dataset from extracted and validated PK data.

Output Format:
- Compatible with prospective_validation_framework
- Standardized units
- Complete metadata
- Ready for prospective validation

Author: Dr. Demetrios Chiuratto Agourakis
Date: October 21, 2025
"""

import logging
from pathlib import Path
from typing import List, Dict, Optional
import json
import pandas as pd
from dataclasses import dataclass
import numpy as np

from pk_data_extractor import PKParameters
from data_validator import DataValidator

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@dataclass
class StandardizedDrug:
    """
    Standardized drug data for validation
    """
    # Required fields
    drug_name: str
    dose: float  # mg
    cmax_obs: float  # ng/mL
    
    # Recommended fields
    therapeutic_class: Optional[str] = None
    route: str = "oral"
    tmax_obs: Optional[float] = None  # h
    auc_obs: Optional[float] = None  # ng·h/mL
    
    # Optional fields (if available)
    CL_lit: Optional[float] = None  # L/h
    Vd_lit: Optional[float] = None  # L
    fu: Optional[float] = None  # fraction unbound
    half_life: Optional[float] = None  # h
    bioavailability: Optional[float] = None  # fraction
    
    # Metadata
    source: Optional[str] = None
    quality_score: Optional[float] = None
    n_subjects: Optional[int] = None
    population: Optional[str] = None


class DatasetBuilder:
    """
    Build standardized validation dataset
    
    Usage:
    ------
    >>> builder = DatasetBuilder()
    >>> drugs = builder.build_from_pk_data(pk_data_list)
    >>> builder.save_dataset(drugs, "validation_dataset.json")
    """
    
    # Unit conversion factors (to standard units)
    UNIT_CONVERSIONS = {
        'cmax': {
            'ng/mL': 1.0,
            'μg/mL': 1000.0,
            'mg/L': 1.0,
            'ng/L': 0.001,
        },
        'auc': {
            'ng·h/mL': 1.0,
            'μg·h/mL': 1000.0,
            'ng*h/mL': 1.0,
        },
        'clearance': {
            'L/h': 1.0,
            'mL/min': 0.06,  # mL/min to L/h
        },
        'vd': {
            'L': 1.0,
            'mL': 0.001,
        }
    }
    
    # Therapeutic class mapping (incomplete - extend as needed)
    THERAPEUTIC_CLASSES = {
        'atorvastatin': 'lipid_lowering',
        'simvastatin': 'lipid_lowering',
        'rivaroxaban': 'anticoagulant',
        'apixaban': 'anticoagulant',
        'warfarin': 'anticoagulant',
        'tacrolimus': 'immunosuppressant',
        'cyclosporine': 'immunosuppressant',
        'venlafaxine': 'antidepressant',
        'duloxetine': 'antidepressant',
        'escitalopram': 'antidepressant',
        'fluoxetine': 'antidepressant',
        'sertraline': 'antidepressant',
        'quetiapine': 'antipsychotic',
        'aripiprazole': 'antipsychotic',
        'olanzapine': 'antipsychotic',
        'midazolam': 'benzodiazepine',
        'alprazolam': 'benzodiazepine',
        'lorazepam': 'benzodiazepine',
        'metoprolol': 'beta_blocker',
        'atenolol': 'beta_blocker',
        'propranolol': 'beta_blocker',
        'amoxicillin': 'antibiotic',
        'vancomycin': 'antibiotic',
    }
    
    def __init__(self, validator: Optional[DataValidator] = None):
        """
        Initialize dataset builder
        
        Parameters:
        -----------
        validator : Optional[DataValidator]
            Data validator (creates new one if not provided)
        """
        self.validator = validator or DataValidator()
        logger.info("Dataset Builder initialized")
    
    def build_from_pk_data(
        self,
        pk_data_list: List[PKParameters],
        min_quality_score: float = 50.0
    ) -> List[StandardizedDrug]:
        """
        Build standardized dataset from extracted PK data
        
        Parameters:
        -----------
        pk_data_list : List[PKParameters]
            Extracted PK data
        min_quality_score : float
            Minimum quality score to include
            
        Returns:
        --------
        List[StandardizedDrug] : Standardized drugs
        """
        logger.info(f"Building dataset from {len(pk_data_list)} PK entries...")
        
        standardized_drugs = []
        
        for pk_data in pk_data_list:
            # Validate
            result = self.validator.validate(pk_data)
            
            if not result.is_valid or result.quality_score < min_quality_score:
                logger.debug(
                    f"Skipping {pk_data.drug_name}: "
                    f"valid={result.is_valid}, score={result.quality_score:.1f}"
                )
                continue
            
            # Convert to standardized format
            try:
                drug = self._standardize_drug(pk_data, result.quality_score)
                standardized_drugs.append(drug)
            except Exception as e:
                logger.warning(f"Failed to standardize {pk_data.drug_name}: {e}")
        
        logger.info(
            f"Built dataset: {len(standardized_drugs)}/{len(pk_data_list)} drugs "
            f"(min_quality={min_quality_score})"
        )
        
        return standardized_drugs
    
    def _standardize_drug(
        self,
        pk_data: PKParameters,
        quality_score: float
    ) -> StandardizedDrug:
        """
        Convert PK data to standardized format
        
        Parameters:
        -----------
        pk_data : PKParameters
            PK data
        quality_score : float
            Quality score from validation
            
        Returns:
        --------
        StandardizedDrug : Standardized drug data
        """
        # Convert units to standard
        cmax = self._convert_unit(
            pk_data.cmax,
            pk_data.cmax_unit,
            'cmax'
        )
        
        auc = self._convert_unit(
            pk_data.auc,
            pk_data.auc_unit,
            'auc'
        )
        
        clearance = self._convert_unit(
            pk_data.clearance,
            pk_data.clearance_unit,
            'clearance'
        )
        
        vd = self._convert_unit(
            pk_data.vd,
            pk_data.vd_unit,
            'vd'
        )
        
        # Infer therapeutic class
        therapeutic_class = self._infer_therapeutic_class(pk_data.drug_name)
        
        drug = StandardizedDrug(
            drug_name=pk_data.drug_name,
            dose=pk_data.dose or np.nan,
            cmax_obs=cmax or np.nan,
            therapeutic_class=therapeutic_class,
            route=pk_data.route or "oral",
            tmax_obs=pk_data.tmax,
            auc_obs=auc,
            CL_lit=clearance,
            Vd_lit=vd,
            half_life=pk_data.half_life,
            bioavailability=pk_data.bioavailability,
            source=pk_data.source_file,
            quality_score=quality_score,
            n_subjects=pk_data.n_subjects,
            population=pk_data.population
        )
        
        return drug
    
    def _convert_unit(
        self,
        value: Optional[float],
        unit: Optional[str],
        param_type: str
    ) -> Optional[float]:
        """
        Convert value to standard unit
        
        Parameters:
        -----------
        value : Optional[float]
            Value to convert
        unit : Optional[str]
            Current unit
        param_type : str
            Parameter type ('cmax', 'auc', etc.)
            
        Returns:
        --------
        Optional[float] : Converted value
        """
        if value is None or unit is None:
            return value
        
        if param_type not in self.UNIT_CONVERSIONS:
            return value
        
        conversions = self.UNIT_CONVERSIONS[param_type]
        
        if unit in conversions:
            return value * conversions[unit]
        else:
            logger.warning(f"Unknown unit for {param_type}: {unit}")
            return value
    
    def _infer_therapeutic_class(self, drug_name: str) -> Optional[str]:
        """
        Infer therapeutic class from drug name
        
        Parameters:
        -----------
        drug_name : str
            Drug name
            
        Returns:
        --------
        Optional[str] : Therapeutic class
        """
        drug_lower = drug_name.lower().strip()
        
        return self.THERAPEUTIC_CLASSES.get(drug_lower, "other")
    
    def save_dataset(
        self,
        drugs: List[StandardizedDrug],
        output_file: Path,
        format: str = "json"
    ):
        """
        Save standardized dataset
        
        Parameters:
        -----------
        drugs : List[StandardizedDrug]
            Standardized drugs
        output_file : Path
            Output file path
        format : str
            Output format ('json' or 'csv')
        """
        output_file = Path(output_file)
        
        # Convert to dictionaries
        drug_dicts = [self._drug_to_dict(drug) for drug in drugs]
        
        if format == "json":
            with open(output_file, 'w') as f:
                json.dump(drug_dicts, f, indent=2)
        elif format == "csv":
            df = pd.DataFrame(drug_dicts)
            df.to_csv(output_file, index=False)
        else:
            raise ValueError(f"Unknown format: {format}")
        
        logger.info(f"Dataset saved: {output_file} ({len(drugs)} drugs)")
    
    def _drug_to_dict(self, drug: StandardizedDrug) -> Dict:
        """Convert StandardizedDrug to dictionary"""
        return {
            'drug_name': drug.drug_name,
            'therapeutic_class': drug.therapeutic_class,
            'dose': drug.dose,
            'route': drug.route,
            'cmax_obs': drug.cmax_obs,
            'tmax_obs': drug.tmax_obs,
            'auc_obs': drug.auc_obs,
            'CL_lit': drug.CL_lit,
            'Vd_lit': drug.Vd_lit,
            'fu': drug.fu,
            'half_life': drug.half_life,
            'bioavailability': drug.bioavailability,
            'source': drug.source,
            'quality_score': drug.quality_score,
            'n_subjects': drug.n_subjects,
            'population': drug.population
        }
    
    def generate_summary_report(
        self,
        drugs: List[StandardizedDrug],
        output_file: Path
    ):
        """
        Generate summary report of dataset
        
        Parameters:
        -----------
        drugs : List[StandardizedDrug]
            Standardized drugs
        output_file : Path
            Output file path
        """
        # Statistics
        n_drugs = len(drugs)
        
        # Count by therapeutic class
        class_counts = {}
        for drug in drugs:
            cls = drug.therapeutic_class or "unknown"
            class_counts[cls] = class_counts.get(cls, 0) + 1
        
        # Data completeness
        completeness = {
            'cmax': sum(1 for d in drugs if d.cmax_obs is not None and not np.isnan(d.cmax_obs)),
            'tmax': sum(1 for d in drugs if d.tmax_obs is not None and not np.isnan(d.tmax_obs)),
            'auc': sum(1 for d in drugs if d.auc_obs is not None and not np.isnan(d.auc_obs)),
            'clearance': sum(1 for d in drugs if d.CL_lit is not None and not np.isnan(d.CL_lit)),
            'vd': sum(1 for d in drugs if d.Vd_lit is not None and not np.isnan(d.Vd_lit)),
        }
        
        # Quality scores
        quality_scores = [d.quality_score for d in drugs if d.quality_score is not None]
        
        report = {
            'summary': {
                'total_drugs': n_drugs,
                'therapeutic_classes': class_counts,
                'mean_quality_score': float(np.mean(quality_scores)) if quality_scores else None,
                'median_quality_score': float(np.median(quality_scores)) if quality_scores else None,
            },
            'data_completeness': {
                param: f"{count}/{n_drugs} ({100*count/n_drugs:.1f}%)"
                for param, count in completeness.items()
            },
            'drug_list': [d.drug_name for d in drugs]
        }
        
        with open(output_file, 'w') as f:
            json.dump(report, f, indent=2)
        
        logger.info(f"Summary report saved: {output_file}")


if __name__ == "__main__":
    # Example usage
    print("Dataset Builder - Example\n")
    
    # Create example PK data
    from pk_data_extractor import PKParameters
    
    pk_data = PKParameters(
        drug_name="Atorvastatin",
        dose=10.0,
        dose_unit="mg",
        route="oral",
        cmax=8.2,
        cmax_unit="ng/mL",
        tmax=1.0,
        tmax_unit="h",
        auc=42.3,
        auc_unit="ng·h/mL",
        half_life=14.0,
        half_life_unit="h",
        clearance=25.0,
        clearance_unit="L/h",
        vd=500.0,
        vd_unit="L",
        bioavailability=0.12,
        extraction_confidence="high"
    )
    
    # Build dataset
    builder = DatasetBuilder()
    drugs = builder.build_from_pk_data([pk_data])
    
    if drugs:
        print(f"✅ Built dataset with {len(drugs)} drug(s):")
        for drug in drugs:
            print(f"\n   {drug.drug_name}:")
            print(f"      Therapeutic class: {drug.therapeutic_class}")
            print(f"      Dose: {drug.dose} mg")
            print(f"      Cmax: {drug.cmax_obs} ng/mL")
            print(f"      AUC: {drug.auc_obs} ng·h/mL")
            print(f"      Quality score: {drug.quality_score:.1f}")
        
        # Save
        builder.save_dataset(drugs, Path("example_dataset.json"))
        builder.generate_summary_report(drugs, Path("example_summary.json"))
    else:
        print("❌ No drugs in dataset")


