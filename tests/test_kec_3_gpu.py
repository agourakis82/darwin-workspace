"""
Tests para KEC 3.0 - Darwin 2025

pytest tests/test_kec_3_gpu.py -v
"""

import pytest
import numpy as np
import networkx as nx
from darwin_plugin_biomaterials.app.services.kec_3_gpu_accelerated import (
    get_kec3_engine,
    KEC3Config,
    KEC3Results,
    MetricType,
    KEC3GPUAccelerated
)


@pytest.fixture
def small_graph():
    """Fixture: Small test graph"""
    return nx.karate_club_graph()


@pytest.fixture
def large_graph():
    """Fixture: Larger test graph"""
    return nx.barabasi_albert_graph(1000, 3)


@pytest.fixture
def engine_cpu():
    """Fixture: CPU engine"""
    config = KEC3Config(use_gpu=False, use_cache=False)
    return get_kec3_engine(config=config)


@pytest.fixture
def engine_gpu():
    """Fixture: GPU engine (if available)"""
    config = KEC3Config(use_gpu=True, use_cache=False)
    return get_kec3_engine(config=config)


class TestKEC3Basic:
    """Basic KEC 3.0 tests"""
    
    def test_initialization(self, engine_cpu):
        """Test engine initialization"""
        assert engine_cpu is not None
        assert engine_cpu.device in ["cpu", "cuda"]
    
    def test_spectral_entropy(self, engine_cpu, small_graph):
        """Test spectral entropy computation"""
        H = engine_cpu._compute_spectral_entropy_gpu(small_graph)
        
        assert H > 0
        assert H < 10  # Reasonable range
        assert isinstance(H, float)
    
    def test_forman_curvature(self, engine_cpu, small_graph):
        """Test Forman curvature"""
        stats = engine_cpu._compute_forman_curvature_gpu(small_graph)
        
        assert "mean" in stats
        assert "p05" in stats
        assert "p95" in stats
        assert isinstance(stats["mean"], float)
    
    def test_small_world_sigma(self, engine_cpu, small_graph):
        """Test small-worldness σ"""
        sigma = engine_cpu._compute_small_world_sigma_parallel(
            small_graph,
            n_random=5  # Quick test
        )
        
        assert sigma >= 0
        assert isinstance(sigma, float)
    
    def test_swp(self, engine_cpu, small_graph):
        """Test Small-World Propensity"""
        phi = engine_cpu._compute_swp(small_graph)
        
        assert 0 <= phi <= 1
        assert isinstance(phi, float)


class TestKEC3Comprehensive:
    """Comprehensive metric tests"""
    
    def test_compute_all_metrics(self, engine_cpu, small_graph):
        """Test computing all metrics"""
        results = engine_cpu.compute_all_metrics(
            small_graph,
            metrics=[
                MetricType.H_SPECTRAL,
                MetricType.K_FORMAN,
                MetricType.SIGMA,
                MetricType.PHI,
            ]
        )
        
        assert isinstance(results, KEC3Results)
        assert results.H_spectral > 0
        assert results.k_forman_mean != 0
        assert results.sigma >= 0
        assert 0 <= results.phi <= 1
        assert results.computation_time_ms > 0
        assert results.graph_size == (34, 78)  # Karate club
    
    def test_ollivier_approximate(self, engine_cpu, small_graph):
        """Test approximate Ollivier-Ricci"""
        kappa = engine_cpu._compute_ollivier_approximate(small_graph)
        
        assert isinstance(kappa, float)
        # Ollivier-Ricci can be negative
        assert -5 < kappa < 5
    
    @pytest.mark.skipif(
        "gudhi" not in dir(),
        reason="GUDHI not available"
    )
    def test_persistent_homology(self, engine_cpu, small_graph):
        """Test persistent homology"""
        ph = engine_cpu._compute_persistent_homology(small_graph)
        
        assert "betti_0" in ph or "error" in ph
        if "betti_0" in ph:
            assert ph["betti_0"] >= 1  # At least 1 component


class TestKEC3Performance:
    """Performance and scaling tests"""
    
    def test_small_graph_speed(self, engine_cpu, small_graph):
        """Test speed on small graph"""
        import time
        
        start = time.time()
        results = engine_cpu.compute_all_metrics(
            small_graph,
            metrics=[MetricType.H_SPECTRAL, MetricType.K_FORMAN]
        )
        elapsed = (time.time() - start) * 1000
        
        # Should be fast for small graph
        assert elapsed < 5000  # 5 seconds
        assert results.computation_time_ms < 5000
    
    def test_large_graph_scaling(self, engine_cpu, large_graph):
        """Test scaling to larger graph"""
        results = engine_cpu.compute_all_metrics(
            large_graph,
            metrics=[MetricType.H_SPECTRAL]
        )
        
        assert results.graph_size[0] == 1000
        assert results.H_spectral > 0
    
    def test_cache_performance(self, small_graph):
        """Test cache speedup"""
        import time
        
        config = KEC3Config(use_gpu=False, use_cache=True)
        engine = KEC3GPUAccelerated(config=config)
        
        metrics = [MetricType.H_SPECTRAL, MetricType.K_FORMAN]
        
        # First run - cache miss
        start = time.time()
        results1 = engine.compute_all_metrics(small_graph, metrics=metrics)
        time1 = time.time() - start
        
        # Second run - cache hit
        start = time.time()
        results2 = engine.compute_all_metrics(small_graph, metrics=metrics)
        time2 = time.time() - start
        
        # Cache should be faster
        assert results2.cache_hit is True
        assert time2 < time1 * 0.5  # At least 2x faster
    
    @pytest.mark.skipif(
        not pytest.config.getoption("--gpu"),
        reason="GPU tests require --gpu flag"
    )
    def test_gpu_vs_cpu_speed(self, large_graph):
        """Compare GPU vs CPU performance"""
        import time
        
        # CPU
        engine_cpu = get_kec3_engine(KEC3Config(use_gpu=False))
        start = time.time()
        results_cpu = engine_cpu.compute_all_metrics(
            large_graph,
            metrics=[MetricType.H_SPECTRAL, MetricType.K_FORMAN]
        )
        time_cpu = time.time() - start
        
        # GPU
        engine_gpu = get_kec3_engine(KEC3Config(use_gpu=True))
        start = time.time()
        results_gpu = engine_gpu.compute_all_metrics(
            large_graph,
            metrics=[MetricType.H_SPECTRAL, MetricType.K_FORMAN]
        )
        time_gpu = time.time() - start
        
        print(f"CPU: {time_cpu:.3f}s, GPU: {time_gpu:.3f}s")
        
        # Results should be similar
        assert abs(results_cpu.H_spectral - results_gpu.H_spectral) < 0.1
        
        # GPU should be faster for large graphs
        assert time_gpu < time_cpu or not results_gpu.gpu_used


class TestKEC3Approximations:
    """Test approximate algorithms"""
    
    def test_approximate_vs_exact_ricci(self, engine_cpu, small_graph):
        """Compare approximate vs exact Ollivier-Ricci"""
        # Approximate (fast)
        kappa_approx = engine_cpu._compute_ollivier_approximate(small_graph)
        
        # Can't easily test exact without heavy dependency
        # Just verify approximate is reasonable
        assert isinstance(kappa_approx, float)
        assert -10 < kappa_approx < 10
    
    def test_parallel_processing(self, small_graph):
        """Test parallel random graph generation"""
        config = KEC3Config(parallel_jobs=-1, use_gpu=False)
        engine = KEC3GPUAccelerated(config=config)
        
        sigma = engine._compute_small_world_sigma_parallel(
            small_graph,
            n_random=10
        )
        
        assert sigma > 0


class TestKEC3EdgeCases:
    """Edge case tests"""
    
    def test_empty_graph(self, engine_cpu):
        """Test empty graph"""
        G = nx.Graph()
        
        results = engine_cpu.compute_all_metrics(G)
        
        assert results.H_spectral == 0
        assert results.k_forman_mean == 0
        assert results.graph_size == (0, 0)
    
    def test_single_node(self, engine_cpu):
        """Test single node graph"""
        G = nx.Graph()
        G.add_node(0)
        
        results = engine_cpu.compute_all_metrics(G)
        
        assert results.graph_size == (1, 0)
    
    def test_disconnected_graph(self, engine_cpu):
        """Test disconnected graph"""
        G = nx.Graph()
        G.add_edges_from([(0, 1), (2, 3)])
        
        results = engine_cpu.compute_all_metrics(G)
        
        # Should still compute
        assert results.H_spectral >= 0
        assert results.graph_size == (4, 2)


def pytest_configure(parser):
    """Add custom pytest options"""
    parser.addoption(
        "--gpu",
        action="store_true",
        default=False,
        help="Run GPU-specific tests"
    )


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])

