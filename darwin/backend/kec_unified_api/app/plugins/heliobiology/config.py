"""
Heliobiology Plugin Configuration
F: Drive storage for solar/geomagnetic data and analysis results
"""

import os
from pathlib import Path

# F: Drive base directory for heliobiology data
F_DRIVE_BASE = Path("/mnt/f/ml-models/heliobiology")

# Data directories
HELIO_DATA_DIR = F_DRIVE_BASE / "data"
HELIO_SOLAR_DATA = HELIO_DATA_DIR / "solar"
HELIO_GEOMAGNETIC_DATA = HELIO_DATA_DIR / "geomagnetic"
HELIO_MENTAL_STATE_DATA = HELIO_DATA_DIR / "mental_states"
HELIO_CORRELATIONS = F_DRIVE_BASE / "correlations"
HELIO_MODELS = F_DRIVE_BASE / "models"
HELIO_CACHE = F_DRIVE_BASE / "cache"

# Ensure all directories exist
for directory in [
    HELIO_DATA_DIR,
    HELIO_SOLAR_DATA,
    HELIO_GEOMAGNETIC_DATA,
    HELIO_MENTAL_STATE_DATA,
    HELIO_CORRELATIONS,
    HELIO_MODELS,
    HELIO_CACHE
]:
    directory.mkdir(parents=True, exist_ok=True)

# NOAA API configuration
NOAA_BASE_URL = "https://services.swpc.noaa.gov/json"
NOAA_GOES_URL = "https://services.swpc.noaa.gov/products"
NASA_DONKI_URL = "https://api.nasa.gov/DONKI"

# NASA API key (optional - public access available)
NASA_API_KEY = os.getenv("NASA_API_KEY", "DEMO_KEY")

# Correlation analysis parameters
CORRELATION_WINDOW_DAYS = 30  # Analysis window
CORRELATION_LAG_HOURS = [0, 6, 12, 24, 48, 72]  # Time lags to test
MIN_CORRELATION_THRESHOLD = 0.3  # Minimum r value to report

# Mental state categories
MENTAL_STATE_CATEGORIES = [
    "anxiety",
    "depression",
    "mania",
    "psychotic_episodes",
    "sleep_disturbances",
    "mood_instability",
    "cognitive_impairment"
]

# Geomagnetic indices
GEOMAGNETIC_INDICES = [
    "kp_index",      # Planetary K-index (0-9)
    "dst_index",     # Disturbance Storm Time
    "ap_index",      # Planetary A-index
    "ae_index"       # Auroral Electrojet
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


def get_helio_storage_usage() -> dict:
    """Get storage usage for heliobiology data"""
    import shutil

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
        "solar_data_gb": get_dir_size(HELIO_SOLAR_DATA) / (1024**3),
        "geomagnetic_data_gb": get_dir_size(HELIO_GEOMAGNETIC_DATA) / (1024**3),
        "mental_state_data_gb": get_dir_size(HELIO_MENTAL_STATE_DATA) / (1024**3),
        "correlations_gb": get_dir_size(HELIO_CORRELATIONS) / (1024**3),
        "models_gb": get_dir_size(HELIO_MODELS) / (1024**3),
        "total_gb": get_dir_size(F_DRIVE_BASE) / (1024**3)
    }
