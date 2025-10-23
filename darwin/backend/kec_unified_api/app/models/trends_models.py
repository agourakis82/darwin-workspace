"""
DARWIN Emerging Trends - Data Models
Modelos para visualização e análise de tendências emergentes
"""

from datetime import datetime
from typing import List, Dict, Optional, Any
from pydantic import BaseModel, Field

from .discovery_models import ScientificDomain, EmergingTrend


class TrendTimeSeries(BaseModel):
    """Série temporal de um trend."""
    trend_id: str
    trend_name: str
    domain: str
    data_points: List[Dict[str, Any]] = Field(
        default_factory=list,
        description="Time series data: [{date, count, papers}, ...]"
    )
    growth_rate: float
    confidence_score: float


class TrendCluster(BaseModel):
    """Cluster de trends relacionados."""
    cluster_id: str
    cluster_name: str
    trends: List[str] = Field(description="Trend IDs in this cluster")
    common_keywords: List[str] = Field(default_factory=list)
    domains: List[str] = Field(default_factory=list)
    paper_count: int
    avg_confidence: float


class TrendPrediction(BaseModel):
    """Previsão de trend futuro."""
    trend_id: str
    trend_name: str
    current_growth_rate: float
    predicted_growth_rate: float
    prediction_confidence: float
    time_horizon_days: int
    predicted_paper_count: int
    risk_factors: List[str] = Field(default_factory=list)
    opportunities: List[str] = Field(default_factory=list)


class TrendVisualizationData(BaseModel):
    """Dados formatados para visualização."""
    trends: List[EmergingTrend]
    time_series: List[TrendTimeSeries] = Field(default_factory=list)
    clusters: List[TrendCluster] = Field(default_factory=list)
    predictions: List[TrendPrediction] = Field(default_factory=list)
    metadata: Dict[str, Any] = Field(default_factory=dict)


class TrendAnalysisRequest(BaseModel):
    """Request para análise de trends."""
    domains: Optional[List[ScientificDomain]] = Field(
        default=None,
        description="Filter by domains (null = all domains)"
    )
    time_window_days: int = Field(
        default=90,
        ge=7,
        le=365,
        description="Analysis time window in days"
    )
    min_confidence: float = Field(
        default=0.5,
        ge=0.0,
        le=1.0,
        description="Minimum confidence score"
    )
    include_predictions: bool = Field(
        default=True,
        description="Include trend predictions"
    )
    include_clusters: bool = Field(
        default=True,
        description="Include trend clustering"
    )


class TrendStatsResponse(BaseModel):
    """Estatísticas gerais de trends."""
    total_trends: int
    trends_by_domain: Dict[str, int]
    avg_growth_rate: float
    avg_confidence: float
    top_growing_trends: List[str] = Field(default_factory=list)
    emerging_concepts: List[str] = Field(default_factory=list)
    time_window_days: int
    analysis_date: datetime = Field(default_factory=datetime.now)


class TrendComparisonRequest(BaseModel):
    """Request para comparação de trends."""
    trend_ids: List[str] = Field(..., min_length=2, max_length=5)
    metrics: List[str] = Field(
        default=["growth_rate", "confidence", "paper_count"],
        description="Metrics to compare"
    )


class TrendComparisonResponse(BaseModel):
    """Response com comparação de trends."""
    trends: List[EmergingTrend]
    comparison_matrix: Dict[str, Dict[str, Any]] = Field(
        description="trend_id -> {metric -> value}"
    )
    winner: Optional[str] = Field(
        default=None,
        description="Trend ID with highest overall score"
    )
    insights: List[str] = Field(default_factory=list)
