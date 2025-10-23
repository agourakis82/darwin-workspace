"""
Example 02: Personalized Health Risk Prediction

This example demonstrates how to:
1. Create an individual health profile
2. Generate a personalized health forecast
3. Get risk assessments for different biological systems
4. Receive tailored mitigation strategies

Use case: Personalized health monitoring for at-risk individuals
"""

import asyncio
from datetime import datetime
from darwin.backend.kec_unified_api.app.plugins.heliobiology.services.solar_effects_predictor import (
    SolarEffectsPredictorService
)


def create_patient_profile(age, gender, conditions=None, medications=None, lifestyle=None):
    """Create a patient profile for prediction"""
    return {
        "age": age,
        "gender": gender,
        "health_conditions": conditions or [],
        "medications": medications or [],
        "lifestyle_factors": lifestyle or []
    }


async def predict_health_risks():
    """Predict health risks based on solar forecast"""
    
    print("="*80)
    print("🏥 DARWIN Heliobiology - Personalized Health Risk Prediction")
    print("="*80)
    print()
    
    # Initialize predictor
    predictor = SolarEffectsPredictorService()
    
    # Example patient profiles
    profiles = {
        "healthy_adult": create_patient_profile(
            age=35,
            gender="male",
            conditions=[],
            medications=[],
            lifestyle=[]
        ),
        "elderly_cardiac": create_patient_profile(
            age=72,
            gender="female",
            conditions=["cardiovascular_disease"],
            medications=["anticoagulants", "antihypertensives"],
            lifestyle=["high_stress"]
        ),
        "migraine_patient": create_patient_profile(
            age=42,
            gender="female",
            conditions=["migraine", "mental_health_conditions"],
            medications=["psychiatric_medications"],
            lifestyle=["poor_sleep"]
        )
    }
    
    # Example solar forecasts (in real use, get from NOAAClient)
    forecasts = {
        "quiet": {
            "sunspot_number": 20,
            "geomagnetic_activity": 2.0,
            "solar_flux": 90
        },
        "active": {
            "sunspot_number": 80,
            "geomagnetic_activity": 5.5,
            "solar_flux": 150
        },
        "storm": {
            "sunspot_number": 150,
            "geomagnetic_activity": 8.0,
            "solar_flux": 220,
            "solar_wind_speed": 650
        }
    }
    
    # Scenario 1: Healthy adult during active conditions
    print("📊 SCENARIO 1: Healthy Adult - Active Solar Conditions")
    print("-" * 80)
    
    forecast1 = predictor.predict_solar_effects(
        forecasts["active"],
        profiles["healthy_adult"],
        "7_days"
    )
    
    print(f"  Overall Risk Level: {forecast1.overall_risk_level.value.upper()}")
    print(f"  Confidence Score: {forecast1.confidence_score:.1%}")
    print()
    print("  System-Specific Risks:")
    for system, risk in forecast1.system_specific_risks.items():
        print(f"    • {system.replace('_', ' ').title()}: {risk.value.upper()}")
    
    print()
    print("  Top Preventive Measures:")
    for i, measure in enumerate(forecast1.preventive_measures[:5], 1):
        print(f"    {i}. {measure}")
    
    print()
    print()
    
    # Scenario 2: Elderly cardiac patient during storm
    print("📊 SCENARIO 2: Elderly Cardiac Patient - Geomagnetic Storm")
    print("-" * 80)
    
    forecast2 = predictor.predict_solar_effects(
        forecasts["storm"],
        profiles["elderly_cardiac"],
        "3_days"
    )
    
    print(f"  Overall Risk Level: {forecast2.overall_risk_level.value.upper()}")
    print(f"  Confidence Score: {forecast2.confidence_score:.1%}")
    print()
    
    if forecast2.overall_risk_level.value in ["high", "critical"]:
        print("  ⚠️  HIGH RISK ALERT!")
        print()
    
    print("  System-Specific Risks:")
    for system, risk in forecast2.system_specific_risks.items():
        icon = "🔴" if risk.value in ["high", "critical"] else "🟡" if risk.value == "moderate" else "🟢"
        print(f"    {icon} {system.replace('_', ' ').title()}: {risk.value.upper()}")
    
    print()
    print("  Preventive Measures:")
    for i, measure in enumerate(forecast2.preventive_measures[:7], 1):
        print(f"    {i}. {measure}")
    
    if forecast2.emergency_preparedness:
        print()
        print("  Emergency Preparedness:")
        for i, prep in enumerate(forecast2.emergency_preparedness[:5], 1):
            print(f"    ⚠️  {i}. {prep}")
    
    print()
    print()
    
    # Scenario 3: Migraine patient - comparison across conditions
    print("📊 SCENARIO 3: Migraine Patient - Risk Comparison")
    print("-" * 80)
    
    scenarios = [
        ("Quiet", forecasts["quiet"]),
        ("Active", forecasts["active"]),
        ("Storm", forecasts["storm"])
    ]
    
    print(f"  Patient: 42-year-old female with migraine & mental health conditions")
    print()
    print("  Risk Level by Solar Activity:")
    print()
    
    for scenario_name, solar_forecast in scenarios:
        forecast = predictor.predict_solar_effects(
            solar_forecast,
            profiles["migraine_patient"],
            "7_days"
        )
        
        neuro_risk = forecast.system_specific_risks.get("neurological", "N/A")
        mental_risk = forecast.system_specific_risks.get("mental_health", "N/A")
        
        # Visual indicators
        if isinstance(neuro_risk, object) and hasattr(neuro_risk, 'value'):
            risk_val = neuro_risk.value
            if risk_val in ["high", "critical"]:
                icon = "🔴"
            elif risk_val == "moderate":
                icon = "🟡"
            else:
                icon = "🟢"
        else:
            icon = "⚪"
            risk_val = "unknown"
        
        print(f"  {icon} {scenario_name} Conditions:")
        print(f"     Overall: {forecast.overall_risk_level.value.upper()}")
        print(f"     Neurological: {risk_val.upper() if risk_val != 'unknown' else 'N/A'}")
        print(f"     Predicted Effects: {len(forecast.predicted_effects)}")
        print()
    
    print()
    print("="*80)
    print("✅ Prediction complete!")
    print("💡 Tip: Use 3-day forecasts for short-term planning,")
    print("        7-day forecasts for weekly health management")
    print("="*80)


async def detailed_prediction_example():
    """Show detailed prediction with all components"""
    
    print("\n" + "="*80)
    print("🔬 Detailed Prediction Example")
    print("="*80)
    print()
    
    predictor = SolarEffectsPredictorService()
    
    # High-risk profile
    profile = create_patient_profile(
        age=65,
        gender="male",
        conditions=["cardiovascular_disease", "neurological_disorders"],
        medications=["anticoagulants"],
        lifestyle=["high_stress", "poor_sleep"]
    )
    
    # Storm conditions
    solar_forecast = {
        "sunspot_number": 130,
        "geomagnetic_activity": 7.5,
        "solar_flux": 200,
        "solar_wind_speed": 680
    }
    
    forecast = predictor.predict_solar_effects(
        solar_forecast,
        profile,
        "3_days"
    )
    
    print("📋 Complete Health Forecast:")
    print("-" * 80)
    print()
    print(f"  Period: {forecast.forecast_period}")
    print(f"  Generated: {forecast.forecast_date.strftime('%Y-%m-%d %H:%M')}")
    print(f"  Overall Risk: {forecast.overall_risk_level.value.upper()}")
    print(f"  Confidence: {forecast.confidence_score:.1%}")
    print()
    
    print("  Predicted Effects (Top 5):")
    for i, effect in enumerate(forecast.predicted_effects[:5], 1):
        print(f"\n  {i}. {effect.predicted_effect}")
        print(f"     System: {effect.biological_system.value}")
        print(f"     Magnitude: {effect.effect_magnitude:.2f}")
        print(f"     Risk: {effect.risk_level.value.upper()}")
        print(f"     Confidence: {effect.confidence.value.upper()}")
        
        if effect.mitigation_strategies:
            print(f"     Mitigation:")
            for strategy in effect.mitigation_strategies[:2]:
                print(f"       • {strategy}")
    
    print()
    print("="*80)


def main():
    """Main entry point"""
    print("\n🏥 Starting DARWIN Heliobiology Health Predictor\n")
    
    # Run predictions
    asyncio.run(predict_health_risks())
    
    # Show detailed example
    asyncio.run(detailed_prediction_example())
    
    print("\n✅ Prediction session complete!\n")


if __name__ == "__main__":
    main()






