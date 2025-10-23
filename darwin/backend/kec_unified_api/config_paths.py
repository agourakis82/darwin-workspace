"""
Path Configuration for DARWIN Validation Framework
===================================================

Centralized path management for validation data, results, and backups.
All large files are stored on F: drive to save space on C:

Author: Dr. Demetrios Chiuratto Agourakis
Date: October 21, 2025
"""

from pathlib import Path

# Main validation directory on F: drive (1.8TB available)
VALIDATION_DATA_DIR = Path("/mnt/f/DARWIN_VALIDATION")

# Subdirectories
RESULTS_DIR = VALIDATION_DATA_DIR / "results"
DATASETS_DIR = VALIDATION_DATA_DIR / "datasets"
BACKUPS_DIR = VALIDATION_DATA_DIR / "backups"
FRAMEWORK_DIR = VALIDATION_DATA_DIR / "framework"

# Ensure directories exist
for directory in [VALIDATION_DATA_DIR, RESULTS_DIR, DATASETS_DIR, BACKUPS_DIR, FRAMEWORK_DIR]:
    directory.mkdir(parents=True, exist_ok=True)

# Helper functions
def get_results_path(filename: str) -> Path:
    """Get full path for a results file"""
    return RESULTS_DIR / filename

def get_dataset_path(filename: str) -> Path:
    """Get full path for a dataset file"""
    return DATASETS_DIR / filename

def get_backup_path(filename: str) -> Path:
    """Get full path for a backup file"""
    return BACKUPS_DIR / filename

# Usage example:
# from config_paths import get_results_path
# results_file = get_results_path("validation_results.json")

