"""Unit Tests for Philosophy Plugin"""
import pytest

class TestPhilosophyPlugin:
    def test_plugin_exists(self):
        """Test that plugin module can be imported"""
        from darwin.backend.kec_unified_api.app.plugins import philosophy
        assert philosophy is not None

