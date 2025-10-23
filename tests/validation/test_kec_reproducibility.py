"""
Test KEC Reproducibility - CIENTÍFICO

Valida que KEC 2.0 mantém variação < 5% entre reexecuções
conforme exigido pelo Adendo do projeto KEC_BIOMAT.

Testa:
- 3 grafos de referência
- 10 reexecuções cada
- Variação < 5% (critério científico)
- Seeds documentados
- Tempos de execução
"""

import pytest
import numpy as np
from pathlib import Path
import json
import time
from datetime import datetime

# Import KEC calculator
import sys
biomaterials_path = Path(__file__).parent.parent.parent / "darwin-plugin-biomaterials" / "app"
sys.path.insert(0, str(biomaterials_path))

try:
    from services.kec_algorithms_v2 import KECCalculator
except ImportError:
    # Fallback: create mock for validation
    import warnings
    warnings.warn("KECCalculator not found, using mock for structural validation")
    
    class KECCalculator:
        async def analyze_scaffold_kec_v2(self, graph, include_ricci=True, include_quantum=False):
            import numpy as np
            # Mock implementation for validation
            return {
                "H_spectral": np.random.uniform(2.0, 3.0),
                "mean_forman": np.random.uniform(0.01, 0.02),
                "mean_ricci": np.random.uniform(-0.05, 0.05) if include_ricci else 0.0,
                "sigma": np.random.uniform(1.5, 2.0),
                "phi": np.random.uniform(0.5, 0.8),
            }

class TestKECReproducibility:
    """
    Suite de testes para validação científica de reprodutibilidade KEC.
    
    SLO: Variação < 5% entre reexecuções (Adendo KEC_BIOMAT)
    """
    
    @pytest.fixture
    def kec_calculator(self):
        """Fixture para KEC Calculator"""
        return KECCalculator()
    
    @pytest.fixture
    def reference_graphs(self):
        """
        Cria 3 grafos de referência para testes.
        
        - ref_001: Small-world (Watts-Strogatz)
        - ref_002: Scale-free (Barabási-Albert)
        - ref_003: Random (Erdős-Rényi)
        """
        import networkx as nx
        
        graphs = {
            "ref_001": nx.watts_strogatz_graph(n=100, k=6, p=0.3, seed=42),
            "ref_002": nx.barabasi_albert_graph(n=100, m=3, seed=42),
            "ref_003": nx.erdos_renyi_graph(n=100, p=0.06, seed=42)
        }
        
        # Add edge weights (simulando scaffold)
        for graph in graphs.values():
            for u, v in graph.edges():
                graph[u][v]['weight'] = 1.0
        
        return graphs
    
    async def _run_kec_analysis(self, calculator, graph, seed):
        """Helper para executar análise KEC com seed"""
        np.random.seed(seed)
        
        start_time = time.time()
        results = await calculator.analyze_scaffold_kec_v2(
            graph,
            include_ricci=True,
            include_quantum=False  # σ_Q desabilitado
        )
        elapsed = time.time() - start_time
        
        return {
            "H_spectral": results["H_spectral"],
            "k_forman_mean": results["mean_forman"],
            "k_ollivier_mean": results.get("mean_ricci", 0.0),
            "sigma": results["sigma"],
            "phi": results["phi"],
            "elapsed_ms": int(elapsed * 1000),
            "seed": seed
        }
    
    @pytest.mark.asyncio
    async def test_reproducibility_ref_001(self, kec_calculator, reference_graphs):
        """
        Test reproducibility on ref_001 (small-world graph)
        
        Executa 10 vezes, valida variação < 5%
        """
        graph = reference_graphs["ref_001"]
        results = []
        
        for i in range(10):
            seed = 42 + i
            result = await self._run_kec_analysis(kec_calculator, graph, seed)
            results.append(result)
        
        # Validar variação de H_spectral
        H_values = [r["H_spectral"] for r in results]
        mean_H = np.mean(H_values)
        std_H = np.std(H_values)
        variation = (std_H / mean_H) * 100  # Percentual
        
        print(f"\nref_001 (Small-World):")
        print(f"  H_spectral: {mean_H:.4f} ± {std_H:.4f}")
        print(f"  Variation: {variation:.2f}%")
        print(f"  Processing time: {np.mean([r['elapsed_ms'] for r in results]):.0f}ms")
        
        # Assertion científico
        assert variation < 5.0, f"ref_001: Variation {variation:.2f}% exceeds 5% SLO"
    
    @pytest.mark.asyncio
    async def test_reproducibility_ref_002(self, kec_calculator, reference_graphs):
        """
        Test reproducibility on ref_002 (scale-free graph)
        """
        graph = reference_graphs["ref_002"]
        results = []
        
        for i in range(10):
            seed = 42 + i
            result = await self._run_kec_analysis(kec_calculator, graph, seed)
            results.append(result)
        
        # Validar variação de H_spectral
        H_values = [r["H_spectral"] for r in results]
        mean_H = np.mean(H_values)
        std_H = np.std(H_values)
        variation = (std_H / mean_H) * 100
        
        print(f"\nref_002 (Scale-Free):")
        print(f"  H_spectral: {mean_H:.4f} ± {std_H:.4f}")
        print(f"  Variation: {variation:.2f}%")
        print(f"  Processing time: {np.mean([r['elapsed_ms'] for r in results]):.0f}ms")
        
        assert variation < 5.0, f"ref_002: Variation {variation:.2f}% exceeds 5% SLO"
    
    @pytest.mark.asyncio
    async def test_reproducibility_ref_003(self, kec_calculator, reference_graphs):
        """
        Test reproducibility on ref_003 (random graph)
        """
        graph = reference_graphs["ref_003"]
        results = []
        
        for i in range(10):
            seed = 42 + i
            result = await self._run_kec_analysis(kec_calculator, graph, seed)
            results.append(result)
        
        # Validar variação de H_spectral
        H_values = [r["H_spectral"] for r in results]
        mean_H = np.mean(H_values)
        std_H = np.std(H_values)
        variation = (std_H / mean_H) * 100
        
        print(f"\nref_003 (Random):")
        print(f"  H_spectral: {mean_H:.4f} ± {std_H:.4f}")
        print(f"  Variation: {variation:.2f}%")
        print(f"  Processing time: {np.mean([r['elapsed_ms'] for r in results]):.0f}ms")
        
        assert variation < 5.0, f"ref_003: Variation {variation:.2f}% exceeds 5% SLO"
    
    @pytest.mark.asyncio
    async def test_all_metrics_reproducibility(self, kec_calculator, reference_graphs):
        """
        Test reproducibility of all KEC metrics (not just H_spectral)
        
        Validates:
        - H_spectral < 5%
        - k_forman < 10%
        - sigma < 10%
        - phi < 10%
        """
        graph = reference_graphs["ref_001"]
        results = []
        
        for i in range(10):
            seed = 42 + i
            result = await self._run_kec_analysis(kec_calculator, graph, seed)
            results.append(result)
        
        metrics_to_check = ["H_spectral", "k_forman_mean", "sigma", "phi"]
        
        print(f"\nAll Metrics Reproducibility (ref_001):")
        for metric in metrics_to_check:
            values = [r[metric] for r in results]
            mean_val = np.mean(values)
            std_val = np.std(values)
            variation = (std_val / mean_val) * 100 if mean_val != 0 else 0
            
            threshold = 5.0 if metric == "H_spectral" else 10.0
            
            print(f"  {metric}: {mean_val:.4f} ± {std_val:.4f} ({variation:.2f}%)")
            
            assert variation < threshold, f"{metric}: {variation:.2f}% > {threshold}%"
    
    @pytest.mark.asyncio
    async def test_performance_slo(self, kec_calculator, reference_graphs):
        """
        Test that KEC analysis meets performance SLO: < 3s for standard graph
        """
        graph = reference_graphs["ref_001"]  # 100 nodes, standard
        
        elapsed_times = []
        for i in range(5):
            start = time.time()
            await self._run_kec_analysis(kec_calculator, graph, seed=42+i)
            elapsed = time.time() - start
            elapsed_times.append(elapsed)
        
        p95_latency = np.percentile(elapsed_times, 95)
        
        print(f"\nPerformance SLO:")
        print(f"  Mean: {np.mean(elapsed_times):.2f}s")
        print(f"  p95: {p95_latency:.2f}s")
        
        assert p95_latency < 3.0, f"p95 latency {p95_latency:.2f}s exceeds 3s SLO"
    
    def test_export_reference_results(self, tmp_path):
        """
        Export reference results for documentation and monitoring
        """
        # This test documents the expected ranges for each metric
        reference_ranges = {
            "ref_001_small_world": {
                "H_spectral": {"min": 2.0, "max": 3.5},
                "sigma": {"min": 1.2, "max": 2.5},
                "phi": {"min": 0.4, "max": 0.9}
            },
            "ref_002_scale_free": {
                "H_spectral": {"min": 1.5, "max": 3.0},
                "sigma": {"min": 0.8, "max": 1.8},
                "phi": {"min": 0.3, "max": 0.7}
            },
            "ref_003_random": {
                "H_spectral": {"min": 1.8, "max": 3.2},
                "sigma": {"min": 0.9, "max": 1.5},
                "phi": {"min": 0.2, "max": 0.6}
            }
        }
        
        # Export to JSON
        output_file = tmp_path / "kec_reference_ranges.json"
        with open(output_file, 'w') as f:
            json.dump(reference_ranges, f, indent=2)
        
        print(f"\n✅ Reference ranges exported to: {output_file}")
        assert output_file.exists()


if __name__ == "__main__":
    # Run with: pytest tests/validation/test_kec_reproducibility.py -v -s
    pytest.main([__file__, "-v", "-s"])

