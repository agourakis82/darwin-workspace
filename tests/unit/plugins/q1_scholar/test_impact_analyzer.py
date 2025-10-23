"""
Unit Tests for Impact Analyzer Service (Q1 Scholar)
Tests impact analysis, bibliometric metrics, and research impact assessment
"""

import pytest
import asyncio
from unittest.mock import Mock, patch, MagicMock, AsyncMock
from datetime import datetime, timedelta
from typing import Dict, List, Any
from darwin.backend.kec_unified_api.app.plugins.q1_scholar.services.impact_analyzer import (
    ImpactAnalyzer
)
from darwin.backend.kec_unified_api.app.plugins.q1_scholar.models.scholar_models import (
    ImpactAnalysisRequest, ImpactAnalysisResponse, Publication, Author, Journal,
    ImpactMetric, TrendAnalysis, PublicationType
)


class TestImpactAnalyzer:
    """Test suite for ImpactAnalyzer"""

    @pytest.fixture
    def service(self):
        """Fixture to provide impact analyzer instance"""
        return ImpactAnalyzer()

    @pytest.fixture
    def sample_publication(self):
        """Sample publication for testing"""
        author = Author(name="Test Author", affiliation="Test University", orcid="0000-0000-0000-0000")
        journal = Journal(name="Nature", issn="0028-0836", impact_factor=42.8, tier="top-tier")
        return Publication(
            title="Test Research Paper",
            doi="10.1038/test.12345",
            citation_count=50,
            publication_date=datetime(2023, 1, 15),
            authors=[author],
            journal=journal,
            publication_type=PublicationType.ARTICLE,
            open_access=True
        )

    @pytest.fixture
    def sample_request(self, sample_publication):
        """Sample impact analysis request"""
        return ImpactAnalysisRequest(
            publications=[sample_publication],
            metrics=[ImpactMetric.CITATIONS, ImpactMetric.IMPACT_FACTOR],
            include_trends=True,
            time_period=365,
            comparison_group=None
        )

    # =====================================================
    # Initialization Tests
    # =====================================================

    def test_service_initialization(self, service):
        """Test that service initializes correctly"""
        assert service is not None
        assert service.crossref_base_url is not None
        assert service.altmetric_base_url is not None
        assert service.dimensions_base_url is not None
        assert "crossref" in service.rate_limits
        assert "altmetric" in service.rate_limits
        assert "dimensions" in service.rate_limits

    def test_rate_limits_configured(self, service):
        """Test that rate limits are configured for all APIs"""
        assert "crossref" in service.rate_limits
        assert "altmetric" in service.rate_limits
        assert "dimensions" in service.rate_limits
        
        # Check specific rate limits
        assert service.rate_limits["crossref"]["requests_per_second"] == 50
        assert service.rate_limits["altmetric"]["requests_per_second"] == 1
        assert service.rate_limits["dimensions"]["requests_per_second"] == 10

    def test_last_request_times_initialized(self, service):
        """Test that last request times are initialized"""
        assert "crossref" in service.last_request_times
        assert "altmetric" in service.last_request_times
        assert "dimensions" in service.last_request_times
        
        # Should be initialized to datetime.min
        for service_name in service.last_request_times:
            assert isinstance(service.last_request_times[service_name], datetime)

    # =====================================================
    # Rate Limiting Tests
    # =====================================================

    @pytest.mark.asyncio
    async def test_rate_limit_crossref(self, service):
        """Test rate limiting for Crossref API"""
        start_time = datetime.now()
        await service._rate_limit("crossref")
        elapsed = (datetime.now() - start_time).total_seconds()
        
        # First call should be quick
        assert elapsed < 0.5

    @pytest.mark.asyncio
    async def test_rate_limit_altmetric(self, service):
        """Test rate limiting for Altmetric API"""
        start_time = datetime.now()
        await service._rate_limit("altmetric")
        elapsed = (datetime.now() - start_time).total_seconds()
        
        # First call should be quick
        assert elapsed < 0.5

    @pytest.mark.asyncio
    async def test_rate_limit_dimensions(self, service):
        """Test rate limiting for Dimensions API"""
        start_time = datetime.now()
        await service._rate_limit("dimensions")
        elapsed = (datetime.now() - start_time).total_seconds()
        
        # First call should be quick
        assert elapsed < 0.5

    # =====================================================
    # Crossref Metrics Tests
    # =====================================================

    @pytest.mark.asyncio
    async def test_get_crossref_metrics_success(self, service):
        """Test successful Crossref metrics retrieval"""
        mock_response_data = {
            "message": {
                "is-referenced-by-count": 45,
                "reference-count": 30,
                "published-print": {
                    "date-parts": [[2023, 1, 15]]
                },
                "type": "journal-article",
                "subject": ["Biotechnology"],
                "funder": [],
                "license": []
            }
        }
        
        with patch('aiohttp.ClientSession') as mock_session:
            mock_response = AsyncMock()
            mock_response.status = 200
            mock_response.json = AsyncMock(return_value=mock_response_data)
            
            mock_session.return_value.__aenter__.return_value.get.return_value.__aenter__.return_value = mock_response
            
            metrics = await service._get_crossref_metrics("10.1038/test.12345")
            
            assert metrics["citation_count"] == 45
            assert metrics["reference_count"] == 30
            assert metrics["type"] == "journal-article"
            assert "Biotechnology" in metrics["subject"]

    @pytest.mark.asyncio
    async def test_get_crossref_metrics_api_error(self, service):
        """Test Crossref API error handling"""
        with patch('aiohttp.ClientSession') as mock_session:
            mock_response = AsyncMock()
            mock_response.status = 404
            
            mock_session.return_value.__aenter__.return_value.get.return_value.__aenter__.return_value = mock_response
            
            metrics = await service._get_crossref_metrics("invalid_doi")
            
            # Should return empty dict on error
            assert metrics == {}

    @pytest.mark.asyncio
    async def test_get_crossref_metrics_exception(self, service):
        """Test Crossref metrics exception handling"""
        with patch('aiohttp.ClientSession', side_effect=Exception("Connection error")):
            metrics = await service._get_crossref_metrics("10.1038/test.12345")
            
            # Should return empty dict on exception
            assert metrics == {}

    # =====================================================
    # Altmetric Metrics Tests
    # =====================================================

    @pytest.mark.asyncio
    async def test_get_altmetric_metrics_success(self, service):
        """Test successful Altmetric metrics retrieval"""
        mock_response_data = {
            "score": 25,
            "total": 150,
            "context": {
                "all": {
                    "count": 150,
                    "mean_score": 20
                }
            },
            "history": {
                "1y": 1.2
            }
        }
        
        with patch('aiohttp.ClientSession') as mock_session:
            mock_response = AsyncMock()
            mock_response.status = 200
            mock_response.json = AsyncMock(return_value=mock_response_data)
            
            mock_session.return_value.__aenter__.return_value.get.return_value.__aenter__.return_value = mock_response
            
            metrics = await service._get_altmetric_metrics("10.1038/test.12345")
            
            assert metrics["altmetric_score"] == 25
            assert metrics["total_mentions"] == 150

    @pytest.mark.asyncio
    async def test_get_altmetric_metrics_api_error(self, service):
        """Test Altmetric API error handling"""
        with patch('aiohttp.ClientSession') as mock_session:
            mock_response = AsyncMock()
            mock_response.status = 401  # Unauthorized
            
            mock_session.return_value.__aenter__.return_value.get.return_value.__aenter__.return_value = mock_response
            
            metrics = await service._get_altmetric_metrics("invalid_doi")
            
            # Should return empty dict on error
            assert metrics == {}

    # =====================================================
    # Dimensions Metrics Tests
    # =====================================================

    @pytest.mark.asyncio
    async def test_get_dimensions_metrics_success(self, service):
        """Test successful Dimensions metrics retrieval"""
        mock_response_data = {
            "metrics": {
                "times_cited": 60,
                "citation_count_last_3_years": 45
            },
            "doi": "10.1038/test.12345"
        }
        
        with patch('aiohttp.ClientSession') as mock_session:
            mock_response = AsyncMock()
            mock_response.status = 200
            mock_response.json = AsyncMock(return_value=mock_response_data)
            
            mock_session.return_value.__aenter__.return_value.get.return_value.__aenter__.return_value = mock_response
            
            metrics = await service._get_dimensions_metrics("10.1038/test.12345")
            
            assert metrics["times_cited"] == 60
            assert metrics["recent_citations"] == 45

    @pytest.mark.asyncio
    async def test_get_dimensions_metrics_api_error(self, service):
        """Test Dimensions API error handling"""
        with patch('aiohttp.ClientSession') as mock_session:
            mock_response = AsyncMock()
            mock_response.status = 500
            
            mock_session.return_value.__aenter__.return_value.get.return_value.__aenter__.return_value = mock_response
            
            metrics = await service._get_dimensions_metrics("invalid_doi")
            
            # Should return empty dict on error
            assert metrics == {}

    # =====================================================
    # Basic Metrics Calculation Tests
    # =====================================================

    def test_calculate_basic_metrics(self, service, sample_publication):
        """Test basic metrics calculation"""
        publications = [sample_publication]
        metrics = service._calculate_basic_metrics(publications)
        
        assert "total_publications" in metrics
        assert "total_citations" in metrics
        assert "average_citations_per_paper" in metrics
        assert "h_index" in metrics
        
        assert metrics["total_publications"] == 1
        assert metrics["total_citations"] == 50

    def test_calculate_basic_metrics_multiple_publications(self, service, sample_publication):
        """Test basic metrics with multiple publications"""
        # Create multiple publications with different citation counts
        pub2 = sample_publication
        pub2.citation_count = 30
        pub3 = sample_publication
        pub3.citation_count = 20
        
        publications = [sample_publication, pub2, pub3]
        metrics = service._calculate_basic_metrics(publications)
        
        assert metrics["total_publications"] == 3
        assert metrics["total_citations"] == 100  # 50 + 30 + 20

    def test_calculate_h_index(self, service):
        """Test H-index calculation"""
        # Create publications with known citation counts for H-index test
        pubs = []
        for i, citations in enumerate([10, 8, 7, 6, 5, 4, 3, 2, 1]):
            pub = Publication(
                title=f"Paper {i+1}",
                doi=f"10.1038/test.{i+1}",
                citation_count=citations,
                publication_date=datetime.now(),
                authors=[],
                journal=None,
                publication_type=PublicationType.ARTICLE,
                open_access=True
            )
            pubs.append(pub)
        
        metrics = service._calculate_basic_metrics(pubs)
        
        # H-index should be 5 (5 papers with at least 5 citations each)
        assert metrics["h_index"] >= 5

    # =====================================================
    # Analysis Integration Tests
    # =====================================================

    @pytest.mark.asyncio
    async def test_analyze_impact_basic(self, service, sample_request):
        """Test basic impact analysis"""
        with patch.object(service, '_get_crossref_metrics', return_value={"citation_count": 45}):
            result = await service.analyze_impact(sample_request)
            
            assert isinstance(result, ImpactAnalysisResponse)
            assert result.total_publications == 1
            assert result.total_citations >= 0
            assert "analysis_timestamp" in result.to_dict()

    @pytest.mark.asyncio
    async def test_analyze_impact_with_trends(self, service, sample_request):
        """Test impact analysis with trend analysis"""
        sample_request.include_trends = True
        
        with patch.object(service, '_get_crossref_metrics', return_value={"citation_count": 45}):
            result = await service.analyze_impact(sample_request)
            
            assert result.trends is not None

    # =====================================================
    # Error Handling Tests
    # =====================================================

    @pytest.mark.asyncio
    async def test_analyze_impact_invalid_request(self, service):
        """Test impact analysis with invalid request"""
        # Test with empty publications
        empty_request = ImpactAnalysisRequest(
            publications=[],
            metrics=[ImpactMetric.CITATIONS],
            include_trends=False,
            time_period=365,
            comparison_group=None
        )
        
        result = await service.analyze_impact(empty_request)
        
        assert result.total_publications == 0
        assert result.total_citations == 0

    def test_rate_limit_invalid_service(self, service):
        """Test rate limiting with invalid service name"""
        with pytest.raises(KeyError):
            asyncio.run(service._rate_limit("invalid_service"))


class TestImpactAnalyzerEdgeCases:
    """Test edge cases and error scenarios"""

    @pytest.fixture
    def service(self):
        return ImpactAnalyzer()

    @pytest.mark.asyncio
    async def test_rate_limit_sequential_calls(self, service):
        """Test sequential rate limit calls"""
        services = ["crossref", "altmetric", "dimensions"]
        
        for service_name in services:
            await service._rate_limit(service_name)
        
        # Should complete without errors
        assert True

    def test_api_endpoints_configured(self, service):
        """Test that all API endpoints are properly configured"""
        assert "crossref.org" in service.crossref_base_url
        assert "altmetric.com" in service.altmetric_base_url
        assert "dimensions.ai" in service.dimensions_base_url

    @pytest.mark.asyncio
    async def test_network_error_handling(self, service):
        """Test handling of network errors"""
        with patch('aiohttp.ClientSession', side_effect=aiohttp.ClientError("Network error")):
            metrics = await service._get_crossref_metrics("10.1038/test.12345")
            assert metrics == {}
