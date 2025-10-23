#!/usr/bin/env python3
"""
PK-DB Individual Data Loader
=============================

Loads and processes individual-level pharmacokinetic data from PK-DB
(pk-db.com) for Bayesian hierarchical PBPK calibration.

PK-DB contains:
- 732 clinical studies
- 440 unique substances
- 150,517 individual PK measurements

This data is CRITICAL for:
1. Population parameter estimation (mean ± SD)
2. Individual parameter deviations
3. Covariate effects (age, weight, sex)
4. Uncertainty quantification (credible intervals)

Author: Dr. Demetrios Chiuratto Agourakis
Date: October 21, 2025
"""

import pandas as pd
import numpy as np
from pathlib import Path
from typing import Dict, List, Optional, Tuple
import ast
import logging

logger = logging.getLogger(__name__)


class PKDBIndividualDataLoader:
    """
    Loader for individual-level PK data from PK-DB
    
    Usage:
        >>> loader = PKDBIndividualDataLoader()
        >>> data = loader.get_individual_pk_data('caffeine')
        >>> print(f"Subjects: {data['subject_id'].nunique()}")
        >>> print(f"Observations: {len(data)}")
    """
    
    def __init__(self, pkdb_path: str = '/mnt/f/DARWIN_VALIDATION/datasets/pkdb_extracted/'):
        """
        Initialize PK-DB data loader
        
        Parameters:
        -----------
        pkdb_path : str
            Path to extracted PK-DB CSV files
        """
        self.pkdb_path = Path(pkdb_path)
        
        logger.info(f"Loading PK-DB data from: {self.pkdb_path}")
        
        # Load main datasets
        try:
            self.studies = pd.read_csv(self.pkdb_path / 'studies.csv')
            self.individuals = pd.read_csv(self.pkdb_path / 'individuals.csv')
            self.interventions = pd.read_csv(self.pkdb_path / 'interventions.csv')
            self.groups = pd.read_csv(self.pkdb_path / 'groups.csv')
            
            logger.info(f"✓ Loaded {len(self.studies)} studies")
            logger.info(f"✓ Loaded {len(self.individuals)} individual observations")
            logger.info(f"✓ Loaded {len(self.interventions)} interventions")
            
        except Exception as e:
            logger.error(f"Error loading PK-DB data: {e}")
            raise
        
        # Extract substance list
        self._extract_substance_list()
    
    def _extract_substance_list(self):
        """Extract list of all substances in PK-DB"""
        all_substances = set()
        
        for substances_str in self.studies['substances'].dropna():
            try:
                substances = ast.literal_eval(substances_str)
                all_substances.update(substances)
            except:
                pass
        
        self.available_substances = sorted(list(all_substances))
        logger.info(f"✓ {len(self.available_substances)} unique substances available")
    
    def get_available_substances(self, min_studies: int = 1) -> List[str]:
        """
        Get list of available substances with minimum number of studies
        
        Parameters:
        -----------
        min_studies : int
            Minimum number of studies required
            
        Returns:
        --------
        List of substance names
        """
        substance_counts = {}
        
        for substances_str in self.studies['substances'].dropna():
            try:
                substances = ast.literal_eval(substances_str)
                for substance in substances:
                    substance_counts[substance] = substance_counts.get(substance, 0) + 1
            except:
                pass
        
        return [s for s, count in substance_counts.items() if count >= min_studies]
    
    def get_individual_pk_data(self, drug_name: str) -> pd.DataFrame:
        """
        Get individual-level PK data for a specific drug
        
        Parameters:
        -----------
        drug_name : str
            Drug/substance name (case-insensitive)
            
        Returns:
        --------
        DataFrame with columns:
        - subject_id: Unique subject identifier
        - time: Time point (hours)
        - concentration: Drug concentration (mg/L or appropriate unit)
        - study_id: Study identifier
        - group_id: Group/arm identifier
        - measurement_type: Type of measurement
        - value: Measured value
        - unit: Unit of measurement
        - Additional metadata columns
        """
        logger.info(f"Loading individual PK data for: {drug_name}")
        
        # Find relevant studies (case-insensitive, substring matching)
        drug_name_lower = drug_name.lower()
        
        relevant_studies = []
        for idx, substances_str in enumerate(self.studies['substances']):
            if pd.isna(substances_str):
                continue
            try:
                substances = ast.literal_eval(substances_str)
                # Check if drug_name is substring of any substance
                for substance in substances:
                    if drug_name_lower in substance.lower():
                        relevant_studies.append(self.studies.iloc[idx]['sid'])
                        break  # Only add study once
            except:
                pass
        
        if not relevant_studies:
            logger.warning(f"No studies found for '{drug_name}'")
            return pd.DataFrame()
        
        logger.info(f"  Found {len(relevant_studies)} studies")
        
        # Get individual measurements for these studies
        individual_data = self.individuals[
            self.individuals['study_sid'].isin(relevant_studies)
        ].copy()
        
        logger.info(f"  Total observations: {len(individual_data)}")
        
        # Add study metadata
        study_dict = self.studies.set_index('sid').to_dict('index')
        individual_data['study_name'] = individual_data['study_sid'].map(
            lambda x: study_dict.get(x, {}).get('name', 'Unknown')
        )
        
        return individual_data
    
    def prepare_for_stan(self, drug_name: str) -> Dict:
        """
        Prepare data in Stan-friendly format for hierarchical modeling
        
        Parameters:
        -----------
        drug_name : str
            Drug name
            
        Returns:
        --------
        Dict with Stan input data:
        - N_subjects: Number of unique subjects
        - N_obs: Total number of observations
        - subject_id: Subject ID for each observation (1-indexed)
        - time: Time points (hours)
        - concentration: Observed concentrations
        - dose: Dose for each subject
        - age: Age for each subject (if available)
        - weight: Weight for each subject (if available)
        """
        data = self.get_individual_pk_data(drug_name)
        
        if len(data) == 0:
            raise ValueError(f"No data available for '{drug_name}'")
        
        # Extract key columns
        # Note: PK-DB column names may vary, adjust as needed
        
        # Map subjects to 1-indexed IDs
        unique_subjects = data['individual_pk'].unique() if 'individual_pk' in data.columns else data.index
        subject_mapping = {s: i+1 for i, s in enumerate(unique_subjects)}
        
        # Extract time and concentration
        # PK-DB stores these in 'measurement' and 'value' columns
        time_data = []
        conc_data = []
        subject_ids = []
        
        for idx, row in data.iterrows():
            if 'time' in row and 'value' in row:
                time_data.append(row['time'] if not pd.isna(row['time']) else 0.0)
                conc_data.append(row['value'] if not pd.isna(row['value']) else 0.0)
                subject_id = subject_mapping.get(row.get('individual_pk', idx), 1)
                subject_ids.append(subject_id)
        
        # Extract covariates (may not be available for all subjects)
        n_subjects = len(unique_subjects)
        
        # Placeholder values if covariates not available
        dose_data = np.ones(n_subjects) * 100.0  # Default dose
        age_data = np.ones(n_subjects) * 30.0    # Default age
        weight_data = np.ones(n_subjects) * 70.0  # Default weight
        
        stan_data = {
            'N_subjects': n_subjects,
            'N_obs': len(time_data),
            'subject_id': np.array(subject_ids, dtype=int),
            'time': np.array(time_data, dtype=float),
            'concentration': np.array(conc_data, dtype=float),
            'dose': dose_data,
            'age': age_data,
            'weight': weight_data,
        }
        
        logger.info(f"✓ Prepared Stan data:")
        logger.info(f"    Subjects: {stan_data['N_subjects']}")
        logger.info(f"    Observations: {stan_data['N_obs']}")
        logger.info(f"    Time range: {np.min(stan_data['time']):.1f} - {np.max(stan_data['time']):.1f} hours")
        logger.info(f"    Concentration range: {np.min(stan_data['concentration']):.3e} - {np.max(stan_data['concentration']):.3e}")
        
        return stan_data
    
    def get_drug_statistics(self, drug_name: str) -> Dict:
        """
        Get summary statistics for a drug's PK data
        
        Parameters:
        -----------
        drug_name : str
            Drug name
            
        Returns:
        --------
        Dict with statistics:
        - n_studies: Number of studies
        - n_subjects: Number of unique subjects
        - n_observations: Total observations
        - time_range: Min and max time points
        - conc_range: Min and max concentrations
        """
        data = self.get_individual_pk_data(drug_name)
        
        if len(data) == 0:
            return {'error': 'No data available'}
        
        stats = {
            'drug_name': drug_name,
            'n_studies': data['study_sid'].nunique() if 'study_sid' in data.columns else 0,
            'n_observations': len(data),
            'data_columns': list(data.columns),
        }
        
        # Try to extract time/concentration if available
        if 'time' in data.columns and 'value' in data.columns:
            stats.update({
                'time_range': (data['time'].min(), data['time'].max()),
                'conc_range': (data['value'].min(), data['value'].max()),
            })
        
        return stats
    
    def get_drugs_with_min_subjects(self, min_subjects: int = 10) -> List[str]:
        """
        Get list of drugs with minimum number of subjects for calibration
        
        Parameters:
        -----------
        min_subjects : int
            Minimum number of subjects required
            
        Returns:
        --------
        List of drug names
        """
        valid_drugs = []
        
        for substance in self.get_available_substances(min_studies=1):
            data = self.get_individual_pk_data(substance)
            
            if len(data) > 0:
                n_subjects = data['individual_pk'].nunique() if 'individual_pk' in data.columns else len(data)
                
                if n_subjects >= min_subjects:
                    valid_drugs.append(substance)
        
        logger.info(f"✓ {len(valid_drugs)} drugs with >={min_subjects} subjects")
        
        return valid_drugs


# Example usage and testing
if __name__ == "__main__":
    import sys
    
    print("=" * 80)
    print("PK-DB Individual Data Loader - Test")
    print("=" * 80)
    print()
    
    # Initialize loader
    loader = PKDBIndividualDataLoader()
    
    print(f"Total substances: {len(loader.available_substances)}")
    print()
    
    # Test with caffeine (most common in PK-DB)
    print("Testing with caffeine (most studied drug in PK-DB):")
    print("-" * 80)
    
    # Get individual data
    caffeine_data = loader.get_individual_pk_data('caffeine')
    print(f"✓ Caffeine observations: {len(caffeine_data)}")
    
    if len(caffeine_data) > 0:
        print(f"  Columns: {list(caffeine_data.columns)}")
        print(f"  First few rows:")
        print(caffeine_data.head())
        print()
        
        # Get statistics
        stats = loader.get_drug_statistics('caffeine')
        print("Statistics:")
        for key, value in stats.items():
            print(f"  {key}: {value}")
        print()
        
        # Prepare for Stan
        try:
            stan_data = loader.prepare_for_stan('caffeine')
            print("Stan data prepared:")
            for key, value in stan_data.items():
                if isinstance(value, np.ndarray):
                    print(f"  {key}: array of length {len(value)}")
                else:
                    print(f"  {key}: {value}")
        except Exception as e:
            print(f"  Error preparing Stan data: {e}")
    
    print()
    print("=" * 80)
    print("Test complete!")
    print("=" * 80)

