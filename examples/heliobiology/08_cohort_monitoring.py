"""
Example 08: Multi-Patient Cohort Monitoring

Monitor multiple patients simultaneously and identify population trends.
Use case: Hospital/clinic-wide monitoring
"""

import asyncio
from darwin.backend.kec_unified_api.app.plugins.heliobiology.services.solar_effects_predictor import SolarEffectsPredictorService


async def monitor_cohort():
    """Monitor a cohort of patients"""
    
    print("👥 Multi-Patient Cohort Monitoring")
    print("=" * 60)
    
    predictor = SolarEffectsPredictorService()
    
    # Cohort of 5 patients
    cohort = [
        {"id": "P001", "age": 68, "gender": "male", "conditions": ["cardiovascular_disease"]},
        {"id": "P002", "age": 45, "gender": "female", "conditions": ["migraine"]},
        {"id": "P003", "age": 72, "gender": "female", "conditions": ["cardiovascular_disease", "migraine"]},
        {"id": "P004", "age": 55, "gender": "male", "conditions": []},
        {"id": "P005", "age": 38, "gender": "female", "conditions": ["mental_health_conditions"]},
    ]
    
    # Current solar conditions
    solar = {
        "sunspot_number": 110,
        "geomagnetic_activity": 6.5,
        "solar_flux": 180
    }
    
    print(f"\nCohort Size: {len(cohort)}")
    print(f"Solar Activity: SSN={solar['sunspot_number']}, Kp={solar['geomagnetic_activity']}")
    print("\nPatient Risk Assessment:")
    print()
    
    high_risk_count = 0
    
    for patient in cohort:
        profile = {
            "age": patient["age"],
            "gender": patient["gender"],
            "health_conditions": patient["conditions"],
            "medications": [],
            "lifestyle_factors": []
        }
        
        forecast = predictor.predict_solar_effects(solar, profile, "3_days")
        
        risk = forecast.overall_risk_level.value
        
        if risk in ["high", "critical"]:
            icon = "🔴"
            high_risk_count += 1
        elif risk == "moderate":
            icon = "🟡"
        else:
            icon = "🟢"
        
        print(f"  {icon} {patient['id']}: {risk.upper()}")
        print(f"     Age: {patient['age']}, Conditions: {', '.join(patient['conditions']) or 'None'}")
        print()
    
    print(f"\n📊 Cohort Summary:")
    print(f"  High/Critical Risk: {high_risk_count}/{len(cohort)} ({100*high_risk_count/len(cohort):.0f}%)")
    
    if high_risk_count > 0:
        print(f"\n  ⚠️  Recommendation: Increase monitoring for {high_risk_count} patients")


if __name__ == "__main__":
    asyncio.run(monitor_cohort())
