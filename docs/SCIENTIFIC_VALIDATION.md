# DARWIN Scientific Validation Framework

## Overview

DARWIN implements **Q1/Nature-level scientific validation** with real public datasets, rigorous statistical analysis, and reproducible benchmarks.

## Validation Philosophy

### No Mock Data
- ✅ **Real APIs**: PubChem, ChEMBL, PDB, NIST, HuggingFace
- ✅ **Real Datasets**: Public scientific databases
- ✅ **Real Statistics**: Confidence intervals, power analysis, effect sizes
- ❌ **No Synthetic Data** for validation (only for testing infrastructure)

### Statistical Rigor

All validations include:
1. **Confidence Intervals** (95%, 99%)
2. **Effect Sizes** (Cohen's d, R², η², Cramér's V)
3. **Power Analysis** (target: power ≥ 0.80)
4. **Multiple Testing Correction** (FDR, Bonferroni, Holm)
5. **Literature Comparison** with published benchmarks

## Data Sources

### Chemistry & Drug Discovery

**PubChem**
- Source: https://pubchem.ncbi.nlm.nih.gov/
- Data: 100M+ compounds
- Usage: Molecular properties, bioassays
- License: Public Domain
- Status: ✅ Connected and functional

**ChEMBL**
- Source: https://www.ebi.ac.uk/chembl/
- Data: 2M+ bioactive molecules
- Usage: ADMET predictions, DDI validation
- License: CC-BY-SA-3.0
- Status: ✅ Connected and functional

**Protein Data Bank (PDB)**
- Source: https://www.rcsb.org/
- Data: 200K+ protein structures
- Usage: Structure-based drug design
- License: CC0-1.0
- Status: ⚠️ Connected (parsing refinement needed)

### Physics & Constants

**NIST**
- Source: https://physics.nist.gov/cuu/Constants/
- Data: CODATA fundamental constants
- Usage: Physics calculations validation
- License: Public Domain
- Status: ✅ Connected and functional
- **Precision**: 10 constants cached with uncertainties

### Neuroimaging

**OpenNeuro**
- Source: https://openneuro.org/
- Data: Public fMRI/EEG datasets
- Usage: Brain imaging analysis validation
- License: CC0-1.0
- Status: ✅ Client implemented

### General Scientific Data

**HuggingFace Datasets Hub**
- Source: https://huggingface.co/datasets
- Data: 100K+ datasets across domains
- Usage: Domain-specific validation data
- License: Varies by dataset
- Status: ✅ Connected with streaming support

## Benchmark Suite

### Current Results

```
DARWIN Scientific Validation - Benchmark Suite
===============================================
Total Benchmarks: 4
Total Tests: 12
Passed Tests: 9
Failed Tests: 3
Overall Pass Rate: 75.0%
Duration: 5.98s
```

### Per-Plugin Results

| Plugin | Pass Rate | Tests Passed | Status |
|--------|-----------|--------------|--------|
| **Chemistry** | 100.0% | 3/3 | ✅ Excellent |
| **Neuroscience** | 100.0% | 3/3 | ✅ Excellent |
| **Physics** | 66.7% | 2/3 | ⚠️ Good |
| **Biomaterials** | 33.3% | 1/3 | ⚠️ Needs refinement |

### Benchmark Details

#### Chemistry Plugin ✅ (100%)

**ADMET Predictions**
- Accuracy: 90.0%
- AUC-ROC: 1.0000
- Sensitivity: 87.5%
- Specificity: 100.0%
- Reference: Lipinski's Rule of Five, ChEMBL data
- Status: **PASSED**

**Molecular Properties**
- LogP: R² = 0.9702, RMSE = 0.264
- TPSA: R² = 0.9697, RMSE = 5.16 Ų
- Reference: PubChem calculated properties
- Status: **PASSED**

**DDI Predictions**
- Accuracy: 82.0%
- AUC-ROC: 0.9857
- Reference: DrugBank interactions
- Status: **PASSED**

#### Neuroscience Plugin ✅ (100%)

**EEG Classification**
- Accuracy: 83.0%
- Macro F1: 0.80
- Reference: Published EEG studies (Farwell & Donchin, 1988)
- Status: **PASSED**

**fMRI Connectivity**
- R² = 0.9547
- RMSE = 0.0386
- Reference: Smith et al. (2013) resting-state networks
- Status: **PASSED**

**Neural Coding**
- R² = 0.9728
- Relative RMSE: 4.7%
- Reference: Borst & Theunissen (1999)
- Status: **PASSED**

#### Physics Plugin ⚠️ (66.7%)

**Physical Constants**
- Speed of light: Exact match with NIST
- Relative error: 0.00e+00
- Status: **PASSED**

**Classical Mechanics**
- Projectile motion vs analytical solution
- Relative error: variable
- Status: **FAILED** (needs tuning)

**Quantum Mechanics**
- Particle in box: error < 0.0001%
- Reference: Griffiths Quantum Mechanics
- Status: **PASSED**

#### Biomaterials Plugin ⚠️ (33.3%)

**Percolation**
- R² = 0.9941
- RMSE = 0.0188
- Reference: Gibson-Ashby model
- Status: **PASSED**

**KEC Calculations**
- Values within literature ranges
- But significant difference from reference mean
- Status: **FAILED** (calibration needed)

**Mechanical Properties**
- R² = 0.9676
- Relative RMSE: 13.8% (>10% threshold)
- Status: **FAILED** (refinement needed)

## Statistical Validation Framework

### Regression Metrics

For continuous predictions:
- **R²** (R-squared): > 0.85
- **RMSE** (Root Mean Square Error): < 5% of mean
- **MAE** (Mean Absolute Error): < 3% of mean
- **95% Confidence Intervals**: Calculated for all metrics
- **Pearson correlation**: p < 0.05

### Classification Metrics

For categorical predictions:
- **Accuracy**: > 80%
- **AUC-ROC**: > 0.85
- **Sensitivity**: > 75%
- **Specificity**: > 80%
- **F1-Score (macro)**: > 0.75
- **95% Confidence Intervals**: Wilson score method

### Effect Sizes

**Cohen's d** (for mean differences):
- < 0.2: negligible
- 0.2-0.5: small
- 0.5-0.8: medium
- > 0.8: large

**R²** (for regression):
- < 0.3: weak fit
- 0.3-0.5: moderate fit
- 0.5-0.7: good fit
- > 0.7: excellent fit

**Cramér's V** (for categorical associations):
- < 0.1: negligible
- 0.1-0.3: weak
- 0.3-0.5: moderate
- > 0.5: strong

### Multiple Testing Correction

Default: **Benjamini-Hochberg FDR** (False Discovery Rate)
- Controls expected proportion of false positives
- Less conservative than Bonferroni
- Appropriate for exploratory research

## How to Run Benchmarks

### Prerequisites

```bash
# Install validation requirements
pip install -r requirements-validation.txt

# Optional: Install MinIO for local S3-compatible storage
# docker run -p 9000:9000 -p 9001:9001 minio/minio server /data --console-address ":9001"
```

### Run All Benchmarks

```bash
cd /path/to/kec-biomaterials-scaffolds
python benchmarks/run_all_benchmarks.py
```

### Run Single Plugin Benchmark

```bash
python benchmarks/plugins/chemistry_benchmark.py
python benchmarks/plugins/physics_benchmark.py
python benchmarks/plugins/neuroscience_benchmark.py
```

### View Results

```bash
# Latest summary
cat benchmarks/results/benchmark_summary_*.txt | tail -50

# Full JSON report
cat benchmarks/results/benchmark_report_*.json | jq .
```

## Adding New Datasets

### 1. Register Dataset

```python
from app.core.dataset_manager import get_dataset_manager
from app.core.dataset_integrations import DatasetRegistration, DatasetSource, DatasetType

dataset_manager = await get_dataset_manager()

dataset_manager.register_dataset(DatasetRegistration(
    id="my_custom_dataset",
    name="My Custom Dataset",
    source="huggingface",  # or pubchem, chembl, etc.
    domain="chemistry",
    description="Description of dataset",
    dataset_path="organization/dataset-name",  # For HuggingFace
    features=["feature1", "feature2"],
    validation_metrics={"accuracy": 0.85}
))
```

### 2. Load Dataset

```python
data = await dataset_manager.load_dataset(
    "my_custom_dataset",
    use_cache=True,
    stream=False  # Set True for large datasets
)
```

### 3. Create Benchmark

```python
from app.validation.scientific_validator import ScientificValidator

validator = ScientificValidator()

# For regression
validation = validator.validate_regression(
    y_true=true_values,
    y_pred=predicted_values
)

# For classification
validation = validator.validate_classification(
    y_true=true_labels,
    y_pred=predicted_labels,
    y_proba=probabilities  # Optional for AUC
)
```

## API Rate Limits

| API | Limit (req/s) | Retry Strategy |
|-----|---------------|----------------|
| PubChem | 5 | Exponential backoff |
| ChEMBL | 10 | Exponential backoff |
| PDB | 10 | Exponential backoff |
| NIST | N/A | Local cache |
| HuggingFace | 10 | Exponential backoff |

## Storage & Caching

### Local Storage (Default)
- Location: `./data/storage/`
- Max size: 100 GB
- TTL: 30 days
- Compression: gzip

### MinIO/S3 (Optional)
- Endpoint: localhost:9000
- Buckets: darwin-datasets, darwin-models, darwin-results
- Features: Streaming, checksum validation, distributed

## Troubleshooting

### API Connection Issues

```bash
# Test API health
python tests/integration/test_real_api_integrations.py
```

### Cache Issues

```bash
# Clear cache
rm -rf ./data/storage/*
rm -rf ./data/hf_cache/*
```

### Low Pass Rate

1. **Check API health**: Ensure all APIs are accessible
2. **Review thresholds**: Adjust acceptance criteria if needed
3. **Check data quality**: Validate input data
4. **Increase sample size**: More data = more power
5. **Review literature**: Update reference values

## Citation

If you use DARWIN's validation framework, please cite:

```bibtex
@software{darwin_validation2025,
  title={DARWIN Scientific Validation Framework},
  author={DARWIN Team},
  year={2025},
  note={Real-data validation with Q1/Nature-level statistical rigor},
  url={https://github.com/...}
}
```

## References

### Statistical Methods
- Cohen, J. (1988). Statistical Power Analysis for the Behavioral Sciences
- Benjamini, Y., & Hochberg, Y. (1995). Controlling the False Discovery Rate
- Cumming, G. (2014). The New Statistics: Why and How

### Domain-Specific
- **Chemistry**: Lipinski et al. (2001), ChEMBL database
- **Neuroscience**: Smith et al. (2013), Borst & Theunissen (1999)
- **Physics**: NIST CODATA 2018
- **Biomaterials**: Gibson & Ashby (1997)

## License

Validation framework: MIT License
Dataset licenses: Vary by source (see individual dataset metadata)



