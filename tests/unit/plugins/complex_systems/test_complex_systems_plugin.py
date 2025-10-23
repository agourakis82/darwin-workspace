"""Unit Tests for Complex Systems Plugin"""
import pytest
from pathlib import Path

class TestComplexSystemsPlugin:
    def test_plugin_directory_exists(self):
        """Test that plugin directory exists"""
        plugin_dir = Path(__file__).parents[4] / "darwin" / "backend" / "kec_unified_api" / "app" / "plugins" / "complex_systems"
        assert plugin_dir.exists()
        assert plugin_dir.is_dir()
    
    def test_plugin_has_services(self):
        """Test that plugin has services directory"""
        services_dir = Path(__file__).parents[4] / "darwin" / "backend" / "kec_unified_api" / "app" / "plugins" / "complex_systems" / "services"
        assert services_dir.exists()

