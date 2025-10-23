"""
DARWIN Drug Repurposing - Signature Matching Module
Implements gene expression signature-based repurposing (LINCS L1000)
Author: Dr. Demetrios Chiuratto Agourakis
"""

import numpy as np
from scipy.stats import spearmanr, ks_2samp
from typing import List, Dict, Optional
import logging

from ..core.base_models import SignatureMatchResult

logger = logging.getLogger(__name__)


class SignatureMatchingEngine:
    """
    Signature-based drug repurposing using:
    - LINCS L1000 gene expression data
    - Connectivity Map (CMap) methodology
    - Reverse signature matching
    """
    
    def __init__(self):
        self.drug_signatures: Dict[str, Dict[str, float]] = {}  # drug_id -> {gene: logFC}
        self.disease_signatures: Dict[str, Dict[str, float]] = {}  # disease_id -> {gene: logFC}
        
    def add_drug_signature(self, drug_id: str, signature: Dict[str, float]) -> None:
        """Add drug-induced gene expression signature"""
        self.drug_signatures[drug_id] = signature
        
    def add_disease_signature(self, disease_id: str, signature: Dict[str, float]) -> None:
        """Add disease gene expression signature"""
        self.disease_signatures[disease_id] = signature
    
    def match_signatures(
        self,
        drug_id: str,
        drug_name: str,
        disease_id: str,
        method: str = "spearman"
    ) -> SignatureMatchResult:
        """
        Alias for calculate_connectivity_score (for API compatibility)
        """
        return self.calculate_connectivity_score(drug_id, disease_id, method)
    
    def calculate_connectivity_score(
        self,
        drug_id: str,
        disease_id: str,
        method: str = "spearman"
    ) -> SignatureMatchResult:
        """
        Calculate connectivity score between drug and disease
        
        Negative correlation = drug reverses disease signature
        
        Methods:
        - spearman: Spearman correlation
        - ks: Kolmogorov-Smirnov test
        - gsea: Gene Set Enrichment Analysis
        """
        drug_sig = self.drug_signatures.get(drug_id, {})
        disease_sig = self.disease_signatures.get(disease_id, {})
        
        if not drug_sig or not disease_sig:
            return SignatureMatchResult(
                drug_id=drug_id,
                disease_id=disease_id,
                connectivity_score=0.0,
                p_value=1.0,
                fdr=1.0,
                n_genes_matched=0,
                data_source="LINCS"
            )
        
        # Find common genes
        common_genes = set(drug_sig.keys()) & set(disease_sig.keys())
        
        if len(common_genes) < 10:  # Minimum overlap
            return SignatureMatchResult(
                drug_id=drug_id,
                disease_id=disease_id,
                connectivity_score=0.0,
                p_value=1.0,
                fdr=1.0,
                n_genes_matched=len(common_genes),
                data_source="LINCS"
            )
        
        # Extract matched gene values
        drug_values = np.array([drug_sig[g] for g in common_genes])
        disease_values = np.array([disease_sig[g] for g in common_genes])
        
        if method == "spearman":
            corr, p_value = spearmanr(drug_values, disease_values)
            connectivity_score = -corr  # Negative correlation = therapeutic
            
        elif method == "ks":
            # Kolmogorov-Smirnov test for distribution difference
            stat, p_value = ks_2samp(drug_values, disease_values)
            connectivity_score = -stat if np.mean(drug_values * disease_values) < 0 else stat
            
        else:
            raise ValueError(f"Unknown method: {method}")
        
        # Top genes contributing to score
        gene_contributions = drug_values * disease_values
        top_gene_indices = np.argsort(np.abs(gene_contributions))[-10:]
        top_genes = [list(common_genes)[i] for i in top_gene_indices]
        
        # FDR correction (simplified - in production use Benjamini-Hochberg)
        fdr = min(p_value * len(self.disease_signatures), 1.0)
        
        return SignatureMatchResult(
            drug_id=drug_id,
            disease_id=disease_id,
            connectivity_score=float(connectivity_score),
            p_value=float(p_value),
            fdr=float(fdr),
            n_genes_matched=len(common_genes),
            top_genes=top_genes,
            data_source="LINCS"
        )
    
    def find_top_candidates(
        self,
        drug_id: str,
        top_k: int = 10,
        min_genes: int = 50
    ) -> List[SignatureMatchResult]:
        """Find top K disease candidates for a drug"""
        results = []
        
        for disease_id in self.disease_signatures.keys():
            result = self.calculate_connectivity_score(drug_id, disease_id)
            if result.n_genes_matched >= min_genes:
                results.append(result)
        
        # Sort by connectivity score (most negative = best) and p-value
        results.sort(key=lambda x: (x.connectivity_score, x.p_value))
        
        return results[:top_k]


