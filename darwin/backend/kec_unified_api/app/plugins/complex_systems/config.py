"""Complex Systems Configuration"""
from pathlib import Path
F_DRIVE_BASE = Path("/mnt/f/ml-models/complex-systems")
NETWORKS_DIR = F_DRIVE_BASE / "networks"
SIMULATIONS_DIR = F_DRIVE_BASE / "simulations"
GRAPHS_DIR = F_DRIVE_BASE / "graphs"
for d in [NETWORKS_DIR, SIMULATIONS_DIR, GRAPHS_DIR]:
    d.mkdir(parents=True, exist_ok=True)
