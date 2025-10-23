"""
Heliobiological PBPK System
World's first comprehensive integration of environmental and temporal factors in pharmacokinetics

Modules:
- circadian_clock: Molecular clock model with CYP rhythms
- chronopharma_database: Time-dependent dosing recommendations
- seasonal_vitaminD: Vitamin D-CYP3A4 seasonal axis
- seasonal_melatonin: Melatonin-CYP1A2 interactions
- temperature_effects: Ambient temperature on PK
- altitude_hypoxia: Altitude and atmospheric pressure effects
- climate_data_fetcher: Real-time climate data APIs
- geoPK_calculator: Location-based PK predictions

Author: Dr. Demetrios Chiuratto Agourakis
Date: 2025-10-20
"""

__version__ = "1.0.0"
__author__ = "Dr. Demetrios Chiuratto Agourakis"

from .circadian_clock import CircadianClock
from .chronopharma_database import ChronopharmaDatabase

__all__ = [
    'CircadianClock',
    'ChronopharmaDatabase',
]

