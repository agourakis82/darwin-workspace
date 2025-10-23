"""
Unit tests for NOAAClient

Tests cover:
1. NOAA SWPC API integration (Kp index, solar wind)
2. NASA DONKI API integration (flares, storms, CMEs)
3. Data parsing and structuring
4. Error handling and timeouts
5. Comprehensive space weather reports
6. Alert level determination
"""

import pytest
from datetime import datetime, timedelta
from unittest.mock import AsyncMock, Mock, patch
import httpx

from darwin.backend.kec_unified_api.app.plugins.heliobiology.services.noaa_client import (
    NOAAClient
)


@pytest.fixture
async def noaa_client():
    """Fixture for NOAAClient"""
    client = NOAAClient()
    yield client
    await client.close()


@pytest.fixture
def mock_kp_response():
    """Mock Kp index response"""
    return [
        {"time_tag": "2025-01-15T12:00:00Z", "kp": 3.0},
        {"time_tag": "2025-01-15T13:00:00Z", "kp": 4.0},
        {"time_tag": "2025-01-15T14:00:00Z", "kp": 5.0},
    ]


@pytest.fixture
def mock_flare_response():
    """Mock solar flare response"""
    return [
        {
            "flrID": "2025-01-15T10:00:00-FLR-001",
            "beginTime": "2025-01-15T10:00:00Z",
            "peakTime": "2025-01-15T10:15:00Z",
            "endTime": "2025-01-15T10:30:00Z",
            "classType": "M5.0",
            "sourceLocation": "S10W20",
            "activeRegionNum": 12345,
            "linkedEvents": []
        }
    ]


@pytest.fixture
def mock_storm_response():
    """Mock geomagnetic storm response"""
    return [
        {
            "gstID": "2025-01-15-GST-001",
            "startTime": "2025-01-15T08:00:00Z",
            "allKpIndex": [
                {"observedTime": "2025-01-15T08:00:00Z", "kpIndex": 6.0}
            ],
            "linkedEvents": []
        }
    ]


class TestNOAAClient:
    """Test suite for NOAAClient"""
    
    # ==================== Initialization Tests ====================
    
    @pytest.mark.asyncio
    async def test_client_initialization(self, noaa_client):
        """Test that client initializes correctly"""
        assert noaa_client is not None
        assert hasattr(noaa_client, 'client')
        assert isinstance(noaa_client.client, httpx.AsyncClient)
    
    @pytest.mark.asyncio
    async def test_client_close(self):
        """Test client cleanup"""
        client = NOAAClient()
        await client.close()
        # Should not raise exception
        assert True
    
    # ==================== Kp Index Tests ====================
    
    @pytest.mark.asyncio
    async def test_get_current_kp_index_success(self, noaa_client, mock_kp_response):
        """Test successful Kp index retrieval"""
        with patch.object(noaa_client.client, 'get') as mock_get:
            mock_response = Mock()
            mock_response.json.return_value = mock_kp_response
            mock_response.raise_for_status = Mock()
            mock_get.return_value = mock_response
            
            result = await noaa_client.get_current_kp_index()
            
            assert isinstance(result, dict)
            assert "kp_index" in result
            assert "kp_scale" in result
            assert "timestamp" in result
            assert result["kp_index"] == 5.0  # Latest value
            assert result["source"] == "NOAA SWPC"
    
    @pytest.mark.asyncio
    async def test_get_current_kp_index_string_conversion(self, noaa_client):
        """Test Kp index conversion from string to float"""
        mock_response_with_string = [
            {"time_tag": "2025-01-15T12:00:00Z", "kp": "3.5"}
        ]
        
        with patch.object(noaa_client.client, 'get') as mock_get:
            mock_response = Mock()
            mock_response.json.return_value = mock_response_with_string
            mock_response.raise_for_status = Mock()
            mock_get.return_value = mock_response
            
            result = await noaa_client.get_current_kp_index()
            
            assert result["kp_index"] == 3.5
            assert isinstance(result["kp_index"], float)
    
    @pytest.mark.asyncio
    async def test_get_current_kp_index_empty_data(self, noaa_client):
        """Test Kp index with empty response"""
        with patch.object(noaa_client.client, 'get') as mock_get:
            mock_response = Mock()
            mock_response.json.return_value = []
            mock_response.raise_for_status = Mock()
            mock_get.return_value = mock_response
            
            result = await noaa_client.get_current_kp_index()
            
            assert "error" in result
    
    @pytest.mark.asyncio
    async def test_get_current_kp_index_http_error(self, noaa_client):
        """Test Kp index with HTTP error"""
        with patch.object(noaa_client.client, 'get') as mock_get:
            mock_get.side_effect = httpx.HTTPStatusError("404", request=Mock(), response=Mock())
            
            result = await noaa_client.get_current_kp_index()
            
            assert "error" in result
    
    @pytest.mark.asyncio
    async def test_get_kp_history_success(self, noaa_client):
        """Test Kp history retrieval"""
        # Use recent timestamps to ensure they pass the date filter
        now = datetime.utcnow()
        mock_kp_response_recent = [
            {"time_tag": (now - timedelta(hours=2)).isoformat() + "Z", "kp": 3.0},
            {"time_tag": (now - timedelta(hours=1)).isoformat() + "Z", "kp": 4.0},
            {"time_tag": now.isoformat() + "Z", "kp": 5.0},
        ]
        
        with patch.object(noaa_client.client, 'get') as mock_get:
            mock_response = Mock()
            mock_response.json.return_value = mock_kp_response_recent
            mock_response.raise_for_status = Mock()
            mock_get.return_value = mock_response
            
            result = await noaa_client.get_kp_history(days=7)
            
            assert isinstance(result, list)
            assert len(result) > 0
            
            if result:
                assert "kp_index" in result[0]
                assert "kp_scale" in result[0]
                assert "timestamp" in result[0]
    
    # ==================== Kp Interpretation Tests ====================
    
    def test_interpret_kp_quiet(self, noaa_client):
        """Test Kp interpretation for quiet conditions"""
        assert noaa_client._interpret_kp(0.0) == "Quiet"
        assert noaa_client._interpret_kp(1.0) == "Quiet"
        assert noaa_client._interpret_kp(2.9) == "Quiet"
    
    def test_interpret_kp_unsettled(self, noaa_client):
        """Test Kp interpretation for unsettled conditions"""
        assert noaa_client._interpret_kp(3.0) == "Unsettled"
        assert noaa_client._interpret_kp(4.0) == "Unsettled"
        assert noaa_client._interpret_kp(4.9) == "Unsettled"
    
    def test_interpret_kp_active(self, noaa_client):
        """Test Kp interpretation for active/storm conditions"""
        assert noaa_client._interpret_kp(5.0) == "Active/Minor Storm"
        assert noaa_client._interpret_kp(6.0) == "Active/Minor Storm"
        assert noaa_client._interpret_kp(6.9) == "Active/Minor Storm"
    
    def test_interpret_kp_moderate_storm(self, noaa_client):
        """Test Kp interpretation for moderate storm"""
        assert noaa_client._interpret_kp(7.0) == "Moderate Storm"
        assert noaa_client._interpret_kp(8.0) == "Moderate Storm"
        assert noaa_client._interpret_kp(8.9) == "Moderate Storm"
    
    def test_interpret_kp_major_storm(self, noaa_client):
        """Test Kp interpretation for major storm"""
        assert noaa_client._interpret_kp(9.0) == "Major Storm"
    
    # ==================== Solar Flares Tests ====================
    
    @pytest.mark.asyncio
    async def test_get_solar_flares_success(self, noaa_client, mock_flare_response):
        """Test solar flares retrieval"""
        with patch.object(noaa_client.client, 'get') as mock_get:
            mock_response = Mock()
            mock_response.json.return_value = mock_flare_response
            mock_response.raise_for_status = Mock()
            mock_get.return_value = mock_response
            
            result = await noaa_client.get_solar_flares("2025-01-15", "2025-01-16")
            
            assert isinstance(result, list)
            assert len(result) == 1
            
            flare = result[0]
            assert "flare_id" in flare
            assert "class_type" in flare
            assert "peak_time" in flare
            assert flare["class_type"] == "M5.0"
    
    @pytest.mark.asyncio
    async def test_get_solar_flares_empty(self, noaa_client):
        """Test solar flares with empty response"""
        with patch.object(noaa_client.client, 'get') as mock_get:
            mock_response = Mock()
            mock_response.json.return_value = []
            mock_response.raise_for_status = Mock()
            mock_get.return_value = mock_response
            
            result = await noaa_client.get_solar_flares("2025-01-15", "2025-01-16")
            
            assert isinstance(result, list)
            assert len(result) == 0
    
    @pytest.mark.asyncio
    async def test_get_solar_flares_error(self, noaa_client):
        """Test solar flares with HTTP error"""
        with patch.object(noaa_client.client, 'get') as mock_get:
            mock_get.side_effect = httpx.RequestError("Connection error")
            
            result = await noaa_client.get_solar_flares("2025-01-15", "2025-01-16")
            
            assert isinstance(result, list)
            assert len(result) == 0
    
    # ==================== Geomagnetic Storms Tests ====================
    
    @pytest.mark.asyncio
    async def test_get_geomagnetic_storms_success(self, noaa_client, mock_storm_response):
        """Test geomagnetic storms retrieval"""
        with patch.object(noaa_client.client, 'get') as mock_get:
            mock_response = Mock()
            mock_response.json.return_value = mock_storm_response
            mock_response.raise_for_status = Mock()
            mock_get.return_value = mock_response
            
            result = await noaa_client.get_geomagnetic_storms("2025-01-15", "2025-01-16")
            
            assert isinstance(result, list)
            assert len(result) == 1
            
            storm = result[0]
            assert "gst_id" in storm
            assert "kp_index" in storm
            assert storm["kp_index"] == 6.0
    
    @pytest.mark.asyncio
    async def test_get_geomagnetic_storms_empty(self, noaa_client):
        """Test geomagnetic storms with empty response"""
        with patch.object(noaa_client.client, 'get') as mock_get:
            mock_response = Mock()
            mock_response.json.return_value = []
            mock_response.raise_for_status = Mock()
            mock_get.return_value = mock_response
            
            result = await noaa_client.get_geomagnetic_storms("2025-01-15", "2025-01-16")
            
            assert isinstance(result, list)
            assert len(result) == 0
    
    # ==================== CME Tests ====================
    
    @pytest.mark.asyncio
    async def test_get_cmes_success(self, noaa_client):
        """Test CME retrieval"""
        mock_cme_response = [
            {
                "activityID": "2025-01-15T09:00:00-CME-001",
                "startTime": "2025-01-15T09:00:00Z",
                "sourceLocation": "N15W30",
                "activeRegionNum": 12345,
                "cmeAnalyses": [
                    {
                        "speed": 500,
                        "type": "C",
                        "latitude": 15,
                        "longitude": -30,
                        "halfAngle": 35
                    }
                ],
                "linkedEvents": []
            }
        ]
        
        with patch.object(noaa_client.client, 'get') as mock_get:
            mock_response = Mock()
            mock_response.json.return_value = mock_cme_response
            mock_response.raise_for_status = Mock()
            mock_get.return_value = mock_response
            
            result = await noaa_client.get_cmes("2025-01-15", "2025-01-16")
            
            assert isinstance(result, list)
            assert len(result) == 1
            
            cme = result[0]
            assert "activity_id" in cme
            assert "speed_km_s" in cme
            assert cme["speed_km_s"] == 500
    
    # ==================== Solar Wind Tests ====================
    
    @pytest.mark.asyncio
    async def test_get_current_solar_wind_success(self, noaa_client):
        """Test solar wind data retrieval"""
        mock_solar_wind = [
            {
                "time_tag": "2025-01-15T14:00:00Z",
                "density": 5.2,
                "speed": 450,
                "temperature": 100000
            }
        ]
        
        with patch.object(noaa_client.client, 'get') as mock_get:
            mock_response = Mock()
            mock_response.json.return_value = mock_solar_wind
            mock_response.raise_for_status = Mock()
            mock_get.return_value = mock_response
            
            result = await noaa_client.get_current_solar_wind()
            
            assert isinstance(result, dict)
            assert "density_cm3" in result
            assert "speed_km_s" in result
            assert "temperature_k" in result
            assert result["density_cm3"] == 5.2
            assert result["speed_km_s"] == 450
    
    @pytest.mark.asyncio
    async def test_get_current_solar_wind_empty(self, noaa_client):
        """Test solar wind with empty data"""
        with patch.object(noaa_client.client, 'get') as mock_get:
            mock_response = Mock()
            mock_response.json.return_value = []
            mock_response.raise_for_status = Mock()
            mock_get.return_value = mock_response
            
            result = await noaa_client.get_current_solar_wind()
            
            assert "error" in result
    
    # ==================== Comprehensive Report Tests ====================
    
    @pytest.mark.asyncio
    async def test_get_comprehensive_space_weather(self, noaa_client, mock_kp_response, mock_flare_response, mock_storm_response):
        """Test comprehensive space weather report"""
        with patch.object(noaa_client, 'get_current_kp_index') as mock_kp_current, \
             patch.object(noaa_client, 'get_kp_history') as mock_kp_history, \
             patch.object(noaa_client, 'get_solar_flares') as mock_flares, \
             patch.object(noaa_client, 'get_geomagnetic_storms') as mock_storms, \
             patch.object(noaa_client, 'get_cmes') as mock_cmes, \
             patch.object(noaa_client, 'get_current_solar_wind') as mock_wind:
            
            mock_kp_current.return_value = {"kp_index": 5.0, "kp_scale": "Active/Minor Storm"}
            mock_kp_history.return_value = [{"kp_index": 3.0}, {"kp_index": 4.0}, {"kp_index": 5.0}]
            mock_flares.return_value = mock_flare_response
            mock_storms.return_value = mock_storm_response
            mock_cmes.return_value = []
            mock_wind.return_value = {"speed_km_s": 450}
            
            result = await noaa_client.get_comprehensive_space_weather(days=7)
            
            assert isinstance(result, dict)
            assert "period" in result
            assert "current_conditions" in result
            assert "historical_data" in result
            assert "summary" in result
            
            # Check structure
            assert "kp_index" in result["current_conditions"]
            assert "solar_wind" in result["current_conditions"]
            assert "kp_history" in result["historical_data"]
            assert "solar_flares" in result["historical_data"]
    
    # ==================== Alert Level Tests ====================
    
    def test_determine_alert_level_minimal(self, noaa_client):
        """Test alert level for minimal activity"""
        assert noaa_client._determine_alert_level(0.0) == "MINIMAL"
        assert noaa_client._determine_alert_level(2.0) == "MINIMAL"
    
    def test_determine_alert_level_low(self, noaa_client):
        """Test alert level for low activity"""
        assert noaa_client._determine_alert_level(3.0) == "LOW"
        assert noaa_client._determine_alert_level(4.0) == "LOW"
    
    def test_determine_alert_level_moderate(self, noaa_client):
        """Test alert level for moderate activity"""
        assert noaa_client._determine_alert_level(5.0) == "MODERATE"
        assert noaa_client._determine_alert_level(6.0) == "MODERATE"
    
    def test_determine_alert_level_high(self, noaa_client):
        """Test alert level for high activity"""
        assert noaa_client._determine_alert_level(7.0) == "HIGH"
        assert noaa_client._determine_alert_level(9.0) == "HIGH"
    
    # ==================== Summary Generation Tests ====================
    
    def test_generate_summary(self, noaa_client, mock_kp_response, mock_flare_response, mock_storm_response):
        """Test summary generation"""
        kp_current = {"kp_index": 5.0}
        kp_history = [{"kp_index": 3.0}, {"kp_index": 5.0}]
        
        results = [kp_current, kp_history, mock_flare_response, mock_storm_response, [], {}]
        
        summary = noaa_client._generate_summary(results)
        
        assert isinstance(summary, dict)
        assert "current_alert_level" in summary
        assert "recent_flare_count" in summary
        assert "recent_storm_count" in summary
        assert "max_kp_observed" in summary
        assert "interpretation" in summary
        
        assert summary["recent_flare_count"] == 1
        assert summary["recent_storm_count"] == 1
    
    def test_generate_interpretation_quiet(self, noaa_client):
        """Test interpretation for quiet conditions"""
        kp_current = {"kp_index": 1.0}
        flares = []
        storms = []
        
        interpretation = noaa_client._generate_interpretation(kp_current, flares, storms)
        
        assert isinstance(interpretation, str)
        assert "QUIET" in interpretation
    
    def test_generate_interpretation_active(self, noaa_client):
        """Test interpretation for active conditions"""
        kp_current = {"kp_index": 7.0}
        flares = [{"class_type": "M5.0"}] * 6
        storms = [{"kp_index": 6.0}]
        
        interpretation = noaa_client._generate_interpretation(kp_current, flares, storms)
        
        assert isinstance(interpretation, str)
        assert "STRONG" in interpretation
        assert "HIGH solar flare activity" in interpretation
        assert "storms observed" in interpretation
    
    # ==================== Edge Cases ====================
    
    @pytest.mark.asyncio
    async def test_timeout_handling(self, noaa_client):
        """Test handling of request timeouts"""
        with patch.object(noaa_client.client, 'get') as mock_get:
            mock_get.side_effect = httpx.TimeoutException("Request timeout")
            
            result = await noaa_client.get_current_kp_index()
            
            assert "error" in result
    
    @pytest.mark.asyncio
    async def test_malformed_json_response(self, noaa_client):
        """Test handling of malformed JSON response"""
        with patch.object(noaa_client.client, 'get') as mock_get:
            mock_response = Mock()
            mock_response.json.side_effect = ValueError("Invalid JSON")
            mock_response.raise_for_status = Mock()
            mock_get.return_value = mock_response
            
            result = await noaa_client.get_current_kp_index()
            
            assert "error" in result

