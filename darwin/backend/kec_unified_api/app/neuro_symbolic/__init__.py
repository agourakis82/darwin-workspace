"""
DARWIN Neuro-Symbolic Architecture
Revolutionary cognitive architecture combining C2C, AHN, and CALM
"""

from .global_workspace import GlobalWorkspace
from .c2c_bus import C2CommunicationBus
from .ahn_memory import ArtificialHippocampusNetwork
from .calm_loop import CALMReflectiveLoop
from .integration import NeuroSymbolicIntegration

__all__ = [
    "GlobalWorkspace",
    "C2CommunicationBus", 
    "ArtificialHippocampusNetwork",
    "CALMReflectiveLoop",
    "NeuroSymbolicIntegration"
]
