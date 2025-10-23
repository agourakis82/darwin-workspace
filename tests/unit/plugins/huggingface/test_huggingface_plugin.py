"""Unit Tests for HuggingFace Plugin"""
import pytest

class TestHuggingFacePlugin:
    def test_plugin_exists(self):
        """Test that plugin module can be imported"""
        from darwin.backend.kec_unified_api.app.plugins import huggingface
        assert huggingface is not None

