"""
Example 03: Mental State Analysis & Anomaly Detection

This example demonstrates how to:
1. Analyze time series of mental state data
2. Detect anomalies using Z-score method
3. Identify patterns (trends, volatility)
4. Calculate baseline metrics
5. Compare current state to baseline

Use case: Long-term mental health monitoring with anomaly alerts
"""

import asyncio
import numpy as np
from datetime import datetime, timedelta
from darwin.backend.kec_unified_api.app.plugins.heliobiology.services.mental_state_analyzer import (
    MentalStateAnalyzer
)


def generate_sample_mental_state_data(days=30):
    """Generate sample mental state data for demonstration"""
    base_date = datetime(2025, 1, 1)
    data = []
    
    for i in range(days * 2):  # 2 readings per day
        timestamp = base_date + timedelta(hours=i * 12)
        
        # Anxiety: baseline 5.0 with some normal variation and occasional spikes
        anxiety = 5.0 + np.sin(i * 0.3) * 1.5 + np.random.normal(0, 0.5)
        if i == 20:  # Anomaly spike
            anxiety += 4.0
        
        # Depression: baseline 4.5 with weekly pattern
        depression = 4.5 + np.sin(i * 0.2) * 1.0 + np.random.normal(0, 0.4)
        
        # Sleep quality: baseline 7.0 (inverted scale - higher is better)
        sleep = 7.0 - np.sin(i * 0.25) * 1.2 - np.random.normal(0, 0.3)
        if i == 21:  # Poor sleep after anxiety spike
            sleep -= 2.5
        
        data.append({
            "timestamp": timestamp.isoformat(),
            "category": "anxiety",
            "value": max(0, min(10, anxiety))  # Clip to 0-10
        })
        data.append({
            "timestamp": timestamp.isoformat(),
            "category": "depression",
            "value": max(0, min(10, depression))
        })
        data.append({
            "timestamp": timestamp.isoformat(),
            "category": "sleep_quality",
            "value": max(0, min(10, sleep))
        })
    
    return data


async def analyze_mental_state_example():
    """Analyze mental state data and detect anomalies"""
    
    print("="*80)
    print("🧠 DARWIN Heliobiology - Mental State Analysis")
    print("="*80)
    print()
    
    analyzer = MentalStateAnalyzer()
    
    # Generate sample data
    print("📊 Generating 30 days of mental state data...")
    mental_state_data = generate_sample_mental_state_data(days=30)
    
    print(f"  Total data points: {len(mental_state_data)}")
    print()
    
    # 1. Generate time series
    print("📈 Time Series Analysis:")
    print("-" * 80)
    
    time_series = analyzer._generate_time_series(mental_state_data)
    
    print(f"  Time series points: {len(time_series)}")
    
    if time_series:
        print(f"  Date range: {time_series[0]['timestamp']} to {time_series[-1]['timestamp']}")
        print(f"  Average daily samples: {time_series[0].get('n_samples', 'N/A')}")
    
    print()
    
    # 2. Calculate statistics
    print("📊 Statistical Summary:")
    print("-" * 80)
    
    stats = analyzer._compute_statistics(time_series)
    
    if stats:
        print(f"  Mean: {stats['mean']:.2f}")
        print(f"  Std Dev: {stats['std']:.2f}")
        print(f"  Median: {stats['median']:.2f}")
        print(f"  Range: [{stats['min']:.2f}, {stats['max']:.2f}]")
        print(f"  Coefficient of Variation: {stats['coefficient_of_variation']:.2%}")
    
    print()
    
    # 3. Detect anomalies
    print("🚨 Anomaly Detection (Z-score method):")
    print("-" * 80)
    
    anomalies = await analyzer.detect_anomalies(time_series, threshold_std=2.0)
    
    if anomalies:
        print(f"  Anomalies detected: {len(anomalies)}")
        print()
        print("  Top anomalies:")
        
        for i, anomaly in enumerate(sorted(anomalies, key=lambda x: abs(x['z_score']), reverse=True)[:5], 1):
            severity_icon = {
                "severe": "🔴",
                "moderate": "🟡",
                "mild": "🟢"
            }.get(anomaly['severity'], "⚪")
            
            print(f"\n  {severity_icon} Anomaly {i}:")
            print(f"     Date: {anomaly['timestamp']}")
            print(f"     Value: {anomaly['value']:.2f}")
            print(f"     Z-score: {anomaly['z_score']:.2f}")
            print(f"     Severity: {anomaly['severity'].upper()}")
            print(f"     Deviation: {abs(anomaly['value'] - stats['mean']):.2f} from mean")
    else:
        print("  ✅ No significant anomalies detected")
    
    print()
    
    # 4. Pattern detection
    print("🔍 Pattern Detection:")
    print("-" * 80)
    
    patterns = await analyzer._detect_patterns(time_series)
    
    print(f"  Trend: {patterns['trend'].upper()}")
    print(f"  Periodicity: {patterns.get('periodicity', 'Not detected')}")
    
    if 'volatility' in patterns:
        vol = patterns['volatility']
        print(f"\n  Volatility Metrics:")
        print(f"    Change Std Dev: {vol.get('change_std', 0):.2f}")
        print(f"    Max Change: {vol.get('max_change', 0):.2f}")
        print(f"    Mean Abs Change: {vol.get('mean_abs_change', 0):.2f}")
    
    print()
    
    # 5. Trend interpretation
    trend = patterns['trend']
    if trend == "increasing":
        print("  ⚠️  WARNING: Increasing trend detected")
        print("     Consider: Medical consultation if symptoms worsening")
    elif trend == "decreasing":
        print("  ✅ POSITIVE: Decreasing trend (improvement)")
    elif trend == "stable":
        print("  ℹ️  INFO: Stable pattern (no significant change)")
    
    print()
    print("="*80)


async def baseline_comparison_example():
    """Compare current mental state to baseline"""
    
    print("\n" + "="*80)
    print("📊 Baseline Comparison Analysis")
    print("="*80)
    print()
    
    analyzer = MentalStateAnalyzer()
    
    # Generate baseline data (30 days)
    print("📈 Establishing baseline (30 days)...")
    baseline_data = generate_sample_mental_state_data(days=30)
    
    # Calculate baseline statistics
    baseline_ts = analyzer._generate_time_series(baseline_data)
    baseline_stats = analyzer._compute_statistics(baseline_ts)
    
    print(f"  Baseline mean: {baseline_stats['mean']:.2f}")
    print(f"  Baseline std: {baseline_stats['std']:.2f}")
    print()
    
    # Current values (simulated)
    print("🔍 Current Mental State:")
    print("-" * 80)
    
    current_values = {
        "anxiety": 8.5,  # Elevated
        "depression": 5.2,  # Slightly elevated
        "sleep_quality": 5.5  # Reduced
    }
    
    baseline_metrics = {
        "anxiety": {"mean": 5.0, "std": 1.0},
        "depression": {"mean": 4.5, "std": 0.8},
        "sleep_quality": {"mean": 7.0, "std": 0.9}
    }
    
    print("  Current Readings:")
    for category, value in current_values.items():
        baseline = baseline_metrics[category]
        deviation_std = (value - baseline["mean"]) / baseline["std"]
        
        # Classify severity
        if abs(deviation_std) >= 3:
            severity = "HIGH"
            icon = "🔴"
        elif abs(deviation_std) >= 2:
            severity = "MODERATE"
            icon = "🟡"
        elif abs(deviation_std) >= 1:
            severity = "MILD"
            icon = "🟢"
        else:
            severity = "NORMAL"
            icon = "✅"
        
        print(f"    {icon} {category.replace('_', ' ').title()}: {value:.1f}")
        print(f"       Baseline: {baseline['mean']:.1f} ± {baseline['std']:.1f}")
        print(f"       Deviation: {deviation_std:+.2f} std ({severity})")
        print()
    
    # Overall assessment
    print("  Overall Assessment:")
    max_deviation = max(
        abs((current_values["anxiety"] - baseline_metrics["anxiety"]["mean"]) / 
            baseline_metrics["anxiety"]["std"]),
        abs((current_values["depression"] - baseline_metrics["depression"]["mean"]) / 
            baseline_metrics["depression"]["std"])
    )
    
    if max_deviation >= 3:
        print("    🔴 ALERT: Significant deviation from baseline detected")
        print("    📞 Recommendation: Contact healthcare provider immediately")
    elif max_deviation >= 2:
        print("    🟡 WARNING: Moderate deviation from baseline")
        print("    💊 Recommendation: Review treatment plan")
    else:
        print("    ✅ STABLE: Within normal variation")
    
    print()
    print("="*80)


async def real_time_monitoring_example():
    """Simulate real-time mental state monitoring"""
    
    print("\n" + "="*80)
    print("⏱️  Real-Time Monitoring Simulation")
    print("="*80)
    print()
    
    analyzer = MentalStateAnalyzer()
    
    print("📊 Monitoring anxiety levels over 10 time points...")
    print()
    
    # Simulate readings
    readings = []
    base_date = datetime.now()
    
    for i in range(10):
        timestamp = base_date + timedelta(hours=i)
        
        # Normal variation with spike at point 5
        if i == 5:
            value = 8.5  # Spike
        else:
            value = 5.0 + np.random.normal(0, 0.5)
        
        readings.append({
            "timestamp": timestamp.isoformat(),
            "value": value
        })
        
        # Real-time assessment
        z_score = (value - 5.0) / 1.0
        
        if abs(z_score) > 2.0:
            status = "🔴 ALERT"
        elif abs(z_score) > 1.0:
            status = "🟡 WARNING"
        else:
            status = "✅ NORMAL"
        
        print(f"  {timestamp.strftime('%H:%M')} | "
              f"Anxiety: {value:.1f} | "
              f"Z-score: {z_score:+.2f} | "
              f"{status}")
    
    # Detect anomalies in the series
    anomalies = await analyzer.detect_anomalies(readings, threshold_std=2.0)
    
    print()
    if anomalies:
        print(f"  ⚠️  {len(anomalies)} anomaly detected during monitoring period")
        for anomaly in anomalies:
            print(f"     Time: {anomaly['timestamp']}")
            print(f"     Value: {anomaly['value']:.2f}")
            print(f"     Action: Recommend immediate assessment")
    else:
        print("  ✅ No anomalies detected - monitoring continues")
    
    print()
    print("="*80)


def main():
    """Main entry point"""
    print("\n🧠 Starting DARWIN Heliobiology Mental State Analyzer\n")
    
    # Run analyses
    asyncio.run(analyze_mental_state_example())
    asyncio.run(baseline_comparison_example())
    asyncio.run(real_time_monitoring_example())
    
    print("\n✅ Analysis session complete!\n")
    print("💡 Key Features:")
    print("   • Z-score anomaly detection (threshold-based)")
    print("   • Trend analysis (increasing/decreasing/stable)")
    print("   • Baseline comparison (personalized)")
    print("   • Real-time monitoring (continuous assessment)")
    print()


if __name__ == "__main__":
    main()






