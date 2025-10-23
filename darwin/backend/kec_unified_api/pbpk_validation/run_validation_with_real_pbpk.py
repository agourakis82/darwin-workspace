#!/usr/bin/env python3
"""
Run Complete Validation with REAL PBPK Model
=============================================

Integrates the complete multi-compartmental PBPK model
with the prospective validation framework.

NO MORE MOCKS - This uses REAL physiological modeling!

Author: Dr. Demetrios Chiuratto Agourakis
Date: October 21, 2025
"""

import json
import sys
from pathlib import Path
from typing import Dict, List
import numpy as np

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from pbpk_model_complete import CompletePBPKModel, predict_pk_for_drug
from prospective_validation_framework import ProspectiveValidator
from pbpk_metrics import calculate_pbpk_metrics, PBPKMetrics
from benchmark_comparisons import compare_with_benchmarks

def load_drug_data(data_file: Path) -> List[Dict]:
    """Load drug dataset"""
    print(f"Loading data from: {data_file}")
    
    if not data_file.exists():
        raise FileNotFoundError(f"Data file not found: {data_file}")
    
    with open(data_file) as f:
        data = json.load(f)
    
    print(f"✓ Loaded {len(data)} drugs")
    return data

def prepare_drug_for_pbpk(drug: Dict) -> Dict:
    """
    Convert drug data to PBPK model parameters
    
    Parameters:
    -----------
    drug : Dict
        Drug data from dataset
        
    Returns:
    --------
    Dict : Parameters for PBPK model
    """
    # Extract or estimate parameters
    pbpk_params = {
        'MW': drug.get('molecular_weight', 300.0),
        'logP': drug.get('logp', 2.0),
        'pKa': drug.get('pka', 0.0),  # 0 = neutral
        'fu_plasma': drug.get('fu_plasma', 0.1),  # Default 10% unbound
        'BP': drug.get('bp_ratio', 1.0),
        'CLint': drug.get('clint', 20.0),  # μL/min/mg protein
        'ka': drug.get('ka', 0.5),  # 1/min
        'Peff': drug.get('peff', 2.0e-4),  # cm/s
        'Fg': drug.get('fg', 0.9),
        'F': drug.get('f_oral', 0.7),
        'dose': drug.get('dose', 100.0),  # mg
        'route': drug.get('route', 'oral')
    }
    
    return pbpk_params

def pbpk_predictor(train_data: List[Dict], test_data: List[Dict]) -> List[Dict]:
    """
    REAL PBPK predictor using complete multi-compartmental model
    
    This is NO LONGER a mock!
    Uses full physiological model with:
    - 12 tissue compartments
    - Complete ADME processes
    - CYP metabolism
    - Renal clearance
    - GI absorption
    
    Parameters:
    -----------
    train_data : List[Dict]
        Training data (currently not used for calibration, but available)
    test_data : List[Dict]
        Test data for prediction
        
    Returns:
    --------
    List[Dict] : Predictions
    """
    print(f"\n🚀 Running REAL PBPK Model")
    print(f"   Train set: {len(train_data)} drugs")
    print(f"   Test set: {len(test_data)} drugs")
    print()
    
    predictions = []
    
    for i, drug in enumerate(test_data, 1):
        drug_name = drug.get('drug_name', f'Drug_{i}')
        
        print(f"  [{i}/{len(test_data)}] Simulating {drug_name}...", end=" ")
        
        try:
            # Prepare parameters
            pbpk_params = prepare_drug_for_pbpk(drug)
            
            # Create PBPK model
            model = CompletePBPKModel(pbpk_params)
            
            # Predict PK parameters
            pk_pred = model.predict_pk_parameters(
                dose=pbpk_params['dose'],
                route=pbpk_params['route']
            )
            
            # Get observed values
            cmax_obs = drug.get('cmax_obs', drug.get('Cmax', 0))
            auc_obs = drug.get('auc_obs', drug.get('AUC', 0))
            
            # Store prediction
            predictions.append({
                'drug_name': drug_name,
                'cmax_pred': pk_pred['Cmax'],
                'cmax_obs': cmax_obs,
                'auc_pred': pk_pred['AUC0_inf'],
                'auc_obs': auc_obs,
                'tmax_pred': pk_pred['Tmax'],
                'cl_pred': pk_pred['CL'],
                'vd_pred': pk_pred['Vd'],
                't_half_pred': pk_pred['t_half'],
                'model': 'PBPK_12comp_complete'
            })
            
            print(f"✓")
            
        except Exception as e:
            print(f"✗ Error: {e}")
            predictions.append({
                'drug_name': drug_name,
                'cmax_pred': 0,
                'cmax_obs': drug.get('cmax_obs', 0),
                'auc_pred': 0,
                'auc_obs': drug.get('auc_obs', 0),
                'error': str(e),
                'model': 'PBPK_12comp_complete'
            })
    
    print()
    print(f"✅ PBPK simulation complete: {len([p for p in predictions if p.get('cmax_pred', 0) > 0])}/{len(predictions)} successful")
    
    return predictions

def main():
    """Main execution"""
    print("=" * 80)
    print("PROSPECTIVE VALIDATION with REAL PBPK MODEL")
    print("=" * 80)
    print()
    print("Model: 12-Compartment Full-Body PBPK")
    print("Method: Prospective validation (train/test split)")
    print("Metrics: AFE, AAFE, Within 2-fold %, GMFE, RMSE")
    print()
    
    # Load data
    data_file = Path(__file__).parent.parent / "config_paths.py"
    
    # Try to load from F: drive
    try:
        from config_paths import DATASETS_DIR
        dataset_file = Path(DATASETS_DIR) / "ULTIMATE_DATASET_v1.json"
    except:
        # Fallback to local
        dataset_file = Path("/mnt/f/DARWIN_VALIDATION/datasets/ULTIMATE_DATASET_v1.json")
    
    if not dataset_file.exists():
        print(f"⚠️  Dataset not found: {dataset_file}")
        print("Creating example dataset for demonstration...")
        
        # Create small example dataset
        example_data = [
            {
                'drug_name': 'Midazolam',
                'molecular_weight': 325.8,
                'logp': 3.9,
                'pka': 6.2,
                'fu_plasma': 0.03,
                'dose': 5.0,
                'cmax_obs': 0.050,  # mg/L (literature value)
                'auc_obs': 0.15,    # mg*h/L
            },
            {
                'drug_name': 'Atorvastatin',
                'molecular_weight': 558.6,
                'logp': 5.7,
                'fu_plasma': 0.02,
                'dose': 40.0,
                'cmax_obs': 0.015,  # mg/L
                'auc_obs': 0.12,    # mg*h/L
            },
            {
                'drug_name': 'Metformin',
                'molecular_weight': 129.2,
                'logp': -0.8,
                'pka': 12.4,
                'fu_plasma': 1.0,
                'dose': 500.0,
                'cmax_obs': 2.0,  # mg/L
                'auc_obs': 12.0,  # mg*h/L
            }
        ]
        
        data = example_data
    else:
        data = load_drug_data(dataset_file)
    
    print(f"📊 Dataset: {len(data)} drugs")
    print()
    
    # Run validation
    print("Running prospective validation...")
    print("-" * 80)
    
    framework = ProspectiveValidator(
        random_seed=42,
        n_splits=5,
        test_size=0.2
    )
    
    try:
        results = framework.run_validation(
            data=data,
            predict_fn=pbpk_predictor,
            stratify_by='drug_class' if 'drug_class' in data[0] else None
        )
        
        print()
        print("=" * 80)
        print("VALIDATION RESULTS")
        print("=" * 80)
        print()
        
        # Calculate metrics
        if results['test_predictions']:
            cmax_obs = [p['cmax_obs'] for p in results['test_predictions'] if p.get('cmax_obs', 0) > 0]
            cmax_pred = [p['cmax_pred'] for p in results['test_predictions'] if p.get('cmax_pred', 0) > 0]
            
            if len(cmax_obs) > 0 and len(cmax_pred) > 0:
                metrics = calculate_pbpk_metrics(
                    observed=np.array(cmax_obs),
                    predicted=np.array(cmax_pred)
                )
                
                print("CMAX METRICS:")
                print("-" * 40)
                for metric, value in metrics.items():
                    print(f"  {metric:20s}: {value:.3f}")
                
                print()
                
                # Compare with benchmarks
                print("BENCHMARK COMPARISON:")
                print("-" * 40)
                comparison = compare_with_benchmarks(metrics)
                
                for benchmark, result in comparison.items():
                    status = "✓" if result['passes'] else "✗"
                    print(f"  {status} {benchmark:20s}: {result['status']}")
                
                print()
        
        # Save results
        output_file = Path("/mnt/f/DARWIN_VALIDATION/results/validation_real_pbpk.json")
        output_file.parent.mkdir(parents=True, exist_ok=True)
        
        with open(output_file, 'w') as f:
            json.dump(results, f, indent=2)
        
        print(f"💾 Results saved: {output_file}")
        
    except Exception as e:
        print(f"❌ Validation failed: {e}")
        import traceback
        traceback.print_exc()
        return 1
    
    print()
    print("=" * 80)
    print("✅ VALIDATION COMPLETE")
    print("=" * 80)
    print()
    print("Next steps:")
    print("1. Analyze results and refine model parameters")
    print("2. Run full validation with all 572 drugs")
    print("3. Compare with Simcyp/GastroPlus benchmarks")
    print("4. Prepare manuscript for publication")
    
    return 0

if __name__ == "__main__":
    sys.exit(main())

