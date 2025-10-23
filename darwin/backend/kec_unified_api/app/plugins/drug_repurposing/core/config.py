"""
Configuration for Drug Repurposing System
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional
from pathlib import Path


@dataclass
class Neo4jConfig:
    """Neo4j database configuration"""
    uri: str = "bolt://localhost:7687"
    user: str = "neo4j"
    password: str = "darwin_repurposing"
    database: str = "repurposing"


@dataclass
class DatasetConfig:
    """Dataset paths and URLs"""
    # Base directory
    data_dir: Path = Path("/mnt/f/datasets/drug_repurposing")
    
    # DrugBank
    drugbank_xml: Optional[Path] = None
    drugbank_csv: Optional[Path] = None
    
    # STITCH
    stitch_protein_links: Optional[Path] = None
    stitch_chemicals: Optional[Path] = None
    
    # DisGeNET
    disgenet_file: Optional[Path] = None
    
    # STRING
    string_protein_links: Optional[Path] = None
    
    # LINCS L1000
    lincs_signatures: Optional[Path] = None
    lincs_metadata: Optional[Path] = None
    
    # FDA FAERS
    faers_dir: Optional[Path] = None
    
    # ClinicalTrials.gov
    clinical_trials_db: Optional[Path] = None


@dataclass
class ModelConfig:
    """ML Model configuration"""
    # GNN
    gnn_hidden_dim: int = 256
    gnn_num_layers: int = 3
    gnn_dropout: float = 0.2
    
    # Transformer
    transformer_hidden_dim: int = 512
    transformer_num_heads: int = 8
    transformer_num_layers: int = 6
    
    # Training
    batch_size: int = 32
    learning_rate: float = 1e-4
    epochs: int = 100
    
    # Model paths
    gnn_model_path: Optional[Path] = None
    transformer_model_path: Optional[Path] = None


@dataclass
class PBPKConfig:
    """PBPK integration configuration"""
    # Use existing DARWIN PBPK system
    use_darwin_pbpk: bool = True
    
    # Target tissue
    default_target_tissue: str = "plasma"
    
    # Safety margins
    therapeutic_index_threshold: float = 3.0
    safety_margin: float = 3.0
    
    # Simulation parameters
    simulation_duration_hours: float = 72.0
    time_points: int = 100


@dataclass
class ScoringWeights:
    """Weights for composite scoring"""
    network_proximity: float = 0.20
    signature_matching: float = 0.20
    ml_prediction: float = 0.25
    pbpk_feasibility: float = 0.15
    safety: float = 0.10
    clinical_evidence: float = 0.10
    
    def __post_init__(self):
        """Validate weights sum to 1.0"""
        total = sum([
            self.network_proximity,
            self.signature_matching,
            self.ml_prediction,
            self.pbpk_feasibility,
            self.safety,
            self.clinical_evidence
        ])
        if abs(total - 1.0) > 0.01:
            raise ValueError(f"Weights must sum to 1.0, got {total}")


@dataclass
class FilteringConfig:
    """Filtering thresholds"""
    # Safety filters
    exclude_high_hepatotoxicity: bool = True
    exclude_high_cardiotoxicity: bool = True
    exclude_clinical_failures: bool = True
    
    # Patent filter
    only_expired_patents: bool = False
    
    # PK feasibility
    min_bioavailability: float = 0.1  # 10%
    max_volume_distribution: float = 10000  # L
    
    # Mechanism plausibility
    require_known_target: bool = False
    
    # Minimum scores
    min_network_score: float = 0.0
    min_signature_score: float = -1.0  # Full range
    min_ml_probability: float = 0.3
    min_composite_score: float = 40.0


@dataclass
class RepurposingConfig:
    """Main configuration for Drug Repurposing System"""
    # Sub-configurations
    neo4j: Neo4jConfig = field(default_factory=Neo4jConfig)
    datasets: DatasetConfig = field(default_factory=DatasetConfig)
    models: ModelConfig = field(default_factory=ModelConfig)
    pbpk: PBPKConfig = field(default_factory=PBPKConfig)
    scoring_weights: ScoringWeights = field(default_factory=ScoringWeights)
    filtering: FilteringConfig = field(default_factory=FilteringConfig)
    
    # General settings
    n_jobs: int = -1  # Use all CPU cores
    random_seed: int = 42
    verbose: bool = True
    
    # Output
    output_dir: Path = Path("/mnt/f/results/drug_repurposing")
    save_intermediate: bool = True
    
    # Performance
    batch_processing: bool = True
    cache_enabled: bool = True
    cache_dir: Path = Path("/mnt/f/cache/drug_repurposing")
    
    # Logging
    log_level: str = "INFO"
    log_file: Optional[Path] = None
    
    def __post_init__(self):
        """Create directories if they don't exist"""
        for path_attr in ['output_dir', 'cache_dir']:
            path = getattr(self, path_attr)
            if path:
                path.mkdir(parents=True, exist_ok=True)
        
        # Dataset directories
        if self.datasets.data_dir:
            self.datasets.data_dir.mkdir(parents=True, exist_ok=True)


# Default configuration
DEFAULT_CONFIG = RepurposingConfig()



