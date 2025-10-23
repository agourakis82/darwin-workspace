"""
DARWIN Emerging Trends Visualization Service
Processamento e formatação de dados para visualização de tendências
"""

import logging
from datetime import datetime, timedelta, timezone
from typing import List, Dict, Optional, Any
from collections import defaultdict
import statistics

from ..models.discovery_models import EmergingTrend, ScientificDomain, PaperMetadata
from ..models.trends_models import (
    TrendTimeSeries, TrendCluster, TrendPrediction,
    TrendVisualizationData, TrendStatsResponse
)

logger = logging.getLogger(__name__)


class TrendsVisualizationService:
    """Serviço para processar e formatar dados de trends para visualização."""

    def __init__(self):
        logger.info("📊 TrendsVisualizationService initialized")

    def create_time_series(
        self,
        trends: List[EmergingTrend],
        papers: List[PaperMetadata],
        time_window_days: int = 90
    ) -> List[TrendTimeSeries]:
        """
        Cria séries temporais para trends.
        Agrupa papers por data e trend.
        """
        time_series_data = []

        for trend in trends:
            # Filter papers related to this trend
            trend_papers = [
                p for p in papers
                if p.doc_id in trend.supporting_papers
            ]

            if not trend_papers:
                continue

            # Group papers by date (daily buckets)
            date_buckets = defaultdict(list)
            for paper in trend_papers:
                if paper.publication_date:
                    # Normalize to date (remove time)
                    pub_date = paper.publication_date.date()
                    date_buckets[pub_date].append(paper)

            # Create time series data points
            data_points = []
            for date, papers_on_date in sorted(date_buckets.items()):
                data_points.append({
                    "date": date.isoformat(),
                    "count": len(papers_on_date),
                    "papers": [p.doc_id for p in papers_on_date],
                    "cumulative": sum(dp["count"] for dp in data_points) + len(papers_on_date)
                })

            time_series = TrendTimeSeries(
                trend_id=trend.trend_id,
                trend_name=trend.trend_name,
                domain=trend.domain.value,
                data_points=data_points,
                growth_rate=trend.growth_rate or 0.0,
                confidence_score=trend.confidence_score
            )
            time_series_data.append(time_series)

        return time_series_data

    def cluster_trends(
        self,
        trends: List[EmergingTrend],
        similarity_threshold: float = 0.5
    ) -> List[TrendCluster]:
        """
        Agrupa trends similares em clusters.
        Usa keywords e domínios para similaridade.
        """
        if not trends:
            return []

        clusters = []

        # Simple keyword-based clustering
        keyword_groups = defaultdict(list)

        for trend in trends:
            # Use first keyword as primary group
            if trend.related_keywords:
                primary_keyword = trend.related_keywords[0]
                keyword_groups[primary_keyword].append(trend)

        # Create clusters
        for cluster_idx, (primary_keyword, cluster_trends) in enumerate(keyword_groups.items()):
            if len(cluster_trends) < 2:
                # Skip single-trend clusters
                continue

            # Aggregate cluster data
            all_keywords = set()
            all_domains = set()
            total_papers = 0

            for trend in cluster_trends:
                all_keywords.update(trend.related_keywords)
                all_domains.add(trend.domain.value)
                total_papers += len(trend.supporting_papers)

            avg_confidence = statistics.mean([t.confidence_score for t in cluster_trends])

            cluster = TrendCluster(
                cluster_id=f"cluster_{cluster_idx}_{primary_keyword}",
                cluster_name=primary_keyword.title(),
                trends=[t.trend_id for t in cluster_trends],
                common_keywords=list(all_keywords)[:10],  # Top 10
                domains=list(all_domains),
                paper_count=total_papers,
                avg_confidence=avg_confidence
            )
            clusters.append(cluster)

        # Sort by paper count descending
        clusters.sort(key=lambda c: c.paper_count, reverse=True)

        return clusters

    def predict_trend_growth(
        self,
        trend: EmergingTrend,
        papers: List[PaperMetadata],
        prediction_days: int = 30
    ) -> TrendPrediction:
        """
        Prevê crescimento futuro do trend.
        Usa regressão simples baseada em growth_rate.
        """
        current_growth = trend.growth_rate or 0.0

        # Simple linear projection
        predicted_growth = current_growth * 1.1  # 10% increase assumption

        # Predict paper count
        current_paper_count = len(trend.supporting_papers)
        predicted_papers = int(current_paper_count * (1 + predicted_growth * prediction_days))

        # Calculate prediction confidence (decreases with time horizon)
        base_confidence = trend.confidence_score
        time_decay = max(0.3, 1.0 - (prediction_days / 365.0))
        prediction_confidence = base_confidence * time_decay

        # Identify risk factors and opportunities
        risk_factors = []
        opportunities = []

        if current_growth < 0.05:
            risk_factors.append("Low current growth rate")
        if current_paper_count < 5:
            risk_factors.append("Small sample size")

        if current_growth > 0.1:
            opportunities.append("High momentum")
        if current_paper_count > 10:
            opportunities.append("Strong evidence base")

        prediction = TrendPrediction(
            trend_id=trend.trend_id,
            trend_name=trend.trend_name,
            current_growth_rate=current_growth,
            predicted_growth_rate=predicted_growth,
            prediction_confidence=prediction_confidence,
            time_horizon_days=prediction_days,
            predicted_paper_count=predicted_papers,
            risk_factors=risk_factors,
            opportunities=opportunities
        )

        return prediction

    def create_visualization_data(
        self,
        trends: List[EmergingTrend],
        papers: List[PaperMetadata],
        time_window_days: int = 90,
        include_predictions: bool = True,
        include_clusters: bool = True
    ) -> TrendVisualizationData:
        """
        Cria dados completos para visualização.
        """
        viz_data = TrendVisualizationData(trends=trends)

        # Time series
        viz_data.time_series = self.create_time_series(trends, papers, time_window_days)

        # Clusters
        if include_clusters:
            viz_data.clusters = self.cluster_trends(trends)

        # Predictions
        if include_predictions:
            viz_data.predictions = [
                self.predict_trend_growth(trend, papers)
                for trend in trends[:10]  # Limit to top 10
            ]

        # Metadata
        viz_data.metadata = {
            "total_trends": len(trends),
            "total_papers": len(papers),
            "time_window_days": time_window_days,
            "analysis_timestamp": datetime.now(timezone.utc).isoformat(),
            "domains_analyzed": list(set(t.domain.value for t in trends))
        }

        return viz_data

    def get_trend_stats(
        self,
        trends: List[EmergingTrend],
        time_window_days: int = 90
    ) -> TrendStatsResponse:
        """
        Calcula estatísticas gerais sobre trends.
        """
        if not trends:
            return TrendStatsResponse(
                total_trends=0,
                trends_by_domain={},
                avg_growth_rate=0.0,
                avg_confidence=0.0,
                time_window_days=time_window_days
            )

        # Count by domain
        domain_counts = defaultdict(int)
        for trend in trends:
            domain_counts[trend.domain.value] += 1

        # Calculate averages
        avg_growth = statistics.mean([
            t.growth_rate for t in trends if t.growth_rate is not None
        ]) if any(t.growth_rate for t in trends) else 0.0

        avg_conf = statistics.mean([t.confidence_score for t in trends])

        # Top growing trends
        sorted_by_growth = sorted(
            [t for t in trends if t.growth_rate],
            key=lambda t: t.growth_rate,
            reverse=True
        )
        top_growing = [t.trend_name for t in sorted_by_growth[:5]]

        # Emerging concepts (all unique trend names)
        emerging_concepts = list(set(t.trend_name for t in trends))

        stats = TrendStatsResponse(
            total_trends=len(trends),
            trends_by_domain=dict(domain_counts),
            avg_growth_rate=avg_growth,
            avg_confidence=avg_conf,
            top_growing_trends=top_growing,
            emerging_concepts=emerging_concepts[:20],  # Top 20
            time_window_days=time_window_days
        )

        return stats

    def compare_trends(
        self,
        trends: List[EmergingTrend],
        metrics: List[str]
    ) -> Dict[str, Any]:
        """
        Compara múltiplos trends em métricas específicas.
        """
        comparison_matrix = {}

        for trend in trends:
            trend_metrics = {}

            for metric in metrics:
                if metric == "growth_rate":
                    trend_metrics[metric] = trend.growth_rate or 0.0
                elif metric == "confidence":
                    trend_metrics[metric] = trend.confidence_score
                elif metric == "paper_count":
                    trend_metrics[metric] = len(trend.supporting_papers)
                elif metric == "keywords":
                    trend_metrics[metric] = len(trend.related_keywords)

            comparison_matrix[trend.trend_id] = trend_metrics

        # Determine winner (highest average normalized score)
        winner = None
        max_score = 0.0

        for trend_id, metrics_dict in comparison_matrix.items():
            # Simple average (could be weighted)
            numeric_values = [
                v for v in metrics_dict.values() if isinstance(v, (int, float))
            ]
            if numeric_values:
                avg_score = statistics.mean(numeric_values)
                if avg_score > max_score:
                    max_score = avg_score
                    winner = trend_id

        # Generate insights
        insights = []

        if trends:
            highest_growth = max(trends, key=lambda t: t.growth_rate or 0.0)
            insights.append(
                f"'{highest_growth.trend_name}' has the highest growth rate "
                f"({highest_growth.growth_rate:.4f})"
            )

            highest_conf = max(trends, key=lambda t: t.confidence_score)
            insights.append(
                f"'{highest_conf.trend_name}' has the highest confidence "
                f"({highest_conf.confidence_score:.2f})"
            )

        return {
            "comparison_matrix": comparison_matrix,
            "winner": winner,
            "insights": insights
        }


# Global singleton
_trends_viz_service: Optional[TrendsVisualizationService] = None


def get_trends_viz_service() -> TrendsVisualizationService:
    """Retorna instância singleton do TrendsVisualizationService."""
    global _trends_viz_service
    if _trends_viz_service is None:
        _trends_viz_service = TrendsVisualizationService()
    return _trends_viz_service
