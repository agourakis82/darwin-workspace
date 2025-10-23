"""
Data Paths Configuration - External Storage for Datasets and Models

This system has dedicated storage units:
- F:\ (7.3TB) - /mnt/f - Primary datasets and models storage (2% used - plenty of space!)
- G:\ (7.3TB) - /mnt/g - Secondary storage (35% used)
- /mnt/darwin_data - DARWIN-specific data (ChromaDB, etc.)

Structure:
/mnt/f/
├── datasets/
│   └── pbpk/
│       ├── tdc/              # Therapeutics Data Commons (PyTDC)
│       ├── drugbank/         # DrugBank Structured Pharmacology
│       ├── pk-db/            # PK-DB concentration-time curves
│       └── literature/       # Manually curated from papers
├── ml-models/
│   └── pbpk/
│       ├── gnn-kp/           # Trained GNN models for Kp prediction
│       └── transformer-clearance/  # Trained Transformer for clearance
└── experiments/              # Experimental results and logs
"""

from pathlib import Path
import os
import logging

logger = logging.getLogger(__name__)

# Check if running in WSL (Windows Subsystem for Linux)
IS_WSL = os.path.exists('/mnt/wsl')

# Base paths for external storage
if IS_WSL:
    # Use F:\ drive (7.3TB, 2% used)
    EXTERNAL_STORAGE_ROOT = Path('/mnt/f')
    SECONDARY_STORAGE_ROOT = Path('/mnt/g')
    DARWIN_DATA_ROOT = Path('/mnt/darwin_data')
else:
    # Fallback for non-WSL systems (use local workspace)
    EXTERNAL_STORAGE_ROOT = Path.home() / 'darwin_data'
    SECONDARY_STORAGE_ROOT = EXTERNAL_STORAGE_ROOT
    DARWIN_DATA_ROOT = EXTERNAL_STORAGE_ROOT / 'darwin_data'
    
    # Create fallback directories
    EXTERNAL_STORAGE_ROOT.mkdir(parents=True, exist_ok=True)
    DARWIN_DATA_ROOT.mkdir(parents=True, exist_ok=True)

# ==================== DATASET PATHS ====================

# PBPK Datasets
PBPK_DATASETS_ROOT = EXTERNAL_STORAGE_ROOT / 'datasets' / 'pbpk'
PBPK_DATASETS_ROOT.mkdir(parents=True, exist_ok=True)

# Specific dataset sources
TDC_DATASETS_PATH = PBPK_DATASETS_ROOT / 'tdc'
DRUGBANK_DATASETS_PATH = PBPK_DATASETS_ROOT / 'drugbank'
PKDB_DATASETS_PATH = PBPK_DATASETS_ROOT / 'pk-db'
LITERATURE_DATASETS_PATH = PBPK_DATASETS_ROOT / 'literature'

# Create subdirectories
for path in [TDC_DATASETS_PATH, DRUGBANK_DATASETS_PATH, PKDB_DATASETS_PATH, LITERATURE_DATASETS_PATH]:
    path.mkdir(parents=True, exist_ok=True)

# ==================== ML MODELS PATHS ====================

# PBPK ML Models
PBPK_MODELS_ROOT = EXTERNAL_STORAGE_ROOT / 'ml-models' / 'pbpk'
PBPK_MODELS_ROOT.mkdir(parents=True, exist_ok=True)

# Specific model types
GNN_KP_MODELS_PATH = PBPK_MODELS_ROOT / 'gnn-kp'
TRANSFORMER_CL_MODELS_PATH = PBPK_MODELS_ROOT / 'transformer-clearance'

# Create model directories
for path in [GNN_KP_MODELS_PATH, TRANSFORMER_CL_MODELS_PATH]:
    path.mkdir(parents=True, exist_ok=True)

# ==================== EXPERIMENT PATHS ====================

EXPERIMENTS_ROOT = EXTERNAL_STORAGE_ROOT / 'experiments'
EXPERIMENTS_ROOT.mkdir(parents=True, exist_ok=True)

PBPK_EXPERIMENTS_PATH = EXPERIMENTS_ROOT / 'pbpk_validation'
PBPK_EXPERIMENTS_PATH.mkdir(parents=True, exist_ok=True)

# ==================== CACHE PATHS ====================

EMBEDDING_CACHE_PATH = EXTERNAL_STORAGE_ROOT / 'cache' / 'embeddings'
EMBEDDING_CACHE_PATH.mkdir(parents=True, exist_ok=True)

# ==================== HELPER FUNCTIONS ====================

def get_dataset_path(source: str, filename: str = None) -> Path:
    """
    Get path for a specific dataset
    
    Args:
        source: 'tdc', 'drugbank', 'pk-db', or 'literature'
        filename: Optional filename to append
    
    Returns:
        Path object
    """
    source_map = {
        'tdc': TDC_DATASETS_PATH,
        'drugbank': DRUGBANK_DATASETS_PATH,
        'pk-db': PKDB_DATASETS_PATH,
        'pkdb': PKDB_DATASETS_PATH,
        'literature': LITERATURE_DATASETS_PATH,
    }
    
    base_path = source_map.get(source.lower())
    if base_path is None:
        raise ValueError(f"Unknown dataset source: {source}")
    
    if filename:
        return base_path / filename
    return base_path


def get_model_path(model_type: str, filename: str = None) -> Path:
    """
    Get path for a specific ML model
    
    Args:
        model_type: 'gnn-kp' or 'transformer-clearance'
        filename: Optional filename to append
    
    Returns:
        Path object
    """
    model_map = {
        'gnn-kp': GNN_KP_MODELS_PATH,
        'gnn_kp': GNN_KP_MODELS_PATH,
        'transformer-clearance': TRANSFORMER_CL_MODELS_PATH,
        'transformer_clearance': TRANSFORMER_CL_MODELS_PATH,
        'transformer-cl': TRANSFORMER_CL_MODELS_PATH,
    }
    
    base_path = model_map.get(model_type.lower())
    if base_path is None:
        raise ValueError(f"Unknown model type: {model_type}")
    
    if filename:
        return base_path / filename
    return base_path


def get_experiment_path(experiment_name: str) -> Path:
    """
    Get path for experiment results
    
    Args:
        experiment_name: Name of the experiment
    
    Returns:
        Path object
    """
    exp_path = PBPK_EXPERIMENTS_PATH / experiment_name
    exp_path.mkdir(parents=True, exist_ok=True)
    return exp_path


def check_storage_space() -> dict:
    """
    Check available storage space on external drives
    
    Returns:
        Dictionary with storage info
    """
    import shutil
    
    storage_info = {}
    
    for name, path in [
        ('External Storage (F:)', EXTERNAL_STORAGE_ROOT),
        ('Secondary Storage (G:)', SECONDARY_STORAGE_ROOT),
        ('DARWIN Data', DARWIN_DATA_ROOT),
    ]:
        try:
            total, used, free = shutil.disk_usage(path)
            storage_info[name] = {
                'path': str(path),
                'total_gb': total / (1024**3),
                'used_gb': used / (1024**3),
                'free_gb': free / (1024**3),
                'used_percent': (used / total) * 100
            }
        except Exception as e:
            storage_info[name] = {'error': str(e)}
    
    return storage_info


# ==================== LOGGING ====================

logger.info("=" * 80)
logger.info("DARWIN Data Paths Configuration")
logger.info("=" * 80)
logger.info(f"External Storage Root: {EXTERNAL_STORAGE_ROOT}")
logger.info(f"PBPK Datasets: {PBPK_DATASETS_ROOT}")
logger.info(f"PBPK Models: {PBPK_MODELS_ROOT}")
logger.info(f"Experiments: {EXPERIMENTS_ROOT}")
logger.info("=" * 80)

# Check storage on import
if IS_WSL:
    storage = check_storage_space()
    for name, info in storage.items():
        if 'error' not in info:
            logger.info(
                f"{name}: {info['free_gb']:.1f} GB free / "
                f"{info['total_gb']:.1f} GB total ({info['used_percent']:.1f}% used)"
            )

