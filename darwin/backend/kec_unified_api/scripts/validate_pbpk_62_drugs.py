"""
DARWIN PBPK - 62-Drug Validation Script
========================================

Validates the PBPK model against 62 drugs using:
- Literature PK data (VALIDATION_DRUGS)
- TDC ADMET data (when available)
- Q1/Nature-level validation metrics

Usage:
    python scripts/validate_pbpk_62_drugs.py
"""

import logging
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from app.plugins.chemistry.services.pbpk.pbpk_factory import create_pbpk_simulator, create_dose_regimen
from app.plugins.chemistry.services.pbpk.pbpk_validation import VALIDATION_DRUGS, PBPKValidator
from app.plugins.chemistry.services.pbpk.pbpk_validation_metrics import RigorousValidationMetrics

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def validate_single_drug(drug_key: str, validator: PBPKValidator, metrics_calc: RigorousValidationMetrics):
    """Validate a single drug"""
    try:
        lit_data = VALIDATION_DRUGS[drug_key]
        logger.info(f"\n{'='*80}")
        logger.info(f"VALIDATING: {lit_data.drug_name}")
        logger.info(f"{'='*80}")
        
        # Create simulator and dose regimen
        simulator = create_pbpk_simulator(drug_key)
        dose_regimen = create_dose_regimen(drug_key)
        
        # Run simulation
        logger.info(f"Running simulation...")
        result = simulator.simulate(dose_regimen, duration=48.0)  # 48h simulation
        
        # Extract predicted PK parameters
        pk_params = result.get('pk_parameters', {})
        predicted = {
            'cmax': pk_params.get('cmax'),
            'tmax': pk_params.get('tmax'),
            'auc': pk_params.get('auc_inf') or pk_params.get('auc'),
            'half_life': pk_params.get('half_life'),
            'clearance': pk_params.get('clearance'),
            'vd': pk_params.get('vd_ss')
        }
        
        # Remove None values
        predicted = {k: v for k, v in predicted.items() if v is not None}
        
        # Format values for logging
        cmax_str = f"{predicted['cmax']:.2f}" if predicted.get('cmax') else 'N/A'
        auc_str = f"{predicted['auc']:.2f}" if predicted.get('auc') else 'N/A'
        vd_str = f"{predicted['vd']:.1f}" if predicted.get('vd') else 'N/A'
        
        logger.info(f"  Predicted: Cmax={cmax_str} mg/L, AUC={auc_str} mg·h/L, Vd={vd_str} L")
        
        # Validate
        validation_result = validator.validate_drug(drug_key, predicted)
        
        # Calculate comprehensive metrics if we have predicted and observed data
        observed_values = []
        predicted_values = []
        
        # Gather available data for metrics calculation
        if lit_data.cmax_mg_l and predicted.get('cmax'):
            observed_values.append(lit_data.cmax_mg_l)
            predicted_values.append(predicted['cmax'])
        if lit_data.auc_mg_h_l and predicted.get('auc'):
            observed_values.append(lit_data.auc_mg_h_l)
            predicted_values.append(predicted['auc'])
        if lit_data.vd_l and predicted.get('vd'):
            observed_values.append(lit_data.vd_l)
            predicted_values.append(predicted['vd'])
        
        comprehensive_metrics = None
        if len(observed_values) >= 2:  # Need at least 2 points for meaningful metrics
            import numpy as np
            comprehensive_metrics = metrics_calc.calculate_comprehensive_metrics(
                np.array(observed_values),
                np.array(predicted_values)
            )
            
            logger.info(f"\n  Validation Status: {validation_result.status}")
            logger.info(f"  R²: {comprehensive_metrics.r_squared:.3f}")
            logger.info(f"  RMSE%: {comprehensive_metrics.rmse_percent:.1f}%")
            logger.info(f"  Within 2-fold: {comprehensive_metrics.percent_within_2fold:.1f}%")
        else:
            logger.warning(f"  Insufficient data for comprehensive metrics (only {len(observed_values)} parameters)")
        
        return {
            'drug_key': drug_key,
            'drug_name': lit_data.drug_name,
            'status': validation_result.status,
            'predicted': predicted,
            'validation_result': validation_result,
            'comprehensive_metrics': comprehensive_metrics,
            'success': validation_result.status in ['passed', 'acceptable']
        }
        
    except Exception as e:
        logger.error(f"❌ Error validating {drug_key}: {e}")
        import traceback
        traceback.print_exc()
        return {
            'drug_key': drug_key,
            'drug_name': VALIDATION_DRUGS[drug_key].drug_name,
            'status': 'error',
            'error': str(e),
            'success': False
        }


def main():
    """Main validation script"""
    logger.info("\n" + "="*80)
    logger.info("DARWIN PBPK - 62-DRUG VALIDATION")
    logger.info("="*80)
    logger.info(f"Total drugs to validate: {len(VALIDATION_DRUGS)}")
    
    # Initialize validator and metrics
    validator = PBPKValidator()
    metrics_calc = RigorousValidationMetrics()
    
    results = []
    passed_count = 0
    acceptable_count = 0
    failed_count = 0
    error_count = 0
    
    # Validate each drug
    for drug_key in VALIDATION_DRUGS.keys():
        result = validate_single_drug(drug_key, validator, metrics_calc)
        results.append(result)
        
        if result['status'] == 'passed':
            passed_count += 1
        elif result['status'] == 'acceptable':
            acceptable_count += 1
        elif result['status'] == 'error':
            error_count += 1
        else:
            failed_count += 1
    
    # Summary
    logger.info("\n" + "="*80)
    logger.info("VALIDATION SUMMARY")
    logger.info("="*80)
    logger.info(f"Total drugs: {len(results)}")
    logger.info(f"✅ Passed: {passed_count} ({passed_count/len(results)*100:.1f}%)")
    logger.info(f"⚠️  Acceptable: {acceptable_count} ({acceptable_count/len(results)*100:.1f}%)")
    logger.info(f"❌ Failed: {failed_count} ({failed_count/len(results)*100:.1f}%)")
    logger.info(f"🔥 Errors: {error_count} ({error_count/len(results)*100:.1f}%)")
    logger.info(f"\nSuccess rate (passed + acceptable): {(passed_count + acceptable_count)/len(results)*100:.1f}%")
    
    # Save results
    import json
    output_file = Path(__file__).parent.parent / "validation_results_62_drugs.json"
    with open(output_file, 'w') as f:
        # Convert results to JSON-serializable format
        json_results = []
        for r in results:
            json_r = {
                'drug_key': r['drug_key'],
                'drug_name': r['drug_name'],
                'status': r['status'],
                'success': r['success']
            }
            if 'predicted' in r:
                json_r['predicted'] = r['predicted']
            if 'error' in r:
                json_r['error'] = r['error']
            if r.get('comprehensive_metrics'):
                m = r['comprehensive_metrics']
                json_r['metrics'] = {
                    'r_squared': m.r_squared,
                    'rmse_percent': m.rmse_percent,
                    'afe': m.afe,
                    'aafe': m.aafe,
                    'percent_within_2fold': m.percent_within_2fold
                }
            json_results.append(json_r)
        
        json.dump(json_results, f, indent=2)
    
    logger.info(f"\n✅ Results saved to: {output_file}")
    
    # Return exit code based on success rate
    success_rate = (passed_count + acceptable_count) / len(results)
    if success_rate >= 0.8:  # 80%+ target
        logger.info("\n🎉 VALIDATION SUCCESSFUL (≥80% success rate)")
        return 0
    else:
        logger.warning(f"\n⚠️  VALIDATION NEEDS IMPROVEMENT (success rate: {success_rate*100:.1f}%)")
        return 1


if __name__ == "__main__":
    sys.exit(main())

