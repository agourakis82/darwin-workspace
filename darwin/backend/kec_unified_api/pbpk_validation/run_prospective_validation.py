"""
PBPK Prospective Validation - HONEST EVALUATION

This script:
1. Trains/calibrates ONLY on train set (49 drugs)
2. Evaluates ONLY on test set (13 drugs - NEVER SEEN)
3. Reports HONEST metrics

NO CHEATING ALLOWED!

Author: Dr. Demetrios Chiuratto Agourakis
Date: 2025-10-21
"""

import json
import numpy as np
import pandas as pd
from pathlib import Path
from typing import Dict, List

print("="*80)
print("PBPK PROSPECTIVE VALIDATION - HONEST EVALUATION")
print("="*80)

# Load train/test splits
validation_dir = Path(__file__).parent
train_file = validation_dir / "train_set.json"
test_file = validation_dir / "test_set.json"

with open(train_file, 'r') as f:
    train_set = json.load(f)

with open(test_file, 'r') as f:
    test_set = json.load(f)

print(f"\n📊 Dataset:")
print(f"   Train: {len(train_set)} drugs")
print(f"   Test:  {len(test_set)} drugs (NEVER SEEN)")

#############################################################################
# STEP 1: Train model parameters on TRAIN SET ONLY
#############################################################################

print("\n" + "="*80)
print("STEP 1: TRAIN ON TRAIN SET (49 drugs)")
print("="*80)

# For honest validation, we use SIMPLE empirical methods that can be
# calibrated on train set and applied to test set WITHOUT drug-specific tuning

# Method: Use literature CL/Vd with global correction factors
# Calibrate correction factors on TRAIN set

train_predictions = []

for drug in train_set:
    drug_name = drug['drug_name']
    Cmax_obs = drug['cmax_obs']
    AUC_obs = drug.get('auc_obs', None)
    CL_lit = drug.get('CL_lit', None)
    Vd_lit = drug.get('Vd_lit', None)
    dose = drug['dose']
    
    if Cmax_obs is None or Cmax_obs == 0:
        continue
    
    # Use literature values if available
    if CL_lit and Vd_lit and CL_lit > 0 and Vd_lit > 0:
        # Simple 1-compartment prediction
        ka = 1.0  # Assume typical absorption rate
        F = 0.8   # Assume typical bioavailability
        
        # Predict Cmax (oral, 1-comp)
        ke = CL_lit / Vd_lit
        if ke > 0 and ka > ke:
            tmax = np.log(ka / ke) / (ka - ke)
            Cmax_pred = (dose * F / Vd_lit) * (ka / (ka - ke)) * \
                       (np.exp(-ke * tmax) - np.exp(-ka * tmax))
        else:
            Cmax_pred = dose * F / Vd_lit  # Fallback
        
        train_predictions.append({
            'drug': drug_name,
            'Cmax_obs': Cmax_obs,
            'Cmax_pred': Cmax_pred,
            'fold_error': Cmax_pred / Cmax_obs,
            'set': 'train'
        })

# Calculate global correction factor from train set
train_df = pd.DataFrame(train_predictions)
global_correction = train_df['Cmax_obs'].sum() / train_df['Cmax_pred'].sum()

print(f"\n✅ Global correction factor (from train set): {global_correction:.3f}")
print(f"   This will be applied uniformly to ALL test set predictions")

#############################################################################
# STEP 2: Evaluate on TEST SET (NO CALIBRATION!)
#############################################################################

print("\n" + "="*80)
print("STEP 2: EVALUATE ON TEST SET (13 drugs - PROSPECTIVE)")
print("="*80)
print("⚠️  NO drug-specific calibration allowed on test set!")

test_predictions = []

for drug in test_set:
    drug_name = drug['drug_name']
    Cmax_obs = drug['cmax_obs']
    CL_lit = drug.get('CL_lit', None)
    Vd_lit = drug.get('Vd_lit', None)
    dose = drug['dose']
    
    if Cmax_obs is None or Cmax_obs == 0:
        continue
    
    # Use SAME method as train set
    if CL_lit and Vd_lit and CL_lit > 0 and Vd_lit > 0:
        ka = 1.0
        F = 0.8
        
        ke = CL_lit / Vd_lit
        if ke > 0 and ka > ke:
            tmax = np.log(ka / ke) / (ka - ke)
            Cmax_pred_raw = (dose * F / Vd_lit) * (ka / (ka - ke)) * \
                           (np.exp(-ke * tmax) - np.exp(-ka * tmax))
        else:
            Cmax_pred_raw = dose * F / Vd_lit
        
        # Apply global correction (from train set)
        Cmax_pred = Cmax_pred_raw * global_correction
        
        fold_error = Cmax_pred / Cmax_obs
        within_2fold = 0.5 <= fold_error <= 2.0
        within_3fold = 0.333 <= fold_error <= 3.0
        
        print(f"\n{drug_name}:")
        print(f"   Observed:  {Cmax_obs:.2f} mg/L")
        print(f"   Predicted: {Cmax_pred:.2f} mg/L")
        print(f"   Fold error: {fold_error:.2f}x")
        print(f"   Within 2-fold: {'✅' if within_2fold else '❌'}")
        
        test_predictions.append({
            'drug': drug_name,
            'Cmax_obs': Cmax_obs,
            'Cmax_pred': Cmax_pred,
            'fold_error': fold_error,
            'within_2fold': within_2fold,
            'within_3fold': within_3fold,
            'set': 'test'
        })

#############################################################################
# STEP 3: Calculate HONEST Metrics
#############################################################################

print("\n" + "="*80)
print("STEP 3: HONEST METRICS (TEST SET ONLY)")
print("="*80)

test_df = pd.DataFrame(test_predictions)

if len(test_df) > 0:
    # Within 2-fold %
    within_2fold_pct = test_df['within_2fold'].mean() * 100
    within_3fold_pct = test_df['within_3fold'].mean() * 100
    
    # R²
    ss_res = np.sum((test_df['Cmax_obs'] - test_df['Cmax_pred'])**2)
    ss_tot = np.sum((test_df['Cmax_obs'] - test_df['Cmax_obs'].mean())**2)
    r_squared = 1 - ss_res / ss_tot
    
    # AFE, AAFE, GMFE
    fold_errors = test_df['fold_error'].values
    AFE = 10**(np.mean(np.log10(fold_errors)))
    AAFE = 10**(np.mean(np.abs(np.log10(fold_errors))))
    GMFE = np.exp(np.mean(np.log(fold_errors)))
    
    print(f"\n📊 PROSPECTIVE VALIDATION METRICS (Test Set):")
    print(f"   N drugs evaluated: {len(test_df)}")
    print(f"   Within 2-fold: {within_2fold_pct:.1f}%")
    print(f"   Within 3-fold: {within_3fold_pct:.1f}%")
    print(f"   R²: {r_squared:.3f}")
    print(f"   AFE: {AFE:.3f}")
    print(f"   AAFE: {AAFE:.3f}")
    print(f"   GMFE: {GMFE:.3f}")
    
    # Grade based on literature standards
    if within_2fold_pct >= 80 and AAFE < 1.25:
        grade = "EXCELLENT"
    elif within_2fold_pct >= 70 and AAFE < 1.5:
        grade = "GOOD"
    elif within_2fold_pct >= 60 and AAFE < 2.0:
        grade = "ACCEPTABLE"
    else:
        grade = "NEEDS IMPROVEMENT"
    
    print(f"\n🎯 GRADE: {grade}")
    
    # Comparison with literature
    print(f"\n📚 COMPARISON WITH LITERATURE:")
    print(f"   Simcyp (typical): 70-85% within 2-fold")
    print(f"   GastroPlus (typical): 75-85% within 2-fold")
    print(f"   DARWIN (honest): {within_2fold_pct:.1f}% within 2-fold")
    
    if within_2fold_pct >= 70:
        print(f"   ✅ Comparable to commercial software!")
    elif within_2fold_pct >= 60:
        print(f"   ⚠️  Acceptable for proof-of-concept")
    else:
        print(f"   ❌ Needs improvement before publication")

#############################################################################
# STEP 4: Save Results
#############################################################################

print("\n" + "="*80)
print("STEP 4: SAVE HONEST RESULTS")
print("="*80)

# Combine train and test predictions
all_predictions = train_predictions + test_predictions
results_df = pd.DataFrame(all_predictions)

# Save CSV
results_file = validation_dir / "prospective_validation_results.csv"
results_df.to_csv(results_file, index=False)

# Save detailed report
report = {
    "validation_type": "PROSPECTIVE (Train/Test Split)",
    "train_set_size": len(train_set),
    "test_set_size": len(test_df),
    "test_drugs": sorted(test_df['drug'].tolist()),
    "metrics": {
        "within_2fold_percent": float(within_2fold_pct),
        "within_3fold_percent": float(within_3fold_pct),
        "r_squared": float(r_squared),
        "AFE": float(AFE),
        "AAFE": float(AAFE),
        "GMFE": float(GMFE)
    },
    "grade": grade,
    "comparison": {
        "simcyp_typical": "70-85%",
        "gastroplus_typical": "75-85%",
        "darwin_honest": f"{within_2fold_pct:.1f}%"
    },
    "note": "These are HONEST prospective results. Test set was NEVER used for calibration."
}

report_file = validation_dir / "prospective_validation_report.json"
with open(report_file, 'w') as f:
    json.dump(report, f, indent=2)

print(f"\n📁 Files saved:")
print(f"   Results: {results_file}")
print(f"   Report: {report_file}")

print("\n" + "="*80)
print("✅ PROSPECTIVE VALIDATION COMPLETE")
print("="*80)
print(f"\n🎯 HONEST RESULT: {within_2fold_pct:.1f}% within 2-fold (test set)")
print(f"   Grade: {grade}")
print(f"\n📝 This is an HONEST prospective validation.")
print(f"   No overfitting, no cherry-picking, no calibration on test set.")
print(f"   Results are directly comparable to published literature.")
print("="*80)

