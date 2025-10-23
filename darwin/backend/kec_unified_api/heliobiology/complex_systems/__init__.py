"""
Complex Systems Analysis for Heliobiological PBPK

This module provides advanced complex systems analysis tools for understanding
non-linear interactions, emergence, and feedback loops in the heliobiological
PBPK system.

Modules:
- network_analysis: Drug-Gene-Environment interaction networks
- abm_simulation: Agent-Based Model for emergent behaviors
- phase_space_analysis: Dynamical systems and attractors
- information_metrics: Information theory (entropy, mutual information)
- catastrophe_detection: Catastrophe theory for discontinuities
- stochastic_models: Stochastic processes and SDEs
- fractal_analysis: Fractal and scaling analysis
- scale_analysis: Renormalization group theory
- maxent_estimation: Maximum entropy estimation
- dashboard: Unified visualization

Author: Dr. Demetrios Chiuratto Agourakis
Date: 2025-10-21
"""

__version__ = "1.0.0"
__author__ = "Dr. Demetrios Chiuratto Agourakis"

from typing import Dict, List, Any

# Complex systems analysis framework
FRAMEWORK_COMPONENTS = {
    "network": "Drug-Gene-Environment interaction networks",
    "abm": "Agent-Based Model for emergent behaviors",
    "phase_space": "Dynamical systems and phase portraits",
    "information": "Information theory metrics",
    "catastrophe": "Catastrophe theory for discontinuities",
    "stochastic": "Stochastic processes and SDEs",
    "fractal": "Fractal and scaling analysis",
    "scale": "Renormalization group theory",
    "maxent": "Maximum entropy estimation",
    "dashboard": "Unified visualization"
}

def get_framework_info() -> Dict[str, Any]:
    """
    Get information about the complex systems framework.
    
    Returns:
        Dictionary with framework components and metadata
    """
    return {
        "version": __version__,
        "author": __author__,
        "components": FRAMEWORK_COMPONENTS,
        "total_components": len(FRAMEWORK_COMPONENTS),
        "description": "Advanced complex systems analysis for Heliobiological PBPK"
    }

# Import key classes (when implemented)
# from .network_analysis import DrugEnvironmentNetwork
# from .abm_simulation import PBPKAgentModel
# from .phase_space_analysis import PhaseSpaceAnalyzer
# from .information_metrics import InformationAnalyzer
# from .catastrophe_detection import CatastropheDetector
# from .stochastic_models import StochasticPBPK
# from .fractal_analysis import FractalAnalyzer
# from .scale_analysis import RenormalizationAnalyzer
# from .maxent_estimation import MaxEntEstimator
# from .dashboard import ComplexSystemsDashboard

