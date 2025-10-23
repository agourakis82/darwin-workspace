"""
Analyze A/B Test Results

Statistical analysis of A/B test results with significance testing.

Usage:
    python benchmarks/analyze_ab_tests.py --test reranker_v1
"""

import json
import argparse
import numpy as np
from pathlib import Path
from typing import List, Dict, Any
from scipy import stats
from dataclasses import dataclass


@dataclass
class TestAnalysis:
    """A/B test analysis results"""
    test_name: str
    control_n: int
    treatment_n: int
    control_mean_latency: float
    treatment_mean_latency: float
    control_p95_latency: float
    treatment_p95_latency: float
    latency_improvement_pct: float
    t_statistic: float
    p_value: float
    is_significant: bool
    confidence_level: float = 0.95


def load_test_results(test_name: str, results_dir: str = "benchmarks/ab_results") -> List[Dict]:
    """
    Load test results from JSONL file.
    
    Args:
        test_name: Name of test
        results_dir: Directory containing results
    
    Returns:
        List of result dictionaries
    """
    results_file = Path(results_dir) / f"{test_name}.jsonl"
    
    if not results_file.exists():
        raise FileNotFoundError(f"Results file not found: {results_file}")
    
    results = []
    with open(results_file, 'r') as f:
        for line in f:
            results.append(json.loads(line))
    
    return results


def analyze_test(test_name: str, results_dir: str = "benchmarks/ab_results") -> TestAnalysis:
    """
    Analyze A/B test results with statistical significance.
    
    Args:
        test_name: Name of test
        results_dir: Directory containing results
    
    Returns:
        TestAnalysis with metrics and significance
    """
    results = load_test_results(test_name, results_dir)
    
    if not results:
        raise ValueError(f"No results found for test: {test_name}")
    
    # Split by variant
    control_results = [r for r in results if r['variant'] == 'control' and r['success']]
    treatment_results = [r for r in results if r['variant'] == 'treatment' and r['success']]
    
    if not control_results or not treatment_results:
        raise ValueError("Insufficient results for analysis (need both control and treatment)")
    
    # Extract latencies
    control_latencies = [r['latency_ms'] for r in control_results]
    treatment_latencies = [r['latency_ms'] for r in treatment_results]
    
    # Compute statistics
    control_mean = np.mean(control_latencies)
    treatment_mean = np.mean(treatment_latencies)
    control_p95 = np.percentile(control_latencies, 95)
    treatment_p95 = np.percentile(treatment_latencies, 95)
    
    # Latency improvement (lower is better, so we subtract)
    latency_improvement = ((control_mean - treatment_mean) / control_mean) * 100
    
    # Statistical significance test (two-sample t-test)
    t_statistic, p_value = stats.ttest_ind(control_latencies, treatment_latencies)
    
    # Check significance (p < 0.05 for 95% confidence)
    is_significant = p_value < 0.05
    
    analysis = TestAnalysis(
        test_name=test_name,
        control_n=len(control_results),
        treatment_n=len(treatment_results),
        control_mean_latency=float(control_mean),
        treatment_mean_latency=float(treatment_mean),
        control_p95_latency=float(control_p95),
        treatment_p95_latency=float(treatment_p95),
        latency_improvement_pct=float(latency_improvement),
        t_statistic=float(t_statistic),
        p_value=float(p_value),
        is_significant=is_significant
    )
    
    return analysis


def print_analysis(analysis: TestAnalysis):
    """
    Print analysis results in a nice format.
    
    Args:
        analysis: TestAnalysis results
    """
    print(f"\n{'='*80}")
    print(f"📊 A/B TEST ANALYSIS: {analysis.test_name}")
    print(f"{'='*80}\n")
    
    print(f"📈 Sample Sizes:")
    print(f"   Control:   {analysis.control_n:6d} requests")
    print(f"   Treatment: {analysis.treatment_n:6d} requests")
    
    print(f"\n⏱️  Latency Metrics:")
    print(f"   {'Metric':<20s} {'Control':>12s} {'Treatment':>12s} {'Improvement':>12s}")
    print(f"   {'-'*60}")
    
    mean_improvement = ((analysis.control_mean_latency - analysis.treatment_mean_latency) / analysis.control_mean_latency) * 100
    p95_improvement = ((analysis.control_p95_latency - analysis.treatment_p95_latency) / analysis.control_p95_latency) * 100
    
    print(f"   {'Mean Latency':<20s} {analysis.control_mean_latency:>10.2f}ms {analysis.treatment_mean_latency:>10.2f}ms {mean_improvement:>10.1f}%")
    print(f"   {'P95 Latency':<20s} {analysis.control_p95_latency:>10.2f}ms {analysis.treatment_p95_latency:>10.2f}ms {p95_improvement:>10.1f}%")
    
    print(f"\n🔬 Statistical Significance:")
    print(f"   t-statistic: {analysis.t_statistic:>8.3f}")
    print(f"   p-value:     {analysis.p_value:>8.4f}")
    print(f"   Confidence:  {analysis.confidence_level*100:.0f}%")
    
    if analysis.is_significant:
        if analysis.latency_improvement_pct > 0:
            print(f"\n   ✅ SIGNIFICANT IMPROVEMENT (p < 0.05)")
            print(f"      Treatment is {abs(analysis.latency_improvement_pct):.1f}% faster!")
        else:
            print(f"\n   ⚠️  SIGNIFICANT REGRESSION (p < 0.05)")
            print(f"      Treatment is {abs(analysis.latency_improvement_pct):.1f}% slower!")
    else:
        print(f"\n   ➡️  NO SIGNIFICANT DIFFERENCE (p >= 0.05)")
        print(f"      Results are statistically indistinguishable.")
    
    print(f"\n{'='*80}\n")


def main():
    """Main analysis CLI"""
    parser = argparse.ArgumentParser(description="Analyze A/B test results")
    parser.add_argument(
        '--test',
        type=str,
        required=True,
        help='Test name to analyze'
    )
    parser.add_argument(
        '--results-dir',
        type=str,
        default='benchmarks/ab_results',
        help='Directory containing results'
    )
    
    args = parser.parse_args()
    
    try:
        analysis = analyze_test(args.test, args.results_dir)
        print_analysis(analysis)
        
        # Exit code based on significance
        if analysis.is_significant and analysis.latency_improvement_pct > 0:
            exit(0)  # Success: significant improvement
        elif analysis.is_significant and analysis.latency_improvement_pct < 0:
            exit(2)  # Regression: significant degradation
        else:
            exit(1)  # No significant difference
            
    except Exception as e:
        print(f"\n❌ Error analyzing test: {e}\n")
        import traceback
        traceback.print_exc()
        exit(3)


if __name__ == "__main__":
    main()



