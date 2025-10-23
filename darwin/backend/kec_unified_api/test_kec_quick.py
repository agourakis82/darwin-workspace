"""
Teste Rápido KEC - Validação Básica
====================================

Teste simplificado para validação rápida das métricas KEC.

Autor: Dr. Demetrios Chiuratto Agourakis
Data: Outubro 2025
"""

import logging
import numpy as np
import networkx as nx
from pathlib import Path
import sys

sys.path.append(str(Path(__file__).parent))

from app.plugins.biomaterials.services.kec_metrics import calculate_kec_metrics
from app.plugins.biomaterials.services.pore_network_graph import extract_pore_network

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def main():
    print("\n" + "="*80)
    print("TESTE RÁPIDO KEC METRICS")
    print("="*80 + "\n")
    
    # 1. Small-world (grafo pequeno)
    print("1. SMALL-WORLD (Watts-Strogatz, n=50)")
    print("-" * 80)
    G_sw = nx.watts_strogatz_graph(50, 6, 0.3, seed=42)
    kec = calculate_kec_metrics(G_sw, include_ollivier_ricci=False)
    
    print(f"  Nós: {G_sw.number_of_nodes()}, Arestas: {G_sw.number_of_edges()}")
    print(f"  H_spectral:     {kec['entropy']['H_spectral']:.3f} bits")
    print(f"  H_random_walk:  {kec['entropy']['H_random_walk']:.3f} bits")
    print(f"  Forman mean:    {kec['curvature']['forman']['mean']:.3f}")
    print(f"  Sigma (σ):      {kec['coherence']['sigma']:.3f}")
    print(f"  Phi (ϕ):        {kec['coherence']['phi']:.3f}")
    
    # 2. Scaffold sintético pequeno
    print("\n2. SCAFFOLD SINTÉTICO (20×20×20)")
    print("-" * 80)
    
    size = 20
    np.random.seed(42)
    binary_img = np.random.rand(size, size, size) > 0.4
    
    print("  Extraindo rede de poros...")
    G, stats = extract_pore_network(binary_img, voxel_size_um=10.0, method="manual")
    
    print(f"  Poros: {stats.num_pores}, Gargantas: {stats.num_throats}")
    print(f"  Diâmetro de percolação: {stats.percolation_diameter_um:.1f} μm")
    
    print("  Calculando KEC...")
    kec_scaffold = calculate_kec_metrics(G, include_ollivier_ricci=False)
    
    print(f"  H_spectral:     {kec_scaffold['entropy']['H_spectral']:.3f} bits")
    print(f"  Forman mean:    {kec_scaffold['curvature']['forman']['mean']:.3f}")
    print(f"  Sigma (σ):      {kec_scaffold['coherence']['sigma']:.3f}")
    print(f"  Eficiência:     {kec_scaffold['coherence']['global_efficiency']:.3f}")
    
    # Validação
    print("\n" + "="*80)
    print("VALIDAÇÃO:")
    print("="*80)
    
    checks = {
        "Small-world σ > 1": kec['coherence']['sigma'] > 1,
        "Small-world ϕ > 0.5": kec['coherence']['phi'] > 0.5,
        "Scaffold H_spectral > 0.3": kec_scaffold['entropy']['H_spectral'] > 0.3,
        "Scaffold tem poros": stats.num_pores > 0,
    }
    
    all_pass = True
    for check, passed in checks.items():
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"  {status}: {check}")
        if not passed:
            all_pass = False
    
    print("\n" + "="*80)
    if all_pass:
        print("✅ TODOS OS TESTES PASSARAM!")
    else:
        print("⚠️  ALGUNS TESTES FALHARAM")
    print("="*80 + "\n")


if __name__ == "__main__":
    main()


