"""
DARWIN Drug Repurposing - Core Data Models
Author: Dr. Demetrios Chiuratto Agourakis
"""

from pydantic import BaseModel, Field
from typing import List, Dict, Optional, Literal, Any
from datetime import datetime
from enum import Enum


class EvidenceLevel(str, Enum):
    """Evidence strength levels"""
    STRONG = "strong"  # Multiple lines of evidence
    MODERATE = "moderate"  # 2-3 lines of evidence
    WEAK = "weak"  # Single evidence
    COMPUTATIONAL = "computational"  # Prediction only


class RepurposingMethod(str, Enum):
    """Repurposing discovery methods"""
    NETWORK_MEDICINE = "network_medicine"
    SIGNATURE_MATCHING = "signature_matching"
    ML_PREDICTION = "ml_prediction"
    MULTI_OMICS = "multi_omics"
    REAL_WORLD_EVIDENCE = "real_world_evidence"
    PBPK_SIMULATION = "pbpk_simulation"


class Drug(BaseModel):
    """Drug entity"""
    drug_id: str
    name: str
    drugbank_id: Optional[str] = None
    chembl_id: Optional[str] = None
    pubchem_cid: Optional[str] = None
    smiles: Optional[str] = None
    inchi_key: Optional[str] = None
    approved_indications: List[str] = Field(default_factory=list)
    moa: Optional[str] = None  # Mechanism of Action
    targets: List[str] = Field(default_factory=list)  # Protein targets
    atc_codes: List[str] = Field(default_factory=list)
    phase: Optional[str] = None  # FDA approval phase


class Disease(BaseModel):
    """Disease entity"""
    disease_id: str
    name: str
    mesh_id: Optional[str] = None
    omim_id: Optional[str] = None
    icd10: Optional[str] = None
    associated_genes: List[str] = Field(default_factory=list)
    pathways: List[str] = Field(default_factory=list)
    phenotypes: List[str] = Field(default_factory=list)


class Target(BaseModel):
    """Protein/Gene target"""
    target_id: str
    gene_symbol: str
    uniprot_id: Optional[str] = None
    ensembl_id: Optional[str] = None
    protein_class: Optional[str] = None
    diseases: List[str] = Field(default_factory=list)


class RepurposingCandidate(BaseModel):
    """Drug-Disease repurposing candidate"""
    drug: Drug
    disease: Disease
    score: float = Field(ge=0, le=1, description="Confidence score 0-1")
    evidence_level: EvidenceLevel
    methods_used: List[RepurposingMethod]
    
    # Evidence details
    network_proximity: Optional[float] = None
    signature_correlation: Optional[float] = None
    ml_probability: Optional[float] = None
    
    # Supporting data
    shared_targets: List[str] = Field(default_factory=list)
    shared_pathways: List[str] = Field(default_factory=list)
    clinical_evidence: List[str] = Field(default_factory=list)
    
    # Safety assessment
    predicted_toxicity: Optional[Dict[str, float]] = None
    known_adverse_events: List[str] = Field(default_factory=list)
    
    # PBPK simulation (if available)
    optimal_dose: Optional[float] = None
    dose_unit: Optional[str] = None
    route: Optional[str] = None
    
    # Metadata
    created_at: datetime = Field(default_factory=datetime.now)
    references: List[str] = Field(default_factory=list)


class NetworkProximityResult(BaseModel):
    """Network-based repurposing result"""
    drug_id: str
    disease_id: str
    proximity_score: float
    z_score: float
    p_value: float
    shortest_path_length: Optional[int] = None
    common_targets: List[str] = Field(default_factory=list)
    network_method: Literal["shortest_path", "random_walk", "diffusion"] = "shortest_path"


class SignatureMatchResult(BaseModel):
    """Signature matching result"""
    drug_id: str
    disease_id: str
    connectivity_score: float  # -1 to 1 (negative = reverses disease)
    correlation: float = Field(default=0.0)  # Alias for connectivity_score
    ks_statistic: float = Field(default=0.0)
    p_value: float
    fdr: float
    n_genes_matched: int
    top_genes: List[str] = Field(default_factory=list)
    dataset: Literal["LINCS", "GEO", "CCLE"] = "LINCS"
    data_source: Literal["LINCS", "GEO", "CCLE"] = "LINCS"  # For backwards compatibility
    
    def model_post_init(self, __context: Any) -> None:
        """Auto-populate correlation from connectivity_score"""
        if self.connectivity_score and not self.correlation:
            self.correlation = self.connectivity_score


class MLPredictionResult(BaseModel):
    """ML/DL prediction result"""
    drug_id: str
    disease_id: str
    probability: float = Field(ge=0, le=1)
    confidence_interval: Optional[tuple[float, float]] = None
    confidence_interval_low: Optional[float] = None
    confidence_interval_high: Optional[float] = None
    model_type: Literal["GNN", "Transformer", "RF", "XGBoost"] = "GNN"
    feature_importance: Optional[Dict[str, float]] = None
    
    def model_post_init(self, __context: Any) -> None:
        """Auto-populate confidence_interval_low/high from confidence_interval"""
        if self.confidence_interval and not self.confidence_interval_low:
            self.confidence_interval_low = self.confidence_interval[0]
            self.confidence_interval_high = self.confidence_interval[1]


class KnowledgeGraph(BaseModel):
    """Knowledge graph representation"""
    nodes: List[Dict[str, Any]]
    edges: List[Dict[str, Any]]
    node_types: List[str]
    edge_types: List[str]
    metadata: Dict[str, Any] = Field(default_factory=dict)


class RepurposingRequest(BaseModel):
    """Request model for drug repurposing API"""
    drug_id: str
    drug_name: str
    methods: List[str] = Field(default=["network_medicine", "signature_matching", "ml_prediction"])
    min_score: float = 0.5
    max_candidates: int = 100
    include_pbpk: bool = True
    include_toxicity: bool = True
    filter_approved_only: bool = False
    disease_focus: Optional[List[str]] = None


class RepurposingPipeline(BaseModel):
    """Full repurposing pipeline configuration"""
    methods: List[RepurposingMethod]
    min_score: float = 0.5
    max_candidates: int = 100
    include_pbpk: bool = True
    include_toxicity: bool = True
    filter_approved_only: bool = False
    disease_focus: Optional[List[str]] = None


