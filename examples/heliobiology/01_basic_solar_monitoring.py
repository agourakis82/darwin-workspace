"""
Example 01: Basic Solar Activity Monitoring

This example demonstrates how to:
1. Monitor current solar activity
2. Retrieve Kp index and solar wind data
3. Get a comprehensive space weather report
4. Display alerts based on activity levels

Use case: Daily monitoring of space weather conditions
"""

import asyncio
from datetime import datetime
from darwin.backend.kec_unified_api.app.plugins.heliobiology.services.noaa_client import NOAAClient


async def monitor_solar_activity():
    """Monitor current solar activity and display a report"""
    
    print("="*80)
    print("🌞 DARWIN Heliobiology - Solar Activity Monitor")
    print("="*80)
    print()
    
    # Initialize NOAA client
    client = NOAAClient()
    
    try:
        # 1. Get current Kp index
        print("📊 Current Geomagnetic Activity:")
        print("-" * 40)
        
        kp_data = await client.get_current_kp_index()
        
        if "error" not in kp_data:
            print(f"  Kp Index: {kp_data['kp_index']:.1f}")
            print(f"  Scale: {kp_data['kp_scale']}")
            print(f"  Timestamp: {kp_data['timestamp']}")
            print(f"  Source: {kp_data['source']}")
            
            # Alert based on Kp level
            kp = kp_data['kp_index']
            if kp >= 7:
                print(f"  ⚠️  ALERT: STRONG geomagnetic storm! (Kp={kp:.1f})")
                print("     Health impact expected - monitor symptoms closely")
            elif kp >= 5:
                print(f"  ⚠️  WARNING: Active geomagnetic conditions (Kp={kp:.1f})")
                print("     Sensitive individuals may experience effects")
            elif kp >= 3:
                print(f"  ℹ️  INFO: Unsettled conditions (Kp={kp:.1f})")
            else:
                print(f"  ✅ QUIET: Minimal geomagnetic activity (Kp={kp:.1f})")
        else:
            print(f"  ❌ Error: {kp_data['error']}")
        
        print()
        
        # 2. Get current solar wind conditions
        print("💨 Current Solar Wind:")
        print("-" * 40)
        
        wind_data = await client.get_current_solar_wind()
        
        if "error" not in wind_data:
            print(f"  Density: {wind_data.get('density_cm3', 'N/A')} particles/cm³")
            print(f"  Speed: {wind_data.get('speed_km_s', 'N/A')} km/s")
            print(f"  Temperature: {wind_data.get('temperature_k', 'N/A'):,} K")
            print(f"  Source: {wind_data.get('source', 'N/A')}")
            
            # Interpret solar wind speed
            speed = wind_data.get('speed_km_s', 0)
            if speed > 600:
                print(f"  ⚠️  HIGH SPEED solar wind! May enhance geomagnetic effects")
            elif speed > 500:
                print(f"  ℹ️  Elevated solar wind speed")
            else:
                print(f"  ✅ Normal solar wind conditions")
        else:
            print(f"  ❌ Error: {wind_data['error']}")
        
        print()
        
        # 3. Get comprehensive 7-day space weather report
        print("📋 7-Day Space Weather Summary:")
        print("-" * 40)
        
        comprehensive = await client.get_comprehensive_space_weather(days=7)
        
        summary = comprehensive.get('summary', {})
        print(f"  Alert Level: {summary.get('current_alert_level', 'N/A')}")
        print(f"  Solar Flares (7 days): {summary.get('recent_flare_count', 0)}")
        print(f"  Geomagnetic Storms (7 days): {summary.get('recent_storm_count', 0)}")
        print(f"  Max Kp Observed: {summary.get('max_kp_observed', 0):.1f}")
        print()
        print(f"  Interpretation:")
        print(f"  {summary.get('interpretation', 'No interpretation available')}")
        
        print()
        print("="*80)
        print("✅ Monitoring complete!")
        print("💡 Tip: Run this daily to track space weather patterns")
        print("="*80)
        
    finally:
        await client.close()


async def monitor_with_history():
    """Monitor current activity with 7-day historical context"""
    
    print("\n" + "="*80)
    print("📊 7-Day Kp Index History")
    print("="*80)
    print()
    
    client = NOAAClient()
    
    try:
        history = await client.get_kp_history(days=7)
        
        if history:
            print(f"  Total readings: {len(history)}")
            print()
            print("  Recent activity:")
            
            # Show last 10 readings
            for reading in history[-10:]:
                timestamp = reading.get('timestamp', 'N/A')
                kp = reading.get('kp_index', 0)
                scale = reading.get('kp_scale', 'N/A')
                
                # Visual indicator
                if kp >= 5:
                    indicator = "🔴"
                elif kp >= 3:
                    indicator = "🟡"
                else:
                    indicator = "🟢"
                
                print(f"  {indicator} {timestamp}: Kp={kp:.1f} ({scale})")
            
            # Calculate statistics
            kp_values = [r['kp_index'] for r in history if 'kp_index' in r]
            if kp_values:
                avg_kp = sum(kp_values) / len(kp_values)
                max_kp = max(kp_values)
                print()
                print(f"  📈 Statistics:")
                print(f"     Average Kp: {avg_kp:.2f}")
                print(f"     Maximum Kp: {max_kp:.1f}")
                print(f"     Readings with Kp≥5: {sum(1 for k in kp_values if k >= 5)}")
        else:
            print("  No history data available")
        
    finally:
        await client.close()


def main():
    """Main entry point"""
    print("\n🌞 Starting DARWIN Heliobiology Solar Monitor\n")
    
    # Run monitoring
    asyncio.run(monitor_solar_activity())
    
    # Show historical context
    asyncio.run(monitor_with_history())
    
    print("\n✅ Monitoring session complete!\n")


if __name__ == "__main__":
    main()






