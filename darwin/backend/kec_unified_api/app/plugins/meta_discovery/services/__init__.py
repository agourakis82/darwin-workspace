"""Meta-Discovery services"""

from .hypothesis_generator import HypothesisGenerator
# from .experiment_designer import ExperimentDesigner  # Has import errors
from .research_synthesizer import ResearchSynthesizer
from .knowledge_graph import KnowledgeGraph
from .novelty_detector import NoveltyDetector
# from .plugin_orchestrator import PluginOrchestrator  # Has import errors

__all__ = [
    "HypothesisGenerator",
    # "ExperimentDesigner",
    "ResearchSynthesizer",
    "KnowledgeGraph",
    "NoveltyDetector",
    # "PluginOrchestrator"
]
