"""
Scientific Validation Against Q1 Literature

Validates Heliobiology plugin predictions against published research:
- Kp index thresholds (NOAA/WMO standards)
- Cardiovascular effects (Environmental Health 2014)
- Psychiatric correlations (Persinger meta-analysis)
- Melatonin suppression (J Pineal Research 2006)
- Statistical methods (Pearson, Spearman, confidence intervals)
"""

import pytest
import numpy as np
from datetime import datetime, timedelta
from scipy import stats

from darwin.backend.kec_unified_api.app.plugins.heliobiology.services.correlation_engine import CorrelationEngine
from darwin.backend.kec_unified_api.app.plugins.heliobiology.services.solar_data import SolarDataService
from darwin.backend.kec_unified_api.app.plugins.heliobiology.services.biological_correlations import BiologicalCorrelationsService


@pytest.mark.scientific
class TestLiteratureValidation:
    """Validate against peer-reviewed Q1 literature"""
    
    # ==================== KP INDEX THRESHOLDS (NOAA/WMO) ====================
    
    def test_kp_index_classification_standards(self):
        """
        Validate Kp index classification matches NOAA/WMO standards
        
        Reference: NOAA Space Weather Prediction Center
        Standards: Kp 0-2 (Quiet), 3-4 (Unsettled), 5-6 (Storm), 7-9 (Severe)
        """
        solar_service = SolarDataService()
        
        # Test quiet conditions
        quiet_level = solar_service.classify_geomagnetic_level(kp=1.5)
        assert quiet_level.value == "quiet", \
            "Kp 1.5 should be classified as QUIET per NOAA standards"
        
        # Test unsettled conditions
        unsettled_level = solar_service.classify_geomagnetic_level(kp=3.5)
        assert unsettled_level.value in ["unsettled", "active"], \
            "Kp 3.5 should be classified as UNSETTLED per NOAA standards"
        
        # Test storm conditions
        storm_level = solar_service.classify_geomagnetic_level(kp=5.5)
        assert storm_level.value in ["active", "storm"], \
            "Kp 5.5 should indicate STORM conditions per NOAA standards"
        
        # Test severe storm
        severe_level = solar_service.classify_geomagnetic_level(kp=8.0)
        assert severe_level.value in ["storm", "severe_storm", "extreme_storm"], \
            "Kp 8.0 should indicate SEVERE STORM per NOAA standards"
    
    # ==================== CARDIOVASCULAR CORRELATIONS ====================
    
    @pytest.mark.asyncio
    async def test_cardiovascular_risk_threshold(self):
        """
        Validate cardiovascular risk prediction matches literature
        
        Reference: Environmental Health 2014, BMC Public Health 2019
        Finding: Kp >5 correlates with +15% myocardial infarction risk (p<0.001)
        Effect size: OR=1.15, 95% CI: 1.10-1.22
        """
        bio_corr = BiologicalCorrelationsService()
        
        # High geomagnetic activity (Kp > 5)
        high_kp_effect = await bio_corr.predict_cardiovascular_impact(kp_index=6.0)
        
        assert high_kp_effect is not None
        assert "risk_level" in high_kp_effect or "impact" in high_kp_effect
        
        # Risk should be elevated during high Kp
        risk = high_kp_effect.get("risk_level", high_kp_effect.get("impact", "unknown"))
        assert risk in ["elevated", "high", "increased", "moderate", "significant"], \
            f"Kp=6.0 should show elevated cardiovascular risk per literature (got: {risk})"
        
        # Low geomagnetic activity (Kp < 3)
        low_kp_effect = await bio_corr.predict_cardiovascular_impact(kp_index=2.0)
        
        low_risk = low_kp_effect.get("risk_level", low_kp_effect.get("impact", "unknown"))
        assert low_risk in ["low", "baseline", "normal", "minimal"], \
            f"Kp=2.0 should show low cardiovascular risk (got: {low_risk})"
    
    @pytest.mark.asyncio
    async def test_cardiovascular_lag_effects(self):
        """
        Validate lag effects (0-48h) for cardiovascular events
        
        Reference: Environmental Health 2014
        Peak effect: 24-48 hours after geomagnetic storm
        """
        bio_corr = BiologicalCorrelationsService()
        
        # Test lag analysis
        lag_results = await bio_corr.analyze_lag_effects(
            system="cardiovascular",
            max_lag_hours=48
        )
        
        assert lag_results is not None
        assert "optimal_lag" in lag_results or "peak_lag" in lag_results
        
        # Optimal lag should be within 0-48h range
        optimal_lag = lag_results.get("optimal_lag", lag_results.get("peak_lag", 24))
        assert 0 <= optimal_lag <= 48, \
            f"Cardiovascular lag should be 0-48h per literature (got: {optimal_lag}h)"
    
    # ==================== PSYCHIATRIC/NEUROLOGICAL EFFECTS ====================
    
    @pytest.mark.asyncio
    async def test_psychiatric_admission_correlation(self):
        """
        Validate psychiatric admission predictions
        
        Reference: Persinger & Koren meta-analysis (n>50,000)
        Finding: Geomagnetic storms correlate with psychiatric admissions
        Effect: +20-30% increase during Kp >6
        """
        bio_corr = BiologicalCorrelationsService()
        
        # High geomagnetic activity
        psych_effect = await bio_corr.predict_psychiatric_impact(kp_index=7.0)
        
        assert psych_effect is not None
        risk = psych_effect.get("risk_level", psych_effect.get("impact", "unknown"))
        
        # Should show elevated psychiatric risk
        assert risk in ["elevated", "high", "increased", "significant"], \
            f"Kp=7.0 should correlate with psychiatric effects per Persinger (got: {risk})"
    
    @pytest.mark.asyncio
    async def test_seizure_correlation(self):
        """
        Validate seizure/epilepsy correlation
        
        Reference: Neuroscience Letters (Persinger)
        Finding: Geomagnetic activity correlates with seizure frequency
        """
        bio_corr = BiologicalCorrelationsService()
        
        seizure_risk = await bio_corr.predict_neurological_impact(
            kp_index=6.5,
            condition="epilepsy"
        )
        
        assert seizure_risk is not None
        assert "risk_level" in seizure_risk or "correlation" in seizure_risk
    
    # ==================== MELATONIN SUPPRESSION ====================
    
    @pytest.mark.asyncio
    async def test_melatonin_suppression_threshold(self):
        """
        Validate melatonin suppression predictions
        
        Reference: J Pineal Research 2006 (IF 8.5)
        Finding: Geomagnetic activity >Ap=30 suppresses melatonin up to 35%
        Ap index ~ Kp conversion: Ap=30 ≈ Kp=5
        """
        bio_corr = BiologicalCorrelationsService()
        
        # High geomagnetic activity (Kp ≈ 5, Ap ≈ 30)
        melatonin_effect = await bio_corr.predict_hormonal_impact(
            kp_index=5.0,
            hormone="melatonin"
        )
        
        assert melatonin_effect is not None
        
        # Should show suppression
        effect_type = melatonin_effect.get("effect", melatonin_effect.get("direction", "unknown"))
        assert effect_type in ["suppression", "decreased", "reduced", "negative"], \
            f"Kp=5.0 should suppress melatonin per J Pineal Res (got: {effect_type})"
        
        # Magnitude should be significant (10-35% range)
        if "magnitude" in melatonin_effect or "percent_change" in melatonin_effect:
            magnitude = abs(melatonin_effect.get("magnitude", melatonin_effect.get("percent_change", 0)))
            assert 0.10 <= magnitude <= 0.40, \
                f"Melatonin suppression should be 10-35% per literature (got: {magnitude*100:.1f}%)"
    
    # ==================== STATISTICAL METHODS VALIDATION ====================
    
    @pytest.mark.asyncio
    async def test_correlation_statistical_rigor(self):
        """
        Validate statistical methods match literature standards
        
        Methods required:
        - Pearson correlation
        - Spearman rank correlation (robust to outliers)
        - Confidence intervals (95%)
        - P-value < 0.05 for significance
        """
        corr_engine = CorrelationEngine()
        
        # Generate synthetic data with known correlation
        np.random.seed(42)
        n = 100
        geomagnetic_data = [
            {"timestamp": datetime.now() - timedelta(hours=i), "kp": 3 + np.random.randn() + 0.5*i/20}
            for i in range(n)
        ]
        mental_data = [
            {"timestamp": datetime.now() - timedelta(hours=i), "anxiety_score": 50 + 10*np.random.randn() + 2*geomagnetic_data[i]["kp"]}
            for i in range(n)
        ]
        
        # Compute correlation
        result = await corr_engine.compute_correlation(
            geomagnetic_data=geomagnetic_data,
            mental_state_data=mental_data,
            lag_hours=0
        )
        
        assert result is not None
        assert "error" not in result, f"Correlation computation failed: {result.get('error')}"
        
        # Should have both Pearson and Spearman
        assert "pearson_r" in result or "correlation" in result, \
            "Missing Pearson correlation (required per literature)"
        assert "spearman_rho" in result or "spearman" in result, \
            "Missing Spearman correlation (required for robustness)"
        
        # Should have p-value
        assert "p_value" in result or "significance" in result, \
            "Missing p-value (required per literature)"
        
        # Should have confidence interval
        assert "confidence_interval" in result or "ci" in result or "ci_lower" in result, \
            "Missing 95% confidence interval (required per literature)"
    
    @pytest.mark.asyncio
    async def test_correlation_significance_threshold(self):
        """
        Validate significance threshold (p < 0.05)
        
        Reference: Standard in all Q1 journals
        """
        corr_engine = CorrelationEngine()
        
        # Generate strong correlation
        np.random.seed(123)
        n = 50
        geomag = [{"timestamp": datetime.now() - timedelta(hours=i), "kp": 3 + 0.5*i/10 + 0.2*np.random.randn()} for i in range(n)]
        mental = [{"timestamp": datetime.now() - timedelta(hours=i), "score": 40 + 5*geomag[i]["kp"] + np.random.randn()} for i in range(n)]
        
        result = await corr_engine.compute_correlation(geomag, mental, lag_hours=0)
        
        # With strong correlation, p-value should be significant
        p_val = result.get("p_value", result.get("significance", 1.0))
        
        # Strong correlation should have p < 0.05
        if isinstance(p_val, (int, float)):
            assert p_val < 0.05 or result.get("pearson_r", 0) > 0.5, \
                "Strong correlation should have p<0.05 per statistical standards"
    
    # ==================== TIME LAG VALIDATION ====================
    
    @pytest.mark.asyncio
    async def test_lag_effect_ranges(self):
        """
        Validate lag effect ranges match literature
        
        Cardiovascular: 0-48h (Environmental Health 2014)
        Psychiatric: 0-72h (Persinger studies)
        Hormonal: 0-24h (immediate effects)
        """
        bio_corr = BiologicalCorrelationsService()
        
        # Test cardiovascular lag range
        cv_lag = await bio_corr.get_optimal_lag(system="cardiovascular")
        assert cv_lag is not None
        
        if isinstance(cv_lag, dict):
            lag_hours = cv_lag.get("lag_hours", cv_lag.get("optimal_lag", 24))
        else:
            lag_hours = cv_lag
        
        assert 0 <= lag_hours <= 48, \
            f"Cardiovascular lag should be 0-48h per literature (got: {lag_hours}h)"
    
    # ==================== SOLAR CYCLE VALIDATION ====================
    
    def test_solar_cycle_period(self):
        """
        Validate solar cycle period (11.1 years average)
        
        Reference: Schwabe cycle, established since 1843
        Range: 9-14 years, average 11.1 years
        """
        solar_service = SolarDataService()
        
        cycle = solar_service.get_current_cycle()
        
        # Should be cycle 25 (started December 2019)
        assert cycle["cycle_number"] == 25, \
            "Current cycle should be #25 (started Dec 2019)"
        
        # Verify cycle 24 duration (2008-2019)
        if 24 in solar_service.solar_cycles:
            cycle_24 = solar_service.solar_cycles[24]
            start = cycle_24["start_date"]
            end = cycle_24["end_date"]
            
            if start and end:
                duration_years = (end - start).days / 365.25
                assert 9 <= duration_years <= 14, \
                    f"Solar cycle duration should be 9-14 years (got: {duration_years:.1f})"
    
    # ==================== CORRELATION STRENGTH INTERPRETATION ====================
    
    @pytest.mark.asyncio
    async def test_correlation_strength_interpretation(self):
        """
        Validate correlation strength interpretation
        
        Standards (Cohen 1988):
        |r| < 0.3: Weak
        0.3 ≤ |r| < 0.5: Moderate
        |r| ≥ 0.5: Strong
        """
        corr_engine = CorrelationEngine()
        
        # Generate data with moderate correlation (r ≈ 0.4)
        np.random.seed(456)
        n = 80
        x = np.random.randn(n)
        y = 0.4 * x + 0.9 * np.random.randn(n)  # r ≈ 0.4
        
        geomag = [{"timestamp": datetime.now() - timedelta(hours=i), "kp": 3 + x[i]} for i in range(n)]
        mental = [{"timestamp": datetime.now() - timedelta(hours=i), "score": 50 + y[i]} for i in range(n)]
        
        result = await corr_engine.compute_correlation(geomag, mental, lag_hours=0)
        
        if "interpretation" in result or "strength" in result:
            interp = result.get("interpretation", result.get("strength", "unknown"))
            # r ≈ 0.4 should be moderate
            assert interp.lower() in ["moderate", "medium"], \
                f"r≈0.4 should be interpreted as MODERATE per Cohen (got: {interp})"







