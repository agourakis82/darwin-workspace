"""
DARWIN Emerging Trends Visualization - API Router
Endpoints para análise e visualização de tendências emergentes
"""

import logging
from typing import List, Optional
from datetime import datetime, timedelta, timezone
from fastapi import APIRouter, HTTPException, Query, Depends

from ..models.trends_models import (
    TrendVisualizationData, TrendAnalysisRequest,
    TrendStatsResponse, TrendComparisonRequest, TrendComparisonResponse
)
from ..models.discovery_models import EmergingTrend, ScientificDomain
from ..services.trends_visualization import get_trends_viz_service, TrendsVisualizationService
from ..services.discovery_engine import get_discovery_engine, DiscoveryEngine

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/trends", tags=["Emerging Trends"])


@router.post("/analyze", response_model=TrendVisualizationData, summary="Analyze Emerging Trends")
async def analyze_trends(
    request: TrendAnalysisRequest,
    viz_service: TrendsVisualizationService = Depends(get_trends_viz_service),
    discovery: DiscoveryEngine = Depends(get_discovery_engine)
):
    """
    Analisa trends emergentes e retorna dados formatados para visualização.

    **Inclui:**
    - Lista de trends detectados
    - Séries temporais (crescimento ao longo do tempo)
    - Clusters de trends relacionados
    - Previsões de crescimento futuro

    **Exemplo:**
    ```json
    {
      "domains": ["biomaterials", "neuroscience"],
      "time_window_days": 90,
      "min_confidence": 0.6,
      "include_predictions": true,
      "include_clusters": true
    }
    ```
    """
    try:
        # Get all papers from discovery engine cache
        all_papers = list(discovery.paper_cache.values())

        if not all_papers:
            raise HTTPException(
                status_code=404,
                detail="No papers available. Run discovery first."
            )

        # Filter by time window
        cutoff_date = datetime.now(timezone.utc) - timedelta(days=request.time_window_days)
        recent_papers = [
            p for p in all_papers
            if p.publication_date and p.publication_date >= cutoff_date
        ]

        # Filter by domains if specified
        if request.domains:
            recent_papers = [
                p for p in recent_papers
                if p.domain in request.domains
            ]

        logger.info(f"Analyzing trends from {len(recent_papers)} recent papers...")

        # Detect trends using novelty detector
        trends = discovery.novelty_detector.detect_emerging_trends(
            recent_papers,
            time_window_days=request.time_window_days
        )

        if not trends:
            logger.warning("No trends detected")
            return TrendVisualizationData(
                trends=[],
                metadata={
                    "message": "No emerging trends detected in current dataset",
                    "papers_analyzed": len(recent_papers),
                    "time_window_days": request.time_window_days
                }
            )

        # Filter by confidence
        trends = [t for t in trends if t.confidence_score >= request.min_confidence]

        # Create visualization data
        viz_data = viz_service.create_visualization_data(
            trends=trends,
            papers=recent_papers,
            time_window_days=request.time_window_days,
            include_predictions=request.include_predictions,
            include_clusters=request.include_clusters
        )

        logger.info(f"✅ Detected {len(trends)} emerging trends")
        return viz_data

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Trend analysis failed: {e}")
        raise HTTPException(status_code=500, detail=f"Analysis failed: {str(e)}")


@router.get("/stats", response_model=TrendStatsResponse, summary="Get Trend Statistics")
async def get_trend_statistics(
    time_window_days: int = Query(default=90, ge=7, le=365),
    domains: Optional[List[ScientificDomain]] = Query(default=None),
    viz_service: TrendsVisualizationService = Depends(get_trends_viz_service),
    discovery: DiscoveryEngine = Depends(get_discovery_engine)
):
    """
    Retorna estatísticas gerais sobre trends emergentes.

    **Inclui:**
    - Total de trends detectados
    - Distribuição por domínio científico
    - Taxa de crescimento média
    - Top trends em crescimento
    - Conceitos emergentes
    """
    try:
        # Get recent papers
        all_papers = list(discovery.paper_cache.values())
        cutoff_date = datetime.now(timezone.utc) - timedelta(days=time_window_days)
        recent_papers = [
            p for p in all_papers
            if p.publication_date and p.publication_date >= cutoff_date
        ]

        # Filter by domains
        if domains:
            recent_papers = [p for p in recent_papers if p.domain in domains]

        # Detect trends
        trends = discovery.novelty_detector.detect_emerging_trends(
            recent_papers,
            time_window_days=time_window_days
        )

        # Calculate stats
        stats = viz_service.get_trend_stats(trends, time_window_days)

        logger.info(f"📊 Generated stats for {len(trends)} trends")
        return stats

    except Exception as e:
        logger.error(f"Failed to get trend stats: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/compare", response_model=TrendComparisonResponse, summary="Compare Trends")
async def compare_trends(
    request: TrendComparisonRequest,
    viz_service: TrendsVisualizationService = Depends(get_trends_viz_service),
    discovery: DiscoveryEngine = Depends(get_discovery_engine)
):
    """
    Compara múltiplos trends em métricas específicas.

    **Exemplo:**
    ```json
    {
      "trend_ids": ["trend_1", "trend_2", "trend_3"],
      "metrics": ["growth_rate", "confidence", "paper_count"]
    }
    ```

    **Retorna:**
    - Matriz de comparação
    - Trend vencedor (melhor performance geral)
    - Insights sobre comparação
    """
    try:
        # Get all papers
        all_papers = list(discovery.paper_cache.values())

        # Detect trends
        trends = discovery.novelty_detector.detect_emerging_trends(all_papers)

        # Filter requested trends
        selected_trends = [t for t in trends if t.trend_id in request.trend_ids]

        if len(selected_trends) < 2:
            raise HTTPException(
                status_code=404,
                detail=f"Could not find enough trends. Found: {len(selected_trends)}"
            )

        # Compare
        comparison = viz_service.compare_trends(selected_trends, request.metrics)

        response = TrendComparisonResponse(
            trends=selected_trends,
            comparison_matrix=comparison["comparison_matrix"],
            winner=comparison["winner"],
            insights=comparison["insights"]
        )

        logger.info(f"📊 Compared {len(selected_trends)} trends")
        return response

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Trend comparison failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/list", response_model=List[EmergingTrend], summary="List All Trends")
async def list_trends(
    time_window_days: int = Query(default=90, ge=7, le=365),
    domain: Optional[ScientificDomain] = Query(default=None),
    min_confidence: float = Query(default=0.5, ge=0.0, le=1.0),
    limit: int = Query(default=20, ge=1, le=100),
    discovery: DiscoveryEngine = Depends(get_discovery_engine)
):
    """
    Lista todos os trends emergentes detectados.

    **Parâmetros:**
    - `time_window_days`: Janela temporal de análise
    - `domain`: Filtrar por domínio específico
    - `min_confidence`: Score mínimo de confiança
    - `limit`: Máximo de trends a retornar
    """
    try:
        # Get recent papers
        all_papers = list(discovery.paper_cache.values())
        cutoff_date = datetime.now(timezone.utc) - timedelta(days=time_window_days)
        recent_papers = [
            p for p in all_papers
            if p.publication_date and p.publication_date >= cutoff_date
        ]

        # Filter by domain
        if domain:
            recent_papers = [p for p in recent_papers if p.domain == domain]

        # Detect trends
        trends = discovery.novelty_detector.detect_emerging_trends(
            recent_papers,
            time_window_days=time_window_days
        )

        # Filter by confidence
        trends = [t for t in trends if t.confidence_score >= min_confidence]

        # Limit
        trends = trends[:limit]

        logger.info(f"📋 Returning {len(trends)} trends")
        return trends

    except Exception as e:
        logger.error(f"Failed to list trends: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/timeline/{trend_id}", summary="Get Trend Timeline")
async def get_trend_timeline(
    trend_id: str,
    viz_service: TrendsVisualizationService = Depends(get_trends_viz_service),
    discovery: DiscoveryEngine = Depends(get_discovery_engine)
):
    """
    Retorna linha do tempo detalhada para um trend específico.

    Mostra evolução temporal do trend com papers associados.
    """
    try:
        # Get all papers
        all_papers = list(discovery.paper_cache.values())

        # Detect trends
        trends = discovery.novelty_detector.detect_emerging_trends(all_papers)

        # Find specific trend
        trend = next((t for t in trends if t.trend_id == trend_id), None)

        if not trend:
            raise HTTPException(status_code=404, detail="Trend not found")

        # Create time series for this trend
        time_series = viz_service.create_time_series([trend], all_papers)

        if not time_series:
            raise HTTPException(
                status_code=404,
                detail="No timeline data available for this trend"
            )

        return {
            "trend": trend,
            "timeline": time_series[0],
            "total_data_points": len(time_series[0].data_points)
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get trend timeline: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/emerging", summary="Get Emerging Trends (Frontend Compatible)")
async def get_emerging_trends(
    domain: Optional[str] = Query(None),
    time_range: str = Query("30d"),
    momentum: Optional[str] = Query(None),
    viz_service: TrendsVisualizationService = Depends(get_trends_viz_service),
    discovery: DiscoveryEngine = Depends(get_discovery_engine)
):
    """
    Endpoint compatível com frontend - retorna trends emergentes.

    **Query Params:**
    - `domain`: Filtrar por domínio (biomaterials, ai, medicine, etc)
    - `time_range`: "7d", "30d", "90d", "1y"
    - `momentum`: "rising", "stable", "declining"
    """
    try:
        # Parse time range
        time_map = {"7d": 7, "30d": 30, "90d": 90, "1y": 365}
        days = time_map.get(time_range, 30)

        # Get recent papers
        all_papers = list(discovery.paper_cache.values())
        cutoff_date = datetime.now(timezone.utc) - timedelta(days=days)
        recent_papers = [
            p for p in all_papers
            if p.publication_date and p.publication_date >= cutoff_date
        ]

        # Filter by domain if specified
        if domain and domain != "all":
            recent_papers = [p for p in recent_papers if p.domain == domain]

        # Detect trends
        trends = discovery.novelty_detector.detect_emerging_trends(
            recent_papers,
            time_window_days=days
        )

        # Filter by momentum if specified
        if momentum and momentum != "all":
            trends = [t for t in trends if getattr(t, 'momentum', 'rising') == momentum]

        # Create visualization data
        viz_data = viz_service.create_visualization_data(
            trends=trends,
            papers=recent_papers,
            time_window_days=days,
            include_predictions=True,
            include_clusters=True
        )

        logger.info(f"📈 Frontend: Returning {len(trends)} emerging trends")
        return viz_data

    except Exception as e:
        logger.error(f"Failed to get emerging trends: {e}")
        return {
            "trends": [],
            "time_series": [],
            "clusters": [],
            "metadata": {"error": str(e)}
        }


@router.get("/clusters", summary="Get Trend Clusters")
async def get_trend_clusters(
    viz_service: TrendsVisualizationService = Depends(get_trends_viz_service),
    discovery: DiscoveryEngine = Depends(get_discovery_engine)
):
    """
    Retorna clusters de trends relacionados.

    Agrupa trends similares usando técnicas de clustering.
    """
    try:
        # Get all papers
        all_papers = list(discovery.paper_cache.values())

        # Detect trends
        trends = discovery.novelty_detector.detect_emerging_trends(all_papers)

        if not trends:
            return {"clusters": []}

        # Generate clusters using viz service
        clusters = viz_service.generate_clusters(trends)

        logger.info(f"🔗 Generated {len(clusters)} trend clusters")
        return {"clusters": clusters}

    except Exception as e:
        logger.error(f"Failed to get clusters: {e}")
        return {"clusters": [], "error": str(e)}


@router.get("/timeseries", summary="Get Trend Time Series Data")
async def get_trend_timeseries(
    range: str = Query("30d"),
    viz_service: TrendsVisualizationService = Depends(get_trends_viz_service),
    discovery: DiscoveryEngine = Depends(get_discovery_engine)
):
    """
    Retorna dados de séries temporais para visualização.

    **Query Params:**
    - `range`: "7d", "30d", "90d", "1y"
    """
    try:
        # Parse time range
        time_map = {"7d": 7, "30d": 30, "90d": 90, "1y": 365}
        days = time_map.get(range, 30)

        # Get recent papers
        all_papers = list(discovery.paper_cache.values())
        cutoff_date = datetime.now(timezone.utc) - timedelta(days=days)
        recent_papers = [
            p for p in all_papers
            if p.publication_date and p.publication_date >= cutoff_date
        ]

        # Detect trends
        trends = discovery.novelty_detector.detect_emerging_trends(
            recent_papers,
            time_window_days=days
        )

        # Create time series
        time_series = viz_service.create_time_series(trends, recent_papers)

        logger.info(f"📊 Generated time series for {len(trends)} trends")
        return {"series": time_series, "total_trends": len(trends)}

    except Exception as e:
        logger.error(f"Failed to get time series: {e}")
        return {"series": [], "error": str(e)}


@router.get("/health", summary="Trends Service Health Check")
async def trends_health_check():
    """Health check para serviço de trends."""
    return {
        "status": "healthy",
        "service": "trends_visualization",
        "features": [
            "trend_analysis",
            "time_series",
            "clustering",
            "predictions",
            "statistics",
            "comparison",
            "emerging_trends",  # New
            "clusters",  # New
            "timeseries"  # New
        ],
        "timestamp": datetime.now()
    }
