# Scientific Datasets Documentation

## Overview

DARWIN integrates with multiple public scientific databases for real-data validation and benchmarking. This document catalogs all available datasets, their sources, and how to use them.

## Quick Start

```python
from app.core.dataset_manager import get_dataset_manager

# Initialize manager
dataset_manager = await get_dataset_manager()

# Check API health
health = await dataset_manager.check_api_health()
# Returns: {'pubchem': True, 'chembl': True, 'pdb': True, 'nist': True, 'huggingface': True}

# Load a dataset
data = await dataset_manager.load_dataset("chembl_admet_data")

# List available datasets
datasets = dataset_manager.list_datasets(domain="chemistry")
```

## Available Datasets

### Chemistry & Drug Discovery

#### 1. ChEMBL ADMET Properties
- **ID**: `chembl_admet_data`
- **Source**: ChEMBL Web Services (https://www.ebi.ac.uk/chembl/)
- **Size**: 2,000,000+ compounds
- **Features**: SMILES, molecular_weight, alogp, hbd, hba, psa, rtb
- **License**: CC-BY-SA-3.0
- **Citation**: Mendez et al. (2019). Nucleic Acids Res. 47:D930-D940
- **Usage**: ADMET predictions, druglikeness screening
- **API**: REST API with pagination
- **Status**: ✅ Operational

**Example**:
```python
# Load ChEMBL compounds
data = await dataset_manager.load_dataset("chembl_admet_data")

# Or query directly
from app.integrations.api_clients.chembl_client import ChEMBLClient
client = ChEMBLClient()
molecules = await client.search_molecules(max_phase=4, limit=100)
```

#### 2. PubChem Drug-like Compounds
- **ID**: `pubchem_druglike`
- **Source**: PubChem PUG REST API (https://pubchem.ncbi.nlm.nih.gov/)
- **Size**: 100,000,000+ compounds
- **Features**: CID, SMILES, molecular_weight, XLogP, TPSA, complexity
- **License**: Public Domain
- **Citation**: Kim et al. (2021). Nucleic Acids Res. 49:D1388-D1395
- **Usage**: Molecular property prediction, similarity search
- **API**: PUG REST with rate limiting (5 req/s)
- **Status**: ✅ Operational

**Example**:
```python
from app.integrations.api_clients.pubchem_client import PubChemClient
client = PubChemClient()

# Get compound by CID
compound = await client.get_compound_by_cid(2244)  # Aspirin

# Search by name
compounds = await client.search_compounds("aspirin", max_results=10)

# Get properties in batch
cids = [2244, 5090, 3672]
properties = await client.batch_get_properties(cids, ["MolecularWeight", "XLogP"])
```

#### 3. Protein Data Bank Structures
- **ID**: `pdb_human_proteins`
- **Source**: RCSB PDB (https://www.rcsb.org/)
- **Size**: 200,000+ structures
- **Features**: PDB_ID, title, resolution, experimental_method, sequence
- **License**: CC0-1.0
- **Citation**: Berman et al. (2000). Nucleic Acids Res. 28:235-242
- **Usage**: Structure-based drug design, protein analysis
- **API**: REST API + file downloads
- **Status**: ⚠️ Operational (parsing refinement needed)

**Example**:
```python
from app.integrations.api_clients.pdb_client import PDBClient
client = PDBClient()

# Get structure
structure = await client.get_structure("1MSO")  # Insulin

# Search by organism
pdb_ids = await client.search_by_organism("Homo sapiens", max_results=100)

# Download structure file
file_path = await client.download_structure_file("1MSO", file_format="pdb")
```

### Physics & Constants

#### 4. NIST Fundamental Physical Constants
- **ID**: `nist_fundamental_constants`
- **Source**: NIST CODATA 2018 (https://physics.nist.gov/cuu/Constants/)
- **Size**: 10 constants (expandable)
- **Features**: name, symbol, value, uncertainty, unit, category
- **License**: Public Domain
- **Citation**: NIST Special Publication 961 (2019)
- **Usage**: Physics calculations validation
- **API**: Local cache with NIST reference values
- **Status**: ✅ Operational
- **Precision**: Uncertainty ≤ 1e-10 for fundamental constants

**Available Constants**:
1. Speed of light in vacuum (c)
2. Planck constant (h)
3. Boltzmann constant (k)
4. Avogadro constant (N_A)
5. Elementary charge (e)
6. Electron mass (m_e)
7. Proton mass (m_p)
8. Gravitational constant (G)
9. Fine-structure constant (α)
10. Rydberg constant (R_∞)

**Example**:
```python
from app.integrations.api_clients.nist_client import NISTClient
client = NISTClient()

# Get specific constant
c = await client.get_physical_constant("speed of light in vacuum")
print(f"{c.symbol} = {c.value} ± {c.uncertainty} {c.unit}")

# Validate calculation
validation = await client.validate_calculation(
    calculated_value=299792458.0,
    constant_name="speed of light in vacuum",
    tolerance=1e-15
)
```

### Neuroimaging

#### 5. OpenNeuro Public Datasets
- **ID**: Various (ds000001, ds000002, etc.)
- **Source**: OpenNeuro (https://openneuro.org/)
- **Size**: 1000+ datasets
- **Modalities**: fMRI, EEG, MEG, iEEG, PET
- **License**: Mostly CC0-1.0
- **Usage**: Brain imaging analysis validation
- **API**: GraphQL API
- **Status**: ✅ Client implemented

**Example**:
```python
from app.integrations.api_clients.openneuro_client import OpenNeuroClient
client = OpenNeuroClient()

# Search datasets
dataset_ids = await client.search_datasets(modality="MRI", limit=10)

# Get dataset info
dataset = await client.get_dataset("ds000001")
print(f"{dataset.name}: {dataset.n_subjects} subjects, {dataset.size_gb:.2f} GB")
```

### General Scientific Data

#### 6. HuggingFace Datasets Hub
- **Source**: HuggingFace (https://huggingface.co/datasets)
- **Size**: 100,000+ datasets
- **Domains**: All scientific domains
- **License**: Varies by dataset
- **Features**: Streaming, automatic caching
- **Status**: ✅ Operational

**Example**:
```python
from app.integrations.api_clients.huggingface_datasets_client import HuggingFaceDatasetClient
client = HuggingFaceDatasetClient(token="your_token")  # Token optional

# Load dataset
dataset = await client.load_dataset("imdb", split="train")

# Stream large dataset
async for batch in client.stream_dataset("imdb", batch_size=1000):
    process_batch(batch)

# Search datasets
results = await client.search_datasets("chemistry", filter_tag="scientific")
```

## Dataset Quality Standards

### Inclusion Criteria

Datasets must meet the following criteria:
1. **Public Access**: No credentials required or publicly available credentials
2. **Well-Documented**: Clear description, features, citation
3. **Quality Controlled**: Validated data from reputable sources
4. **Appropriate License**: CC0, CC-BY, or similar open license
5. **Sufficient Size**: Adequate samples for statistical power
6. **Relevant**: Directly applicable to plugin validation

### Validation Requirements

For each dataset used in benchmarks:
- **Sample Size**: n ≥ 30 (preferably n ≥ 100)
- **Data Quality**: Missing data < 10%, outliers identified
- **Statistical Power**: Power ≥ 0.80 for hypothesis tests
- **Literature Support**: Published reference for expected metrics
- **Reproducibility**: Same results with same seed

## API Authentication

### Required (None Currently)
All current APIs use public endpoints.

### Optional (Increased Limits)
- **HuggingFace Token**: For private datasets or higher rate limits
- **Zenodo Token**: For increased download limits

### Configuration

```bash
# In config/validation.env.example
HUGGINGFACE_TOKEN=your_token_here
ZENODO_TOKEN=your_token_here
```

## Storage & Caching

### Local Storage (Default)

```
./data/storage/
├── darwin-datasets/      # Cached datasets
├── darwin-models/        # Trained models
├── darwin-results/       # Benchmark results
└── darwin-cache/         # Temporary cache
```

### MinIO/S3 (Optional)

Benefits:
- Scalable (100+ GB)
- Distributed
- S3-compatible
- Automatic backup

Setup:
```bash
docker run -p 9000:9000 minio/minio server /data
```

## Troubleshooting

### API Not Responding

```python
# Check health of all APIs
health = await dataset_manager.check_api_health()
print(health)
# {'pubchem': True, 'chembl': True, 'pdb': False, ...}
```

### Rate Limiting

All clients have built-in rate limiting and retry logic:
- Exponential backoff (2^n seconds)
- Max retries: 3
- Respects 429 (Too Many Requests)

### Cache Issues

```python
# Clear specific dataset cache
await storage.delete("dataset_key", bucket="datasets")

# Get cache statistics
stats = storage.get_statistics()
print(f"Cache size: {stats['total_size_gb']:.2f} GB")
```

## Best Practices

### 1. Use Streaming for Large Datasets

```python
# DON'T: Load 10GB dataset into memory
data = await client.load_dataset("large_dataset", streaming=False)

# DO: Stream in batches
async for batch in client.stream_dataset("large_dataset", batch_size=1000):
    process_batch(batch)
```

### 2. Cache Expensive Queries

```python
# Datasets are automatically cached
data = await dataset_manager.load_dataset("chembl_admet_data", use_cache=True)
# Second call uses cache (much faster)
```

### 3. Validate Against Multiple Sources

```python
# Get same compound from multiple sources for cross-validation
pubchem_data = await pubchem_client.get_compound_by_cid(2244)
chembl_data = await chembl_client.search_molecules(molecule_name="aspirin")

# Compare molecular weights
assert abs(pubchem_data.molecular_weight - chembl_data[0].molecular_weight) < 0.1
```

### 4. Always Report Confidence Intervals

```python
validation = validator.validate_regression(y_true, y_pred)

print(f"R² = {validation.raw_data['r_squared']:.4f}")
print(f"95% CI: [{validation.confidence_interval.lower:.4f}, "
      f"{validation.confidence_interval.upper:.4f}]")
```

## Future Datasets (Planned)

- **MIMIC-IV**: Clinical data (requires credentialing)
- **UK Biobank**: Large-scale biomedical (requires application)
- **Allen Brain Atlas**: Comprehensive brain data
- **Gene Expression Omnibus**: Genomic data
- **ClinicalTrials.gov**: Clinical trial results
- **Materials Project**: Computational materials data

## Support

For issues with:
- **API access**: Check network and firewall
- **Data quality**: Report to dataset maintainers
- **Benchmarks**: Open GitHub issue with details



