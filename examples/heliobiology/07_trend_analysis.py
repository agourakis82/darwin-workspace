"""
Example 07: Long-term Trend Analysis

Analyze long-term trends in solar activity and health correlations.
Use case: Research and epidemiological studies
"""

import asyncio
import numpy as np
from datetime import datetime, timedelta
from darwin.backend.kec_unified_api.app.plugins.heliobiology.services.mental_state_analyzer import MentalStateAnalyzer


async def analyze_trends():
    """Analyze long-term trends"""
    
    print("📈 Long-term Trend Analysis")
    print("=" * 60)
    
    analyzer = MentalStateAnalyzer()
    
    # Simulate 90 days of data
    data = []
    base = datetime(2024, 10, 1)
    
    for i in range(90):
        # Increasing trend with noise
        value = 5.0 + (i / 30) + np.random.normal(0, 0.5)
        data.append({
            "timestamp": (base + timedelta(days=i)).isoformat(),
            "value": value
        })
    
    # Generate time series
    ts = analyzer._generate_time_series(data)
    
    # Detect patterns
    patterns = await analyzer._detect_patterns(ts)
    
    print(f"\nPeriod: {90} days")
    print(f"Data points: {len(ts)}")
    print(f"\nTrend: {patterns['trend'].upper()}")
    
    if patterns['trend'] == 'increasing':
        print("  ⚠️  Deteriorating condition detected")
        print("  Recommendation: Clinical intervention")
    elif patterns['trend'] == 'decreasing':
        print("  ✅ Improvement trend detected")
    
    # Statistics
    stats = analyzer._compute_statistics(ts)
    print(f"\nStatistics:")
    print(f"  Mean: {stats['mean']:.2f}")
    print(f"  Std: {stats['std']:.2f}")
    print(f"  Range: [{stats['min']:.2f}, {stats['max']:.2f}]")


if __name__ == "__main__":
    asyncio.run(analyze_trends())
