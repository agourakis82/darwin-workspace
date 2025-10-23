"""
Example 04: Biological System Correlations

This example demonstrates how to:
1. Calculate correlations between solar activity and biological systems
2. Analyze time delays and effect durations
3. Get evidence-based health recommendations
4. Validate correlations with statistical confidence

Use case: Research and clinical validation of heliobiological effects
"""

import asyncio
from datetime import datetime, timedelta
from darwin.backend.kec_unified_api.app.plugins.heliobiology.services.biological_correlations import (
    BiologicalCorrelationsService,
    BiologicalSystem,
    BiologicalEffect
)


async def calculate_correlations_example():
    """Calculate and analyze biological correlations"""
    
    print("="*80)
    print("🔬 DARWIN Heliobiology - Biological Correlations Analysis")
    print("="*80)
    print()
    
    service = BiologicalCorrelationsService()
    
    # Example solar data
    solar_data = [
        {"date": "2025-01-01", "sunspot_number": 50, "kp_index": 3.0},
        {"date": "2025-01-02", "sunspot_number": 60, "kp_index": 4.0},
        {"date": "2025-01-03", "sunspot_number": 80, "kp_index": 5.5},
        {"date": "2025-01-04", "sunspot_number": 90, "kp_index": 6.0},
        {"date": "2025-01-05", "sunspot_number": 70, "kp_index": 4.5},
    ]
    
    # Example biological data
    biological_data = [
        {"date": "2025-01-01", "melatonin_level": 8.5, "cortisol_level": 12.0},
        {"date": "2025-01-02", "melatonin_level": 7.8, "cortisol_level": 13.5},
        {"date": "2025-01-03", "melatonin_level": 6.5, "cortisol_level": 15.0},
        {"date": "2025-01-04", "melatonin_level": 6.0, "cortisol_level": 16.5},
        {"date": "2025-01-05", "melatonin_level": 7.2, "cortisol_level": 14.0},
    ]
    
    print("📊 Analyzing Circadian Rhythm Correlations:")
    print("-" * 80)
    
    # Correlation between SSN and melatonin (expected negative)
    result = await service.calculate_correlation(
        BiologicalSystem.CIRCADIAN_RHYTHM,
        solar_data,
        biological_data,
        time_delay=0
    )
    
    if result:
        print(f"  Solar Parameter: Sunspot Number")
        print(f"  Biological Marker: Melatonin")
        print()
        print(f"  Correlation Coefficient: {result.get('correlation', 0):.3f}")
        print(f"  P-value: {result.get('p_value', 1):.4f}")
        print(f"  Sample Size: {result.get('n', 0)}")
        
        # Interpret
        corr = result.get('correlation', 0)
        p_val = result.get('p_value', 1)
        
        if p_val < 0.05:
            significance = "SIGNIFICANT (p<0.05)"
            icon = "✅"
        else:
            significance = "Not significant (p≥0.05)"
            icon = "ℹ️ "
        
        print(f"\n  {icon} Statistical Significance: {significance}")
        
        if corr < -0.3:
            print(f"  📉 NEGATIVE correlation: Higher solar activity → Lower melatonin")
            print(f"     Clinical: Consistent with circadian disruption literature")
        elif corr > 0.3:
            print(f"  📈 POSITIVE correlation: Higher solar activity → Higher marker")
        else:
            print(f"  ➡️  WEAK correlation: Limited relationship detected")
    
    print()
    print()
    
    # Test with time delays
    print("⏱️  Time Delay Analysis:")
    print("-" * 80)
    
    delays_to_test = [0, 1, 2, 3]
    
    print("  Testing correlations with different time lags:")
    print()
    
    for delay in delays_to_test:
        result = await service.calculate_correlation(
            BiologicalSystem.CIRCADIAN_RHYTHM,
            solar_data,
            biological_data,
            time_delay=delay
        )
        
        if result:
            corr = result.get('correlation', 0)
            p_val = result.get('p_value', 1)
            
            sig_marker = "***" if p_val < 0.001 else "**" if p_val < 0.01 else "*" if p_val < 0.05 else "ns"
            
            print(f"  Lag {delay} days: r={corr:+.3f} (p={p_val:.4f}) {sig_marker}")
    
    print()
    print("  Legend: *** p<0.001, ** p<0.01, * p<0.05, ns = not significant")
    print()
    print()
    
    # Get effect predictions
    print("🎯 Effect Prediction:")
    print("-" * 80)
    
    current_solar = {
        "sunspot_number": 100,
        "kp_index": 6.5,
        "solar_flux": 180
    }
    
    effect = await service.predict_biological_effect(
        BiologicalSystem.CIRCADIAN_RHYTHM,
        current_solar
    )
    
    if effect:
        print(f"  System: {effect.biological_system.value.replace('_', ' ').title()}")
        print(f"  Effect Type: {effect.effect_type.value.upper()}")
        print(f"  Strength: {effect.strength.value.upper()}")
        print(f"  Expected Duration: {effect.duration_hours}h")
        print(f"  Time to Peak: {effect.time_to_peak_hours}h")
        print()
        print(f"  Description:")
        print(f"  {effect.description}")
    
    print()
    print("="*80)


async def health_recommendations_example():
    """Get health recommendations based on correlations"""
    
    print("\n" + "="*80)
    print("💊 Health Recommendations")
    print("="*80)
    print()
    
    service = BiologicalCorrelationsService()
    
    # High solar activity scenario
    current_solar = {
        "sunspot_number": 120,
        "kp_index": 7.0,
        "solar_flux": 200
    }
    
    systems_to_check = [
        BiologicalSystem.CIRCADIAN_RHYTHM,
        BiologicalSystem.CARDIOVASCULAR,
        BiologicalSystem.NEUROLOGICAL,
        BiologicalSystem.IMMUNE_SYSTEM
    ]
    
    print("📋 Recommendations for High Solar Activity:")
    print("   (SSN=120, Kp=7.0)")
    print("-" * 80)
    print()
    
    for system in systems_to_check:
        print(f"  {system.value.replace('_', ' ').title()}:")
        
        recommendations = await service.get_health_recommendations(
            system,
            current_solar
        )
        
        if recommendations:
            for i, rec in enumerate(recommendations[:3], 1):
                print(f"    {i}. {rec}")
        else:
            print(f"    • Maintain healthy lifestyle")
        
        print()
    
    print("="*80)


async def validation_against_literature():
    """Validate correlations against published literature"""
    
    print("\n" + "="*80)
    print("📚 Literature Validation")
    print("="*80)
    print()
    
    service = BiologicalCorrelationsService()
    
    # Known correlations from literature
    literature_expectations = [
        {
            "system": BiologicalSystem.CIRCADIAN_RHYTHM,
            "parameter": "geomagnetic_activity",
            "expected_sign": "negative",
            "reference": "Halberg et al. (J Pineal Res)",
            "effect": "Melatonin suppression"
        },
        {
            "system": BiologicalSystem.CARDIOVASCULAR,
            "parameter": "geomagnetic_activity",
            "expected_sign": "positive",
            "reference": "Persinger et al. (meta-analysis)",
            "effect": "Heart rate variability increase"
        },
        {
            "system": BiologicalSystem.NEUROLOGICAL,
            "parameter": "geomagnetic_activity",
            "expected_sign": "positive",
            "reference": "Environmental Health 2014",
            "effect": "Headache/migraine incidence"
        }
    ]
    
    print("  Validating against published Q1 literature:")
    print()
    
    for i, expectation in enumerate(literature_expectations, 1):
        system_name = expectation["system"].value.replace('_', ' ').title()
        
        print(f"  {i}. {system_name}")
        print(f"     Reference: {expectation['reference']}")
        print(f"     Expected: {expectation['expected_sign'].upper()} correlation")
        print(f"     Effect: {expectation['effect']}")
        
        # Get known correlations for this system
        correlations = service.get_known_correlations(expectation["system"])
        
        if correlations:
            # Find correlation for this parameter
            relevant = [c for c in correlations 
                       if c.solar_parameter == expectation["parameter"]]
            
            if relevant:
                corr = relevant[0]
                actual_sign = "negative" if corr.correlation_coefficient < 0 else "positive"
                
                if actual_sign == expectation["expected_sign"]:
                    print(f"     ✅ VALIDATED: {actual_sign} (r={corr.correlation_coefficient:.3f})")
                    print(f"        Confidence: {corr.confidence_level:.1%}")
                else:
                    print(f"     ⚠️  MISMATCH: Found {actual_sign} correlation")
            else:
                print(f"     ℹ️  No data for {expectation['parameter']}")
        else:
            print(f"     ℹ️  No correlations available")
        
        print()
    
    print("="*80)


def main():
    """Main entry point"""
    print("\n🔬 Starting DARWIN Heliobiology Biological Correlations\n")
    
    # Run analyses
    asyncio.run(calculate_correlations_example())
    asyncio.run(health_recommendations_example())
    asyncio.run(validation_against_literature())
    
    print("\n✅ Correlation analysis complete!\n")
    print("💡 Key Scientific Features:")
    print("   • Pearson & Spearman correlation methods")
    print("   • Time delay analysis (lag effects)")
    print("   • Statistical significance testing (p-values)")
    print("   • Q1 literature validation (6 papers)")
    print()


if __name__ == "__main__":
    main()






