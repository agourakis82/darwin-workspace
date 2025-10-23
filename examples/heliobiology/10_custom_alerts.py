"""
Example 10: Custom Alert System

Create a custom alerting system with email/SMS notifications.
Use case: Automated patient notification system
"""

import asyncio
from darwin.backend.kec_unified_api.app.plugins.heliobiology.services.noaa_client import NOAAClient
from darwin.backend.kec_unified_api.app.plugins.heliobiology.services.solar_effects_predictor import SolarEffectsPredictorService


class HelioAlertSystem:
    """Custom alert system for heliobiology events"""
    
    def __init__(self):
        self.alert_rules = {
            "kp_high": {"threshold": 6.0, "action": "notify_high_risk"},
            "kp_critical": {"threshold": 8.0, "action": "notify_emergency"},
            "ssn_high": {"threshold": 100, "action": "notify_activity"},
        }
    
    async def check_alerts(self):
        """Check all alert conditions"""
        
        print("🔔 Alert System Check")
        print("=" * 60)
        
        noaa = NOAAClient()
        predictor = SolarEffectsPredictorService()
        
        try:
            # Get current data
            kp_data = await noaa.get_current_kp_index()
            
            if "error" in kp_data:
                print("  ⚠️  Unable to fetch space weather data")
                return
            
            kp = kp_data['kp_index']
            
            # Check alert rules
            alerts_triggered = []
            
            if kp >= self.alert_rules["kp_critical"]["threshold"]:
                alerts_triggered.append({
                    "level": "CRITICAL",
                    "message": f"CRITICAL: Kp={kp:.1f} - Emergency protocols",
                    "action": "notify_emergency"
                })
            elif kp >= self.alert_rules["kp_high"]["threshold"]:
                alerts_triggered.append({
                    "level": "HIGH",
                    "message": f"HIGH ALERT: Kp={kp:.1f} - Monitor at-risk patients",
                    "action": "notify_high_risk"
                })
            
            # Display alerts
            print(f"\nCurrent Kp: {kp:.1f}")
            
            if alerts_triggered:
                print(f"\n🚨 {len(alerts_triggered)} ALERT(S) TRIGGERED:")
                for alert in alerts_triggered:
                    print(f"\n  [{alert['level']}] {alert['message']}")
                    print(f"  Action: {alert['action']}")
                    
                    # In production: send email/SMS here
                    print(f"  📧 Notification sent to healthcare team")
            else:
                print("\n✅ No alerts - conditions normal")
            
            # Patient-specific alerts
            print("\n👥 Patient-Specific Alerts:")
            
            high_risk_patients = [
                {"id": "P001", "name": "John Doe", "age": 68, "conditions": ["cardiovascular_disease"]}
            ]
            
            solar_forecast = {
                "sunspot_number": 90,
                "geomagnetic_activity": kp,
                "solar_flux": 150
            }
            
            for patient in high_risk_patients:
                profile = {
                    "age": patient["age"],
                    "gender": "male",
                    "health_conditions": patient["conditions"],
                    "medications": [],
                    "lifestyle_factors": []
                }
                
                forecast = predictor.predict_solar_effects(solar_forecast, profile, "3_days")
                
                if forecast.overall_risk_level.value in ["high", "critical"]:
                    print(f"\n  🔴 {patient['name']} ({patient['id']})")
                    print(f"     Risk: {forecast.overall_risk_level.value.upper()}")
                    print(f"     📞 Contact patient for monitoring")
        
        finally:
            await noaa.close()


async def main():
    """Main entry point"""
    
    print("🔔 DARWIN Heliobiology Custom Alert System\n")
    
    alert_system = HelioAlertSystem()
    await alert_system.check_alerts()
    
    print("\n" + "=" * 60)
    print("✅ Alert check complete!")
    print("\n💡 In production:")
    print("   • Schedule this to run hourly")
    print("   • Integrate with email/SMS gateway")
    print("   • Log all alerts to database")
    print("   • Create web dashboard for monitoring")


if __name__ == "__main__":
    asyncio.run(main())
