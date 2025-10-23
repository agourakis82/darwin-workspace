#!/usr/bin/env python3
"""
Quick Start Example - Prospective Validation
=============================================

This script demonstrates how to use the prospective validation framework
with a minimal working example.

Author: Dr. Demetrios Chiuratto Agourakis
Date: October 21, 2025
"""

import numpy as np
from pathlib import Path

# Import our validation framework
from pbpk_metrics import calculate_pbpk_metrics, print_metrics_report
from prospective_validation_framework import ProspectiveValidator
from benchmark_comparisons import BenchmarkComparator, print_non_inferiority_test


def create_example_data(n_drugs=30):
    """
    Create example drug data for demonstration
    
    In a real application, you would load this from:
    - FDA Clinical Pharmacology reviews
    - EMA assessment reports
    - Published clinical trials
    - Your own clinical data
    """
    np.random.seed(42)
    
    therapeutic_classes = ["cardiovascular", "analgesic", "antibiotic", "antidepressant"]
    
    data = []
    for i in range(n_drugs):
        # Generate realistic pharmacokinetic parameters
        CL = np.random.lognormal(2.0, 0.5)    # Clearance (L/h)
        Vd = np.random.lognormal(3.5, 0.5)    # Volume of distribution (L)
        dose = np.random.choice([10, 25, 50, 100, 200])  # Dose (mg)
        
        # Simulate observed Cmax with biological variability
        Cmax_theoretical = dose / Vd
        Cmax_obs = Cmax_theoretical * np.random.lognormal(0, 0.25)
        
        data.append({
            'drug_name': f"Drug_{i+1}",
            'therapeutic_class': therapeutic_classes[i % len(therapeutic_classes)],
            'dose': dose,
            'CL_lit': CL,
            'Vd_lit': Vd,
            'cmax_obs': Cmax_obs,
            'route': 'oral'
        })
    
    return data


def example_pbpk_predictor(train_data, test_data):
    """
    Example PBPK prediction function
    
    This demonstrates the interface your PBPK model should implement:
    
    1. train_data: List of drug dicts for calibration/training
    2. test_data: List of drug dicts for prediction
    3. Returns: List of predictions with 'drug_name', 'observed', 'predicted'
    
    In a real implementation, replace this with your actual PBPK model!
    """
    print("  [Predictor] Calibrating on training data...")
    
    # Step 1: Calibrate global correction factor on train set
    train_fold_errors = []
    for drug in train_data:
        if 'CL_lit' in drug and 'Vd_lit' in drug:
            # Simple 1-compartment prediction
            CL = drug['CL_lit']
            Vd = drug['Vd_lit']
            dose = drug['dose']
            
            if CL > 0 and Vd > 0:
                # Simplified steady-state Cmax
                Cmax_pred = dose / Vd
                Cmax_obs = drug['cmax_obs']
                
                if Cmax_obs > 0:
                    train_fold_errors.append(Cmax_pred / Cmax_obs)
    
    # Calculate correction factor from training data
    if len(train_fold_errors) > 0:
        # Geometric mean of fold errors
        correction = 1.0 / np.exp(np.mean(np.log(train_fold_errors)))
    else:
        correction = 1.0
    
    print(f"  [Predictor] Correction factor: {correction:.3f}")
    
    # Step 2: Predict test set using calibrated model
    print("  [Predictor] Predicting test data...")
    predictions = []
    
    for drug in test_data:
        if 'CL_lit' in drug and 'Vd_lit' in drug:
            CL = drug['CL_lit']
            Vd = drug['Vd_lit']
            dose = drug['dose']
            
            if CL > 0 and Vd > 0:
                # Apply calibrated model (NO FITTING TO TEST DATA!)
                Cmax_pred_raw = dose / Vd
                Cmax_pred = Cmax_pred_raw * correction
                
                predictions.append({
                    'drug_name': drug['drug_name'],
                    'observed': drug['cmax_obs'],
                    'predicted': Cmax_pred
                })
    
    return predictions


def main():
    """
    Main demonstration workflow
    """
    print("="*80)
    print("PROSPECTIVE VALIDATION - QUICK START EXAMPLE")
    print("="*80)
    print("\nThis demonstrates the complete validation workflow:")
    print("  1. Load/create drug data")
    print("  2. Run prospective validation with k-fold CV")
    print("  3. Calculate comprehensive metrics")
    print("  4. Compare with literature benchmarks")
    print("  5. Save results\n")
    
    # =================================================================
    # STEP 1: Prepare Data
    # =================================================================
    print("STEP 1: Preparing example data...")
    print("-" * 80)
    
    # In real use, load from FDA/EMA data
    data = create_example_data(n_drugs=30)
    print(f"✅ Created {len(data)} example drugs")
    print(f"   Classes: {set(d['therapeutic_class'] for d in data)}\n")
    
    # =================================================================
    # STEP 2: Initialize Validator
    # =================================================================
    print("STEP 2: Initializing validator...")
    print("-" * 80)
    
    validator = ProspectiveValidator(random_seed=42)
    print("✅ Validator initialized with fixed random seed (reproducibility)\n")
    
    # =================================================================
    # STEP 3: Run Prospective Validation
    # =================================================================
    print("STEP 3: Running 5-fold cross-validation...")
    print("-" * 80)
    print("⚠️  IMPORTANT: Test set is NEVER used for calibration!\n")
    
    results = validator.validate(
        data=data,
        predict_fn=example_pbpk_predictor,
        n_folds=5,
        stratify_by="therapeutic_class"
    )
    
    print("✅ Validation complete!\n")
    
    # =================================================================
    # STEP 4: Analyze Results
    # =================================================================
    print("STEP 4: Analyzing results...")
    print("-" * 80)
    
    validator.print_summary(results)
    
    # =================================================================
    # STEP 5: Compare with Literature
    # =================================================================
    print("\nSTEP 5: Comparing with published benchmarks...")
    print("-" * 80)
    
    # Get aggregated metrics
    aggregated = validator.aggregate_results(results)
    
    # Create metrics object for comparison
    from pbpk_metrics import PBPKMetrics
    darwin_metrics = PBPKMetrics(**aggregated['overall_metrics'])
    
    # Compare with literature
    comparator = BenchmarkComparator()
    comparator.compare_with_literature(darwin_metrics, parameter="Cmax")
    comparator.print_comparison_table()
    
    # Non-inferiority test vs Simcyp
    print_non_inferiority_test(
        darwin_metrics,
        reference_name="Simcyp (typical)",
        reference_2fold=76.0,
        margin=10.0
    )
    
    # =================================================================
    # STEP 6: Save Results
    # =================================================================
    print("\nSTEP 6: Saving results...")
    print("-" * 80)
    
    output_dir = Path("./validation_results")
    output_dir.mkdir(exist_ok=True)
    
    validator.save_results(results, output_dir, prefix="quickstart")
    
    comparison_file = output_dir / "benchmark_comparison.csv"
    comparator.save_comparison(comparison_file)
    
    print(f"✅ Results saved to: {output_dir}")
    print(f"   - Predictions CSV")
    print(f"   - Detailed results JSON")
    print(f"   - Benchmark comparison CSV")
    
    # =================================================================
    # FINAL SUMMARY
    # =================================================================
    print("\n" + "="*80)
    print("VALIDATION SUMMARY")
    print("="*80)
    print(f"\n✅ Prospective validation completed successfully!")
    print(f"\n📊 Key Results:")
    print(f"   • Drugs validated: {darwin_metrics.n_samples}")
    print(f"   • Within 2-fold: {darwin_metrics.within_2fold_percent:.1f}%")
    print(f"   • AAFE: {darwin_metrics.aafe:.3f}")
    print(f"   • Grade: {darwin_metrics.grade()}")
    print(f"\n📈 Method:")
    print(f"   • 5-fold cross-validation")
    print(f"   • Stratified by therapeutic class")
    print(f"   • Zero data leakage")
    print(f"   • Fixed random seed (reproducible)")
    print(f"\n🎯 Next Steps:")
    print(f"   1. Replace example_pbpk_predictor with your real PBPK model")
    print(f"   2. Load real clinical data (FDA/EMA/trials)")
    print(f"   3. Run validation and compare with benchmarks")
    print(f"   4. Use results in scientific publications")
    print("\n" + "="*80 + "\n")


if __name__ == "__main__":
    main()


