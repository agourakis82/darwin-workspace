"""
Example 06: Solar Flare Tracking & Alerts

Track solar flares and get alerts for significant events.
Use case: Automated flare monitoring and notification system
"""

import asyncio
from darwin.backend.kec_unified_api.app.plugins.heliobiology.services.noaa_client import NOAAClient


async def track_solar_flares():
    """Track solar flares over last 7 days"""
    
    print("🌟 Solar Flare Tracking System")
    print("=" * 60)
    
    client = NOAAClient()
    
    try:
        # Get recent flares
        flares = await client.get_solar_flares("2025-01-01", "2025-01-07")
        
        print(f"\nTotal Flares: {len(flares)}")
        
        # Classify by magnitude
        by_class = {}
        for flare in flares:
            class_type = flare.get('class_type', 'Unknown')[:1]  # X, M, C, B, A
            by_class[class_type] = by_class.get(class_type, 0) + 1
        
        print("\nFlare Classification:")
        for cls in ['X', 'M', 'C', 'B', 'A']:
            if cls in by_class:
                icon = "🔴" if cls == 'X' else "🟡" if cls == 'M' else "🟢"
                print(f"  {icon} Class {cls}: {by_class[cls]}")
        
        # Show major events (X and M class)
        major = [f for f in flares if f.get('class_type', '')[0] in ['X', 'M']]
        
        if major:
            print(f"\n⚠️  {len(major)} MAJOR FLARES detected:")
            for flare in major[:5]:
                print(f"  • {flare.get('class_type')}: {flare.get('peak_time')}")
                print(f"    Location: {flare.get('source_location', 'Unknown')}")
        
    finally:
        await client.close()


if __name__ == "__main__":
    asyncio.run(track_solar_flares())
