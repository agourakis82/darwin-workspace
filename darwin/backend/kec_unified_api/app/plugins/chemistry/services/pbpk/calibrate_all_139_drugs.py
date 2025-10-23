#!/usr/bin/env python3
"""
Batch Calibration Script - 139 Drugs with Complete PK Data
===========================================================

Runs Bayesian PBPK calibration on all 139 drugs from ULTIMATE_DATASET_v1.json
that have complete PK data (Cmax + AUC).

This is the PRODUCTION calibration run for publication.

Expected runtime: 30-60 minutes (4 chains × 2000 iterations)

Output:
-------
- Calibrated parameters with credible intervals
- Convergence diagnostics
- Prediction performance metrics
- Drug-specific parameter estimates
- Covariate effects
- Results saved to /mnt/f/DARWIN_VALIDATION/stan_results/

Author: Dr. Demetrios Chiuratto Agourakis
Date: October 21, 2025
"""

import sys
import logging
from pathlib import Path
from datetime import datetime

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(message)s',
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler('/mnt/f/DARWIN_VALIDATION/stan_results/calibration.log')
    ]
)
logger = logging.getLogger(__name__)

from pbpk_stan_calibration import StanPBPKCalibrator

def main():
    """
    Main calibration pipeline
    """
    logger.info("")
    logger.info("=" * 100)
    logger.info("DARWIN PBPK SYSTEM - BAYESIAN CALIBRATION")
    logger.info("=" * 100)
    logger.info("")
    logger.info(f"Start time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    logger.info("")
    logger.info("Configuration:")
    logger.info("  Dataset: ULTIMATE_DATASET_v1.json (572 drugs)")
    logger.info("  Calibration: 139 drugs with complete PK data (Cmax + AUC)")
    logger.info("  Method: Hierarchical Bayesian PBPK (Stan MCMC)")
    logger.info("  Chains: 4")
    logger.info("  Iterations: 1000 warmup + 2000 sampling = 3000 total per chain")
    logger.info("  Total MCMC samples: 4 × 2000 = 8000 posterior samples")
    logger.info("")
    logger.info("Estimated runtime: 30-60 minutes")
    logger.info("")
    logger.info("=" * 100)
    logger.info("")
    
    # Initialize calibrator
    logger.info("Initializing calibrator...")
    calibrator = StanPBPKCalibrator()
    
    # Check CmdStanPy availability
    if not calibrator.cmdstanpy_available:
        logger.error("")
        logger.error("=" * 100)
        logger.error("ERROR: CmdStanPy not installed")
        logger.error("=" * 100)
        logger.error("")
        logger.error("Please install CmdStanPy first:")
        logger.error("  1. pip install cmdstanpy")
        logger.error("  2. python -m cmdstanpy.install_cmdstan")
        logger.error("")
        logger.error("See INSTALL_STAN.md for detailed instructions.")
        logger.error("")
        return 1
    
    logger.info("✓ CmdStanPy available")
    logger.info("")
    
    # Get all drugs with complete PK data
    all_drugs = calibrator.data_loader.get_all_drugs_with_pk_data(min_quality='complete')
    logger.info(f"✓ Found {len(all_drugs)} drugs with complete PK data")
    logger.info("")
    
    # Run calibration
    logger.info("=" * 100)
    logger.info("STARTING BAYESIAN CALIBRATION")
    logger.info("=" * 100)
    logger.info("")
    
    try:
        results = calibrator.calibrate_population(
            drug_list=all_drugs,
            chains=4,
            iter_warmup=1000,
            iter_sampling=2000,
            adapt_delta=0.95,
            max_treedepth=12,
            parallel_chains=4  # Use all 4 cores
        )
        
        # Save results
        output_dir = Path('/mnt/f/DARWIN_VALIDATION/stan_results')
        output_dir.mkdir(parents=True, exist_ok=True)
        
        output_file = output_dir / f"calibration_139drugs_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        calibrator.save_results(results, output_file)
        
        # Print final summary
        logger.info("")
        logger.info("=" * 100)
        logger.info("CALIBRATION COMPLETE")
        logger.info("=" * 100)
        logger.info("")
        logger.info(f"End time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        logger.info("")
        logger.info("Results saved to:")
        logger.info(f"  {output_file}")
        logger.info("")
        
        # Performance summary
        if 'performance' in results:
            perf = results['performance']
            logger.info("Performance Summary:")
            logger.info(f"  Cmax within 2-fold: {perf.get('within_2fold_Cmax', 0)*100:.1f}%")
            logger.info(f"  AUC within 2-fold:  {perf.get('within_2fold_AUC', 0)*100:.1f}%")
        
        logger.info("")
        
        # Convergence summary
        if 'diagnostics' in results:
            diag = results['diagnostics']
            logger.info("Convergence Summary:")
            logger.info(f"  Converged: {'YES ✓' if diag.get('converged', False) else 'NO ⚠️'}")
            logger.info(f"  Max R_hat: {diag.get('rhat_max', 'N/A')}")
            logger.info(f"  Divergences: {diag.get('n_divergent', 'N/A')}")
        
        logger.info("")
        logger.info("=" * 100)
        logger.info("")
        
        # Next steps
        logger.info("NEXT STEPS:")
        logger.info("")
        logger.info("1. Review results:")
        logger.info(f"   cat {output_file}")
        logger.info("")
        logger.info("2. Integrate calibrated parameters into pbpk_simulator.py")
        logger.info("")
        logger.info("3. Run validation with 572 drugs:")
        logger.info("   python run_validation_with_calibrated_pbpk.py")
        logger.info("")
        logger.info("4. Prepare manuscript:")
        logger.info("   - Population parameters with 90% CI")
        logger.info("   - Covariate effects (logP, MW)")
        logger.info("   - Prediction performance vs commercial software")
        logger.info("")
        logger.info("=" * 100)
        logger.info("")
        
        return 0
        
    except KeyboardInterrupt:
        logger.info("")
        logger.info("=" * 100)
        logger.info("CALIBRATION INTERRUPTED BY USER")
        logger.info("=" * 100)
        logger.info("")
        return 2
    
    except Exception as e:
        logger.error("")
        logger.error("=" * 100)
        logger.error("ERROR DURING CALIBRATION")
        logger.error("=" * 100)
        logger.error("")
        logger.error(f"Error: {e}")
        logger.error("")
        import traceback
        traceback.print_exc()
        logger.error("")
        return 1


if __name__ == "__main__":
    sys.exit(main())




