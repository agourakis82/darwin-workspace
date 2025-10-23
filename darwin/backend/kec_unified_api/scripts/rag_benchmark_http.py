"""
RAG++ HTTP Benchmark Suite
Tests RAG endpoint performance via HTTP

Author: Dr. Demetrios Chiuratto Agourakis  
Date: 2025-10-20
"""

import requests
import time
import json
import statistics
from pathlib import Path
import logging
from datetime import datetime

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

BASE_URL = "http://localhost:8091"

# Test queries
TEST_QUERIES = [
    "What are the latest advances in PBPK modeling?",
    "Explain drug-drug interactions in pharmacokinetics",
    "How does CYP2D6 polymorphism affect drug metabolism?",
    "What is the role of P-glycoprotein in drug transport?",
    "Which drugs can be repurposed for Alzheimer's disease?",
    "Explain the mechanism of action of metformin",
    "What are the side effects of statins?",
    "How does a Graph Neural Network work?",
    "Explain transformer architecture for drug discovery",
    "What is DARWIN?",
]

def benchmark_rag(iterations=3):
    """Benchmark RAG endpoint"""
    logger.info(f"\n{'='*80}")
    logger.info("RAG++ HTTP BENCHMARK")
    logger.info(f"{'='*80}")
    logger.info(f"Endpoint: {BASE_URL}/api/v1/rag-plus/query")
    logger.info(f"Queries: {len(TEST_QUERIES)}")
    logger.info(f"Iterations: {iterations}")
    logger.info(f"Total: {len(TEST_QUERIES) * iterations} requests\n")
    
    results = {
        'latencies': [],
        'successes': 0,
        'failures': 0,
        'timestamp': datetime.now().isoformat()
    }
    
    for iteration in range(iterations):
        logger.info(f"Iteration {iteration + 1}/{iterations}")
        
        for i, query in enumerate(TEST_QUERIES, 1):
            start_time = time.time()
            
            try:
                response = requests.post(
                    f"{BASE_URL}/api/v1/rag-plus/query",
                    json={"query": query, "collection_name": "darwin_knowledge"},
                    timeout=30
                )
                
                latency = (time.time() - start_time) * 1000  # ms
                results['latencies'].append(latency)
                
                if response.status_code == 200:
                    results['successes'] += 1
                    logger.info(f"  Query {i:2d}: {latency:6.2f}ms ✅ - {query[:50]}...")
                else:
                    results['failures'] += 1
                    logger.warning(f"  Query {i:2d}: {latency:6.2f}ms ❌ Status {response.status_code}")
                    
            except Exception as e:
                results['failures'] += 1
                logger.error(f"  Query {i:2d}: ERROR - {e}")
            
            time.sleep(0.1)  # Small delay
    
    # Calculate statistics
    latencies = results['latencies']
    if latencies:
        latencies_sorted = sorted(latencies)
        n = len(latencies)
        
        stats = {
            'count': n,
            'avg_latency_ms': statistics.mean(latencies),
            'median_latency_ms': statistics.median(latencies),
            'min_latency_ms': min(latencies),
            'max_latency_ms': max(latencies),
            'p95_latency_ms': latencies_sorted[int(0.95 * n)],
            'p99_latency_ms': latencies_sorted[int(0.99 * n)],
            'stddev_ms': statistics.stdev(latencies) if n > 1 else 0,
            'throughput_qps': n / (sum(latencies) / 1000),
            'success_rate': results['successes'] / (results['successes'] + results['failures']),
            'successes': results['successes'],
            'failures': results['failures']
        }
        
        # Print report
        logger.info(f"\n{'='*80}")
        logger.info("BENCHMARK RESULTS")
        logger.info(f"{'='*80}\n")
        
        logger.info("📊 LATENCY:")
        logger.info(f"  Total Queries : {stats['count']:,}")
        logger.info(f"  Average       : {stats['avg_latency_ms']:.2f} ms")
        logger.info(f"  Median        : {stats['median_latency_ms']:.2f} ms")
        logger.info(f"  Min           : {stats['min_latency_ms']:.2f} ms")
        logger.info(f"  Max           : {stats['max_latency_ms']:.2f} ms")
        logger.info(f"  P95           : {stats['p95_latency_ms']:.2f} ms")
        logger.info(f"  P99           : {stats['p99_latency_ms']:.2f} ms")
        logger.info(f"  Std Dev       : {stats['stddev_ms']:.2f} ms")
        
        logger.info(f"\n⚡ PERFORMANCE:")
        logger.info(f"  Throughput    : {stats['throughput_qps']:.2f} queries/sec")
        logger.info(f"  Success Rate  : {stats['success_rate']*100:.1f}%")
        logger.info(f"  Successes     : {stats['successes']}")
        logger.info(f"  Failures      : {stats['failures']}")
        
        # Grade
        avg = stats['avg_latency_ms']
        if avg < 100 and stats['success_rate'] > 0.95:
            grade = "🌟 EXCELLENT"
        elif avg < 300 and stats['success_rate'] > 0.90:
            grade = "✅ GOOD"
        elif avg < 500 and stats['success_rate'] > 0.80:
            grade = "⚠️  ACCEPTABLE"
        else:
            grade = "❌ NEEDS IMPROVEMENT"
        
        logger.info(f"\n🎯 GRADE: {grade}")
        logger.info(f"{'='*80}\n")
        
        # Save results
        output = Path("/tmp/rag_benchmark_results.json")
        with open(output, 'w') as f:
            json.dump({'timestamp': results['timestamp'], 'statistics': stats, 'raw_latencies': latencies}, f, indent=2)
        logger.info(f"✅ Results saved: {output}")
        
        return stats
    else:
        logger.error("No data collected!")
        return None


if __name__ == "__main__":
    try:
        stats = benchmark_rag(iterations=3)
        
        if stats and stats['success_rate'] > 0.80 and stats['avg_latency_ms'] < 500:
            logger.info("✅ BENCHMARK PASSED")
            exit(0)
        else:
            logger.warning("⚠️  BENCHMARK COMPLETED WITH WARNINGS")
            exit(1)
            
    except Exception as e:
        logger.error(f"❌ BENCHMARK FAILED: {e}")
        import traceback
        traceback.print_exc()
        exit(2)

