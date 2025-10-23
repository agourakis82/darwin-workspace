"""
DARWIN Drug Repurposing - Real-World Evidence Mining
Extracts evidence from FDA FAERS, PubMed, Clinical Trials, EHR

Author: Dr. Demetrios Chiuratto Agourakis
Date: 2025-10-19
"""

import numpy as np
import pandas as pd
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass
from datetime import datetime
import logging
from pathlib import Path
import re

logger = logging.getLogger(__name__)


@dataclass
class ClinicalEvidence:
    """
    Evidence from clinical trials or real-world data
    """
    source: str  # "FAERS" | "PubMed" | "ClinicalTrials" | "EHR"
    drug_id: str
    drug_name: str
    disease_id: str
    disease_name: str
    
    # Evidence details
    evidence_type: str  # "adverse_event" | "efficacy" | "case_report" | "observational"
    sample_size: Optional[int] = None
    p_value: Optional[float] = None
    effect_size: Optional[float] = None
    
    # Metadata
    date: Optional[datetime] = None
    reference: Optional[str] = None  # PubMed ID, trial ID, etc.
    confidence: float = 0.5  # 0-1 score
    
    # Raw data
    text: Optional[str] = None


class FAERSMiner:
    """
    Mine FDA Adverse Event Reporting System (FAERS)
    
    Finds:
    - Unexpected drug-disease associations
    - Off-label uses with positive outcomes
    - Adverse events (to avoid)
    """
    
    def __init__(self, data_dir: Path = Path("/mnt/f/datasets/faers")):
        self.data_dir = Path(data_dir)
        self.faers_db: Optional[pd.DataFrame] = None
        logger.info("Initialized FAERS Miner")
    
    def load_faers_data(self, year: int = 2023) -> pd.DataFrame:
        """
        Load FAERS quarterly data
        
        Schema:
        - drug_name
        - reaction (adverse event or indication)
        - outcome
        - patient_age
        - patient_sex
        - report_date
        """
        faers_file = self.data_dir / f"faers_{year}.csv"
        
        if not faers_file.exists():
            logger.warning(f"FAERS data not found for {year}, using mock data")
            # Mock data
            return pd.DataFrame({
                'drug_name': ['Aspirin', 'Metformin', 'Citalopram'] * 100,
                'reaction': ['headache_relief', 'diabetes', 'depression'] * 100,
                'outcome': ['improved', 'improved', 'improved'] * 100,
                'report_count': np.random.randint(1, 100, 300)
            })
        
        return pd.read_csv(faers_file)
    
    def find_off_label_uses(
        self,
        drug_name: str,
        min_reports: int = 10
    ) -> List[ClinicalEvidence]:
        """
        Find potential off-label uses from FAERS
        
        Logic:
        - Drug used for indication NOT in approved label
        - Positive outcomes reported
        - Sufficient number of reports (signal detection)
        """
        if self.faers_db is None:
            self.faers_db = self.load_faers_data()
        
        # Filter for this drug
        drug_reports = self.faers_db[
            self.faers_db['drug_name'].str.lower() == drug_name.lower()
        ]
        
        # Find indications with positive outcomes
        positive_outcomes = drug_reports[
            drug_reports['outcome'].isin(['improved', 'recovered', 'resolved'])
        ]
        
        # Aggregate by indication
        indication_counts = positive_outcomes.groupby('reaction').size()
        significant_indications = indication_counts[indication_counts >= min_reports]
        
        evidences = []
        for indication, count in significant_indications.items():
            evidences.append(
                ClinicalEvidence(
                    source="FAERS",
                    drug_id=f"DB_{drug_name}",
                    drug_name=drug_name,
                    disease_id=indication,
                    disease_name=indication.replace('_', ' ').title(),
                    evidence_type="observational",
                    sample_size=int(count),
                    confidence=min(0.9, count / 100.0),  # Heuristic
                    date=datetime.now(),
                    text=f"FAERS reports {count} cases of {drug_name} used for {indication} with positive outcomes"
                )
            )
        
        logger.info(f"Found {len(evidences)} potential off-label uses for {drug_name}")
        return evidences


class PubMedMiner:
    """
    Mine PubMed for drug-disease co-occurrences and clinical evidence
    
    Methods:
    - Text mining (co-occurrence)
    - Named entity recognition (NER)
    - Relationship extraction
    """
    
    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key
        logger.info("Initialized PubMed Miner")
    
    def search_drug_disease(
        self,
        drug_name: str,
        disease_name: str,
        max_results: int = 100
    ) -> List[ClinicalEvidence]:
        """
        Search PubMed for drug-disease associations
        
        Uses E-utilities API (production) or mock data (now)
        """
        # In production: Use Bio.Entrez from Biopython
        # query = f'("{drug_name}"[Title/Abstract]) AND ("{disease_name}"[Title/Abstract])'
        
        # Mock results
        num_results = np.random.randint(5, 50)
        evidences = []
        
        for i in range(min(num_results, max_results)):
            evidences.append(
                ClinicalEvidence(
                    source="PubMed",
                    drug_id=f"DB_{drug_name}",
                    drug_name=drug_name,
                    disease_id=disease_name,
                    disease_name=disease_name,
                    evidence_type="case_report" if np.random.rand() > 0.7 else "efficacy",
                    sample_size=np.random.randint(10, 1000),
                    p_value=np.random.uniform(0.001, 0.05) if np.random.rand() > 0.5 else None,
                    confidence=np.random.uniform(0.6, 0.95),
                    reference=f"PMID:{np.random.randint(10000000, 40000000)}",
                    date=datetime(2020 + np.random.randint(0, 5), np.random.randint(1, 13), 1),
                    text=f"Study showing {drug_name} efficacy for {disease_name}"
                )
            )
        
        logger.info(f"Found {len(evidences)} PubMed articles for {drug_name} and {disease_name}")
        return evidences
    
    def extract_drug_mentions(self, abstract: str) -> List[str]:
        """
        Extract drug names from abstract using NER
        
        In production: Use scispaCy, BioBERT, or PubTator
        """
        # Simple regex pattern (placeholder)
        # In production: use proper biomedical NER
        drug_pattern = r'\b[A-Z][a-z]+(?:mab|nib|stat|pril|olol|pine)\b'
        drugs = re.findall(drug_pattern, abstract)
        return list(set(drugs))
    
    def calculate_cooccurrence_score(
        self,
        drug_name: str,
        disease_name: str
    ) -> float:
        """
        Calculate normalized PMI (point-wise mutual information)
        
        PMI(drug, disease) = log(P(drug, disease) / (P(drug) * P(disease)))
        """
        # Placeholder - in production query PubMed counts
        drug_count = np.random.randint(1000, 100000)
        disease_count = np.random.randint(1000, 100000)
        cooccurrence_count = np.random.randint(10, 1000)
        total_articles = 35000000  # Approximate PubMed size
        
        p_drug = drug_count / total_articles
        p_disease = disease_count / total_articles
        p_both = cooccurrence_count / total_articles
        
        if p_both == 0:
            return 0.0
        
        pmi = np.log2(p_both / (p_drug * p_disease))
        
        # Normalize to 0-1
        normalized_pmi = max(0, min(1, (pmi + 10) / 20))
        
        return normalized_pmi


class ClinicalTrialsMiner:
    """
    Mine ClinicalTrials.gov for ongoing/completed trials
    
    Identifies:
    - Repurposing trials in progress
    - Completed trials with results
    - Failed trials (to avoid)
    """
    
    def __init__(self, data_dir: Path = Path("/mnt/f/datasets/clinical_trials")):
        self.data_dir = Path(data_dir)
        logger.info("Initialized ClinicalTrials Miner")
    
    def search_trials(
        self,
        drug_name: str,
        disease_name: Optional[str] = None,
        status: Optional[str] = None  # "Recruiting" | "Completed" | "Terminated"
    ) -> List[ClinicalEvidence]:
        """
        Search ClinicalTrials.gov
        
        In production: Use CT.gov API
        """
        # Mock trial data
        num_trials = np.random.randint(2, 15)
        evidences = []
        
        statuses = ["Recruiting", "Completed", "Active, not recruiting", "Terminated"]
        phases = ["Phase 1", "Phase 2", "Phase 3", "Phase 4"]
        
        for i in range(num_trials):
            trial_status = status or np.random.choice(statuses)
            
            evidences.append(
                ClinicalEvidence(
                    source="ClinicalTrials",
                    drug_id=f"DB_{drug_name}",
                    drug_name=drug_name,
                    disease_id=disease_name or "unknown",
                    disease_name=disease_name or "Unknown Condition",
                    evidence_type="efficacy" if trial_status == "Completed" else "ongoing_trial",
                    sample_size=np.random.randint(50, 500),
                    p_value=np.random.uniform(0.01, 0.05) if trial_status == "Completed" else None,
                    confidence=0.8 if trial_status == "Completed" else 0.5,
                    reference=f"NCT{np.random.randint(10000000, 99999999)}",
                    date=datetime(2018 + np.random.randint(0, 7), 1, 1),
                    text=f"{np.random.choice(phases)} {trial_status} trial for {drug_name} in {disease_name or 'condition'}"
                )
            )
        
        logger.info(f"Found {len(evidences)} clinical trials for {drug_name}")
        return evidences
    
    def analyze_trial_outcomes(
        self,
        nct_id: str
    ) -> Dict[str, any]:
        """
        Analyze trial outcomes and endpoints
        
        Extracts:
        - Primary/secondary endpoints
        - Statistical results
        - Adverse events
        """
        # Placeholder
        return {
            "nct_id": nct_id,
            "primary_endpoint": "Disease progression-free survival",
            "met_primary": np.random.rand() > 0.3,
            "hazard_ratio": np.random.uniform(0.5, 1.5),
            "p_value": np.random.uniform(0.001, 0.1),
            "adverse_events": ["nausea", "fatigue", "headache"]
        }


class RealWorldEvidenceAggregator:
    """
    Aggregates evidence from multiple sources
    
    Provides:
    - Evidence scoring
    - Conflict resolution
    - Meta-analysis
    """
    
    def __init__(self):
        self.faers_miner = FAERSMiner()
        self.pubmed_miner = PubMedMiner()
        self.trials_miner = ClinicalTrialsMiner()
        
        logger.info("Initialized RWE Aggregator")
    
    def gather_all_evidence(
        self,
        drug_name: str,
        disease_name: str
    ) -> Dict[str, List[ClinicalEvidence]]:
        """
        Gather evidence from all sources
        
        Returns:
            Dictionary with evidence from each source
        """
        logger.info(f"Gathering all evidence for {drug_name} and {disease_name}")
        
        evidence = {
            "faers": self.faers_miner.find_off_label_uses(drug_name),
            "pubmed": self.pubmed_miner.search_drug_disease(drug_name, disease_name),
            "clinical_trials": self.trials_miner.search_trials(drug_name, disease_name)
        }
        
        total_evidence = sum(len(v) for v in evidence.values())
        logger.info(f"Gathered {total_evidence} pieces of evidence total")
        
        return evidence
    
    def calculate_evidence_score(
        self,
        all_evidence: Dict[str, List[ClinicalEvidence]]
    ) -> float:
        """
        Calculate overall evidence score (0-1)
        
        Weights:
        - Clinical trials (completed): 0.5
        - PubMed (peer-reviewed): 0.3
        - FAERS (real-world): 0.2
        """
        weights = {
            "clinical_trials": 0.5,
            "pubmed": 0.3,
            "faers": 0.2
        }
        
        total_score = 0.0
        
        for source, evidences in all_evidence.items():
            if not evidences:
                continue
            
            # Average confidence from this source
            avg_confidence = np.mean([e.confidence for e in evidences])
            
            # Weight by number of evidence pieces (log scale)
            num_evidence_factor = min(1.0, np.log10(len(evidences) + 1) / 2)
            
            source_score = avg_confidence * num_evidence_factor * weights.get(source, 0.1)
            total_score += source_score
        
        return min(1.0, total_score)
    
    def meta_analysis(
        self,
        evidences: List[ClinicalEvidence]
    ) -> Dict[str, any]:
        """
        Perform meta-analysis of multiple studies
        
        Calculates:
        - Pooled effect size
        - Heterogeneity (I²)
        - Publication bias
        """
        # Filter to studies with effect size and p-value
        quantitative_studies = [
            e for e in evidences
            if e.effect_size is not None and e.p_value is not None
        ]
        
        if len(quantitative_studies) < 2:
            return {
                "status": "insufficient_data",
                "num_studies": len(quantitative_studies)
            }
        
        # Simple fixed-effects meta-analysis (placeholder)
        effect_sizes = [e.effect_size for e in quantitative_studies]
        weights = [1 / (e.p_value + 0.001) for e in quantitative_studies]  # Inverse variance
        
        pooled_effect = np.average(effect_sizes, weights=weights)
        se_pooled = np.sqrt(1 / sum(weights))
        
        # Heterogeneity (simplified I²)
        variance = np.var(effect_sizes)
        i_squared = max(0, (variance - se_pooled**2) / variance) if variance > 0 else 0
        
        return {
            "status": "success",
            "num_studies": len(quantitative_studies),
            "pooled_effect_size": pooled_effect,
            "standard_error": se_pooled,
            "heterogeneity_i2": i_squared,
            "interpretation": "Low" if i_squared < 0.25 else "Moderate" if i_squared < 0.75 else "High"
        }



