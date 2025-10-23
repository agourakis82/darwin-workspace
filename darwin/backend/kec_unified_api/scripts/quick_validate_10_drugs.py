"""
Quick PBPK Validation - 10 Representative Drugs

Validates DARWIN PBPK simulator against 10 diverse drugs from literature.
This is a rapid validation to check if the system works before expanding to 50 drugs.

Usage:
    cd darwin/backend/kec_unified_api
    python scripts/quick_validate_10_drugs.py
"""

import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

import logging
import numpy as np
import pandas as pd
from typing import Dict, List
import json
from datetime import datetime

from app.plugins.chemistry.services.pbpk.pbpk_factory import (
    create_pbpk_simulator,
    create_dose_regimen
)
from app.plugins.chemistry.services.pbpk.pbpk_validation import VALIDATION_DRUGS
from app.plugins.chemistry.services.pbpk.pbpk_validation_metrics import (
    RigorousValidationMetrics
)

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Select 10 representative drugs across different classes
TEST_DRUGS = [
    'aspirin',          # Simple NSAID, short t½
    'caffeine',         # Methylxanthine, moderate kinetics
    'ibuprofen',        # NSAID, high protein binding
    'fluoxetine',       # SSRI, long t½, active metabolite
    'sertraline',       # SSRI, moderate t½
    'venlafaxine',      # SNRI, moderate kinetics
    'alprazolam',       # Benzodiazepine, intermediate t½
    'lithium',          # Mood stabilizer, narrow therapeutic index
    'morphine',         # Opioid, first-pass metabolism
    'rivaroxaban'       # NOAC, renal excretion
]


def validate_single_drug(drug_key: str) -> Dict:
    """
    Validate PBPK simulation for a single drug
    
    Args:
        drug_key: Drug identifier in VALIDATION_DRUGS
        
    Returns:
        Dictionary with validation results
    """
    print(f"\n{'='*80}")
    print(f"VALIDATING: {drug_key.upper()}")
    print(f"{'='*80}")
    
    try:
        lit_data = VALIDATION_DRUGS[drug_key]
        print(f"Drug: {lit_data.drug_name}")
        print(f"Dose: {lit_data.dose_mg} mg ({lit_data.route})")
        print(f"Reference: {lit_data.reference}")
        
        # Create simulator
        print("\n[1/4] Creating PBPK simulator...")
        sim = create_pbpk_simulator(drug_key, model_type='minimal_pbpk')
        
        # Create dose regimen
        print("[2/4] Setting up dose regimen...")
        regimen = create_dose_regimen(drug_key)
        
        # Run simulation
        print("[3/4] Running simulation...")
        duration = max(24, lit_data.half_life_h * 5) if lit_data.half_life_h else 24
        result = sim.simulate(regimen, duration=duration)
        
        # Extract predictions
        pk_pred = result['pk_parameters']
        
        # Collect observed and predicted values
        observed_values = []
        predicted_values = []
        param_names = []
        
        # Cmax
        if lit_data.cmax_mg_l is not None:
            observed_values.append(lit_data.cmax_mg_l)
            predicted_values.append(pk_pred['cmax'])
            param_names.append('Cmax')
        
        # Tmax
        if lit_data.tmax_h is not None:
            observed_values.append(lit_data.tmax_h)
            predicted_values.append(pk_pred['tmax'])
            param_names.append('Tmax')
        
        # AUC
        if lit_data.auc_mg_h_l is not None:
            observed_values.append(lit_data.auc_mg_h_l)
            predicted_values.append(pk_pred['auc'])
            param_names.append('AUC')
        
        # Half-life
        if lit_data.half_life_h is not None:
            observed_values.append(lit_data.half_life_h)
            predicted_values.append(pk_pred['half_life'])
            param_names.append('t½')
        
        # Clearance
        if lit_data.clearance_l_h is not None:
            observed_values.append(lit_data.clearance_l_h)
            predicted_values.append(pk_pred['clearance'])
            param_names.append('CL')
        
        # Vd
        if lit_data.vd_l is not None:
            observed_values.append(lit_data.vd_l)
            predicted_values.append(pk_pred['vd_ss'])
            param_names.append('Vd')
        
        if len(observed_values) == 0:
            raise ValueError("No PK parameters available for validation")
        
        # Calculate metrics
        print("[4/4] Computing validation metrics...")
        obs_array = np.array(observed_values)
        pred_array = np.array(predicted_values)
        
        metrics_calc = RigorousValidationMetrics()
        metrics_obj = metrics_calc.calculate_comprehensive_metrics(pred_array, obs_array, param_names)
        
        # Convert dataclass to dict for easier handling
        metrics = {
            'r_squared': metrics_obj.r_squared,
            'rmse': metrics_obj.rmse,
            'rmse_percent': metrics_obj.rmse_percent,
            'mae': metrics_obj.mae,
            'afe': metrics_obj.afe,
            'aafe': metrics_obj.aafe,
            'gmfe': metrics_obj.gmfe,
            'within_1.25_fold': metrics_obj.percent_within_1_25fold,
            'within_2_fold': metrics_obj.percent_within_2fold,
            'shapiro_wilk_p': metrics_obj.shapiro_wilk_p,
            'paired_t_test_p': metrics_obj.paired_t_test_p,
            'bias': metrics_obj.bias,
            'precision': metrics_obj.precision,
            'overall_status': metrics_obj.status,
            'notes': metrics_obj.notes
        }
        
        # Print results
        print(f"\n{'─'*80}")
        print("VALIDATION RESULTS:")
        print(f"{'─'*80}")
        print(f"R² = {metrics['r_squared']:.3f}")
        print(f"RMSE% = {metrics['rmse_percent']:.1f}%")
        print(f"AFE = {metrics['afe']:.3f}")
        print(f"AAFE = {metrics['aafe']:.3f}")
        print(f"GMFE = {metrics['gmfe']:.3f}")
        print(f"Within 1.25-fold = {metrics['within_1.25_fold']:.1f}%")
        print(f"Within 2-fold = {metrics['within_2_fold']:.1f}%")
        print(f"Status: {metrics['overall_status'].upper()}")
        
        print(f"\n{'─'*80}")
        print("PARAMETER COMPARISON:")
        print(f"{'─'*80}")
        print(f"{'Parameter':<12} {'Observed':>12} {'Predicted':>12} {'Fold Error':>12}")
        print(f"{'─'*80}")
        
        for i, param in enumerate(param_names):
            obs = observed_values[i]
            pred = predicted_values[i]
            fold_error = pred / obs if obs != 0 else float('inf')
            print(f"{param:<12} {obs:>12.3f} {pred:>12.3f} {fold_error:>12.3f}x")
        
        return {
            'drug_key': drug_key,
            'drug_name': lit_data.drug_name,
            'status': 'success',
            'metrics': metrics,
            'parameters': {
                'observed': {name: val for name, val in zip(param_names, observed_values)},
                'predicted': {name: val for name, val in zip(param_names, predicted_values)}
            },
            'error': None
        }
        
    except Exception as e:
        logger.error(f"❌ Validation failed for {drug_key}: {e}", exc_info=True)
        
        return {
            'drug_key': drug_key,
            'drug_name': VALIDATION_DRUGS.get(drug_key, {}).drug_name if drug_key in VALIDATION_DRUGS else 'Unknown',
            'status': 'failed',
            'metrics': None,
            'parameters': None,
            'error': str(e)
        }


def main():
    """Run quick validation on 10 drugs"""
    print(f"\n{'#'*80}")
    print(f"#  DARWIN PBPK - Quick Validation (10 Drugs)")
    print(f"#  Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"{'#'*80}\n")
    
    results = []
    
    for drug_key in TEST_DRUGS:
        result = validate_single_drug(drug_key)
        results.append(result)
    
    # Aggregate statistics
    print(f"\n{'#'*80}")
    print(f"#  VALIDATION SUMMARY")
    print(f"{'#'*80}\n")
    
    successful = [r for r in results if r['status'] == 'success']
    failed = [r for r in results if r['status'] == 'failed']
    
    print(f"✅ Successful: {len(successful)}/{len(TEST_DRUGS)} ({len(successful)/len(TEST_DRUGS)*100:.1f}%)")
    print(f"❌ Failed: {len(failed)}/{len(TEST_DRUGS)}")
    
    if failed:
        print("\nFailed drugs:")
        for r in failed:
            print(f"  - {r['drug_key']}: {r['error']}")
    
    if successful:
        print(f"\n{'─'*80}")
        print("AGGREGATE METRICS (Successful Validations):")
        print(f"{'─'*80}")
        
        r2_values = [r['metrics']['r_squared'] for r in successful]
        rmse_values = [r['metrics']['rmse_percent'] for r in successful]
        afe_values = [r['metrics']['afe'] for r in successful]
        within_2fold = [r['metrics']['within_2_fold'] for r in successful]
        
        print(f"R² (mean ± SD): {np.mean(r2_values):.3f} ± {np.std(r2_values):.3f}")
        print(f"R² (median): {np.median(r2_values):.3f}")
        print(f"R² (range): [{np.min(r2_values):.3f}, {np.max(r2_values):.3f}]")
        print()
        print(f"RMSE% (mean ± SD): {np.mean(rmse_values):.1f}% ± {np.std(rmse_values):.1f}%")
        print(f"RMSE% (median): {np.median(rmse_values):.1f}%")
        print()
        print(f"AFE (geometric mean): {np.exp(np.mean(np.log(afe_values))):.3f}")
        print(f"Within 2-fold (mean): {np.mean(within_2fold):.1f}%")
        
        # Status distribution
        print(f"\n{'─'*80}")
        print("STATUS DISTRIBUTION:")
        print(f"{'─'*80}")
        status_counts = {}
        for r in successful:
            status = r['metrics']['overall_status']
            status_counts[status] = status_counts.get(status, 0) + 1
        
        for status in ['excellent', 'good', 'acceptable', 'failed']:
            count = status_counts.get(status, 0)
            if count > 0:
                print(f"  {status.capitalize()}: {count}")
    
    # Export results to CSV
    output_dir = Path('/tmp')
    csv_path = output_dir / 'darwin_quick_validation_results.csv'
    json_path = output_dir / 'darwin_quick_validation_results.json'
    
    # Create DataFrame
    df_rows = []
    for r in results:
        if r['status'] == 'success':
            row = {
                'Drug': r['drug_key'],
                'Drug Name': r['drug_name'],
                'Status': r['status'],
                'Validation Status': r['metrics']['overall_status'],
                'R²': r['metrics']['r_squared'],
                'RMSE%': r['metrics']['rmse_percent'],
                'AFE': r['metrics']['afe'],
                'AAFE': r['metrics']['aafe'],
                'Within 2-fold %': r['metrics']['within_2_fold']
            }
        else:
            row = {
                'Drug': r['drug_key'],
                'Drug Name': r['drug_name'],
                'Status': 'failed',
                'Validation Status': 'failed',
                'R²': None,
                'RMSE%': None,
                'AFE': None,
                'AAFE': None,
                'Within 2-fold %': None
            }
        df_rows.append(row)
    
    df = pd.DataFrame(df_rows)
    df.to_csv(csv_path, index=False)
    
    # Export detailed JSON
    with open(json_path, 'w') as f:
        json.dump(results, f, indent=2)
    
    print(f"\n{'─'*80}")
    print("📊 RESULTS EXPORTED:")
    print(f"{'─'*80}")
    print(f"  CSV: {csv_path}")
    print(f"  JSON: {json_path}")
    
    print(f"\n{'#'*80}")
    print(f"#  VALIDATION COMPLETE")
    print(f"{'#'*80}\n")
    
    # Return exit code based on success rate
    success_rate = len(successful) / len(TEST_DRUGS)
    if success_rate >= 0.7:
        print("✅ SUCCESS: 70%+ drugs validated successfully")
        return 0
    else:
        print("⚠️  WARNING: <70% success rate - parameter estimation needs tuning")
        return 1


if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)

