"""
PBPK (Physiologically-Based Pharmacokinetic) Modeling Module

Advanced pharmacokinetic simulation system for drug discovery and development.
Integrates ML predictions, public datasets, and virtual populations.

Features:
- Multi-compartment PBPK models
- ML-driven parameter prediction
- Virtual population simulation
- Drug-drug interaction (DDI) modeling
- Metabolite kinetics
- Dose optimization
"""

from .pbpk_simulator import PBPKSimulator, get_pbpk_simulator
from .pbpk_compartments import CompartmentModel, TissueCompartment

__all__ = [
    "PBPKSimulator",
    "get_pbpk_simulator",
    "CompartmentModel",
    "TissueCompartment"
]
