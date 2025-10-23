"""
Example 05: Complete Clinical Workflow

Integrated example showing a complete clinical workflow:
1. Get current space weather
2. Analyze patient's mental state
3. Calculate health risks
4. Generate personalized recommendations
5. Create monitoring plan

Use case: Daily clinical assessment for at-risk patients
"""

import asyncio
from datetime import datetime
from darwin.backend.kec_unified_api.app.plugins.heliobiology.services.noaa_client import NOAAClient
from darwin.backend.kec_unified_api.app.plugins.heliobiology.services.solar_effects_predictor import (
    SolarEffectsPredictorService
)


async def complete_clinical_assessment():
    """Complete clinical assessment workflow"""
    
    print("="*80)
    print("🏥 DARWIN Heliobiology - Complete Clinical Assessment")
    print("="*80)
    print()
    
    # Patient information
    patient = {
        "id": "P001",
        "name": "John Doe",
        "age": 68,
        "gender": "male",
        "conditions": ["cardiovascular_disease", "migraine"],
        "medications": ["anticoagulants"]
    }
    
    print(f"📋 Patient: {patient['name']} (ID: {patient['id']})")
    print(f"   Age: {patient['age']}, Conditions: {', '.join(patient['conditions'])}")
    print()
    
    # STEP 1: Get current space weather
    print("STEP 1: Current Space Weather Assessment")
    print("-" * 80)
    
    noaa = NOAAClient()
    
    try:
        kp_data = await noaa.get_current_kp_index()
        wind_data = await noaa.get_current_solar_wind()
        
        if "error" not in kp_data:
            kp = kp_data['kp_index']
            print(f"  Kp Index: {kp:.1f} ({kp_data['kp_scale']})")
            
            if kp >= 5:
                print(f"  ⚠️  ALERT: Elevated geomagnetic activity detected!")
            else:
                print(f"  ✅ Normal geomagnetic conditions")
        
        if "error" not in wind_data:
            speed = wind_data.get('speed_km_s', 0)
            print(f"  Solar Wind: {speed} km/s")
        
        print()
        
        # STEP 2: Risk Assessment
        print("STEP 2: Personalized Health Risk Assessment")
        print("-" * 80)
        
        predictor = SolarEffectsPredictorService()
        
        # Create forecast (use real data in production)
        solar_forecast = {
            "sunspot_number": 90,
            "geomagnetic_activity": kp if "error" not in kp_data else 4.0,
            "solar_wind_speed": speed if "error" not in wind_data else 450
        }
        
        # Create patient profile
        profile = {
            "age": patient["age"],
            "gender": patient["gender"],
            "health_conditions": patient["conditions"],
            "medications": patient["medications"],
            "lifestyle_factors": []
        }
        
        forecast = predictor.predict_solar_effects(
            solar_forecast,
            profile,
            "3_days"
        )
        
        print(f"  Overall Risk: {forecast.overall_risk_level.value.upper()}")
        print(f"  Confidence: {forecast.confidence_score:.0%}")
        print()
        
        print("  System-Specific Risks:")
        for system, risk in list(forecast.system_specific_risks.items())[:4]:
            icon = "🔴" if risk.value in ["high", "critical"] else "🟡" if risk.value == "moderate" else "🟢"
            print(f"    {icon} {system.replace('_', ' ').title()}: {risk.value.upper()}")
        
        print()
        
        # STEP 3: Recommendations
        print("STEP 3: Clinical Recommendations")
        print("-" * 80)
        
        print("  Preventive Measures:")
        for i, measure in enumerate(forecast.preventive_measures[:5], 1):
            print(f"    {i}. {measure}")
        
        if forecast.emergency_preparedness:
            print()
            print("  Emergency Preparedness:")
            for i, prep in enumerate(forecast.emergency_preparedness[:3], 1):
                print(f"    ⚠️  {i}. {prep}")
        
        print()
        
        # STEP 4: Monitoring Plan
        print("STEP 4: Monitoring Plan (Next 3 Days)")
        print("-" * 80)
        
        if forecast.overall_risk_level.value in ["high", "critical"]:
            monitoring_freq = "Every 4 hours"
            vital_signs = "Blood pressure, heart rate, oxygen saturation"
        elif forecast.overall_risk_level.value == "moderate":
            monitoring_freq = "Every 8 hours"
            vital_signs = "Blood pressure, heart rate"
        else:
            monitoring_freq = "Every 12 hours"
            vital_signs = "Blood pressure"
        
        print(f"  Monitoring Frequency: {monitoring_freq}")
        print(f"  Vital Signs: {vital_signs}")
        print(f"  Symptoms to Track: Headache, chest pain, palpitations")
        print()
        
        # STEP 5: Clinical Actions
        print("STEP 5: Recommended Clinical Actions")
        print("-" * 80)
        
        if forecast.overall_risk_level.value == "critical":
            print("  🔴 URGENT:")
            print("    • Schedule immediate medical evaluation")
            print("    • Consider temporary hospitalization")
            print("    • Increase medication monitoring")
        elif forecast.overall_risk_level.value == "high":
            print("  ⚠️  HIGH PRIORITY:")
            print("    • Schedule medical appointment within 24h")
            print("    • Increase monitoring frequency")
            print("    • Patient education on warning signs")
        elif forecast.overall_risk_level.value == "moderate":
            print("  🟡 MODERATE PRIORITY:")
            print("    • Continue routine monitoring")
            print("    • Educate patient on symptoms")
            print("    • Follow up in 3 days")
        else:
            print("  ✅ STANDARD CARE:")
            print("    • Continue regular follow-up")
            print("    • Standard monitoring protocol")
        
        print()
        print("="*80)
        print("✅ Clinical assessment complete!")
        print(f"📅 Next assessment: {(datetime.now()).strftime('%Y-%m-%d %H:%M')}")
        print("="*80)
        
    finally:
        await noaa.close()


def main():
    """Main entry point"""
    print("\n🏥 Starting DARWIN Complete Clinical Workflow\n")
    
    asyncio.run(complete_clinical_assessment())
    
    print("\n✅ Workflow complete!\n")
    print("💡 This workflow integrates:")
    print("   • Real-time space weather (NOAA/NASA)")
    print("   • Personalized risk assessment")
    print("   • Evidence-based recommendations")
    print("   • Clinical action planning")
    print()


if __name__ == "__main__":
    main()






