"""
DARWIN Drug Repurposing System
===============================

World-class drug repurposing platform integrating:
- Network Medicine (GNN, proximity algorithms)
- Machine Learning (DTI prediction, multi-task)
- Signature Matching (LINCS L1000)
- PBPK Integration (dose optimization)
- Multi-Omics (genomics, transcriptomics, proteomics, metabolomics)
- Real-World Evidence (FDA FAERS, PubMed NLP)
- Toxicology Assessment (17K compounds)
- Validation & Prioritization

Target: >70% precision @ 10, AUC-ROC >0.85
Timeline: 14 weeks (Q1 2026)
"""

__version__ = "1.0.0-alpha"
__author__ = "DARWIN Team"
__status__ = "Development"

from .core import DrugRepurposingEngine

__all__ = ["DrugRepurposingEngine"]



