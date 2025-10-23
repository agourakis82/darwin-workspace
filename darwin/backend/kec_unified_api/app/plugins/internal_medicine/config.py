"""Internal Medicine Configuration"""
from pathlib import Path
F_DRIVE_BASE = Path("/mnt/f/ml-models/internal-medicine")
CLINICAL_DATA = F_DRIVE_BASE / "clinical"
BIOMARKERS_DATA = F_DRIVE_BASE / "biomarkers"
IMAGING_DATA = F_DRIVE_BASE / "imaging"
for d in [CLINICAL_DATA, BIOMARKERS_DATA, IMAGING_DATA]:
    d.mkdir(parents=True, exist_ok=True)

ORGAN_SYSTEMS = ["cardiovascular", "respiratory", "gastrointestinal", "renal", "endocrine", "hematologic", "immunologic"]
VITAL_SIGNS = ["heart_rate", "blood_pressure", "respiratory_rate", "temperature", "oxygen_saturation"]
