"""
Type definitions for Drug Repurposing System
"""

from dataclasses import dataclass, field
from typing import List, Dict, Optional, Any
from enum import Enum


class EvidenceType(Enum):
    """Types of evidence for drug repurposing"""
    NETWORK = "network"
    SIGNATURE = "signature"
    ML_PREDICTION = "ml_prediction"
    PBPK = "pbpk"
    OMICS = "omics"
    RWE = "real_world_evidence"
    LITERATURE = "literature"
    CLINICAL_TRIAL = "clinical_trial"


class SafetyLevel(Enum):
    """Safety assessment levels"""
    SAFE = "safe"
    CAUTION = "caution"
    HIGH_RISK = "high_risk"
    UNKNOWN = "unknown"


class ConfidenceLevel(Enum):
    """Confidence levels for predictions"""
    HIGH = "high"        # Score > 80
    MEDIUM = "medium"    # Score 60-80
    LOW = "low"          # Score 40-60
    VERY_LOW = "very_low"  # Score < 40


@dataclass
class DrugCandidate:
    """Drug candidate for repurposing"""
    drugbank_id: str
    name: str
    smiles: str
    inchi: Optional[str] = None
    
    # Targets
    targets: List[str] = field(default_factory=list)
    
    # Existing indications
    approved_indications: List[str] = field(default_factory=list)
    
    # Pharmacokinetics (from DARWIN PBPK)
    vd: Optional[float] = None  # L
    cl: Optional[float] = None  # L/h
    bioavailability: Optional[float] = None
    half_life: Optional[float] = None  # hours
    
    # Safety
    hepatotoxicity: Optional[str] = None
    cardiotoxicity: Optional[str] = None
    overall_safety: SafetyLevel = SafetyLevel.UNKNOWN
    
    # Metadata
    molecular_weight: Optional[float] = None
    logp: Optional[float] = None
    patent_status: Optional[str] = None


@dataclass
class Disease:
    """Disease entity"""
    disease_id: str  # ICD-10, OMIM, MeSH, etc.
    name: str
    category: str
    
    # Associated genes
    genes: List[str] = field(default_factory=list)
    
    # Pathways
    pathways: List[str] = field(default_factory=list)
    
    # Prevalence
    prevalence: Optional[float] = None
    
    # Current treatments
    existing_treatments: List[str] = field(default_factory=list)


@dataclass
class EvidenceScore:
    """Evidence score from a specific method"""
    evidence_type: EvidenceType
    score: float  # 0-1
    confidence: float  # 0-1
    details: Dict[str, Any] = field(default_factory=dict)


@dataclass
class DoseRecommendation:
    """Dose recommendation from PBPK"""
    dose_mg: float
    frequency: str  # "QD", "BID", "TID", etc.
    route: str  # "oral", "IV", etc.
    
    # Tissue concentrations
    target_tissue_concentration: Optional[float] = None  # mg/L
    ec50: Optional[float] = None  # mg/L
    therapeutic_index: Optional[float] = None
    
    # Population-specific
    population_adjustments: Dict[str, float] = field(default_factory=dict)


@dataclass
class RepurposingResult:
    """Complete drug repurposing result"""
    drug: DrugCandidate
    disease: Disease
    
    # Overall score (0-100)
    composite_score: float
    confidence: ConfidenceLevel
    
    # Evidence from different methods
    evidence_scores: List[EvidenceScore] = field(default_factory=list)
    
    # PBPK-based dose recommendation
    dose_recommendation: Optional[DoseRecommendation] = None
    
    # Safety assessment
    safety_flags: List[str] = field(default_factory=list)
    contraindications: List[str] = field(default_factory=list)
    
    # Supporting information
    mechanism_of_action: Optional[str] = None
    clinical_evidence: List[str] = field(default_factory=list)
    similar_approved_drugs: List[str] = field(default_factory=list)
    
    # Metadata
    rank: Optional[int] = None
    tier: Optional[int] = None  # 1=high confidence, 2=promising, 3=exploratory


@dataclass
class NetworkProximityResult:
    """Result from network proximity calculation"""
    drug_id: str
    disease_id: str
    proximity_score: float  # Lower is better (shorter path)
    z_score: float
    p_value: float
    
    # Network details
    shortest_path_length: Optional[int] = None
    num_drug_targets: int = 0
    num_disease_genes: int = 0
    overlap_genes: List[str] = field(default_factory=list)


@dataclass
class SignatureMatchResult:
    """Result from gene expression signature matching"""
    drug_id: str
    disease_id: str
    connectivity_score: float  # -1 to 1, negative = therapeutic potential
    correlation: float
    p_value: float
    
    # Signature details
    num_signature_genes: int = 0
    top_reversed_genes: List[str] = field(default_factory=list)


@dataclass
class MLPredictionResult:
    """Result from ML-based prediction"""
    drug_id: str
    disease_id: str
    probability: float  # 0-1
    model_confidence: float  # 0-1
    model_type: str  # "GNN", "Transformer", "Multi-task", etc.
    
    # Feature importance
    feature_importance: Dict[str, float] = field(default_factory=dict)



