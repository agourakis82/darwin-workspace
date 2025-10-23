"""
Complex Systems Plugin - Pydantic Models for Network Analysis and Dynamics
"""

from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any, Union, Tuple
from datetime import datetime
from enum import Enum


class NetworkType(str, Enum):
    """Types of networks"""
    SOCIAL = "social"
    BIOLOGICAL = "biological"
    TECHNOLOGICAL = "technological"
    ECONOMIC = "economic"
    INFORMATION = "information"
    TRANSPORTATION = "transportation"
    CUSTOM = "custom"


class NodeType(str, Enum):
    """Types of network nodes"""
    PERSON = "person"
    ORGANIZATION = "organization"
    GENE = "gene"
    PROTEIN = "protein"
    WEBSITE = "website"
    DOCUMENT = "document"
    LOCATION = "location"
    CONCEPT = "concept"
    CUSTOM = "custom"


class EdgeType(str, Enum):
    """Types of network edges"""
    FRIENDSHIP = "friendship"
    COLLABORATION = "collaboration"
    INTERACTION = "interaction"
    REGULATION = "regulation"
    LINK = "link"
    CITATION = "citation"
    DISTANCE = "distance"
    SIMILARITY = "similarity"
    CUSTOM = "custom"


class NetworkNode(BaseModel):
    """Network node representation"""
    id: str = Field(..., description="Unique node identifier")
    label: str = Field(..., description="Node label")
    node_type: NodeType = Field(..., description="Type of node")
    attributes: Dict[str, Any] = Field(default_factory=dict, description="Node attributes")
    position: Optional[Tuple[float, float]] = Field(None, description="Node position (x, y)")
    weight: Optional[float] = Field(None, description="Node weight")
    community: Optional[int] = Field(None, description="Community assignment")


class NetworkEdge(BaseModel):
    """Network edge representation"""
    source: str = Field(..., description="Source node ID")
    target: str = Field(..., description="Target node ID")
    edge_type: EdgeType = Field(..., description="Type of edge")
    weight: float = Field(1.0, description="Edge weight")
    attributes: Dict[str, Any] = Field(default_factory=dict, description="Edge attributes")
    directed: bool = Field(False, description="Whether edge is directed")


class Network(BaseModel):
    """Network representation"""
    name: str = Field(..., description="Network name")
    network_type: NetworkType = Field(..., description="Type of network")
    nodes: List[NetworkNode] = Field(..., description="Network nodes")
    edges: List[NetworkEdge] = Field(..., description="Network edges")
    directed: bool = Field(False, description="Whether network is directed")
    weighted: bool = Field(False, description="Whether network is weighted")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Network metadata")


class CentralityMeasures(BaseModel):
    """Network centrality measures"""
    degree_centrality: Optional[Dict[str, float]] = Field(None, description="Degree centrality for each node")
    betweenness_centrality: Optional[Dict[str, float]] = Field(None, description="Betweenness centrality for each node")
    closeness_centrality: Optional[Dict[str, float]] = Field(None, description="Closeness centrality for each node")
    eigenvector_centrality: Optional[Dict[str, float]] = Field(None, description="Eigenvector centrality for each node")
    pagerank: Optional[Dict[str, float]] = Field(None, description="PageRank scores for each node")
    hub_scores: Optional[Dict[str, float]] = Field(None, description="Hub scores (for directed networks)")
    authority_scores: Optional[Dict[str, float]] = Field(None, description="Authority scores (for directed networks)")


class CommunityStructure(BaseModel):
    """Network community structure"""
    communities: Dict[int, List[str]] = Field(..., description="Community assignments")
    community_assignments: Dict[str, int] = Field(..., description="Node to community mapping")
    modularity: float = Field(..., description="Network modularity")
    num_communities: int = Field(..., description="Number of communities")
    community_sizes: Dict[int, int] = Field(..., description="Size of each community")
    algorithm_used: str = Field(..., description="Community detection algorithm used")


class NetworkTopology(BaseModel):
    """Network topology metrics"""
    num_nodes: int = Field(..., description="Number of nodes")
    num_edges: int = Field(..., description="Number of edges")
    density: float = Field(..., description="Network density")
    average_degree: float = Field(..., description="Average node degree")
    degree_distribution: Dict[int, int] = Field(..., description="Degree distribution")
    clustering_coefficient: float = Field(..., description="Global clustering coefficient")
    average_clustering: float = Field(..., description="Average local clustering coefficient")
    transitivity: float = Field(..., description="Network transitivity (global clustering)")
    diameter: Optional[int] = Field(None, description="Network diameter")
    average_path_length: Optional[float] = Field(None, description="Average shortest path length")
    is_connected: bool = Field(..., description="Whether network is connected")
    assortativity: Optional[float] = Field(None, description="Degree assortativity coefficient")


class NetworkResilience(BaseModel):
    """Network resilience analysis"""
    robustness_random: float = Field(..., description="Robustness to random failures")
    robustness_targeted: float = Field(..., description="Robustness to targeted attacks")
    robustness_score: float = Field(..., description="Overall robustness score")
    vulnerability_score: float = Field(..., description="Overall vulnerability score")
    critical_nodes: List[str] = Field(..., description="Most critical nodes")
    critical_edges: List[Tuple[str, str]] = Field(..., description="Most critical edges")
    percolation_threshold: Optional[float] = Field(None, description="Percolation threshold")
    resilience_metrics: Dict[str, Any] = Field(default_factory=dict, description="Additional resilience metrics")


class DynamicalSystem(BaseModel):
    """Dynamical system representation"""
    name: Optional[str] = Field(None, description="System name")
    system_type: str = Field(..., description="Type of dynamical system")
    equations: Optional[List[str]] = Field(None, description="System equations")
    parameters: Dict[str, float] = Field(default_factory=dict, description="System parameters")
    initial_conditions: Dict[str, float] = Field(..., description="Initial conditions")
    time_span: Tuple[float, float] = Field(..., description="Time span (start, end)")
    time_step: float = Field(0.01, description="Time step size")


class SystemDynamics(BaseModel):
    """Dynamical system analysis results"""
    model_config = {"arbitrary_types_allowed": True}
    
    time_series: Any = Field(..., description="Time series data (numpy array)")
    equilibrium_points: Optional[List[Dict[str, float]]] = Field(None, description="Equilibrium points")
    stability_analysis: Optional[Dict[str, Any]] = Field(None, description="Stability analysis")
    bifurcation_points: Optional[List[Dict[str, Any]]] = Field(None, description="Bifurcation points")
    lyapunov_exponents: Optional[List[float]] = Field(None, description="Lyapunov exponents")
    attractor_type: Optional[str] = Field(None, description="Type of attractor")


class FractalAnalysis(BaseModel):
    """Fractal dimension analysis"""
    fractal_dimension: float = Field(..., description="Fractal dimension")
    correlation_dimension: Optional[float] = Field(None, description="Correlation dimension")
    box_counting_dimension: Optional[float] = Field(None, description="Box counting dimension")
    hurst_exponent: Optional[float] = Field(None, description="Hurst exponent")
    analysis_method: str = Field(..., description="Method used for analysis")
    confidence_interval: Optional[Tuple[float, float]] = Field(None, description="Confidence interval")


class ChaosAnalysis(BaseModel):
    """Chaos detection analysis"""
    is_chaotic: bool = Field(..., description="Whether system exhibits chaos")
    lyapunov_exponent: float = Field(..., description="Largest Lyapunov exponent")
    correlation_dimension: float = Field(..., description="Correlation dimension")
    entropy: float = Field(..., description="Approximate entropy")
    recurrence_rate: float = Field(..., description="Recurrence rate")
    determinism: float = Field(..., description="Determinism measure")
    analysis_method: str = Field(..., description="Method used for chaos detection")


class NetworkAnalysisRequest(BaseModel):
    """Request for network analysis"""
    network: Network = Field(..., description="Network to analyze")
    analysis_types: List[str] = Field(..., description="Types of analysis to perform")
    parameters: Dict[str, Any] = Field(default_factory=dict, description="Analysis parameters")


class DynamicsAnalysisRequest(BaseModel):
    """Request for dynamical system analysis"""
    system: DynamicalSystem = Field(..., description="Dynamical system to analyze")
    analysis_types: List[str] = Field(..., description="Types of analysis to perform")
    parameters: Dict[str, Any] = Field(default_factory=dict, description="Analysis parameters")


class FractalAnalysisRequest(BaseModel):
    """Request for fractal analysis"""
    data: List[float] = Field(..., description="Time series data for analysis")
    analysis_method: str = Field("box_counting", description="Fractal analysis method")
    parameters: Dict[str, Any] = Field(default_factory=dict, description="Analysis parameters")


class ChaosDetectionRequest(BaseModel):
    """Request for chaos detection"""
    data: List[float] = Field(..., description="Time series data for analysis")
    analysis_method: str = Field("lyapunov", description="Chaos detection method")
    parameters: Dict[str, Any] = Field(default_factory=dict, description="Analysis parameters")


class NetworkVisualization(BaseModel):
    """Network visualization data"""
    nodes: List[Dict[str, Any]] = Field(..., description="Node visualization data")
    edges: List[Dict[str, Any]] = Field(..., description="Edge visualization data")
    layout: str = Field(..., description="Layout algorithm used")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Visualization metadata")


class ComplexSystemsReport(BaseModel):
    """Comprehensive complex systems analysis report"""
    report_date: datetime = Field(..., description="Report generation date")
    network_analysis: Optional[Dict[str, Any]] = Field(None, description="Network analysis results")
    dynamics_analysis: Optional[Dict[str, Any]] = Field(None, description="Dynamics analysis results")
    fractal_analysis: Optional[FractalAnalysis] = Field(None, description="Fractal analysis results")
    chaos_analysis: Optional[ChaosAnalysis] = Field(None, description="Chaos analysis results")
    visualizations: List[NetworkVisualization] = Field(default_factory=list, description="Network visualizations")
    insights: List[str] = Field(default_factory=list, description="Key insights from analysis")
    recommendations: List[str] = Field(default_factory=list, description="Recommendations based on analysis")
