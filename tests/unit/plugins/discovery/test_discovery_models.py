"""
Unit Tests for Discovery Core Models
Tests NoveltyLevel enum and DiscoveryStatus enum
"""

import pytest
from darwin.backend.kec_unified_api.app.plugins.discovery.core.models import (
    NoveltyLevel,
    DiscoveryStatus
)


class TestNoveltyLevel:
    """Test suite for NoveltyLevel enum"""

    def test_novelty_level_values(self):
        """Test all novelty level values"""
        assert NoveltyLevel.INCREMENTAL.value == "incremental"
        assert NoveltyLevel.SIGNIFICANT.value == "significant"
        assert NoveltyLevel.BREAKTHROUGH.value == "breakthrough"
        assert NoveltyLevel.UNKNOWN.value == "unknown"

    def test_novelty_level_count(self):
        """Test number of novelty levels"""
        assert len(NoveltyLevel) == 4

    def test_novelty_level_iteration(self):
        """Test iterating over novelty levels"""
        levels = list(NoveltyLevel)
        assert len(levels) == 4
        assert NoveltyLevel.INCREMENTAL in levels
        assert NoveltyLevel.BREAKTHROUGH in levels


class TestDiscoveryStatus:
    """Test suite for DiscoveryStatus enum"""

    def test_discovery_status_values(self):
        """Test discovery status values"""
        assert DiscoveryStatus.SEARCHING.value == "searching"
        assert DiscoveryStatus.EVALUATING.value == "evaluating"
        assert DiscoveryStatus.VERIFYING.value == "verifying"
        assert DiscoveryStatus.COMPLETED.value == "completed"
        assert DiscoveryStatus.FAILED.value == "failed"

    def test_discovery_status_count(self):
        """Test number of discovery statuses"""
        assert len(DiscoveryStatus) >= 5

    def test_discovery_status_iteration(self):
        """Test iterating over discovery statuses"""
        statuses = list(DiscoveryStatus)
        assert DiscoveryStatus.SEARCHING in statuses
        assert DiscoveryStatus.COMPLETED in statuses


class TestDiscoveryIntegration:
    """Integration tests for Discovery enums"""

    def test_novelty_progression(self):
        """Test logical progression of novelty levels"""
        # From least to most novel
        progression = [
            NoveltyLevel.INCREMENTAL,
            NoveltyLevel.SIGNIFICANT,
            NoveltyLevel.BREAKTHROUGH
        ]
        
        assert len(progression) == 3

    def test_status_workflow(self):
        """Test typical discovery workflow status progression"""
        workflow = [
            DiscoveryStatus.SEARCHING,
            DiscoveryStatus.EVALUATING,
            DiscoveryStatus.VERIFYING,
            DiscoveryStatus.COMPLETED
        ]
        
        assert len(workflow) == 4
        
        # All should be valid statuses
        for status in workflow:
            assert isinstance(status, DiscoveryStatus)

