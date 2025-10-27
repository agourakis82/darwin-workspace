#!/usr/bin/env python3
"""
Benchmark KEC 3.0 vs KEC 2.0

Compara performance e accuracy entre as duas versões.

Usage:
    python scripts/benchmark_kec.py
"""

import sys
import os
import time
import json
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

import networkx as nx
import numpy as np
from darwin_plugin_biomaterials.app.services.kec_3_gpu_accelerated import (
    get_kec3_engine,
    KEC3Config,
    MetricType
)
from darwin_plugin_biomaterials.app.services.kec_calculator import (
    KECCalculatorService
)


def generate_test_graphs():
    """Generate various test graphs"""
    graphs = {}
    
    # 1. Small graph (Karate Club)
    graphs["karate"] = {
        "graph": nx.karate_club_graph(),
        "name": "Karate Club",
        "size": "small"
    }
    
    # 2. Medium graph (Barabási-Albert)
    graphs["ba_500"] = {
        "graph": nx.barabasi_albert_graph(500, 3),
        "name": "Barabási-Albert (500 nodes)",
        "size": "medium"
    }
    
    # 3. Large graph
    graphs["ba_2000"] = {
        "graph": nx.barabasi_albert_graph(2000, 3),
        "name": "Barabási-Albert (2000 nodes)",
        "size": "large"
    }
    
    # 4. Erdős-Rényi random
    graphs["er_1000"] = {
        "graph": nx.erdos_renyi_graph(1000, 0.01),
        "name": "Erdős-Rényi (1000 nodes, p=0.01)",
        "size": "medium"
    }
    
    # 5. Watts-Strogatz small-world
    graphs["ws_1000"] = {
        "graph": nx.watts_strogatz_graph(1000, 6, 0.1),
        "name": "Watts-Strogatz (1000 nodes, k=6, p=0.1)",
        "size": "medium"
    }
    
    return graphs


def benchmark_kec_v2(G, metrics_to_compute):
    """Benchmark KEC 2.0"""
    print("  Running KEC 2.0...")
    
    service = KECCalculatorService()
    
    start = time.time()
    results = service.analyze_scaffold_kec_v2(G)
    elapsed = time.time() - start
    
    return {
        "time_seconds": elapsed,
        "H_spectral": results.get("H_spectral", 0),
        "k_forman_mean": results.get("k_forman", {}).get("mean", 0),
        "sigma": results.get("small_world_metrics", {}).get("sigma", 0),
        "phi": results.get("small_world_metrics", {}).get("phi", 0),
    }


def benchmark_kec_v3(G, metrics_to_compute, use_gpu=True):
    """Benchmark KEC 3.0"""
    print(f"  Running KEC 3.0 (GPU={'ON' if use_gpu else 'OFF'})...")
    
    config = KEC3Config(
        use_gpu=use_gpu,
        use_cache=False,  # No cache for fair comparison
        approximate_ricci=True,
        parallel_jobs=-1
    )
    engine = get_kec3_engine(config=config)
    
    results = engine.compute_all_metrics(G, metrics=metrics_to_compute)
    
    return {
        "time_seconds": results.computation_time_ms / 1000,
        "H_spectral": results.H_spectral,
        "k_forman_mean": results.k_forman_mean,
        "sigma": results.sigma,
        "phi": results.phi,
        "gpu_used": results.gpu_used,
        "cache_hit": results.cache_hit,
    }


def run_benchmark():
    """Run full benchmark suite"""
    print("=" * 60)
    print("KEC 3.0 vs KEC 2.0 Benchmark")
    print("=" * 60)
    print()
    
    # Metrics to compute
    metrics = [
        MetricType.H_SPECTRAL,
        MetricType.K_FORMAN,
        MetricType.SIGMA,
        MetricType.PHI,
    ]
    
    # Generate test graphs
    print("Generating test graphs...")
    graphs = generate_test_graphs()
    print(f"Generated {len(graphs)} test graphs\n")
    
    # Results storage
    results = {}
    
    # Run benchmarks
    for graph_id, graph_data in graphs.items():
        G = graph_data["graph"]
        name = graph_data["name"]
        
        print(f"\n{'='*60}")
        print(f"Graph: {name}")
        print(f"  Nodes: {G.number_of_nodes()}, Edges: {G.number_of_edges()}")
        print(f"{'='*60}")
        
        # KEC 2.0
        try:
            v2_results = benchmark_kec_v2(G, metrics)
            print(f"  ✅ KEC 2.0: {v2_results['time_seconds']:.3f}s")
        except Exception as e:
            print(f"  ❌ KEC 2.0 failed: {e}")
            v2_results = None
        
        # KEC 3.0 CPU
        try:
            v3_cpu_results = benchmark_kec_v3(G, metrics, use_gpu=False)
            print(f"  ✅ KEC 3.0 (CPU): {v3_cpu_results['time_seconds']:.3f}s")
        except Exception as e:
            print(f"  ❌ KEC 3.0 CPU failed: {e}")
            v3_cpu_results = None
        
        # KEC 3.0 GPU
        try:
            v3_gpu_results = benchmark_kec_v3(G, metrics, use_gpu=True)
            gpu_status = "GPU" if v3_gpu_results["gpu_used"] else "CPU fallback"
            print(f"  ✅ KEC 3.0 ({gpu_status}): {v3_gpu_results['time_seconds']:.3f}s")
        except Exception as e:
            print(f"  ❌ KEC 3.0 GPU failed: {e}")
            v3_gpu_results = None
        
        # Calculate speedup
        if v2_results and v3_cpu_results:
            speedup_cpu = v2_results["time_seconds"] / v3_cpu_results["time_seconds"]
            print(f"  📊 Speedup (CPU): {speedup_cpu:.1f}x")
        
        if v2_results and v3_gpu_results and v3_gpu_results["gpu_used"]:
            speedup_gpu = v2_results["time_seconds"] / v3_gpu_results["time_seconds"]
            print(f"  📊 Speedup (GPU): {speedup_gpu:.1f}x")
        
        # Store results
        results[graph_id] = {
            "graph_name": name,
            "nodes": G.number_of_nodes(),
            "edges": G.number_of_edges(),
            "kec_v2": v2_results,
            "kec_v3_cpu": v3_cpu_results,
            "kec_v3_gpu": v3_gpu_results,
        }
    
    # Summary
    print("\n" + "=" * 60)
    print("SUMMARY")
    print("=" * 60)
    
    total_speedup_cpu = []
    total_speedup_gpu = []
    
    for graph_id, data in results.items():
        v2 = data.get("kec_v2")
        v3_cpu = data.get("kec_v3_cpu")
        v3_gpu = data.get("kec_v3_gpu")
        
        if v2 and v3_cpu:
            speedup = v2["time_seconds"] / v3_cpu["time_seconds"]
            total_speedup_cpu.append(speedup)
        
        if v2 and v3_gpu and v3_gpu.get("gpu_used"):
            speedup = v2["time_seconds"] / v3_gpu["time_seconds"]
            total_speedup_gpu.append(speedup)
    
    if total_speedup_cpu:
        avg_speedup_cpu = np.mean(total_speedup_cpu)
        print(f"Average Speedup (CPU): {avg_speedup_cpu:.1f}x")
    
    if total_speedup_gpu:
        avg_speedup_gpu = np.mean(total_speedup_gpu)
        print(f"Average Speedup (GPU): {avg_speedup_gpu:.1f}x")
    else:
        print("GPU not available for benchmarking")
    
    # Save results
    output_file = "benchmark_results.json"
    with open(output_file, "w") as f:
        json.dump(results, f, indent=2, default=str)
    
    print(f"\n✅ Results saved to {output_file}")


if __name__ == "__main__":
    run_benchmark()

