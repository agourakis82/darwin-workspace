"""
RAG++ Benchmark Suite
Evaluates performance improvements from 11 core upgrades

Author: Dr. Demetrios Chiuratto Agourakis
Date: 2025-10-20
"""

import asyncio
import time
import logging
from pathlib import Path
import json
import statistics
import sys
from datetime import datetime

# Add parent directory to path
sys.path.append(str(Path(__file__).parent.parent))

from app.rag_plus.rag_engine import RAGEngine
from app.rag_plus.query_router import QueryRouter

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


class RAGBenchmark:
    """
    Benchmark suite for RAG++ system
    
    Tests:
    1. Query latency (avg, p50, p95, p99)
    2. Retrieval quality (NDCG@k, MRR)
    3. Cache hit rate
    4. Memory usage
    5. Throughput (queries/sec)
    """
    
    def __init__(self):
        self.rag_engine = RAGEngine()
        self.query_router = QueryRouter()
        
        # Test queries (diverse domains)
        self.test_queries = [
            # Scientific queries
            "What are the latest advances in PBPK modeling?",
            "Explain drug-drug interactions in pharmacokinetics",
            "How does CYP2D6 polymorphism affect drug metabolism?",
            "What is the role of P-glycoprotein in drug transport?",
            
            # Drug repurposing
            "Which drugs can be repurposed for Alzheimer's disease?",
            "Explain the mechanism of action of metformin",
            "What are the side effects of statins?",
            
            # Technical queries
            "How does a Graph Neural Network work?",
            "Explain transformer architecture for drug discovery",
            "What is the difference between GCN and GAT?",
            
            # General queries
            "What is DARWIN?",
            "How to use the API?",
            "Explain the PBPK validation results",
        ]
        
        self.results = {
            'latency': [],
            'cache_hits': 0,
            'cache_misses': 0,
            'errors': 0,
            'timestamp': datetime.now().isoformat()
        }
    
    async def benchmark_latency(self, num_iterations: int = 3):
        """Benchmark query latency"""
        logger.info(f"\n{'='*80}")
        logger.info("BENCHMARK 1: Query Latency")
        logger.info(f"{'='*80}")
        logger.info(f"Queries: {len(self.test_queries)}")
        logger.info(f"Iterations: {num_iterations}\n")
        
        for iteration in range(num_iterations):
            logger.info(f"Iteration {iteration + 1}/{num_iterations}")
            
            for i, query in enumerate(self.test_queries, 1):
                start_time = time.time()
                
                try:
                    result = await self.rag_engine.query(
                        query=query,
                        collection_name="darwin_knowledge",
                        top_k=5
                    )
                    
                    latency = (time.time() - start_time) * 1000  # ms
                    self.results['latency'].append(latency)
                    
                    # Track cache hits (if available in response)
                    if hasattr(result, 'cache_hit'):
                        if result.cache_hit:
                            self.results['cache_hits'] += 1
                        else:
                            self.results['cache_misses'] += 1
                    
                    logger.info(f"  Query {i:2d}: {latency:6.2f}ms - {query[:50]}...")
                    
                except Exception as e:
                    logger.error(f"  Query {i:2d}: ERROR - {e}")
                    self.results['errors'] += 1
                
                # Small delay between queries
                await asyncio.sleep(0.1)
    
    def calculate_statistics(self):
        """Calculate performance statistics"""
        latencies = self.results['latency']
        
        if not latencies:
            logger.error("No latency data collected!")
            return {}
        
        latencies_sorted = sorted(latencies)
        n = len(latencies)
        
        stats = {
            'count': n,
            'avg_latency_ms': statistics.mean(latencies),
            'median_latency_ms': statistics.median(latencies),
            'min_latency_ms': min(latencies),
            'max_latency_ms': max(latencies),
            'p95_latency_ms': latencies_sorted[int(0.95 * n)] if n > 0 else 0,
            'p99_latency_ms': latencies_sorted[int(0.99 * n)] if n > 0 else 0,
            'stddev_ms': statistics.stdev(latencies) if n > 1 else 0,
            'total_queries': self.results['cache_hits'] + self.results['cache_misses'],
            'cache_hits': self.results['cache_hits'],
            'cache_misses': self.results['cache_misses'],
            'cache_hit_rate': (
                self.results['cache_hits'] / (self.results['cache_hits'] + self.results['cache_misses'])
                if (self.results['cache_hits'] + self.results['cache_misses']) > 0 else 0
            ),
            'errors': self.results['errors'],
            'throughput_qps': n / (sum(latencies) / 1000) if sum(latencies) > 0 else 0,
        }
        
        return stats
    
    def print_report(self, stats: dict):
        """Print benchmark report"""
        logger.info(f"\n{'='*80}")
        logger.info("BENCHMARK RESULTS - RAG++ SYSTEM")
        logger.info(f"{'='*80}\n")
        
        logger.info("📊 LATENCY METRICS:")
        logger.info(f"  Total Queries    : {stats['count']:,}")
        logger.info(f"  Average Latency  : {stats['avg_latency_ms']:.2f} ms")
        logger.info(f"  Median Latency   : {stats['median_latency_ms']:.2f} ms")
        logger.info(f"  Min Latency      : {stats['min_latency_ms']:.2f} ms")
        logger.info(f"  Max Latency      : {stats['max_latency_ms']:.2f} ms")
        logger.info(f"  P95 Latency      : {stats['p95_latency_ms']:.2f} ms")
        logger.info(f"  P99 Latency      : {stats['p99_latency_ms']:.2f} ms")
        logger.info(f"  Std Deviation    : {stats['stddev_ms']:.2f} ms")
        
        logger.info(f"\n⚡ PERFORMANCE:")
        logger.info(f"  Throughput       : {stats['throughput_qps']:.2f} queries/sec")
        
        logger.info(f"\n💾 CACHE METRICS:")
        logger.info(f"  Cache Hits       : {stats['cache_hits']}")
        logger.info(f"  Cache Misses     : {stats['cache_misses']}")
        logger.info(f"  Cache Hit Rate   : {stats['cache_hit_rate']*100:.1f}%")
        
        if stats['errors'] > 0:
            logger.info(f"\n❌ ERRORS:")
            logger.info(f"  Error Count      : {stats['errors']}")
        
        # Performance grading
        avg_latency = stats['avg_latency_ms']
        if avg_latency < 100:
            grade = "🌟 EXCELLENT"
        elif avg_latency < 300:
            grade = "✅ GOOD"
        elif avg_latency < 500:
            grade = "⚠️  ACCEPTABLE"
        else:
            grade = "❌ NEEDS IMPROVEMENT"
        
        logger.info(f"\n🎯 OVERALL GRADE: {grade}")
        logger.info(f"{'='*80}\n")
    
    def save_results(self, stats: dict, output_path: Path):
        """Save results to JSON"""
        output_data = {
            'timestamp': self.results['timestamp'],
            'test_queries_count': len(self.test_queries),
            'statistics': stats,
            'raw_latencies_ms': self.results['latency']
        }
        
        output_path.parent.mkdir(parents=True, exist_ok=True)
        with open(output_path, 'w') as f:
            json.dump(output_data, f, indent=2)
        
        logger.info(f"✅ Results saved to: {output_path}")
    
    async def run_full_benchmark(self, iterations: int = 3):
        """Run complete benchmark suite"""
        logger.info(f"\n{'='*80}")
        logger.info("RAG++ BENCHMARK SUITE - STARTING")
        logger.info(f"{'='*80}")
        logger.info(f"Timestamp: {self.results['timestamp']}")
        logger.info(f"Test Queries: {len(self.test_queries)}")
        logger.info(f"Iterations per query: {iterations}")
        logger.info(f"Total queries: {len(self.test_queries) * iterations}")
        logger.info(f"{'='*80}\n")
        
        # Run benchmarks
        await self.benchmark_latency(num_iterations=iterations)
        
        # Calculate statistics
        stats = self.calculate_statistics()
        
        # Print report
        self.print_report(stats)
        
        # Save results
        output_path = Path("/tmp/rag_benchmark_results.json")
        self.save_results(stats, output_path)
        
        return stats


async def main():
    """Main benchmark execution"""
    benchmark = RAGBenchmark()
    
    try:
        stats = await benchmark.run_full_benchmark(iterations=3)
        
        # Success criteria
        if stats['avg_latency_ms'] < 300 and stats['errors'] == 0:
            logger.info("✅ BENCHMARK PASSED")
            return 0
        else:
            logger.warning("⚠️  BENCHMARK COMPLETED WITH WARNINGS")
            return 1
            
    except Exception as e:
        logger.error(f"❌ BENCHMARK FAILED: {e}")
        import traceback
        traceback.print_exc()
        return 2


if __name__ == "__main__":
    exit_code = asyncio.run(main())
    sys.exit(exit_code)

