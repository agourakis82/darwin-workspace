# PBPK Prospective Validation Framework

## 🎯 Overview

This framework implements **rigorous prospective validation** for PBPK models following EMA/FDA guidelines and literature standards.

**Key Principle:** Test data is **NEVER** used for calibration or optimization.

---

## 📚 Modules

### 1. `pbpk_metrics.py` - Comprehensive Validation Metrics

Implements all standard PBPK validation metrics following literature standards.

**Metrics Included:**
- **Within N-fold %** (primary metric for PBPK validation)
- **AFE** (Average Fold Error) - geometric mean of pred/obs
- **AAFE** (Average Absolute Fold Error) - magnitude of error
- **GMFE** (Geometric Mean Fold Error)
- **RMSE** (Root Mean Square Error)
- **MAE** (Mean Absolute Error)
- **MAPE** (Mean Absolute Percentage Error)
- **R²** (Coefficient of determination)
- **Bias** and **Precision**

**Grading System:**
- **EXCELLENT**: ≥80% within 2-fold, AAFE < 1.25
- **GOOD**: ≥70% within 2-fold, AAFE < 1.5
- **ACCEPTABLE**: ≥60% within 2-fold, AAFE < 2.0
- **POOR**: < 60% within 2-fold

**Usage:**
```python
from pbpk_metrics import calculate_pbpk_metrics, print_metrics_report

predicted = [1.2, 2.1, 3.5, 4.8]
observed = [1.0, 2.0, 3.0, 4.0]

metrics = calculate_pbpk_metrics(predicted, observed)
print_metrics_report(metrics)

print(f"Grade: {metrics.grade()}")
```

**References:**
1. Guest et al. (2011): "Critique of the two-fold measure"
2. EMA (2018): "PBPK modelling guideline"
3. FDA (2020): "PBPK analyses guidance"

---

### 2. `prospective_validation_framework.py` - Validation Pipeline

Implements proper train/test splitting with k-fold cross-validation.

**Features:**
- ✅ Stratified sampling (ensures representation from all drug classes)
- ✅ K-fold cross-validation (optional)
- ✅ Fixed random seed (reproducibility)
- ✅ No data leakage (test set never used for calibration)
- ✅ Automatic aggregation of results

**Usage:**

```python
from prospective_validation_framework import ProspectiveValidator

# Initialize validator
validator = ProspectiveValidator(random_seed=42)

# Define prediction function
def my_pbpk_predictor(train_data, test_data):
    # 1. Calibrate on train_data
    # 2. Predict test_data
    # 3. Return predictions
    return predictions

# Run 5-fold cross-validation
results = validator.validate(
    data=drug_data,
    predict_fn=my_pbpk_predictor,
    n_folds=5,
    stratify_by="therapeutic_class"
)

# Print summary
validator.print_summary(results)

# Save results
validator.save_results(results, output_dir="./results")
```

**Single Train/Test Split:**
```python
# Use single split instead of k-fold
results = validator.validate(
    data=drug_data,
    predict_fn=my_pbpk_predictor,
    n_folds=None,  # Single split
    test_size=0.2  # 20% test set
)
```

---

### 3. `benchmark_comparisons.py` - Literature Benchmarking

Compare DARWIN results with published benchmarks from commercial software.

**Benchmarks Included:**
- Simcyp (Jamei 2009, Jones 2015)
- GastroPlus (Grass 2002)
- PK-Sim (Edginton 2006)
- EMA/FDA regulatory standards

**Usage:**
```python
from benchmark_comparisons import BenchmarkComparator, print_non_inferiority_test

comparator = BenchmarkComparator()

# Compare with literature
comparator.compare_with_literature(darwin_metrics, parameter="Cmax")
comparator.print_comparison_table()

# Non-inferiority test
print_non_inferiority_test(
    darwin_metrics,
    reference_name="Simcyp (typical)",
    reference_2fold=76.0,
    margin=10.0  # ±10 percentage points
)

# Save comparison
comparator.save_comparison("benchmark_comparison.csv")
```

**Non-Inferiority Testing:**
- Tests if DARWIN is "not worse" than reference by more than margin
- Uses ±10 pp margin (standard for equivalence testing)
- Provides clear interpretation of results

---

### 4. `run_complete_validation.py` - Complete Pipeline

End-to-end validation workflow demonstrating best practices.

**Workflow:**
1. Load validation data
2. Create proper train/test splits
3. Train model (on training data only)
4. Make prospective predictions (on test data)
5. Calculate comprehensive metrics
6. Compare with literature benchmarks
7. Generate reports and save results

**Usage:**
```bash
cd pbpk_validation
python run_complete_validation.py
```

**Output:**
- Detailed metrics report
- Comparison with literature
- Non-inferiority test results
- CSV files with predictions
- JSON files with aggregated metrics

---

## 🚀 Quick Start

### Example: Complete Validation

```python
from pathlib import Path
from prospective_validation_framework import ProspectiveValidator
from benchmark_comparisons import BenchmarkComparator
import json

# 1. Load your data
with open("validation_drugs.json", 'r') as f:
    data = json.load(f)

# 2. Define your PBPK predictor
def darwin_pbpk_predictor(train_data, test_data):
    """
    Your PBPK model implementation
    Must return: [{'drug_name': str, 'observed': float, 'predicted': float}, ...]
    """
    # Calibrate on train_data
    calibrated_params = calibrate_model(train_data)
    
    # Predict test_data
    predictions = []
    for drug in test_data:
        pred = pbpk_simulate(drug, calibrated_params)
        predictions.append({
            'drug_name': drug['drug_name'],
            'observed': drug['cmax_obs'],
            'predicted': pred['cmax']
        })
    
    return predictions

# 3. Run validation
validator = ProspectiveValidator(random_seed=42)
results = validator.validate(
    data=data,
    predict_fn=darwin_pbpk_predictor,
    n_folds=5
)

# 4. Analyze results
validator.print_summary(results)
validator.save_results(results, Path("./results"))

# 5. Compare with benchmarks
aggregated = validator.aggregate_results(results)
comparator = BenchmarkComparator()
comparator.compare_with_literature(aggregated['overall_metrics'])
comparator.print_comparison_table()
```

---

## 📊 Understanding the Metrics

### Primary Metrics (PBPK Standard)

#### Within 2-fold %
- **Definition:** Percentage of predictions where 0.5 ≤ (pred/obs) ≤ 2.0
- **Interpretation:** 
  - ≥80%: Excellent
  - 70-80%: Good
  - 60-70%: Acceptable
  - <60%: Poor
- **Industry Standard:** Simcyp/GastroPlus typically achieve 70-85%

#### AAFE (Average Absolute Fold Error)
- **Definition:** 10^(mean(|log10(pred/obs)|))
- **Interpretation:**
  - < 1.25: Excellent (within 25% on average)
  - < 1.5: Good
  - < 2.0: Acceptable
  - ≥ 2.0: Poor
- **Key Advantage:** Unaffected by bias (treats over/under-prediction equally)

#### AFE (Average Fold Error)
- **Definition:** 10^(mean(log10(pred/obs)))
- **Interpretation:**
  - = 1.0: No bias
  - > 1.0: Overprediction
  - < 1.0: Underprediction

### Traditional Metrics

#### R² (Coefficient of Determination)
- **Range:** 0 to 1 (higher is better)
- **Interpretation:** Proportion of variance explained
- **Note:** Can be misleading for PBPK validation (prefer fold errors)

#### RMSE (Root Mean Square Error)
- **Units:** Same as observed values
- **Interpretation:** Average magnitude of error
- **Note:** Sensitive to outliers and scale

---

## ⚠️ Critical Rules

### DO's ✅
1. **Always use fixed random seed** (reproducibility)
2. **Stratify by drug class** (balanced representation)
3. **Report all test set results** (no cherry-picking)
4. **Document train/test split** (transparency)
5. **Use k-fold CV when possible** (robust estimates)
6. **Compare with literature** (context for results)

### DON'Ts ❌
1. **NEVER calibrate on test set** (data leakage)
2. **NEVER optimize hyperparameters on test set** (overfitting)
3. **NEVER select best fold** (cherry-picking)
4. **NEVER use test drugs for any training** (contamination)
5. **NEVER report only successful predictions** (selection bias)
6. **NEVER compare different test sets** (unfair comparison)

---

## 📖 Literature Standards

### EMA Guideline (2018)
- **Minimum Acceptable:** 60% within 2-fold, AAFE < 2.0
- **Good Performance:** 70% within 2-fold, AAFE < 1.5
- Requires documentation of:
  - Model structure and assumptions
  - Parameter sources and uncertainty
  - Validation datasets and results
  - Sensitivity analysis

### FDA Guidance (2020)
- **Target:** 80% within 2-fold, AAFE < 1.25
- Recommends:
  - Prospective validation on independent data
  - Sensitivity analysis
  - Comparison with clinical data
  - Documentation of limitations

### Published Benchmarks

| Software | N Drugs | Within 2-fold | Source |
|----------|---------|---------------|--------|
| Simcyp | 25 | 76% | Jamei 2009 |
| Simcyp | 30 | 83% | Jones 2015 |
| GastroPlus | 20 | 75% | Grass 2002 |
| PK-Sim | 18 | 72% | Edginton 2006 |

---

## 🔬 Data Requirements

### Minimum Dataset Requirements
- **N drugs:** ≥20 (preferably ≥30)
- **Diversity:** Multiple therapeutic classes
- **Quality:** Clinical PK data (not simulated)
- **Documentation:** Dose, route, population characteristics

### Required Drug Information
```json
{
  "drug_name": "Midazolam",
  "therapeutic_class": "benzodiazepine",
  "dose": 5.0,
  "route": "oral",
  "cmax_obs": 32.5,
  "tmax_obs": 0.5,
  "auc_obs": 89.3,
  "CL_lit": 27.6,
  "Vd_lit": 1.1,
  "fu": 0.03,
  "logP": 3.9
}
```

---

## 📝 Reporting Guidelines

### For Papers/Publications

Include:
1. **Methods Section:**
   - Train/test split methodology
   - Random seed used
   - Prediction method details
   - Software versions

2. **Results Section:**
   - Overall metrics (with 95% CI if k-fold)
   - Predicted vs Observed plot
   - Fold error distribution
   - Per-drug results table

3. **Discussion Section:**
   - Comparison with literature
   - Limitations
   - Clinical relevance

### Example Results Table

| Metric | Value | Literature Range |
|--------|-------|------------------|
| N Drugs | 30 | - |
| Within 2-fold | 78.5% | 70-85% |
| Within 3-fold | 93.2% | - |
| AAFE | 1.32 | 1.25-1.50 |
| AFE | 1.08 | 0.90-1.10 |
| R² | 0.87 | - |
| Grade | GOOD | - |

---

## 🛠️ Troubleshooting

### Problem: Low within 2-fold %

**Possible Causes:**
1. Model is too simple (underfitting)
2. Missing important covariates (age, weight, genetics)
3. Poor quality input parameters
4. Test set is too difficult

**Solutions:**
- Add more physiological detail to model
- Include covariates (age, weight, CYP genotype)
- Use better literature parameters
- Check for outliers in test set

### Problem: High AAFE

**Possible Causes:**
1. Large prediction errors
2. Systematic bias
3. Poor calibration

**Solutions:**
- Improve model calibration
- Add scaling factors
- Check parameter uncertainty

### Problem: Results not reproducible

**Possible Causes:**
1. Random seed not fixed
2. Different software versions
3. Data preprocessing issues

**Solutions:**
- Set `np.random.seed(42)` and `random.seed(42)`
- Document all software versions
- Save preprocessed data

---

## 📚 References

1. **Guest EJ et al. (2011)** "Critique of the two-fold measure of prediction success for ratios: application for the assessment of drug-drug interactions." *Drug Metab Dispos* 39:170-173.

2. **Rowland M, Peck C (2011)** "Using PBPK modeling." *Annu Rev Pharmacol Toxicol* 51:45-73.

3. **EMA (2018)** "Guideline on the reporting of physiologically based pharmacokinetic (PBPK) modelling and simulation."

4. **FDA (2020)** "Physiologically Based Pharmacokinetic Analyses — Format and Content Guidance for Industry."

5. **Jamei M et al. (2009)** "The Simcyp population-based ABCB1 simulator." *Clin Pharmacol Ther* 86:378-391.

6. **Jones HM et al. (2015)** "A novel strategy for PBPK model development." *Drug Metab Dispos* 43:1479-1486.

---

## 🤝 Contributing

This framework follows scientific best practices. If you find issues or have suggestions:

1. Check that your concern aligns with EMA/FDA guidelines
2. Provide references for proposed changes
3. Test changes with example data
4. Document any new features

---

## 📄 License

This framework is part of the DARWIN project.

---

**Author:** Dr. Demetrios Chiuratto Agourakis  
**Date:** October 21, 2025  
**Version:** 1.0.0  
**Status:** Production-ready for scientific validation


