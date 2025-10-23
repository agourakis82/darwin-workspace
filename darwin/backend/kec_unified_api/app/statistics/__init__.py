"""
Robust Statistical Suite for External Data Analysis
"""

from .data_loader import RobustDataLoader
from .comprehensive_stats import ComprehensiveStatistics
from .meta_analysis import MetaAnalysis

try:
    from .visualizations import StatisticalVisualizations
    VISUALIZATIONS_AVAILABLE = True
except ImportError:
    StatisticalVisualizations = None
    VISUALIZATIONS_AVAILABLE = False

__all__ = [
    "RobustDataLoader",
    "ComprehensiveStatistics", 
    "MetaAnalysis",
    "StatisticalVisualizations",
    "VISUALIZATIONS_AVAILABLE"
]
