"""
Neuroscience Plugin

This plugin provides comprehensive neuroscience analysis capabilities including:
- Neural data analysis (EEG, fMRI)
- Neural network modeling and simulation
- Computational neuroscience (coding, plasticity, learning)
- Brain network analysis
- Neural connectivity analysis
"""

from .router import neuroscience_router
from .core.neuroscience_core import NeuroscienceCoreService

__all__ = ["neuroscience_router", "NeuroscienceCoreService"]