"""
Compare Benchmark Results

Compare two benchmark runs to quantify improvements.

Usage:
    python benchmarks/compare_benchmarks.py results/baseline.json results/reranker.json
"""

import json
import sys
from pathlib import Path
from typing import Dict, Any


def load_results(path: str) -> Dict[str, Any]:
    """Load benchmark results from JSON"""
    with open(path, 'r') as f:
        return json.load(f)


def compute_improvement(baseline: float, treatment: float, higher_is_better: bool = True) -> float:
    """
    Compute percentage improvement.
    
    Args:
        baseline: Baseline value
        treatment: Treatment value
        higher_is_better: If True, positive improvement means treatment > baseline
    
    Returns:
        Percentage improvement (can be negative)
    """
    if baseline == 0:
        return 0.0
    
    improvement = ((treatment - baseline) / baseline) * 100
    
    if not higher_is_better:
        improvement = -improvement
    
    return improvement


def compare_results(baseline_path: str, treatment_path: str):
    """Compare two benchmark results"""
    
    baseline = load_results(baseline_path)
    treatment = load_results(treatment_path)
    
    print(f"\n{'='*80}")
    print(f"📊 DARWIN RAG Benchmark Comparison")
    print(f"{'='*80}\n")
    
    print(f"Baseline:  {baseline['config_name']} (timestamp: {baseline['timestamp']})")
    print(f"Treatment: {treatment['config_name']} (timestamp: {treatment['timestamp']})")
    
    print(f"\n{'─'*80}")
    print(f"🚀 LATENCY METRICS (lower is better)")
    print(f"{'─'*80}\n")
    
    latency_metrics = [
        ('p50_ms', 'P50 Latency'),
        ('p95_ms', 'P95 Latency'),
        ('p99_ms', 'P99 Latency'),
        ('mean_ms', 'Mean Latency')
    ]
    
    for key, label in latency_metrics:
        base_val = baseline['latency'][key]
        treat_val = treatment['latency'][key]
        improvement = compute_improvement(base_val, treat_val, higher_is_better=False)
        
        symbol = "📈" if improvement > 0 else ("📉" if improvement < 0 else "➡️ ")
        color = "\033[92m" if improvement > 0 else ("\033[91m" if improvement < 0 else "\033[93m")
        reset = "\033[0m"
        
        print(f"{symbol} {label:20s}: {base_val:7.2f}ms → {treat_val:7.2f}ms "
              f"({color}{improvement:+.1f}%{reset})")
    
    print(f"\n{'─'*80}")
    print(f"✨ QUALITY METRICS (higher is better)")
    print(f"{'─'*80}\n")
    
    quality_metrics = [
        ('ndcg_at_5', 'NDCG@5'),
        ('mrr', 'MRR'),
        ('recall_at_5', 'Recall@5')
    ]
    
    for key, label in quality_metrics:
        base_val = baseline['quality'][key]
        treat_val = treatment['quality'][key]
        improvement = compute_improvement(base_val, treat_val, higher_is_better=True)
        
        symbol = "📈" if improvement > 0 else ("📉" if improvement < 0 else "➡️ ")
        color = "\033[92m" if improvement > 0 else ("\033[91m" if improvement < 0 else "\033[93m")
        reset = "\033[0m"
        
        print(f"{symbol} {label:20s}: {base_val:7.3f} → {treat_val:7.3f} "
              f"({color}{improvement:+.1f}%{reset})")
    
    print(f"\n{'─'*80}")
    print(f"💾 CACHE METRICS")
    print(f"{'─'*80}\n")
    
    cache_metrics = [
        ('embedding_cache_hit_rate', 'Embedding Cache Hit Rate'),
        ('semantic_cache_hit_rate', 'Semantic Cache Hit Rate'),
        ('embedding_cache_size', 'Embedding Cache Size'),
        ('semantic_cache_size', 'Semantic Cache Size')
    ]
    
    for key, label in cache_metrics:
        base_val = baseline['cache'][key]
        treat_val = treatment['cache'][key]
        
        if 'hit_rate' in key:
            print(f"💚 {label:30s}: {base_val:6.1%} → {treat_val:6.1%}")
        else:
            print(f"📦 {label:30s}: {base_val:6d} → {treat_val:6d}")
    
    print(f"\n{'='*80}")
    print(f"📝 SUMMARY")
    print(f"{'='*80}\n")
    
    # Compute overall scores
    latency_improvement = compute_improvement(
        baseline['latency']['p95_ms'],
        treatment['latency']['p95_ms'],
        higher_is_better=False
    )
    
    quality_improvement = compute_improvement(
        baseline['quality']['ndcg_at_5'],
        treatment['quality']['ndcg_at_5'],
        higher_is_better=True
    )
    
    if latency_improvement > 0 and quality_improvement > 0:
        print(f"✅ SUCCESS: Both latency and quality improved!")
        print(f"   Latency (P95): {latency_improvement:+.1f}%")
        print(f"   Quality (NDCG@5): {quality_improvement:+.1f}%")
    elif latency_improvement > 0:
        print(f"⚠️  MIXED: Latency improved but quality decreased")
        print(f"   Latency (P95): {latency_improvement:+.1f}%")
        print(f"   Quality (NDCG@5): {quality_improvement:+.1f}%")
    elif quality_improvement > 0:
        print(f"⚠️  MIXED: Quality improved but latency increased")
        print(f"   Latency (P95): {latency_improvement:+.1f}%")
        print(f"   Quality (NDCG@5): {quality_improvement:+.1f}%")
    else:
        print(f"❌ REGRESSION: Both latency and quality regressed")
        print(f"   Latency (P95): {latency_improvement:+.1f}%")
        print(f"   Quality (NDCG@5): {quality_improvement:+.1f}%")
    
    print(f"\n{'='*80}\n")


def main():
    """Main comparison CLI"""
    if len(sys.argv) != 3:
        print("Usage: python compare_benchmarks.py <baseline.json> <treatment.json>")
        sys.exit(1)
    
    baseline_path = sys.argv[1]
    treatment_path = sys.argv[2]
    
    if not Path(baseline_path).exists():
        print(f"❌ Baseline file not found: {baseline_path}")
        sys.exit(1)
    
    if not Path(treatment_path).exists():
        print(f"❌ Treatment file not found: {treatment_path}")
        sys.exit(1)
    
    compare_results(baseline_path, treatment_path)


if __name__ == "__main__":
    main()



