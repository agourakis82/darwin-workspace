#!/usr/bin/env python3
"""
Aggregated PK Data Loader for Stan Calibration
===============================================

Loads aggregated (mean ± SD) PK data for Bayesian PBPK calibration.

While individual-level data would be ideal, aggregated data from
multiple studies can still provide:
1. Population parameter estimates
2. Inter-study variability quantification
3. Uncertainty quantification
4. More robust calibration than point estimates

Uses the 572-drug dataset from ULTIMATE_DATASET_v1.json

Author: Dr. Demetrios Chiuratto Agourakis
Date: October 21, 2025
"""

import json
import numpy as np
from pathlib import Path
from typing import Dict, List, Optional, Tuple
import logging

logger = logging.getLogger(__name__)


class AggregatedPKDataLoader:
    """
    Loader for aggregated PK data (mean ± SD from multiple studies)
    
    This enables Stan calibration even without individual-level data.
    """
    
    def __init__(self, dataset_path: str = '/mnt/f/DARWIN_VALIDATION/datasets/ULTIMATE_DATASET_v1.json'):
        """
        Initialize loader
        
        Parameters:
        -----------
        dataset_path : str
            Path to the consolidated dataset JSON
        """
        self.dataset_path = Path(dataset_path)
        
        logger.info(f"Loading aggregated PK data from: {self.dataset_path}")
        
        try:
            with open(self.dataset_path, 'r') as f:
                self.data = json.load(f)
            
            logger.info(f"✓ Loaded {len(self.data)} drugs")
            
        except Exception as e:
            logger.error(f"Error loading dataset: {e}")
            raise
    
    def get_drug_data(self, drug_name: str) -> Optional[Dict]:
        """
        Get aggregated PK data for a drug
        
        Parameters:
        -----------
        drug_name : str
            Drug name (case-insensitive)
            
        Returns:
        --------
        Dict with PK parameters or None
        """
        drug_name_lower = drug_name.lower()
        
        for drug in self.data:
            name = (drug.get('drug_name') or drug.get('DrugName') or drug.get('name') or drug.get('compound_name', '')).lower()
            
            if drug_name_lower in name or name in drug_name_lower:
                return drug
        
        return None
    
    def prepare_for_stan_aggregated(self, drug_list: List[str]) -> Dict:
        """
        Prepare aggregated data for Stan calibration
        
        This uses multiple drugs to estimate population parameters
        
        Parameters:
        -----------
        drug_list : List[str]
            List of drug names to include
            
        Returns:
        --------
        Dict with Stan input data:
        - N_drugs: Number of drugs
        - Cmax_obs: Observed Cmax (mean)
        - Cmax_sd: Cmax standard deviation
        - AUC_obs: Observed AUC (mean)
        - AUC_sd: AUC standard deviation
        - dose: Doses
        - logP: LogP values
        - mol_weight: Molecular weights
        """
        logger.info(f"Preparing Stan data for {len(drug_list)} drugs")
        
        Cmax_obs = []
        Cmax_sd = []
        AUC_obs = []
        AUC_sd = []
        doses = []
        logP_values = []
        mol_weights = []
        valid_drugs = []
        
        for drug_name in drug_list:
            drug_data = self.get_drug_data(drug_name)
            
            if not drug_data:
                continue
            
            # Extract PK parameters (correct field names from ULTIMATE_DATASET_v1.json)
            cmax = drug_data.get('cmax_obs') or drug_data.get('Cmax') or drug_data.get('cmax')
            auc = drug_data.get('auc_obs') or drug_data.get('AUC') or drug_data.get('auc')
            dose = drug_data.get('dose', 100.0)  # Default 100 mg
            
            # Skip if essential data missing
            if not cmax or not auc:
                continue
            
            # Skip if values are None or 0
            try:
                cmax_val = float(cmax) if not isinstance(cmax, dict) else float(cmax.get('value', cmax.get('mean', 0)))
                auc_val = float(auc) if not isinstance(auc, dict) else float(auc.get('value', auc.get('mean', 0)))
                
                if cmax_val <= 0 or auc_val <= 0:
                    continue
            except (ValueError, TypeError):
                continue
            
            # Cmax
            if isinstance(cmax, dict):
                Cmax_obs.append(float(cmax.get('value', cmax.get('mean', 0))))
                Cmax_sd.append(float(cmax.get('sd', cmax.get('std', Cmax_obs[-1] * 0.3))))  # 30% CV if SD missing
            else:
                Cmax_obs.append(float(cmax))
                Cmax_sd.append(Cmax_obs[-1] * 0.3)  # Assume 30% CV
            
            # AUC
            if isinstance(auc, dict):
                AUC_obs.append(float(auc.get('value', auc.get('mean', 0))))
                AUC_sd.append(float(auc.get('sd', auc.get('std', AUC_obs[-1] * 0.3))))
            else:
                AUC_obs.append(float(auc))
                AUC_sd.append(AUC_obs[-1] * 0.3)
            
            # Other parameters
            doses.append(float(dose))
            
            # Molecular properties
            logP_values.append(float(drug_data.get('logp', drug_data.get('logP', drug_data.get('XLogP', 2.0)))))
            mol_weights.append(float(drug_data.get('molecular_weight', drug_data.get('MolecularWeight', 300.0))))
            
            valid_drugs.append(drug_name)
        
        if len(valid_drugs) == 0:
            raise ValueError(f"No valid drugs found in provided list")
        
        logger.info(f"✓ {len(valid_drugs)} drugs with complete PK data")
        
        stan_data = {
            'N_drugs': len(valid_drugs),
            'Cmax_obs': np.array(Cmax_obs, dtype=float),
            'Cmax_sd': np.array(Cmax_sd, dtype=float),
            'AUC_obs': np.array(AUC_obs, dtype=float),
            'AUC_sd': np.array(AUC_sd, dtype=float),
            'dose': np.array(doses, dtype=float),
            'logP': np.array(logP_values, dtype=float),
            'mol_weight': np.array(mol_weights, dtype=float),
            # drug_names removed - Stan doesn't accept string arrays
            # Store separately for reference
            '_drug_names': valid_drugs,  # Metadata, not passed to Stan
        }
        
        logger.info(f"  Cmax range: {np.min(Cmax_obs):.3f} - {np.max(Cmax_obs):.3f}")
        logger.info(f"  AUC range: {np.min(AUC_obs):.3f} - {np.max(AUC_obs):.3f}")
        
        return stan_data
    
    def get_all_drugs_with_pk_data(self, min_quality: str = 'any') -> List[str]:
        """
        Get list of all drugs with PK data
        
        Parameters:
        -----------
        min_quality : str
            'any': all drugs
            'complete': only drugs with Cmax, AUC, Tmax
            
        Returns:
        --------
        List of drug names
        """
        valid_drugs = []
        
        for drug in self.data:
            name = drug.get('drug_name') or drug.get('DrugName') or drug.get('name') or drug.get('compound_name')
            
            if not name:
                continue
            
            cmax = drug.get('cmax_obs') or drug.get('Cmax') or drug.get('cmax')
            auc = drug.get('auc_obs') or drug.get('AUC') or drug.get('auc')
            
            if min_quality == 'complete':
                if cmax and auc:
                    try:
                        cmax_val = float(cmax) if not isinstance(cmax, dict) else float(cmax.get('value', cmax.get('mean', 0)))
                        auc_val = float(auc) if not isinstance(auc, dict) else float(auc.get('value', auc.get('mean', 0)))
                        if cmax_val > 0 and auc_val > 0:
                            valid_drugs.append(name)
                    except:
                        pass
            else:
                valid_drugs.append(name)
        
        return valid_drugs


# Test
if __name__ == "__main__":
    print("=" * 80)
    print("Aggregated PK Data Loader - Test")
    print("=" * 80)
    print()
    
    loader = AggregatedPKDataLoader()
    
    print(f"Total drugs in dataset: {len(loader.data)}")
    print()
    
    # Get drugs with complete PK data
    complete_drugs = loader.get_all_drugs_with_pk_data(min_quality='complete')
    print(f"Drugs with complete PK data (Cmax + AUC): {len(complete_drugs)}")
    print()
    
    # Test with a subset
    test_drugs = complete_drugs[:20]
    print(f"Testing Stan data preparation with {len(test_drugs)} drugs:")
    print("-" * 80)
    
    try:
        stan_data = loader.prepare_for_stan_aggregated(test_drugs)
        
        print(f"✓ Stan data prepared:")
        print(f"  N_drugs: {stan_data['N_drugs']}")
        print(f"  Cmax_obs: {stan_data['Cmax_obs'][:5]}")
        print(f"  AUC_obs: {stan_data['AUC_obs'][:5]}")
        print(f"  Dose: {stan_data['dose'][:5]}")
        
    except Exception as e:
        print(f"❌ Error: {e}")
    
    print()
    print("=" * 80)
    print("Test complete!")
    print("=" * 80)

