"""
Scaffold Optimization Engine

Composed of 4 modules:
A) problem_detector.py - Detect structural issues
B) suggestion_engine.py - Generate optimization suggestions
C) graph_surgery.py - Apply geometric corrections
D) manufacturing_recipe.py - Generate manufacturing parameters
"""
from .problem_detector import detect_problems
from .suggestion_engine import generate_suggestions
from .graph_surgery import perform_graph_surgery
from .manufacturing_recipe import generate_recipe

__all__ = [
    'detect_problems',
    'generate_suggestions',
    'perform_graph_surgery',
    'generate_recipe'
]

