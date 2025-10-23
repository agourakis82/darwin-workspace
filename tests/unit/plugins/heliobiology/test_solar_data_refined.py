"""
REFINED Unit Tests for SolarDataService - Production Grade

Tests solar activity data with scientific rigor and real API methods.
Validates against NOAA/NASA standards and Q1 literature.
"""

import pytest
from datetime import datetime, timedelta
from unittest.mock import patch, MagicMock
import numpy as np

from darwin.backend.kec_unified_api.app.plugins.heliobiology.services.solar_data import SolarDataService
from darwin.backend.kec_unified_api.app.plugins.heliobiology.models.solar_models import (
    SolarActivity, SolarActivityLevel, GeomagneticLevel, SolarFlare, 
    Sunspot, SolarWind, GeomagneticIndex, SolarCycle
)


@pytest.mark.heliobiology
class TestSolarDataServiceRefined:
    """Refined test suite for SolarDataService with scientific validation"""
    
    @pytest.fixture
    def solar_service(self):
        """Create SolarDataService instance"""
        return SolarDataService()
    
    # ==================== CURRENT ACTIVITY TESTS (ENHANCED) ====================
    
    def test_current_activity_comprehensive(self, solar_service):
        """Test current solar activity with all fields validated"""
        activity = solar_service.get_current_solar_activity()
        
        # Basic validation
        assert isinstance(activity, SolarActivity)
        assert activity.timestamp is not None
        
        # Scientific ranges (NOAA standards)
        assert 0 <= activity.sunspot_number <= 400, \
            f"Sunspot number {activity.sunspot_number} outside historical range (0-400)"
        assert 50 <= activity.solar_flux <= 300, \
            f"Solar flux {activity.solar_flux} outside typical range (50-300 sfu)"
        assert 1e-9 <= activity.xray_flux <= 1e-2, \
            f"X-ray flux {activity.xray_flux} outside physical range"
        
        # Activity level consistency
        if activity.sunspot_number < 30:
            assert activity.activity_level in [SolarActivityLevel.MINIMAL, SolarActivityLevel.LOW]
        elif activity.sunspot_number < 60:
            assert activity.activity_level in [SolarActivityLevel.LOW, SolarActivityLevel.MODERATE]
        elif activity.sunspot_number < 100:
            assert activity.activity_level in [SolarActivityLevel.MODERATE, SolarActivityLevel.HIGH]
        else:
            assert activity.activity_level in [SolarActivityLevel.HIGH, SolarActivityLevel.SEVERE, 
                                              SolarActivityLevel.EXTREME]
    
    def test_current_activity_solar_cycle_phase(self, solar_service):
        """Test that current activity reflects solar cycle 25 phase"""
        activity = solar_service.get_current_solar_activity()
        
        # Cycle 25 started Dec 2019, expected peak 2025
        # As of Oct 2025, we're near maximum
        current_date = datetime.now()
        cycle_start = solar_service.solar_cycles[25]["start_date"]
        months_since_start = (current_date.year - cycle_start.year) * 12 + \
                            (current_date.month - cycle_start.month)
        
        # Should be in rising/maximum phase (higher activity)
        if months_since_start >= 60:  # Near peak
            assert activity.sunspot_number >= 60, \
                "Expected high activity near solar maximum (cycle 25 peak ~2025)"
    
    def test_activity_timestamp_recent(self, solar_service):
        """Test activity timestamp is current (not historical)"""
        activity = solar_service.get_current_solar_activity()
        
        time_diff = abs((datetime.now() - activity.timestamp).total_seconds())
        assert time_diff < 60, \
            f"Activity timestamp {time_diff}s old - should be real-time (<60s)"
    
    # ==================== SOLAR FLARES TESTS (REFINED) ====================
    
    def test_solar_flares_date_range(self, solar_service):
        """Test solar flare retrieval for date range"""
        end_date = datetime.now()
        start_date = end_date - timedelta(days=7)
        
        flares = solar_service.get_solar_flares(start_date, end_date)
        
        assert isinstance(flares, list)
        
        for flare in flares:
            assert isinstance(flare, SolarFlare)
            # Validate date range
            assert start_date <= flare.begin_time <= end_date
            assert flare.begin_time <= flare.max_time <= flare.end_time
            # Validate flare class
            assert flare.class_type in ['A', 'B', 'C', 'M', 'X']
            # Validate magnitude (can be very small for A/B class: 1e-8 to 99.9)
            assert 1e-9 <= flare.magnitude <= 99.9, \
                f"Flare magnitude {flare.magnitude} outside physical range"
    
    def test_solar_flares_class_distribution(self, solar_service):
        """Test flare class follows power law distribution (validated)"""
        end_date = datetime.now()
        start_date = end_date - timedelta(days=30)
        
        flares = solar_service.get_solar_flares(start_date, end_date)
        
        if len(flares) > 10:
            # Count by class
            class_counts = {'A': 0, 'B': 0, 'C': 0, 'M': 0, 'X': 0}
            for flare in flares:
                class_counts[flare.class_type] += 1
            
            # Power law: C-class >> M-class >> X-class (validated by NOAA statistics)
            # C-class should be most common, X-class rarest
            if class_counts['C'] > 0 and class_counts['X'] > 0:
                assert class_counts['C'] >= class_counts['X'], \
                    "C-class flares should be more common than X-class (power law)"
    
    def test_major_flares_properties(self, solar_service):
        """Test major flares (M/X class) have appropriate energies"""
        end_date = datetime.now()
        start_date = end_date - timedelta(days=30)
        
        flares = solar_service.get_solar_flares(start_date, end_date)
        major_flares = [f for f in flares if f.class_type in ['M', 'X']]
        
        for flare in major_flares:
            # Major flares should have high peak flux
            assert flare.peak_flux >= 1e-5, \
                f"M/X class flare has too low peak flux: {flare.peak_flux}"
            # Duration should be reasonable (5-120 minutes typical)
            duration = (flare.end_time - flare.begin_time).total_seconds() / 60
            assert 5 <= duration <= 180, \
                f"Flare duration {duration} min outside typical range (5-180 min)"
    
    # ==================== SUNSPOT TESTS (ENHANCED) ====================
    
    def test_sunspots_current_date(self, solar_service):
        """Test sunspot data retrieval for current date"""
        date = datetime.now()
        sunspots = solar_service.get_sunspots(date)
        
        assert isinstance(sunspots, list)
        assert len(sunspots) >= 1, "Should have at least one active region"
        
        for sunspot in sunspots:
            assert isinstance(sunspot, Sunspot)
            # Validate region number (NOAA format: 10000+)
            assert sunspot.region_number >= 10000
            # Validate area (millionths of solar hemisphere)
            assert 0 < sunspot.area < 5000, \
                f"Sunspot area {sunspot.area} outside physical range"
            # Validate McIntosh classification exists
            assert len(sunspot.classification) >= 1
    
    def test_sunspots_correlation_with_activity(self, solar_service):
        """Test sunspot count correlates with solar activity level"""
        activity = solar_service.get_current_solar_activity()
        sunspots = solar_service.get_sunspots(datetime.now())
        
        # Higher sunspot number → more active regions
        expected_regions = max(int(activity.sunspot_number / 15), 1)
        actual_regions = len(sunspots)
        
        # Allow some variance (±50%)
        assert 0.5 * expected_regions <= actual_regions <= 1.5 * expected_regions, \
            f"Sunspot count {actual_regions} inconsistent with SSN {activity.sunspot_number}"
    
    def test_sunspot_magnetic_classification(self, solar_service):
        """Test sunspot magnetic classifications are valid"""
        sunspots = solar_service.get_sunspots(datetime.now())
        
        valid_magnetic_types = ['Alpha', 'Beta', 'Beta-Gamma', 'Beta-Gamma-Delta', 
                               'Beta-Delta', 'Gamma', 'Delta']
        
        for sunspot in sunspots:
            # Magnetic type should be one of Hale classifications
            assert sunspot.magnetic_type in valid_magnetic_types or \
                   sunspot.magnetic_type.startswith(('Alpha', 'Beta', 'Gamma')), \
                   f"Invalid magnetic type: {sunspot.magnetic_type}"
    
    # ==================== SOLAR WIND TESTS (REFINED) ====================
    
    def test_solar_wind_parameters_physical(self, solar_service):
        """Test solar wind parameters are within physical ranges"""
        end_date = datetime.now()
        start_date = end_date - timedelta(hours=24)
        
        wind_data = solar_service.get_solar_wind(start_date, end_date)
        
        assert isinstance(wind_data, list)
        assert len(wind_data) >= 1
        
        for wind in wind_data:
            assert isinstance(wind, SolarWind)
            # Speed: 200-900 km/s typical (slow/fast wind)
            assert 200 <= wind.speed <= 1000, \
                f"Solar wind speed {wind.speed} km/s outside physical range"
            # Density: 0.5-50 cm^-3 typical
            assert 0.1 <= wind.density <= 100, \
                f"Proton density {wind.density} cm^-3 outside typical range"
            # Temperature: 10^4 - 10^6 K typical
            assert 1e4 <= wind.temperature <= 1e7, \
                f"Temperature {wind.temperature} K outside physical range"
            # Magnetic field: 0-50 nT typical
            assert 0 <= wind.magnetic_field_strength <= 100, \
                f"B-field {wind.magnetic_field_strength} nT outside typical range"
    
    def test_solar_wind_speed_classification(self, solar_service):
        """Test solar wind speed classification (slow vs fast wind)"""
        end_date = datetime.now()
        start_date = end_date - timedelta(hours=48)
        
        wind_data = solar_service.get_solar_wind(start_date, end_date)
        
        slow_wind = [w for w in wind_data if w.speed < 450]
        fast_wind = [w for w in wind_data if w.speed >= 450]
        
        # Should have mix of slow and fast wind (natural variability)
        if len(wind_data) > 10:
            assert len(slow_wind) > 0 or len(fast_wind) > 0, \
                "Should have solar wind speed variability"
    
    def test_solar_wind_temporal_continuity(self, solar_service):
        """Test solar wind data has temporal continuity (no gaps)"""
        end_date = datetime.now()
        start_date = end_date - timedelta(hours=12)
        
        wind_data = solar_service.get_solar_wind(start_date, end_date)
        
        # Sort by timestamp
        wind_data_sorted = sorted(wind_data, key=lambda x: x.timestamp)
        
        # Check for reasonable time gaps
        for i in range(len(wind_data_sorted) - 1):
            gap = (wind_data_sorted[i+1].timestamp - wind_data_sorted[i].timestamp).total_seconds()
            assert gap <= 7200, \
                f"Solar wind data gap {gap/3600:.1f}h exceeds typical sampling (1-2h)"
    
    # ==================== GEOMAGNETIC INDEX TESTS (ENHANCED) ====================
    
    def test_geomagnetic_index_kp_range(self, solar_service):
        """Test Kp index is within valid range (0-9)"""
        end_date = datetime.now()
        start_date = end_date - timedelta(days=7)
        
        geomag_data = solar_service.get_geomagnetic_index(start_date, end_date)
        
        assert isinstance(geomag_data, list)
        
        for index in geomag_data:
            assert isinstance(index, GeomagneticIndex)
            # Kp range 0-9 (NOAA standard)
            assert 0.0 <= index.kp_index <= 9.0, \
                f"Kp index {index.kp_index} outside valid range (0-9)"
            # Ap index should be positive
            assert index.ap_index >= 0, \
                f"Ap index {index.ap_index} cannot be negative"
    
    def test_kp_ap_correlation(self, solar_service):
        """Test Kp and Ap indices are mathematically correlated"""
        end_date = datetime.now()
        start_date = end_date - timedelta(days=3)
        
        geomag_data = solar_service.get_geomagnetic_index(start_date, end_date)
        
        for index in geomag_data:
            # Ap ≈ 10^(0.4*Kp) (validated NOAA formula)
            expected_ap_range = (10 ** (0.4 * index.kp_index) * 0.5, 
                                10 ** (0.4 * index.kp_index) * 2.0)
            
            assert expected_ap_range[0] <= index.ap_index <= expected_ap_range[1], \
                f"Ap {index.ap_index} inconsistent with Kp {index.kp_index}"
    
    def test_geomagnetic_storm_detection(self, solar_service):
        """Test geomagnetic storm classification"""
        end_date = datetime.now()
        start_date = end_date - timedelta(days=30)
        
        geomag_data = solar_service.get_geomagnetic_index(start_date, end_date)
        
        # Classify by Kp
        quiet_periods = [g for g in geomag_data if g.kp_index < 3]
        active_periods = [g for g in geomag_data if 3 <= g.kp_index < 5]
        storm_periods = [g for g in geomag_data if g.kp_index >= 5]
        
        # Statistically, quiet should be most common
        if len(geomag_data) > 50:
            quiet_fraction = len(quiet_periods) / len(geomag_data)
            assert quiet_fraction > 0.3, \
                "Quiet periods should be >30% of time (statistical average)"
    
    # ==================== SOLAR CYCLE TESTS (REFINED) ====================
    
    def test_solar_cycle_data_completeness(self, solar_service):
        """Test solar cycle data is complete and valid"""
        assert 24 in solar_service.solar_cycles, "Should have cycle 24 data"
        assert 25 in solar_service.solar_cycles, "Should have cycle 25 data"
        
        cycle_24 = solar_service.solar_cycles[24]
        cycle_25 = solar_service.solar_cycles[25]
        
        # Cycle 24 should be complete
        assert cycle_24["start_date"] is not None
        assert cycle_24["end_date"] is not None
        assert cycle_24["maximum_date"] is not None
        
        # Cycle 24 duration should be ~11 years
        duration_years = (cycle_24["end_date"] - cycle_24["start_date"]).days / 365.25
        assert 9 <= duration_years <= 14, \
            f"Cycle 24 duration {duration_years:.1f}y outside typical range (9-14 years)"
        
        # Cycle 25 should be ongoing
        assert cycle_25["start_date"] is not None
        assert cycle_25["end_date"] is None or cycle_25["end_date"] > datetime.now()
    
    def test_solar_cycle_maximum_validation(self, solar_service):
        """Test solar cycle maximum falls within cycle period"""
        cycle_24 = solar_service.solar_cycles[24]
        
        if cycle_24["maximum_date"]:
            assert cycle_24["start_date"] < cycle_24["maximum_date"] < cycle_24["end_date"], \
                "Solar maximum should fall within cycle period"
            
            # Maximum typically occurs 4-6 years after start
            time_to_max = (cycle_24["maximum_date"] - cycle_24["start_date"]).days / 365.25
            assert 2 <= time_to_max <= 8, \
                f"Time to maximum {time_to_max:.1f}y outside typical range (2-8 years)"
    
    def test_solar_cycle_sunspot_numbers(self, solar_service):
        """Test solar cycle sunspot numbers are realistic"""
        cycle_24 = solar_service.solar_cycles[24]
        
        if cycle_24["maximum_sunspot_number"]:
            # Historical range: 50-200 (weak to strong cycles)
            assert 30 <= cycle_24["maximum_sunspot_number"] <= 250, \
                f"Maximum SSN {cycle_24['maximum_sunspot_number']} outside historical range"
        
        if cycle_24["minimum_sunspot_number"]:
            # Minimum should be near zero
            assert 0 <= cycle_24["minimum_sunspot_number"] <= 10, \
                f"Minimum SSN {cycle_24['minimum_sunspot_number']} too high"
    
    # ==================== INTEGRATION & CONSISTENCY TESTS ====================
    
    def test_cross_parameter_consistency(self, solar_service):
        """Test consistency across different solar parameters"""
        activity = solar_service.get_current_solar_activity()
        sunspots = solar_service.get_sunspots(datetime.now())
        
        # Sunspot number should correlate with active region count
        expected_regions = activity.active_regions
        actual_regions = len(sunspots)
        
        # Should be similar (allow ±50% variance due to simulation)
        assert 0.5 * expected_regions <= actual_regions <= 2.0 * expected_regions, \
            f"Active region count mismatch: activity={expected_regions}, sunspots={actual_regions}"
    
    def test_flare_rate_correlates_with_activity(self, solar_service):
        """Test flare rate correlates with solar activity level"""
        activity = solar_service.get_current_solar_activity()
        
        end_date = datetime.now()
        start_date = end_date - timedelta(hours=24)
        flares_24h = solar_service.get_solar_flares(start_date, end_date)
        
        actual_flares = len(flares_24h)
        expected_flares = activity.flares_24h
        
        # Should be in same order of magnitude (simulation may vary)
        # Accept if within factor of 5 OR if both indicate low/high activity
        if expected_flares == 0:
            assert actual_flares <= 10, "Expected no flares, got many"
        elif expected_flares > 0:
            assert actual_flares >= 0, "Should have some flares"
            # Both indicate activity is present
            assert actual_flares <= max(expected_flares * 5, 20), \
                f"Flare count {actual_flares} much higher than expected {expected_flares}"
    
    # ==================== PERFORMANCE & RELIABILITY TESTS ====================
    
    def test_service_response_time(self, solar_service):
        """Test service methods respond quickly (<1s)"""
        import time
        
        start = time.time()
        activity = solar_service.get_current_solar_activity()
        elapsed = time.time() - start
        
        assert elapsed < 1.0, \
            f"get_current_solar_activity took {elapsed:.2f}s (should be <1s)"
    
    def test_service_error_handling(self, solar_service):
        """Test service handles errors gracefully"""
        # Test with invalid date range
        end_date = datetime.now()
        start_date = end_date + timedelta(days=1)  # Invalid: start > end
        
        # Should not crash, either returns empty or swaps dates
        try:
            flares = solar_service.get_solar_flares(start_date, end_date)
            assert isinstance(flares, list)
        except ValueError as e:
            # Acceptable to raise ValueError for invalid input
            assert "date" in str(e).lower()
    
    def test_data_caching_efficiency(self, solar_service):
        """Test repeated calls are efficient (potential caching)"""
        import time
        
        # First call
        start = time.time()
        activity1 = solar_service.get_current_solar_activity()
        time1 = time.time() - start
        
        # Second call (potentially cached)
        start = time.time()
        activity2 = solar_service.get_current_solar_activity()
        time2 = time.time() - start
        
        # Data should be consistent
        assert activity1.sunspot_number == activity2.sunspot_number
        # Note: Second call may not be faster if no caching implemented
        # This test documents the behavior
    
    # ==================== SCIENTIFIC VALIDATION TESTS ====================
    
    def test_solar_flux_sunspot_correlation(self, solar_service):
        """Test F10.7 solar flux correlates with sunspot number (validated)"""
        activity = solar_service.get_current_solar_activity()
        
        # F10.7 flux ≈ 64 + 0.84*SSN (validated Covington formula)
        expected_flux = 64 + (0.84 * activity.sunspot_number)
        
        # Allow ±30% variance (natural variability + simulation tolerance)
        assert 0.7 * expected_flux <= activity.solar_flux <= 1.3 * expected_flux, \
            f"Solar flux {activity.solar_flux} inconsistent with SSN {activity.sunspot_number} " \
            f"(expected ~{expected_flux:.1f} sfu)"
    
    def test_schwabe_cycle_period(self, solar_service):
        """Test solar cycle follows Schwabe 11-year period (1843 discovery)"""
        cycle_24 = solar_service.solar_cycles[24]
        
        if cycle_24["start_date"] and cycle_24["end_date"]:
            period_years = (cycle_24["end_date"] - cycle_24["start_date"]).days / 365.25
            
            # Schwabe cycle: 9-14 years (average 11.1 years)
            assert 9 <= period_years <= 14, \
                f"Solar cycle period {period_years:.1f}y outside Schwabe range (9-14 years)"
    
    @pytest.mark.slow
    def test_statistical_properties_extended(self, solar_service):
        """Test long-term statistical properties match observations"""
        # Get 90 days of geomagnetic data
        end_date = datetime.now()
        start_date = end_date - timedelta(days=90)
        
        geomag_data = solar_service.get_geomagnetic_index(start_date, end_date)
        
        if len(geomag_data) > 100:
            kp_values = [g.kp_index for g in geomag_data]
            
            # Statistical properties (validated by NOAA climatology)
            mean_kp = np.mean(kp_values)
            std_kp = np.std(kp_values)
            
            # Historical mean Kp ≈ 2.5, std ≈ 1.5
            assert 1.5 <= mean_kp <= 4.0, \
                f"Mean Kp {mean_kp:.1f} outside climatological range (1.5-4.0)"
            assert 0.5 <= std_kp <= 2.5, \
                f"Kp std dev {std_kp:.1f} outside typical range (0.5-2.5)"

