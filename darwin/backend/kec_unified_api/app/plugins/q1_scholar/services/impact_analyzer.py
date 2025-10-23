"""
Q1 Scholar Plugin - Impact Analysis Service
Service for analyzing research impact and bibliometric metrics
"""

import asyncio
import aiohttp
import json
from typing import List, Dict, Any, Optional, Union
from datetime import datetime, timedelta
import logging
import statistics

from ..models.scholar_models import (
    ImpactAnalysisRequest, ImpactAnalysisResponse, Publication, Author, Journal,
    ImpactMetric, TrendAnalysis, PublicationType
)

logger = logging.getLogger(__name__)

class ImpactAnalyzer:
    """Service for analyzing research impact and bibliometric metrics"""
    
    def __init__(self):
        self.crossref_base_url = "https://api.crossref.org"
        self.altmetric_base_url = "https://api.altmetric.com/v1"
        self.dimensions_base_url = "https://app.dimensions.ai/api"
        
        # API keys (should be in environment variables)
        self.altmetric_api_key = "your_altmetric_api_key"  # Replace with actual API key
        self.dimensions_api_key = "your_dimensions_api_key"  # Replace with actual API key
        
        # Rate limiting
        self.rate_limits = {
            "crossref": {"requests_per_second": 50, "requests_per_day": 1000000},
            "altmetric": {"requests_per_second": 1, "requests_per_day": 1000},
            "dimensions": {"requests_per_second": 10, "requests_per_day": 10000}
        }
        
        self.last_request_times = {
            "crossref": datetime.min,
            "altmetric": datetime.min,
            "dimensions": datetime.min
        }

    async def _rate_limit(self, service: str):
        """Implement rate limiting for API requests"""
        now = datetime.now()
        last_request = self.last_request_times[service]
        min_interval = 1.0 / self.rate_limits[service]["requests_per_second"]
        
        time_since_last = (now - last_request).total_seconds()
        if time_since_last < min_interval:
            await asyncio.sleep(min_interval - time_since_last)
        
        self.last_request_times[service] = datetime.now()

    async def _get_crossref_metrics(self, doi: str) -> Dict[str, Any]:
        """Get metrics from Crossref"""
        try:
            await self._rate_limit("crossref")
            
            async with aiohttp.ClientSession() as session:
                async with session.get(f"{self.crossref_base_url}/works/{doi}") as response:
                    if response.status == 200:
                        data = await response.json()
                        work = data.get("message", {})
                        
                        return {
                            "citation_count": work.get("is-referenced-by-count", 0),
                            "reference_count": work.get("reference-count", 0),
                            "published_date": work.get("published-print", {}).get("date-parts", [[]])[0],
                            "type": work.get("type", ""),
                            "subject": work.get("subject", []),
                            "funder": work.get("funder", []),
                            "license": work.get("license", [])
                        }
                    else:
                        logger.error(f"Crossref API error: {response.status}")
                        return {}
                        
        except Exception as e:
            logger.error(f"Error getting Crossref metrics: {e}")
            return {}

    async def _get_altmetric_metrics(self, doi: str) -> Dict[str, Any]:
        """Get Altmetric metrics"""
        try:
            await self._rate_limit("altmetric")
            
            headers = {"X-API-Key": self.altmetric_api_key}
            
            async with aiohttp.ClientSession() as session:
                async with session.get(f"{self.altmetric_base_url}/doi/{doi}", headers=headers) as response:
                    if response.status == 200:
                        data = await response.json()
                        
                        return {
                            "altmetric_score": data.get("score", 0),
                            "total_mentions": data.get("total", 0),
                            "twitter_mentions": data.get("twitter", 0),
                            "facebook_mentions": data.get("facebook", 0),
                            "news_mentions": data.get("news", 0),
                            "blog_mentions": data.get("blog", 0),
                            "policy_mentions": data.get("policy", 0),
                            "wikipedia_mentions": data.get("wikipedia", 0),
                            "reddit_mentions": data.get("reddit", 0),
                            "peer_review_mentions": data.get("peer_review", 0),
                            "mendeley_readers": data.get("mendeley", 0),
                            "citeulike_readers": data.get("citeulike", 0),
                            "connotea_readers": data.get("connotea", 0),
                            "last_updated": data.get("last_updated", "")
                        }
                    else:
                        logger.error(f"Altmetric API error: {response.status}")
                        return {}
                        
        except Exception as e:
            logger.error(f"Error getting Altmetric metrics: {e}")
            return {}

    async def _get_dimensions_metrics(self, doi: str) -> Dict[str, Any]:
        """Get Dimensions metrics"""
        try:
            await self._rate_limit("dimensions")
            
            headers = {"Authorization": f"JWT {self.dimensions_api_key}"}
            
            # Search for the publication
            search_params = {
                "q": f"doi:{doi}",
                "limit": 1
            }
            
            async with aiohttp.ClientSession() as session:
                async with session.get(f"{self.dimensions_base_url}/publications", 
                                     params=search_params, headers=headers) as response:
                    if response.status == 200:
                        data = await response.json()
                        publications = data.get("publications", [])
                        
                        if publications:
                            pub = publications[0]
                            return {
                                "dimensions_citations": pub.get("times_cited", 0),
                                "dimensions_altmetric": pub.get("altmetric", {}).get("score", 0),
                                "field_citation_ratio": pub.get("field_citation_ratio", 0),
                                "relative_citation_ratio": pub.get("relative_citation_ratio", 0),
                                "open_access": pub.get("open_access", False),
                                "funding": pub.get("funding", []),
                                "research_areas": pub.get("research_areas", []),
                                "concepts": pub.get("concepts", [])
                            }
                        else:
                            return {}
                    else:
                        logger.error(f"Dimensions API error: {response.status}")
                        return {}
                        
        except Exception as e:
            logger.error(f"Error getting Dimensions metrics: {e}")
            return {}

    def _calculate_h_index(self, publications: List[Publication]) -> int:
        """Calculate h-index for a set of publications"""
        if not publications:
            return 0
        
        # Sort publications by citation count in descending order
        sorted_pubs = sorted(publications, key=lambda x: x.citation_count, reverse=True)
        
        h_index = 0
        for i, pub in enumerate(sorted_pubs):
            if pub.citation_count >= i + 1:
                h_index = i + 1
            else:
                break
        
        return h_index

    def _calculate_i10_index(self, publications: List[Publication]) -> int:
        """Calculate i10-index (number of publications with 10+ citations)"""
        return sum(1 for pub in publications if pub.citation_count >= 10)

    def _calculate_g_index(self, publications: List[Publication]) -> int:
        """Calculate g-index"""
        if not publications:
            return 0
        
        sorted_pubs = sorted(publications, key=lambda x: x.citation_count, reverse=True)
        
        g_index = 0
        cumulative_citations = 0
        
        for i, pub in enumerate(sorted_pubs):
            cumulative_citations += pub.citation_count
            if cumulative_citations >= (i + 1) ** 2:
                g_index = i + 1
            else:
                break
        
        return g_index

    def _calculate_m_index(self, publications: List[Publication], years_active: int) -> float:
        """Calculate m-index (h-index divided by years active)"""
        h_index = self._calculate_h_index(publications)
        return h_index / years_active if years_active > 0 else 0

    def _analyze_trends(self, publications: List[Publication], time_period: Optional[tuple] = None) -> TrendAnalysis:
        """Analyze publication trends"""
        if not publications:
            return TrendAnalysis(
                topic="Unknown",
                time_period="N/A",
                publication_count=0,
                citation_count=0,
                growth_rate=0.0,
                trending_keywords=[],
                emerging_authors=[],
                top_journals=[]
            )
        
        # Filter by time period if specified
        if time_period:
            start_year, end_year = time_period
            filtered_pubs = [
                pub for pub in publications 
                if pub.publication_date and start_year <= pub.publication_date.year <= end_year
            ]
        else:
            filtered_pubs = publications
        
        # Calculate basic metrics
        total_publications = len(filtered_pubs)
        total_citations = sum(pub.citation_count for pub in filtered_pubs)
        
        # Calculate growth rate
        if len(filtered_pubs) > 1:
            years = [pub.publication_date.year for pub in filtered_pubs if pub.publication_date]
            if years:
                year_span = max(years) - min(years)
                if year_span > 0:
                    growth_rate = (total_publications / year_span) * 100
                else:
                    growth_rate = 0.0
            else:
                growth_rate = 0.0
        else:
            growth_rate = 0.0
        
        # Extract trending keywords
        all_keywords = []
        for pub in filtered_pubs:
            all_keywords.extend(pub.keywords)
        
        # Count keyword frequency
        keyword_counts = {}
        for keyword in all_keywords:
            keyword_counts[keyword] = keyword_counts.get(keyword, 0) + 1
        
        # Get top keywords
        trending_keywords = sorted(keyword_counts.items(), key=lambda x: x[1], reverse=True)[:10]
        trending_keywords = [kw[0] for kw in trending_keywords]
        
        # Extract emerging authors
        author_counts = {}
        for pub in filtered_pubs:
            for author in pub.authors:
                author_counts[author.name] = author_counts.get(author.name, 0) + 1
        
        # Get top authors
        top_authors = sorted(author_counts.items(), key=lambda x: x[1], reverse=True)[:10]
        emerging_authors = [Author(name=name) for name, count in top_authors]
        
        # Extract top journals
        journal_counts = {}
        for pub in filtered_pubs:
            if pub.journal:
                journal_counts[pub.journal.name] = journal_counts.get(pub.journal.name, 0) + 1
        
        # Get top journals
        top_journals = sorted(journal_counts.items(), key=lambda x: x[1], reverse=True)[:10]
        top_journals = [Journal(name=name) for name, count in top_journals]
        
        return TrendAnalysis(
            topic="Research Analysis",
            time_period=f"{min(years) if years else 'N/A'}-{max(years) if years else 'N/A'}",
            publication_count=total_publications,
            citation_count=total_citations,
            growth_rate=growth_rate,
            trending_keywords=trending_keywords,
            emerging_authors=emerging_authors,
            top_journals=top_journals
        )

    def _compare_with_reference(self, publications: List[Publication], reference_publications: List[Publication]) -> Dict[str, Any]:
        """Compare publications with a reference group"""
        if not reference_publications:
            return {}
        
        # Calculate metrics for both groups
        target_metrics = self._calculate_basic_metrics(publications)
        reference_metrics = self._calculate_basic_metrics(reference_publications)
        
        # Calculate comparison ratios
        comparison = {
            "target_metrics": target_metrics,
            "reference_metrics": reference_metrics,
            "ratios": {
                "citation_ratio": target_metrics["avg_citations"] / reference_metrics["avg_citations"] if reference_metrics["avg_citations"] > 0 else 0,
                "publication_ratio": len(publications) / len(reference_publications) if reference_publications else 0,
                "h_index_ratio": target_metrics["h_index"] / reference_metrics["h_index"] if reference_metrics["h_index"] > 0 else 0
            },
            "percentiles": {
                "citation_percentile": self._calculate_percentile(publications, reference_publications, "citation_count"),
                "publication_percentile": self._calculate_percentile(publications, reference_publications, "publication_count")
            }
        }
        
        return comparison

    def _calculate_basic_metrics(self, publications: List[Publication]) -> Dict[str, Union[int, float]]:
        """Calculate basic bibliometric metrics"""
        if not publications:
            return {
                "total_publications": 0,
                "total_citations": 0,
                "avg_citations": 0.0,
                "median_citations": 0.0,
                "h_index": 0,
                "i10_index": 0,
                "g_index": 0,
                "max_citations": 0,
                "min_citations": 0
            }
        
        citation_counts = [pub.citation_count for pub in publications]
        
        return {
            "total_publications": len(publications),
            "total_citations": sum(citation_counts),
            "avg_citations": statistics.mean(citation_counts),
            "median_citations": statistics.median(citation_counts),
            "h_index": self._calculate_h_index(publications),
            "i10_index": self._calculate_i10_index(publications),
            "g_index": self._calculate_g_index(publications),
            "max_citations": max(citation_counts),
            "min_citations": min(citation_counts)
        }

    def _calculate_percentile(self, target_pubs: List[Publication], reference_pubs: List[Publication], metric: str) -> float:
        """Calculate percentile ranking"""
        if not target_pubs or not reference_pubs:
            return 0.0
        
        # Get target value
        if metric == "citation_count":
            target_value = sum(pub.citation_count for pub in target_pubs)
        elif metric == "publication_count":
            target_value = len(target_pubs)
        else:
            return 0.0
        
        # Get reference values
        if metric == "citation_count":
            reference_values = [sum(pub.citation_count for pub in reference_pubs)]
        elif metric == "publication_count":
            reference_values = [len(reference_pubs)]
        else:
            return 0.0
        
        # Calculate percentile
        if reference_values:
            return (sum(1 for val in reference_values if val <= target_value) / len(reference_values)) * 100
        return 0.0

    async def analyze_impact(self, request: ImpactAnalysisRequest) -> ImpactAnalysisResponse:
        """Analyze research impact and bibliometric metrics"""
        start_time = datetime.now()
        
        # Calculate basic metrics
        overall_metrics = self._calculate_basic_metrics(request.publications)
        
        # Calculate individual publication metrics
        publication_metrics = []
        
        for pub in request.publications:
            pub_metrics = {
                "title": pub.title,
                "doi": pub.doi,
                "citation_count": pub.citation_count,
                "publication_date": pub.publication_date.isoformat() if pub.publication_date else None,
                "journal": pub.journal.name if pub.journal else None,
                "authors": [author.name for author in pub.authors],
                "publication_type": pub.publication_type.value,
                "open_access": pub.open_access
            }
            
            # Get additional metrics from external APIs if DOI is available
            if pub.doi and request.metrics:
                if ImpactMetric.CITATIONS in request.metrics:
                    crossref_metrics = await self._get_crossref_metrics(pub.doi)
                    pub_metrics.update(crossref_metrics)
                
                if ImpactMetric.IMPACT_FACTOR in request.metrics:
                    altmetric_metrics = await self._get_altmetric_metrics(pub.doi)
                    pub_metrics.update(altmetric_metrics)
                
                if ImpactMetric.SJR in request.metrics:
                    dimensions_metrics = await self._get_dimensions_metrics(pub.doi)
                    pub_metrics.update(dimensions_metrics)
            
            publication_metrics.append(pub_metrics)
        
        # Analyze trends if requested
        trends = None
        if request.include_trends:
            trends = self._analyze_trends(request.publications, request.time_period)
        
        # Compare with reference group if provided
        comparison = None
        if request.comparison_group:
            comparison = self._compare_with_reference(request.publications, request.comparison_group)
        
        # Calculate analysis metadata
        analysis_metadata = {
            "analysis_date": datetime.now().isoformat(),
            "publications_analyzed": len(request.publications),
            "metrics_calculated": [metric.value for metric in request.metrics],
            "time_period": request.time_period,
            "comparison_group_size": len(request.comparison_group) if request.comparison_group else 0,
            "analysis_duration": (datetime.now() - start_time).total_seconds()
        }
        
        return ImpactAnalysisResponse(
            overall_metrics=overall_metrics,
            publication_metrics=publication_metrics,
            trends=trends,
            comparison=comparison,
            analysis_metadata=analysis_metadata
        )
