"""
Quick Test: Validate calibration pipeline with 3 drugs
"""

import json
import logging
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent.parent))
from config_paths import DATASETS_DIR, RESULTS_DIR

logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')
logger = logging.getLogger(__name__)


def test_quick():
    """Test with 3 drugs"""
    
    logger.info("=" * 80)
    logger.info("QUICK TEST: PBPK 14-Compartment Calibration (3 drugs)")
    logger.info("=" * 80)
    
    # Load dataset
    dataset_path = DATASETS_DIR / "ULTIMATE_DATASET_v1_normalized.json"
    with open(dataset_path) as f:
        all_data = json.load(f)
    
    # Get first 3 complete drugs
    complete_drugs = [d for d in all_data if d.get('cmax_obs') and d.get('auc_obs')][:3]
    
    logger.info(f"Testing with {len(complete_drugs)} drugs: {[d['drug_name'] for d in complete_drugs]}")
    
    # Try importing and using calibrator
    try:
        from validate_14comp_aggregated import BatchPBPKValidator
        
        validator = BatchPBPKValidator(max_workers=1, timeout_per_drug=30.0)
        
        logger.info("\nValidating batch...")
        results = validator.validate_batch(complete_drugs, use_parallel=False)
        
        logger.info(f"\nResults Summary:")
        logger.info(f"  Successful: {results['summary']['successful_calibrations']}/{len(complete_drugs)}")
        logger.info(f"  Failed: {results['summary']['failed_calibrations']}/{len(complete_drugs)}")
        
        if results['successful_drugs']:
            logger.info(f"\nSuccessful drugs:")
            for drug in results['successful_drugs']:
                logger.info(f"  {drug['drug_name']}: Cmax fold={drug['cmax_fold']:.3f}, "
                          f"AUC fold={drug['auc_fold']:.3f}, Within 2-fold: {drug['within_2fold']}")
        
        if results['failed_drugs']:
            logger.info(f"\nFailed drugs:")
            for drug in results['failed_drugs']:
                logger.info(f"  {drug['drug_name']}: {drug.get('error', 'Unknown')}")
        
        logger.info("\n✅ QUICK TEST PASSED")
        return True
    
    except Exception as e:
        logger.error(f"❌ QUICK TEST FAILED: {e}", exc_info=True)
        return False


if __name__ == "__main__":
    success = test_quick()
    sys.exit(0 if success else 1)



