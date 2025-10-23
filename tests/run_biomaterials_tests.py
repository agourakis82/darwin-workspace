#!/usr/bin/env python3
"""
Simple test runner for Biomaterials plugin tests (without pytest).
"""

import sys
import os
from pathlib import Path

# Add project to path
sys.path.insert(0, str(Path(__file__).parent.parent / 'darwin' / 'backend' / 'kec_unified_api'))

import numpy as np
import networkx as nx

# Import test fixtures
def create_simple_graph():
    """Create a simple test graph."""
    G = nx.Graph()
    G.add_edges_from([(0, 1), (1, 2), (2, 3), (3, 0), (0, 2)])
    return G

def create_pore_network_graph():
    """Create synthetic pore network."""
    G = nx.random_geometric_graph(50, 0.3, seed=42)
    
    for node in G.nodes():
        G.nodes[node]['volume'] = np.random.uniform(100, 1000)
        G.nodes[node]['diameter'] = np.random.uniform(50, 200)
    
    for u, v in G.edges():
        G.edges[u, v]['diameter'] = np.random.uniform(20, 100)
        G.edges[u, v]['length'] = np.random.uniform(10, 50)
    
    return G

def create_scaffold_image():
    """Create synthetic 3D scaffold."""
    size = (50, 50, 50)
    x, y, z = np.meshgrid(
        np.linspace(0, 2*np.pi, size[0]),
        np.linspace(0, 2*np.pi, size[1]),
        np.linspace(0, 2*np.pi, size[2]),
        indexing='ij'
    )
    
    gyroid = np.sin(x)*np.cos(y) + np.sin(y)*np.cos(z) + np.sin(z)*np.cos(x)
    scaffold = (gyroid > 0).astype(np.uint8)
    
    return scaffold

# Import modules to test
from app.services.kec_algorithms_v2 import KEC2Algorithms

print("="*60)
print("EXECUTANDO TESTES - BIOMATERIALS PLUGIN")
print("="*60)
print()

# Test counters
passed = 0
failed = 0
errors = []

# ============================================================================
# TEST SUITE 1: KEC Algorithms V2
# ============================================================================

print("📋 Test Suite 1: KEC Algorithms V2")
print("-" * 60)

# Test 1: Spectral Entropy - Simple Graph
try:
    G = create_simple_graph()
    H = KEC2Algorithms.calculate_spectral_entropy(G)
    assert isinstance(H, float) and H >= 0
    print("✅ Test 1: Spectral entropy on simple graph")
    passed += 1
except Exception as e:
    print(f"❌ Test 1 FAILED: {e}")
    failed += 1
    errors.append(("Spectral entropy simple", str(e)))

# Test 2: Spectral Entropy - Complete Graph
try:
    G = nx.complete_graph(10)
    H = KEC2Algorithms.calculate_spectral_entropy(G)
    assert H > 1.5  # Complete graph has high entropy
    print("✅ Test 2: Spectral entropy on complete graph (high)")
    passed += 1
except Exception as e:
    print(f"❌ Test 2 FAILED: {e}")
    failed += 1
    errors.append(("Spectral entropy complete", str(e)))

# Test 3: Forman Curvature
try:
    G = create_simple_graph()
    result = KEC2Algorithms.calculate_forman_curvature(G)
    assert 'mean_curvature' in result
    assert 'negative_edges_fraction' in result
    assert 0.0 <= result['negative_edges_fraction'] <= 1.0
    print("✅ Test 3: Forman curvature calculation")
    passed += 1
except Exception as e:
    print(f"❌ Test 3 FAILED: {e}")
    failed += 1
    errors.append(("Forman curvature", str(e)))

# Test 4: Small-World Index
try:
    G = create_pore_network_graph()
    result = KEC2Algorithms.calculate_small_worldness(G)
    assert 'sigma' in result
    assert 'clustering' in result
    assert 'path_length' in result
    assert result['sigma'] >= 0
    print("✅ Test 4: Small-world index calculation")
    passed += 1
except Exception as e:
    print(f"❌ Test 4 FAILED: {e}")
    failed += 1
    errors.append(("Small-world index", str(e)))

# Test 5: Small-World Propensity
try:
    G = create_simple_graph()
    result = KEC2Algorithms.calculate_small_world_propensity(G)
    assert 'phi' in result
    assert 0.0 <= result['phi'] <= 1.0
    print("✅ Test 5: Small-world propensity calculation")
    passed += 1
except Exception as e:
    print(f"❌ Test 5 FAILED: {e}")
    failed += 1
    errors.append(("Small-world propensity", str(e)))

# Test 6: Percolation Diameter
try:
    G = create_pore_network_graph()
    d_perc = KEC2Algorithms.calculate_percolation_diameter(G)
    assert isinstance(d_perc, (int, float))
    assert d_perc >= 0
    print("✅ Test 6: Percolation diameter calculation")
    passed += 1
except Exception as e:
    print(f"❌ Test 6 FAILED: {e}")
    failed += 1
    errors.append(("Percolation diameter", str(e)))

# Test 7: Calculate All Metrics
try:
    G = create_pore_network_graph()
    result = KEC2Algorithms.calculate_all_kec_metrics(G, compute_ollivier_ricci=False)
    
    required = ['entropy', 'forman_curvature', 'small_worldness', 
                'small_world_propensity', 'percolation_diameter']
    assert all(k in result for k in required)
    print("✅ Test 7: Calculate all KEC metrics at once")
    passed += 1
except Exception as e:
    print(f"❌ Test 7 FAILED: {e}")
    failed += 1
    errors.append(("All metrics", str(e)))

# Test 8: Empty Graph Handling
try:
    G = nx.Graph()
    H = KEC2Algorithms.calculate_spectral_entropy(G)
    assert H == 0.0
    print("✅ Test 8: Empty graph handling")
    passed += 1
except Exception as e:
    print(f"❌ Test 8 FAILED: {e}")
    failed += 1
    errors.append(("Empty graph", str(e)))

# Test 9: Disconnected Graph
try:
    G = nx.Graph()
    G.add_edges_from([(0, 1), (2, 3)])
    result = KEC2Algorithms.calculate_all_kec_metrics(G)
    assert result['percolation_diameter'] == 0.0
    print("✅ Test 9: Disconnected graph percolation")
    passed += 1
except Exception as e:
    print(f"❌ Test 9 FAILED: {e}")
    failed += 1
    errors.append(("Disconnected graph", str(e)))

# Test 10: Literature Validation
try:
    G = create_pore_network_graph()
    result = KEC2Algorithms.calculate_all_kec_metrics(G)
    
    # Validate ranges from KEC paper (Agourakis, 2025)
    assert 0.0 <= result['entropy'] <= 2.0
    assert 0.0 <= result['small_world_propensity']['phi'] <= 1.0
    assert result['percolation_diameter'] >= 0
    print("✅ Test 10: Literature validation (ranges)")
    passed += 1
except Exception as e:
    print(f"❌ Test 10 FAILED: {e}")
    failed += 1
    errors.append(("Literature validation", str(e)))

print()
print("="*60)
print(f"📊 RESULTADOS: {passed} passed, {failed} failed")
print("="*60)

if errors:
    print("\n❌ ERROS ENCONTRADOS:")
    for test_name, error in errors:
        print(f"  - {test_name}: {error}")

# Return exit code
sys.exit(0 if failed == 0 else 1)



