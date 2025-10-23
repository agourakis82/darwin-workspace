"""
Psychiatry & Neuroscience Plugin Configuration
F: Drive storage for psychiatric models, datasets, and clinical data
"""

import os
from pathlib import Path

# F: Drive base directory for psychiatry data
F_DRIVE_BASE = Path("/mnt/f/ml-models/psychiatry")

# Data directories
PSYCH_MODELS_DIR = F_DRIVE_BASE / "models"
PSYCH_CLINICAL_DATA = F_DRIVE_BASE / "clinical_data"
PSYCH_NEUROIMAGING = F_DRIVE_BASE / "neuroimaging"
PSYCH_EEG_DATA = F_DRIVE_BASE / "eeg"
PSYCH_ASSESSMENTS = F_DRIVE_BASE / "assessments"
PSYCH_EMBEDDINGS = F_DRIVE_BASE / "embeddings"
PSYCH_CACHE = F_DRIVE_BASE / "cache"

# Ensure all directories exist
for directory in [
    PSYCH_MODELS_DIR,
    PSYCH_CLINICAL_DATA,
    PSYCH_NEUROIMAGING,
    PSYCH_EEG_DATA,
    PSYCH_ASSESSMENTS,
    PSYCH_EMBEDDINGS,
    PSYCH_CACHE
]:
    directory.mkdir(parents=True, exist_ok=True)

# HuggingFace Models
MENTAL_HEALTH_MODELS = {
    "mental_bert": "mental/mental-bert-base-uncased",  # Mental health BERT
    "mental_roberta": "mental/mental-roberta-base",
    "clinical_bert": "emilyalsentzer/Bio_ClinicalBERT",
    "pubmed_bert": "microsoft/BiomedNLP-PubMedBERT-base-uncased-abstract-fulltext",
}

# Assessment scales
PSYCHIATRIC_SCALES = {
    "depression": ["PHQ-9", "BDI-II", "MADRS", "HAM-D"],
    "anxiety": ["GAD-7", "BAI", "HAM-A"],
    "mania": ["YMRS", "MDQ"],
    "psychosis": ["PANSS", "BPRS"],
    "ptsd": ["PCL-5", "CAPS-5"],
    "ocd": ["Y-BOCS"],
    "adhd": ["ASRS", "CAARS"],
    "autism": ["ADOS-2", "ADI-R"]
}

# Diagnostic categories (DSM-5 / ICD-11)
DIAGNOSTIC_CATEGORIES = [
    "mood_disorders",
    "anxiety_disorders",
    "psychotic_disorders",
    "trauma_related_disorders",
    "neurodevelopmental_disorders",
    "personality_disorders",
    "substance_use_disorders",
    "eating_disorders",
    "sleep_disorders",
    "cognitive_disorders"
]

# Neuroimaging modalities
NEUROIMAGING_MODALITIES = [
    "fMRI",      # Functional MRI
    "sMRI",      # Structural MRI
    "DTI",       # Diffusion Tensor Imaging
    "PET",       # Positron Emission Tomography
    "EEG",       # Electroencephalography
    "MEG",       # Magnetoencephalography
    "fNIRS"      # Functional Near-Infrared Spectroscopy
]

# Neurotransmitter systems
NEUROTRANSMITTER_SYSTEMS = [
    "serotonin",
    "dopamine",
    "norepinephrine",
    "gaba",
    "glutamate",
    "acetylcholine"
]

# Brain regions of interest
BRAIN_REGIONS = [
    "prefrontal_cortex",
    "amygdala",
    "hippocampus",
    "anterior_cingulate_cortex",
    "basal_ganglia",
    "thalamus",
    "cerebellum",
    "insula",
    "temporal_lobe",
    "parietal_lobe"
]

# Cognitive domains
COGNITIVE_DOMAINS = [
    "attention",
    "memory",
    "executive_function",
    "processing_speed",
    "language",
    "visuospatial",
    "social_cognition"
]


def get_storage_info() -> dict:
    """Get F: drive storage statistics"""
    import shutil

    stats = shutil.disk_usage("/mnt/f")

    return {
        "total_gb": stats.total / (1024**3),
        "used_gb": stats.used / (1024**3),
        "free_gb": stats.free / (1024**3),
        "percent_used": (stats.used / stats.total) * 100
    }


def get_psychiatry_storage_usage() -> dict:
    """Get storage usage for psychiatry data"""
    def get_dir_size(path: Path) -> int:
        """Calculate directory size recursively"""
        total = 0
        try:
            for entry in path.rglob("*"):
                if entry.is_file():
                    total += entry.stat().st_size
        except Exception:
            pass
        return total

    return {
        "models_gb": get_dir_size(PSYCH_MODELS_DIR) / (1024**3),
        "clinical_data_gb": get_dir_size(PSYCH_CLINICAL_DATA) / (1024**3),
        "neuroimaging_gb": get_dir_size(PSYCH_NEUROIMAGING) / (1024**3),
        "eeg_data_gb": get_dir_size(PSYCH_EEG_DATA) / (1024**3),
        "assessments_gb": get_dir_size(PSYCH_ASSESSMENTS) / (1024**3),
        "embeddings_gb": get_dir_size(PSYCH_EMBEDDINGS) / (1024**3),
        "total_gb": get_dir_size(F_DRIVE_BASE) / (1024**3)
    }
