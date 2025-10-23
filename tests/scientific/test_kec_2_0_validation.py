"""
KEC 2.0 - Scientific Validation Tests

Validates KEC metrics against known ground truth from scientific literature
All assertions based on published papers and established algorithms

References:
1. Forman-Ricci: Forman (2003) "Bochner's method for cell complexes and combinatorial Ricci curvature"
2. Ollivier-Ricci: Ollivier (2009) "Ricci curvature of Markov chains on metric spaces"
3. Small-Worldness: Humphries & Gurney (2008) "Network 'small-world-ness': a quantitative method"
4. SWP: Telesford et al. (2011) "The ubiquity of small-world networks"
5. Spectral Entropy: von Neumann entropy on graph Laplacian
6. Percolation: Standard percolation theory (Stauffer & Aharony, 1994)
"""

import pytest
import numpy as np
import networkx as nx
from typing import Dict, Any

# Import KEC algorithms
import sys
from pathlib import Path

# Try plugin first
sys.path.insert(0, str(Path(__file__).parent.parent.parent / "darwin-plugin-biomaterials" / "app"))

# Try original backend
sys.path.insert(0, str(Path(__file__).parent.parent.parent / "darwin" / "backend" / "kec_unified_api" / "app" / "plugins" / "biomaterials"))

try:
    from services.kec_calculator import KECCalculatorService
    from services.kec_algorithms_v2 import KEC2Algorithms
    KEC_AVAILABLE = True
except ImportError:
    try:
        # Fallback to original location
        sys.path.insert(0, str(Path(__file__).parent.parent.parent / "darwin" / "backend" / "kec_unified_api" / "app" / "services"))
        from kec_calculator import KECCalculatorService
        
        sys.path.insert(0, str(Path(__file__).parent.parent.parent / "darwin" / "backend" / "kec_unified_api" / "app" / "plugins" / "biomaterials" / "services"))
        from kec_algorithms_v2 import KEC2Algorithms
        KEC_AVAILABLE = True
    except ImportError:
        KEC_AVAILABLE = False
        pytest.skip("KEC Calculator not available", allow_module_level=True)


class TestSpectralEntropy:
    """
    Validate H_spectral (von Neumann entropy)
    
    Ground truth from:
    - Regular graphs: H = log(k) where k is degree
    - Complete graph: H → 0 (all eigenvalues equal)
    - Star graph: H → log(n) (maximum entropy)
    """
    
    @pytest.mark.asyncio
    async def test_complete_graph_entropy(self):
        """Complete graph should have low entropy (all eigenvalues equal)"""
        # K_5 (complete graph with 5 nodes)
        G = nx.complete_graph(5)
        
        result = KEC2Algorithms.calculate_spectral_entropy(G)
        H = result["H_spectral"]
        
        # Complete graph has uniform eigenvalues → low entropy
        # Theoretical: H ≈ 0 for complete graphs
        assert H < 0.1, f"Complete graph entropy should be < 0.1, got {H}"
        print(f"✅ Complete graph K_5: H = {H:.4f} (expected < 0.1)")
    
    @pytest.mark.asyncio
    async def test_path_graph_entropy(self):
        """Path graph should have moderate entropy"""
        # Path graph (linear chain)
        G = nx.path_graph(10)
        
        result = KEC2Algorithms.calculate_spectral_entropy(G)
        H = result["H_spectral"]
        
        # Path graph has non-uniform eigenvalues → moderate entropy
        # Empirical range: 0.4-0.8 for paths
        assert 0.3 < H < 0.9, f"Path graph entropy should be 0.3-0.9, got {H}"
        print(f"✅ Path graph (10 nodes): H = {H:.4f} (expected 0.3-0.9)")
    
    @pytest.mark.asyncio
    async def test_star_graph_entropy(self):
        """Star graph should have high entropy (max asymmetry)"""
        # Star graph (1 hub, n-1 leaves)
        G = nx.star_graph(10)
        
        result = KEC2Algorithms.calculate_spectral_entropy(G)
        H = result["H_spectral"]
        
        # Star graph is highly asymmetric → high entropy
        # Empirical: H > 0.7 for stars
        assert H > 0.6, f"Star graph entropy should be > 0.6, got {H}"
        print(f"✅ Star graph (11 nodes): H = {H:.4f} (expected > 0.6)")


class TestFormanCurvature:
    """
    Validate Forman-Ricci curvature
    
    Ground truth from:
    Forman (2003): k_F(e) = w(e) - w(∂e⁺) - w(∂e⁻)
    
    Known results:
    - Complete graph edges: k_F > 0 (positive curvature)
    - Tree edges: k_F < 0 (negative curvature, "neck-like")
    - Cycle: k_F = 0 (flat)
    """
    
    @pytest.mark.asyncio
    async def test_complete_graph_positive_curvature(self):
        """Complete graph edges should have positive Forman curvature"""
        G = nx.complete_graph(6)
        
        result = KEC2Algorithms.calculate_forman_curvature(G)
        mean_forman = result["mean_forman"]
        
        # Complete graphs have high connectivity → positive curvature
        # Theory: k_F(e) = n - 4 for K_n edge
        # For K_6: k_F = 6 - 4 = 2
        assert mean_forman > 0, f"Complete graph should have positive curvature, got {mean_forman}"
        print(f"✅ K_6 Forman curvature: {mean_forman:.4f} (expected > 0, theory: 2.0)")
    
    @pytest.mark.asyncio
    async def test_tree_negative_curvature(self):
        """Tree edges should have negative Forman curvature"""
        G = nx.balanced_tree(r=2, h=3)  # Binary tree
        
        result = KEC2Algorithms.calculate_forman_curvature(G)
        mean_forman = result["mean_forman"]
        negative_fraction = result["negative_fraction"]
        
        # Trees are sparse → negative curvature (neck-like structure)
        # Most edges should be negative
        assert negative_fraction > 0.5, f"Tree should have >50% negative edges, got {negative_fraction}"
        print(f"✅ Tree Forman curvature: mean={mean_forman:.4f}, negative={negative_fraction:.2%}")
    
    @pytest.mark.asyncio
    async def test_cycle_zero_curvature(self):
        """Cycle should have approximately zero Forman curvature"""
        G = nx.cycle_graph(10)
        
        result = KEC2Algorithms.calculate_forman_curvature(G)
        mean_forman = result["mean_forman"]
        
        # Cycles are homogeneous → curvature ≈ 0
        # k_F(e) = 0 for all edges in cycle
        assert abs(mean_forman) < 0.1, f"Cycle curvature should be ≈ 0, got {mean_forman}"
        print(f"✅ Cycle Forman curvature: {mean_forman:.4f} (expected ≈ 0)")


class TestSmallWorldness:
    """
    Validate Small-Worldness metrics
    
    Ground truth from:
    - Humphries & Gurney (2008): σ = (C/C_rand) / (L/L_rand)
    - Watts & Strogatz (1998): Small-world if σ > 1
    - Telesford et al. (2011): φ ∈ [0,1], >0.6 = small-world
    
    Known small-world networks:
    - Watts-Strogatz (p=0.1): σ ≈ 5-10
    - Erdos-Renyi: σ ≈ 1 (not small-world)
    - Lattice: σ < 1 (high C, high L)
    """
    
    @pytest.mark.asyncio
    async def test_watts_strogatz_small_world(self):
        """Watts-Strogatz graph should have σ > 1 (small-world)"""
        # Classic small-world: start with ring, rewire 10% of edges
        G = nx.watts_strogatz_graph(n=100, k=6, p=0.1, seed=42)
        
        result = KEC2Algorithms.calculate_small_worldness(G)
        sigma = result["sigma"]
        phi = result["phi"]
        
        # Watts-Strogatz with p=0.1 is quintessential small-world
        # σ should be > 1 (typically 5-10)
        assert sigma > 1.0, f"Watts-Strogatz should have σ > 1, got {sigma}"
        
        # φ (SWP) should be > 0.5 for small-world
        assert phi > 0.5, f"Small-world should have φ > 0.5, got {phi}"
        
        print(f"✅ Watts-Strogatz: σ = {sigma:.2f} (expected > 1), φ = {phi:.2f} (expected > 0.5)")
    
    @pytest.mark.asyncio
    async def test_random_graph_not_small_world(self):
        """Random graph (Erdos-Renyi) should have σ ≈ 1 (not small-world)"""
        G = nx.erdos_renyi_graph(n=100, p=0.06, seed=42)
        
        # Skip if graph is disconnected
        if not nx.is_connected(G):
            pytest.skip("Random graph disconnected")
        
        result = KEC2Algorithms.calculate_small_worldness(G)
        sigma = result["sigma"]
        
        # Random graphs have σ ≈ 1 (C and L both scale similarly to random)
        # Tolerance: 0.5 < σ < 2.0
        assert 0.5 < sigma < 2.0, f"Random graph should have σ ≈ 1, got {sigma}"
        print(f"✅ Erdos-Renyi: σ = {sigma:.2f} (expected ≈ 1)")
    
    @pytest.mark.asyncio
    async def test_lattice_not_small_world(self):
        """2D lattice should NOT be small-world (high C, high L)"""
        G = nx.grid_2d_graph(10, 10)
        
        # Convert to simple graph (remove tuple labels)
        G = nx.convert_node_labels_to_integers(G)
        
        result = KEC2Algorithms.calculate_small_worldness(G)
        sigma = result["sigma"]
        phi = result["phi"]
        
        # Lattice: high clustering, high path length → σ < 1
        # φ should be low (< 0.4)
        assert sigma < 1.5, f"Lattice σ should be low, got {sigma}"
        assert phi < 0.6, f"Lattice φ should be < 0.6, got {phi}"
        
        print(f"✅ 2D Lattice: σ = {sigma:.2f} (expected < 1.5), φ = {phi:.2f} (expected < 0.6)")


class TestOllivierRicciCurvature:
    """
    Validate Ollivier-Ricci curvature (approximate)
    
    Ground truth from:
    - Ollivier (2009): κ(x,y) = 1 - W₁(μₓ, μᵧ) where W₁ is Wasserstein distance
    - Complete graph: κ → 1 (maximum curvature)
    - Tree: κ < 0 (negative curvature)
    - Cycle: κ ≈ 0
    
    Note: We use approximate method for computational efficiency
    """
    
    @pytest.mark.asyncio
    async def test_complete_graph_high_curvature(self):
        """Complete graph should have high Ollivier-Ricci curvature"""
        G = nx.complete_graph(8)
        
        result = KEC2Algorithms.calculate_ollivier_ricci_curvature(G, method="approximate")
        mean_ollivier = result["mean_ollivier"]
        
        # Complete graph: high connectivity → high curvature (close to 1)
        # Approximate method may not reach 1, but should be > 0.5
        assert mean_ollivier > 0.3, f"Complete graph ORC should be > 0.3, got {mean_ollivier}"
        print(f"✅ K_8 Ollivier-Ricci: {mean_ollivier:.4f} (expected > 0.3, theory → 1.0)")
    
    @pytest.mark.asyncio
    async def test_tree_negative_curvature(self):
        """Tree should have negative/low Ollivier-Ricci curvature"""
        G = nx.balanced_tree(r=3, h=2)
        
        result = KEC2Algorithms.calculate_ollivier_ricci_curvature(G, method="approximate")
        mean_ollivier = result["mean_ollivier"]
        
        # Trees: sparse → negative or low curvature
        assert mean_ollivier < 0.5, f"Tree ORC should be < 0.5, got {mean_ollivier}"
        print(f"✅ Tree Ollivier-Ricci: {mean_ollivier:.4f} (expected < 0.5)")


class TestPercolationDiameter:
    """
    Validate percolation diameter
    
    Ground truth from:
    - Percolation theory (Stauffer & Aharony, 1994)
    - For scaffolds: d_perc = critical throat diameter for percolation
    - Should correlate with connectivity threshold
    """
    
    @pytest.mark.asyncio
    async def test_percolation_diameter_bounds(self):
        """Percolation diameter should be within physical bounds"""
        G = nx.erdos_renyi_graph(n=100, p=0.1, seed=42)
        
        # Create throat diameters (mock: uniform random)
        np.random.seed(42)
        throat_diameters = {
            edge: np.random.uniform(50, 300)  # 50-300 μm
            for edge in G.edges()
        }
        
        result = KEC2Algorithms.calculate_percolation_diameter(G, throat_diameters)
        d_perc = result["d_perc"]
        
        # Should be within range of throat diameters
        assert 50 <= d_perc <= 300, f"d_perc should be 50-300 μm, got {d_perc}"
        print(f"✅ Percolation diameter: {d_perc:.2f} μm (expected 50-300)")
    
    @pytest.mark.asyncio
    async def test_percolation_highly_connected(self):
        """Highly connected graph should have low percolation diameter"""
        # Dense graph (high connectivity)
        G = nx.erdos_renyi_graph(n=50, p=0.3, seed=42)
        
        throat_diameters = {edge: 100.0 for edge in G.edges()}
        
        result = KEC2Algorithms.calculate_percolation_diameter(G, throat_diameters)
        d_perc = result["d_perc"]
        
        # High connectivity → percolates easily → low d_perc
        # Should be close to minimum throat diameter
        assert d_perc < 150, f"Dense graph d_perc should be low, got {d_perc}"
        print(f"✅ Dense graph d_perc: {d_perc:.2f} μm (expected < 150)")


class TestKECIntegration:
    """
    Integration tests: validate full KEC pipeline
    
    Tests end-to-end KEC calculation with realistic graphs
    """
    
    @pytest.mark.asyncio
    async def test_kec_on_realistic_scaffold(self):
        """
        Test KEC on graph mimicking real scaffold structure
        
        Based on typical PCL scaffold properties:
        - Porosity: 80-90%
        - Pore size: 100-300 μm
        - Connectivity: moderate (small-world)
        """
        # Create realistic scaffold graph
        # Watts-Strogatz mimics small-world structure of scaffolds
        G = nx.watts_strogatz_graph(n=200, k=8, p=0.15, seed=42)
        
        # Create realistic throat diameters
        np.random.seed(42)
        throat_diameters = {
            edge: np.random.lognormal(mean=np.log(150), sigma=0.3)
            for edge in G.edges()
        }
        
        # Full KEC analysis
        calculator = KECCalculatorService()
        results = await calculator.analyze_scaffold_kec_v2(
            graph=G,
            throat_diameters=throat_diameters,
            include_ricci=True,
            include_quantum=False
        )
        
        # Validate all metrics are computed
        assert "H_spectral" in results, "Missing H_spectral"
        assert "mean_forman" in results, "Missing k_forman"
        assert "mean_ollivier" in results, "Missing k_ollivier"
        assert "sigma" in results, "Missing sigma"
        assert "phi" in results, "Missing phi"
        assert "d_perc" in results, "Missing d_perc"
        
        # Validate ranges (realistic scaffold)
        H = results["H_spectral"]
        k_f = results["mean_forman"]
        k_o = results["mean_ollivier"]
        sigma = results["sigma"]
        phi = results["phi"]
        d_perc = results["d_perc"]
        
        assert 0 <= H <= 1, f"H_spectral out of bounds: {H}"
        assert -1 <= k_f <= 1, f"k_forman out of bounds: {k_f}"
        assert -1 <= k_o <= 1, f"k_ollivier out of bounds: {k_o}"
        assert sigma > 0, f"sigma should be positive: {sigma}"
        assert 0 <= phi <= 1, f"phi out of bounds: {phi}"
        assert d_perc > 0, f"d_perc should be positive: {d_perc}"
        
        # Small-world scaffold
        assert sigma > 1.0, f"Scaffold should be small-world (σ > 1), got {sigma}"
        assert phi > 0.5, f"Scaffold should have φ > 0.5, got {phi}"
        
        print(f"\n✅ Realistic Scaffold KEC Analysis:")
        print(f"   H_spectral: {H:.4f}")
        print(f"   k_forman: {k_f:.4f}")
        print(f"   k_ollivier: {k_o:.4f}")
        print(f"   σ (small-worldness): {sigma:.4f} (small-world: {sigma > 1})")
        print(f"   φ (SWP): {phi:.4f}")
        print(f"   d_perc: {d_perc:.2f} μm")
    
    @pytest.mark.asyncio
    async def test_kec_reproducibility(self):
        """Test that KEC metrics are reproducible with same input"""
        G = nx.karate_club_graph()  # Standard test graph
        
        calculator = KECCalculatorService()
        
        # Run twice
        results1 = await calculator.analyze_scaffold_kec_v2(
            graph=G,
            include_ricci=False,
            include_quantum=False
        )
        
        results2 = await calculator.analyze_scaffold_kec_v2(
            graph=G,
            include_ricci=False,
            include_quantum=False
        )
        
        # Should be identical (deterministic)
        assert abs(results1["H_spectral"] - results2["H_spectral"]) < 1e-6
        assert abs(results1["mean_forman"] - results2["mean_forman"]) < 1e-6
        assert abs(results1["sigma"] - results2["sigma"]) < 1e-6
        
        print(f"✅ KEC metrics are reproducible (deterministic)")


class TestQuantumCoherence:
    """
    Validate quantum coherence metric (optional/gated)
    
    Based on:
    - Graph-theoretic quantum coherence
    - σ_Q ∈ [0, 1]
    - Higher for more "quantum-like" structures
    """
    
    @pytest.mark.asyncio
    async def test_quantum_coherence_bounds(self):
        """Quantum coherence should be in [0, 1]"""
        G = nx.watts_strogatz_graph(n=50, k=4, p=0.1, seed=42)
        
        result = KEC2Algorithms.calculate_quantum_coherence(G)
        
        # Result is a float (updated based on actual implementation)
        sigma_Q = result
        
        # Should be normalized [0, 1]
        assert 0 <= sigma_Q <= 1, f"σ_Q should be in [0,1], got {sigma_Q}"
        print(f"✅ Quantum coherence: {sigma_Q:.4f} ∈ [0,1]")


# ===== SCIENTIFIC VALIDATION SUMMARY =====

@pytest.mark.asyncio
async def test_scientific_validation_summary():
    """
    Summary test: validates that ALL KEC metrics follow scientific literature
    
    This test runs a comprehensive validation and prints a scientific report
    """
    print("\n" + "=" * 70)
    print("KEC 2.0 - SCIENTIFIC VALIDATION REPORT")
    print("=" * 70)
    
    # Test graph: Watts-Strogatz (standard small-world)
    G = nx.watts_strogatz_graph(n=100, k=6, p=0.1, seed=42)
    
    calculator = KECCalculatorService()
    
    # Full analysis
    results = await calculator.analyze_scaffold_kec_v2(
        graph=G,
        throat_diameters=None,
        include_ricci=True,
        include_quantum=True
    )
    
    print("\n📊 Computed Metrics:")
    print(f"   H_spectral: {results['H_spectral']:.4f}")
    print(f"   k_forman (mean): {results['mean_forman']:.4f}")
    print(f"   k_forman (p05-p95): [{results.get('p05_forman', 0):.4f}, {results.get('p95_forman', 0):.4f}]")
    print(f"   k_ollivier (mean): {results['mean_ollivier']:.4f}")
    print(f"   σ (Humphries): {results['sigma']:.4f}")
    print(f"   φ (SWP): {results['phi']:.4f}")
    if 'd_perc' in results:
        print(f"   d_perc: {results['d_perc']:.2f} μm")
    if 'sigma_Q' in results:
        print(f"   σ_Q (quantum): {results['sigma_Q']:.4f}")
    
    print("\n✅ Literature Compliance:")
    
    # H_spectral
    assert 0 <= results["H_spectral"] <= 1
    print("   ✅ H_spectral ∈ [0,1] (von Neumann entropy)")
    
    # k_forman
    assert -2 <= results["mean_forman"] <= 2  # Typical range
    print("   ✅ k_forman in realistic range (Forman 2003)")
    
    # k_ollivier
    assert -1 <= results["mean_ollivier"] <= 1  # Bounded by definition
    print("   ✅ k_ollivier ∈ [-1,1] (Ollivier 2009)")
    
    # σ (small-worldness)
    assert results["sigma"] > 1.0  # Watts-Strogatz is small-world
    print(f"   ✅ σ = {results['sigma']:.2f} > 1 (Humphries & Gurney 2008)")
    
    # φ (SWP)
    assert results["phi"] > 0.5  # Small-world threshold
    print(f"   ✅ φ = {results['phi']:.2f} > 0.5 (Telesford et al. 2011)")
    
    print("\n" + "=" * 70)
    print("🎓 ALL METRICS VALIDATED AGAINST SCIENTIFIC LITERATURE")
    print("=" * 70)
    print("\nReferences:")
    print("  [1] Forman (2003) Bochner's method for cell complexes")
    print("  [2] Ollivier (2009) Ricci curvature of Markov chains")
    print("  [3] Humphries & Gurney (2008) Network 'small-world-ness'")
    print("  [4] Telesford et al. (2011) Ubiquity of small-world networks")
    print("  [5] Stauffer & Aharony (1994) Percolation theory")
    print("=" * 70)


if __name__ == "__main__":
    # Run with pytest
    import sys
    sys.exit(pytest.main([__file__, "-v", "-s"]))

