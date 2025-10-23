"""
RAG++ Benchmark - HTTP API

Measures:
- Latency (p50, p95, p99)
- Throughput (queries/sec)
- Success rate
- Qdrant performance
- BGE Reranker impact (if enabled)

Author: Dr. Demetrios Chiuratto Agourakis
Date: 2025-10-21
"""

import time
import requests
import numpy as np
from typing import List, Dict
import json
from pathlib import Path

# Configuration
BASE_URL = "http://localhost:8091"
N_QUERIES = 50
N_WARMUP = 5

# Test queries (diverse types)
TEST_QUERIES = [
    # PBPK queries
    "How does the PBPK model calculate drug distribution?",
    "What is the role of partition coefficients in tissue distribution?",
    "Explain clearance calculation in PBPK models",
    "How do we model oral absorption kinetics?",
    "What factors affect bioavailability?",
    
    # Drug Repurposing queries
    "How does knowledge graph help with drug repurposing?",
    "What is the GNN architecture for drug-disease prediction?",
    "Explain the embedding space for drugs and diseases",
    "How do we integrate multi-omics data?",
    
    # Heliobiology queries
    "How does circadian rhythm affect drug metabolism?",
    "What is the impact of altitude on pharmacokinetics?",
    "Explain temperature effects on transdermal absorption",
    "How does seasonal variation affect CYP3A4 activity?",
    "What is chronopharmacology?",
    
    # Technical queries
    "How does Qdrant vector search work?",
    "What is the BGE reranker model?",
    "Explain semantic search vs keyword search",
    "How do we handle context window limits?",
    "What is RAG (Retrieval Augmented Generation)?",
    
    # Clinical queries
    "How do we calculate drug dose adjustments?",
    "What is therapeutic drug monitoring?",
    "Explain population pharmacokinetics",
    "How does pharmacogenomics affect dosing?",
    "What are CYP450 polymorphisms?",
]

print("="*80)
print("RAG++ BENCHMARK - HTTP API")
print("="*80)
print(f"\nConfiguration:")
print(f"  Base URL: {BASE_URL}")
print(f"  Queries: {N_QUERIES}")
print(f"  Warmup: {N_WARMUP}")

# Check if API is running
try:
    response = requests.get(f"{BASE_URL}/health", timeout=5)
    if response.status_code == 200:
        print(f"  API Status: ✅ Running")
    else:
        print(f"  API Status: ⚠️  Unhealthy (status {response.status_code})")
except Exception as e:
    print(f"  API Status: ❌ Not accessible")
    print(f"  Error: {e}")
    print("\n⚠️  Please start the backend: cd backend && uvicorn kec_unified_api.main:app --reload")
    exit(1)

# Warmup
print(f"\n🔥 Warming up ({N_WARMUP} queries)...")
for i in range(N_WARMUP):
    query = TEST_QUERIES[i % len(TEST_QUERIES)]
    try:
        response = requests.post(
            f"{BASE_URL}/api/v1/rag-plus/query",
            json={"query": query, "use_scientific_search": False},
            timeout=30
        )
    except:
        pass

time.sleep(1)

# Benchmark
print(f"\n📊 Running benchmark ({N_QUERIES} queries)...")

results = []
errors = []

for i in range(N_QUERIES):
    query = TEST_QUERIES[i % len(TEST_QUERIES)]
    
    try:
        start_time = time.time()
        response = requests.post(
            f"{BASE_URL}/api/v1/rag-plus/query",
            json={"query": query, "use_scientific_search": False},
            timeout=30
        )
        latency_ms = (time.time() - start_time) * 1000
        
        if response.status_code == 200:
            data = response.json()
            n_results = len(data.get('results', []))
            
            results.append({
                'query': query,
                'latency_ms': latency_ms,
                'n_results': n_results,
                'status': 'success'
            })
            
            # Progress
            if (i + 1) % 10 == 0:
                print(f"  {i+1}/{N_QUERIES} queries completed...")
        else:
            errors.append({
                'query': query,
                'status_code': response.status_code,
                'error': response.text
            })
    
    except Exception as e:
        errors.append({
            'query': query,
            'error': str(e)
        })

# Calculate metrics
print("\n" + "="*80)
print("BENCHMARK RESULTS")
print("="*80)

if len(results) > 0:
    latencies = [r['latency_ms'] for r in results]
    
    # Latency metrics
    p50 = np.percentile(latencies, 50)
    p95 = np.percentile(latencies, 95)
    p99 = np.percentile(latencies, 99)
    mean_lat = np.mean(latencies)
    std_lat = np.std(latencies)
    
    # Throughput
    total_time_sec = sum(latencies) / 1000
    throughput = len(results) / total_time_sec if total_time_sec > 0 else 0
    
    # Success rate
    success_rate = len(results) / N_QUERIES * 100
    
    print(f"\n📊 LATENCY METRICS:")
    print(f"   Mean:   {mean_lat:.1f} ms")
    print(f"   Median (p50): {p50:.1f} ms")
    print(f"   p95:    {p95:.1f} ms")
    print(f"   p99:    {p99:.1f} ms")
    print(f"   Std Dev: {std_lat:.1f} ms")
    
    print(f"\n🚀 THROUGHPUT:")
    print(f"   {throughput:.2f} queries/sec")
    
    print(f"\n✅ SUCCESS RATE:")
    print(f"   {success_rate:.1f}% ({len(results)}/{N_QUERIES})")
    
    # Grade
    print(f"\n🎯 GRADE:")
    if p95 < 500 and success_rate > 95:
        grade = "EXCELLENT"
        emoji = "🏆"
    elif p95 < 1000 and success_rate > 90:
        grade = "GOOD"
        emoji = "✅"
    elif p95 < 2000 and success_rate > 80:
        grade = "ACCEPTABLE"
        emoji = "⚠️"
    else:
        grade = "NEEDS IMPROVEMENT"
        emoji = "❌"
    
    print(f"   {emoji} {grade}")
    print(f"   - p95 < 500ms: {'✅' if p95 < 500 else '❌'}")
    print(f"   - Success > 95%: {'✅' if success_rate > 95 else '❌'}")
    
    # Average results per query
    avg_results = np.mean([r['n_results'] for r in results])
    print(f"\n📄 AVERAGE RESULTS PER QUERY: {avg_results:.1f}")
    
else:
    print("\n❌ NO SUCCESSFUL QUERIES!")

# Errors
if len(errors) > 0:
    print(f"\n❌ ERRORS ({len(errors)}):")
    for i, error in enumerate(errors[:5], 1):
        print(f"   {i}. {error.get('error', error.get('status_code'))}")
    if len(errors) > 5:
        print(f"   ... and {len(errors) - 5} more")

# Save results
output_dir = Path(__file__).parent.parent / "benchmarks"
output_dir.mkdir(exist_ok=True)

output_file = output_dir / "rag_benchmark_results.json"

benchmark_data = {
    "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
    "n_queries": N_QUERIES,
    "n_successful": len(results),
    "n_errors": len(errors),
    "latency": {
        "mean_ms": float(mean_lat) if len(results) > 0 else 0,
        "p50_ms": float(p50) if len(results) > 0 else 0,
        "p95_ms": float(p95) if len(results) > 0 else 0,
        "p99_ms": float(p99) if len(results) > 0 else 0,
        "std_ms": float(std_lat) if len(results) > 0 else 0
    },
    "throughput_qps": float(throughput) if len(results) > 0 else 0,
    "success_rate_percent": float(success_rate) if len(results) > 0 else 0,
    "grade": grade if len(results) > 0 else "FAIL",
    "detailed_results": results,
    "errors": errors
}

with open(output_file, 'w') as f:
    json.dump(benchmark_data, f, indent=2)

print(f"\n📁 Results saved: {output_file}")

print("\n" + "="*80)
print("✅ BENCHMARK COMPLETE")
print("="*80)

