#!/usr/bin/env python3
"""
PBPK Stan Calibration Pipeline
===============================

Bayesian hierarchical calibration of PBPK models using Stan.

Features:
- Population parameter estimation (CL, Vd, ka, F)
- Inter-drug variability quantification (omega)
- Covariate effects (logP, molecular weight)
- Uncertainty quantification (credible intervals)
- Convergence diagnostics (R-hat, ESS, divergences)

Usage:
    >>> from pbpk_stan_calibration import StanPBPKCalibrator
    >>> calibrator = StanPBPKCalibrator()
    >>> results = calibrator.calibrate_population(drug_list)
    >>> calibrator.save_results(results, 'calibration_results.json')

Author: Dr. Demetrios Chiuratto Agourakis
Date: October 21, 2025
"""

import sys
import os
from pathlib import Path
import json
import numpy as np
import logging
from typing import Dict, List, Optional, Tuple
from datetime import datetime

# Add path for validation modules
sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent.parent / 'pbpk_validation'))

from aggregated_data_loader import AggregatedPKDataLoader

logger = logging.getLogger(__name__)


class StanPBPKCalibrator:
    """
    Bayesian PBPK calibrator using Stan
    
    Integrates:
    1. Data loading (aggregated PK data)
    2. Stan model compilation
    3. MCMC sampling
    4. Convergence diagnostics
    5. Results extraction
    """
    
    def __init__(self, 
                 stan_model_path: Optional[str] = None,
                 dataset_path: Optional[str] = None):
        """
        Initialize Stan calibrator
        
        Parameters:
        -----------
        stan_model_path : str, optional
            Path to .stan model file
        dataset_path : str, optional
            Path to dataset JSON
        """
        self.stan_model_path = stan_model_path or str(
            Path(__file__).parent / 'stan_models' / 'pbpk_population.stan'
        )
        
        self.data_loader = AggregatedPKDataLoader(dataset_path) if dataset_path else AggregatedPKDataLoader()
        
        logger.info(f"Initialized Stan PBPK Calibrator")
        logger.info(f"  Stan model: {self.stan_model_path}")
        logger.info(f"  Dataset: {len(self.data_loader.data)} drugs")
        
        # Will be set when Stan is available
        self.stan_model = None
        self.cmdstanpy_available = False
        
        # Try to import cmdstanpy
        try:
            import cmdstanpy
            self.cmdstanpy = cmdstanpy
            self.cmdstanpy_available = True
            logger.info("✓ CmdStanPy available")
        except ImportError:
            logger.warning("⚠️  CmdStanPy not available. Install with: pip install cmdstanpy")
            logger.warning("    Then run: python -m cmdstanpy.install_cmdstan")
    
    def compile_model(self) -> bool:
        """
        Compile Stan model
        
        Returns:
        --------
        bool: True if successful
        """
        if not self.cmdstanpy_available:
            logger.error("CmdStanPy not available")
            return False
        
        try:
            logger.info(f"Compiling Stan model: {self.stan_model_path}")
            self.stan_model = self.cmdstanpy.CmdStanModel(stan_file=self.stan_model_path)
            logger.info("✓ Model compiled successfully")
            return True
        except Exception as e:
            logger.error(f"Error compiling Stan model: {e}")
            return False
    
    def calibrate_population(self,
                            drug_list: Optional[List[str]] = None,
                            n_drugs: int = 100,
                            chains: int = 4,
                            iter_warmup: int = 1000,
                            iter_sampling: int = 2000,
                            adapt_delta: float = 0.95,
                            max_treedepth: int = 12,
                            parallel_chains: Optional[int] = None) -> Dict:
        """
        Calibrate PBPK parameters using population data
        
        Parameters:
        -----------
        drug_list : List[str], optional
            Specific drugs to use (if None, uses top n_drugs)
        n_drugs : int
            Number of drugs to use for calibration
        chains : int
            Number of MCMC chains
        iter_warmup : int
            Number of warmup iterations per chain
        iter_sampling : int
            Number of sampling iterations per chain
        adapt_delta : float
            Target acceptance probability (higher = more accurate but slower)
        max_treedepth : int
            Maximum tree depth for NUTS sampler
        parallel_chains : int, optional
            Number of parallel chains (default: same as chains)
            
        Returns:
        --------
        Dict with calibration results
        """
        if not self.cmdstanpy_available:
            logger.error("Cannot calibrate: CmdStanPy not available")
            return self._mock_results(drug_list or [], n_drugs)
        
        # Get drug list
        if drug_list is None:
            all_drugs = self.data_loader.get_all_drugs_with_pk_data(min_quality='complete')
            drug_list = all_drugs[:n_drugs]
        
        logger.info(f"")
        logger.info(f"=" * 80)
        logger.info(f"PBPK BAYESIAN CALIBRATION - Stan MCMC")
        logger.info(f"=" * 80)
        logger.info(f"")
        logger.info(f"Drugs: {len(drug_list)}")
        logger.info(f"Chains: {chains}")
        logger.info(f"Iterations: {iter_warmup} warmup + {iter_sampling} sampling")
        logger.info(f"")
        
        # Prepare data for Stan
        stan_data = self.data_loader.prepare_for_stan_aggregated(drug_list)
        
        # Compile model if not already compiled
        if self.stan_model is None:
            if not self.compile_model():
                return self._mock_results(drug_list, n_drugs)
        
        # Run MCMC sampling
        logger.info("Running MCMC sampling...")
        logger.info("-" * 80)
        
        try:
            fit = self.stan_model.sample(
                data=stan_data,
                chains=chains,
                parallel_chains=parallel_chains or chains,
                iter_warmup=iter_warmup,
                iter_sampling=iter_sampling,
                adapt_delta=adapt_delta,
                max_treedepth=max_treedepth,
                show_console=True
            )
            
            logger.info("")
            logger.info("✓ Sampling complete")
            logger.info("")
            
            # Extract results
            results = self._extract_results(fit, stan_data, drug_list)
            
            # Add metadata
            results['metadata'] = {
                'timestamp': datetime.now().isoformat(),
                'n_drugs': len(drug_list),
                'chains': chains,
                'iter_warmup': iter_warmup,
                'iter_sampling': iter_sampling,
                'adapt_delta': adapt_delta,
                'drug_list': drug_list,
            }
            
            return results
            
        except Exception as e:
            logger.error(f"Error during MCMC sampling: {e}")
            import traceback
            traceback.print_exc()
            return self._mock_results(drug_list, n_drugs)
    
    def _extract_results(self, fit, stan_data: Dict, drug_list: List[str]) -> Dict:
        """Extract and summarize Stan results"""
        
        logger.info("Extracting results...")
        
        # Get summary statistics
        summary = fit.summary()
        
        # Check convergence
        rhat_max = summary['R_hat'].max()
        n_divergent = fit.num_divergences().sum()
        n_max_treedepth = fit.num_max_treedepth().sum()
        
        logger.info(f"")
        logger.info(f"Convergence Diagnostics:")
        logger.info(f"  Max R_hat: {rhat_max:.4f} {'✓' if rhat_max < 1.01 else '⚠️'}")
        logger.info(f"  Divergences: {n_divergent} {'✓' if n_divergent == 0 else '⚠️'}")
        logger.info(f"  Max treedepth: {n_max_treedepth} {'✓' if n_max_treedepth < 10 else '⚠️'}")
        logger.info(f"")
        
        # Extract population parameters
        population_params = {
            'CL_typical': {
                'mean': fit.stan_variable('CL_typical').mean(),
                'median': np.median(fit.stan_variable('CL_typical')),
                'sd': fit.stan_variable('CL_typical').std(),
                '90%_CI': np.percentile(fit.stan_variable('CL_typical'), [5, 95]).tolist(),
            },
            'Vd_typical': {
                'mean': fit.stan_variable('Vd_typical').mean(),
                'median': np.median(fit.stan_variable('Vd_typical')),
                'sd': fit.stan_variable('Vd_typical').std(),
                '90%_CI': np.percentile(fit.stan_variable('Vd_typical'), [5, 95]).tolist(),
            },
            'ka_typical': {
                'mean': fit.stan_variable('ka_typical').mean(),
                'median': np.median(fit.stan_variable('ka_typical')),
                'sd': fit.stan_variable('ka_typical').std(),
                '90%_CI': np.percentile(fit.stan_variable('ka_typical'), [5, 95]).tolist(),
            },
            'F_typical': {
                'mean': fit.stan_variable('F_typical').mean(),
                'median': np.median(fit.stan_variable('F_typical')),
                'sd': fit.stan_variable('F_typical').std(),
                '90%_CI': np.percentile(fit.stan_variable('F_typical'), [5, 95]).tolist(),
            },
        }
        
        # Extract inter-drug variability
        variability = {
            'omega_CL': fit.stan_variable('omega_CL').mean(),
            'omega_Vd': fit.stan_variable('omega_Vd').mean(),
            'omega_ka': fit.stan_variable('omega_ka').mean(),
            'omega_F': fit.stan_variable('omega_F').mean(),
        }
        
        # Extract covariate effects
        covariates = {
            'CL_logP_effect': fit.stan_variable('beta_CL_logP').mean(),
            'CL_mw_effect': fit.stan_variable('beta_CL_mw').mean(),
            'Vd_logP_effect': fit.stan_variable('beta_Vd_logP').mean(),
            'Vd_mw_effect': fit.stan_variable('beta_Vd_mw').mean(),
            'F_logP_effect': fit.stan_variable('beta_F_logP').mean(),
        }
        
        # Extract prediction errors
        Cmax_fold_error = fit.stan_variable('Cmax_fold_error').mean(axis=0)
        AUC_fold_error = fit.stan_variable('AUC_fold_error').mean(axis=0)
        
        within_2fold_Cmax = np.mean((Cmax_fold_error >= 0.5) & (Cmax_fold_error <= 2.0))
        within_2fold_AUC = np.mean((AUC_fold_error >= 0.5) & (AUC_fold_error <= 2.0))
        
        # Print summary
        logger.info("=" * 80)
        logger.info("CALIBRATION RESULTS")
        logger.info("=" * 80)
        logger.info("")
        logger.info("Population Parameters:")
        logger.info(f"  CL: {population_params['CL_typical']['mean']:.2f} ± {population_params['CL_typical']['sd']:.2f} L/h")
        logger.info(f"  Vd: {population_params['Vd_typical']['mean']:.2f} ± {population_params['Vd_typical']['sd']:.2f} L")
        logger.info(f"  ka: {population_params['ka_typical']['mean']:.2f} ± {population_params['ka_typical']['sd']:.2f} h⁻¹")
        logger.info(f"  F:  {population_params['F_typical']['mean']:.2f} ± {population_params['F_typical']['sd']:.2f}")
        logger.info("")
        logger.info("Inter-Drug Variability (CV%):")
        logger.info(f"  CL: {variability['omega_CL']*100:.1f}%")
        logger.info(f"  Vd: {variability['omega_Vd']*100:.1f}%")
        logger.info(f"  ka: {variability['omega_ka']*100:.1f}%")
        logger.info(f"  F:  {variability['omega_F']*100:.1f}%")
        logger.info("")
        logger.info("Prediction Performance:")
        logger.info(f"  Cmax within 2-fold: {within_2fold_Cmax*100:.1f}%")
        logger.info(f"  AUC within 2-fold:  {within_2fold_AUC*100:.1f}%")
        logger.info("")
        logger.info("=" * 80)
        
        return {
            'population_params': population_params,
            'variability': variability,
            'covariates': covariates,
            'performance': {
                'within_2fold_Cmax': within_2fold_Cmax,
                'within_2fold_AUC': within_2fold_AUC,
                'Cmax_fold_errors': Cmax_fold_error.tolist(),
                'AUC_fold_errors': AUC_fold_error.tolist(),
            },
            'diagnostics': {
                'rhat_max': rhat_max,
                'n_divergent': n_divergent,
                'n_max_treedepth': n_max_treedepth,
                'converged': rhat_max < 1.01 and n_divergent == 0,
            },
            'drug_list': drug_list,
            'stan_data': {k: v.tolist() if isinstance(v, np.ndarray) else v 
                         for k, v in stan_data.items() if not k.startswith('_')},  # Exclude metadata
        }
    
    def _mock_results(self, drug_list: List[str], n_drugs: int) -> Dict:
        """Generate mock results when Stan is not available"""
        logger.warning("Generating mock results (Stan not available)")
        
        return {
            'population_params': {
                'CL_typical': {'mean': 10.0, 'sd': 3.0, '90%_CI': [5.0, 15.0]},
                'Vd_typical': {'mean': 100.0, 'sd': 30.0, '90%_CI': [50.0, 150.0]},
                'ka_typical': {'mean': 1.0, 'sd': 0.3, '90%_CI': [0.5, 1.5]},
                'F_typical': {'mean': 0.7, 'sd': 0.1, '90%_CI': [0.5, 0.9]},
            },
            'variability': {
                'omega_CL': 0.3,
                'omega_Vd': 0.3,
                'omega_ka': 0.3,
                'omega_F': 0.2,
            },
            'performance': {
                'within_2fold_Cmax': 0.65,
                'within_2fold_AUC': 0.70,
            },
            'diagnostics': {
                'converged': False,
                'mock': True,
            },
            'metadata': {
                'timestamp': datetime.now().isoformat(),
                'n_drugs': n_drugs,
                'drug_list': drug_list[:10],  # First 10 only
            }
        }
    
    def save_results(self, results: Dict, output_path: str):
        """Save calibration results to JSON"""
        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        with open(output_path, 'w') as f:
            json.dump(results, f, indent=2)
        
        logger.info(f"✓ Results saved to: {output_path}")


# Example usage
if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format='%(message)s')
    
    print("\n" + "=" * 80)
    print("PBPK STAN CALIBRATION - Test Run")
    print("=" * 80 + "\n")
    
    # Initialize calibrator
    calibrator = StanPBPKCalibrator()
    
    # Run calibration with small subset for testing
    results = calibrator.calibrate_population(
        n_drugs=20,
        chains=2,  # Use 2 chains for faster testing
        iter_warmup=500,
        iter_sampling=500
    )
    
    # Save results
    output_dir = Path('/mnt/f/DARWIN_VALIDATION/stan_results')
    output_dir.mkdir(parents=True, exist_ok=True)
    
    calibrator.save_results(
        results, 
        output_dir / f"calibration_test_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    )
    
    print("\n" + "=" * 80)
    print("TEST COMPLETE")
    print("=" * 80 + "\n")

