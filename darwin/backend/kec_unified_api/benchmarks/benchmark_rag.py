"""
DARWIN RAG Benchmark Framework

Quantitative evaluation of RAG system performance and quality.

Metrics:
- Latency: p50, p95, p99, mean
- Quality: NDCG@5, MRR, Recall@5
- Cache: Hit rate, effectiveness

Usage:
    python benchmarks/benchmark_rag.py
    python benchmarks/benchmark_rag.py --config baseline --output results/baseline.json
"""

import json
import time
import statistics
import argparse
from pathlib import Path
from typing import List, Dict, Any
from dataclasses import dataclass, asdict
import sys
import numpy as np

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from app.services.qdrant_memory import QdrantSemanticMemory, SearchQuery, Domain

import logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@dataclass
class LatencyMetrics:
    """Latency performance metrics"""
    p50_ms: float
    p95_ms: float
    p99_ms: float
    mean_ms: float
    min_ms: float
    max_ms: float
    total_queries: int


@dataclass
class QualityMetrics:
    """Retrieval quality metrics"""
    ndcg_at_5: float
    mrr: float
    recall_at_5: float
    total_queries: int


@dataclass
class CacheMetrics:
    """Cache performance metrics"""
    embedding_cache_hit_rate: float
    embedding_cache_size: int
    semantic_cache_hit_rate: float
    semantic_cache_size: int


@dataclass
class BenchmarkResults:
    """Complete benchmark results"""
    latency: LatencyMetrics
    quality: QualityMetrics
    cache: CacheMetrics
    timestamp: float
    config_name: str


class RAGBenchmark:
    """Benchmark RAG system performance and quality"""
    
    def __init__(self, test_queries_path: str = "benchmarks/test_queries.json"):
        """
        Initialize benchmark.
        
        Args:
            test_queries_path: Path to test queries JSON
        """
        with open(test_queries_path, 'r') as f:
            data = json.load(f)
        
        self.test_queries = data['queries']
        logger.info(f"✅ Loaded {len(self.test_queries)} test queries")
    
    def benchmark_latency(self, service: QdrantSemanticMemory) -> LatencyMetrics:
        """
        Measure latency metrics.
        
        Args:
            service: QdrantSemanticMemory service
        
        Returns:
            LatencyMetrics with p50, p95, p99, mean, min, max
        """
        logger.info("📊 Running latency benchmark...")
        latencies = []
        
        for query_data in self.test_queries:
            start = time.time()
            
            try:
                results = service.search_conversations(
                    SearchQuery(
                        query=query_data['query'],
                        top_k=5
                    )
                )
            except Exception as e:
                logger.warning(f"Query failed: {e}")
                continue
            
            latency_ms = (time.time() - start) * 1000
            latencies.append(latency_ms)
        
        if not latencies:
            logger.error("❌ No successful queries")
            return LatencyMetrics(0, 0, 0, 0, 0, 0, 0)
        
        metrics = LatencyMetrics(
            p50_ms=float(np.percentile(latencies, 50)),
            p95_ms=float(np.percentile(latencies, 95)),
            p99_ms=float(np.percentile(latencies, 99)),
            mean_ms=float(np.mean(latencies)),
            min_ms=float(np.min(latencies)),
            max_ms=float(np.max(latencies)),
            total_queries=len(latencies)
        )
        
        logger.info(f"✅ Latency metrics:")
        logger.info(f"   P50: {metrics.p50_ms:.2f}ms")
        logger.info(f"   P95: {metrics.p95_ms:.2f}ms")
        logger.info(f"   P99: {metrics.p99_ms:.2f}ms")
        logger.info(f"   Mean: {metrics.mean_ms:.2f}ms")
        
        return metrics
    
    def benchmark_quality(
        self,
        service: QdrantSemanticMemory,
        relevance_judgments: Dict[str, Dict[str, int]] = None
    ) -> QualityMetrics:
        """
        Measure retrieval quality (NDCG, MRR, Recall).
        
        Note: Since we don't have explicit relevance judgments in the dataset,
        this is a simplified version that checks for keyword presence.
        In production, you'd want human-labeled relevance scores.
        
        Args:
            service: QdrantSemanticMemory service
            relevance_judgments: Optional dict of {query_id: {doc_id: relevance_score}}
        
        Returns:
            QualityMetrics with NDCG@5, MRR, Recall@5
        """
        logger.info("📊 Running quality benchmark...")
        
        # Simplified quality metrics based on keyword presence
        ndcg_scores = []
        mrr_scores = []
        recall_scores = []
        
        for query_data in self.test_queries:
            try:
                results = service.search_conversations(
                    SearchQuery(
                        query=query_data['query'],
                        top_k=5
                    )
                )
                
                # Simplified relevance: check if expected keywords appear in results
                expected_keywords = query_data.get('expected_keywords', [])
                
                if not expected_keywords:
                    continue
                
                # Score each result based on keyword presence
                relevance_scores = []
                for result in results:
                    score = sum(
                        1 for keyword in expected_keywords
                        if keyword.lower() in result.content.lower()
                    ) / len(expected_keywords)
                    relevance_scores.append(score)
                
                # Compute NDCG@5
                ndcg = self._compute_ndcg(relevance_scores, k=5)
                ndcg_scores.append(ndcg)
                
                # Compute MRR (reciprocal rank of first relevant result)
                first_relevant = next(
                    (i+1 for i, score in enumerate(relevance_scores) if score > 0.3),
                    None
                )
                mrr = 1/first_relevant if first_relevant else 0
                mrr_scores.append(mrr)
                
                # Recall@5 (simplified)
                recall = sum(1 for score in relevance_scores if score > 0.3) / min(5, len(expected_keywords))
                recall_scores.append(recall)
                
            except Exception as e:
                logger.warning(f"Quality check failed: {e}")
                continue
        
        if not ndcg_scores:
            logger.warning("⚠️  No quality scores computed")
            return QualityMetrics(0, 0, 0, 0)
        
        metrics = QualityMetrics(
            ndcg_at_5=float(np.mean(ndcg_scores)),
            mrr=float(np.mean(mrr_scores)),
            recall_at_5=float(np.mean(recall_scores)),
            total_queries=len(ndcg_scores)
        )
        
        logger.info(f"✅ Quality metrics:")
        logger.info(f"   NDCG@5: {metrics.ndcg_at_5:.3f}")
        logger.info(f"   MRR: {metrics.mrr:.3f}")
        logger.info(f"   Recall@5: {metrics.recall_at_5:.3f}")
        
        return metrics
    
    def _compute_ndcg(self, relevance_scores: List[float], k: int = 5) -> float:
        """
        Compute Normalized Discounted Cumulative Gain @ k.
        
        Args:
            relevance_scores: List of relevance scores (0.0-1.0)
            k: Number of top results to consider
        
        Returns:
            NDCG@k score
        """
        if not relevance_scores:
            return 0.0
        
        # DCG (Discounted Cumulative Gain)
        dcg = sum(
            score / np.log2(i + 2)  # +2 because log2(1) = 0
            for i, score in enumerate(relevance_scores[:k])
        )
        
        # IDCG (Ideal DCG - sorted by relevance)
        ideal_scores = sorted(relevance_scores, reverse=True)
        idcg = sum(
            score / np.log2(i + 2)
            for i, score in enumerate(ideal_scores[:k])
        )
        
        return dcg / idcg if idcg > 0 else 0.0
    
    def benchmark_cache(self, service: QdrantSemanticMemory) -> CacheMetrics:
        """
        Measure cache performance.
        
        Args:
            service: QdrantSemanticMemory service
        
        Returns:
            CacheMetrics with hit rates and sizes
        """
        logger.info("📊 Checking cache metrics...")
        
        # Get embedding cache stats
        emb_cache_stats = service.embedding_cache.stats() if hasattr(service, 'embedding_cache') else {}
        
        # Get semantic cache stats
        query_cache_stats = service.query_cache.stats() if hasattr(service, 'query_cache') and service.query_cache else {}
        
        metrics = CacheMetrics(
            embedding_cache_hit_rate=emb_cache_stats.get('hit_rate', 0.0),
            embedding_cache_size=emb_cache_stats.get('count', 0),
            semantic_cache_hit_rate=query_cache_stats.get('hit_rate', 0.0),
            semantic_cache_size=query_cache_stats.get('size', 0)
        )
        
        logger.info(f"✅ Cache metrics:")
        logger.info(f"   Embedding cache hit rate: {metrics.embedding_cache_hit_rate:.1%}")
        logger.info(f"   Embedding cache size: {metrics.embedding_cache_size}")
        logger.info(f"   Semantic cache hit rate: {metrics.semantic_cache_hit_rate:.1%}")
        logger.info(f"   Semantic cache size: {metrics.semantic_cache_size}")
        
        return metrics
    
    def run_full_benchmark(
        self,
        service: QdrantSemanticMemory,
        config_name: str = "default"
    ) -> BenchmarkResults:
        """
        Run complete benchmark suite.
        
        Args:
            service: QdrantSemanticMemory service
            config_name: Configuration name for tracking
        
        Returns:
            BenchmarkResults with all metrics
        """
        logger.info(f"\n{'='*70}")
        logger.info(f"🚀 Running DARWIN RAG Benchmark (config: {config_name})")
        logger.info(f"{'='*70}\n")
        
        # Run benchmarks
        latency = self.benchmark_latency(service)
        quality = self.benchmark_quality(service)
        cache = self.benchmark_cache(service)
        
        results = BenchmarkResults(
            latency=latency,
            quality=quality,
            cache=cache,
            timestamp=time.time(),
            config_name=config_name
        )
        
        logger.info(f"\n{'='*70}")
        logger.info(f"✅ Benchmark complete!")
        logger.info(f"{'='*70}\n")
        
        return results
    
    def save_results(self, results: BenchmarkResults, output_path: str):
        """
        Save benchmark results to JSON.
        
        Args:
            results: BenchmarkResults to save
            output_path: Output file path
        """
        output_file = Path(output_path)
        output_file.parent.mkdir(parents=True, exist_ok=True)
        
        with open(output_file, 'w') as f:
            json.dump(asdict(results), f, indent=2)
        
        logger.info(f"💾 Results saved to {output_path}")


def main():
    """Main benchmark CLI"""
    parser = argparse.ArgumentParser(description="DARWIN RAG Benchmark")
    parser.add_argument(
        '--config',
        type=str,
        default='default',
        help='Configuration name (default, baseline, reranker, etc.)'
    )
    parser.add_argument(
        '--output',
        type=str,
        default='benchmarks/results/latest.json',
        help='Output file path'
    )
    parser.add_argument(
        '--test-queries',
        type=str,
        default='benchmarks/test_queries.json',
        help='Test queries JSON file'
    )
    
    args = parser.parse_args()
    
    # Initialize service
    logger.info("Initializing Qdrant service...")
    service = QdrantSemanticMemory()
    service.initialize()
    
    # Run benchmark
    benchmark = RAGBenchmark(args.test_queries)
    results = benchmark.run_full_benchmark(service, args.config)
    
    # Save results
    benchmark.save_results(results, args.output)


if __name__ == "__main__":
    main()



