"""
Teste Rápido KEC 2.0 - Pipeline Completo Simplificado
MicroCT → Grafo → KEC (sem small-worldness completo para velocidade)
"""

import sys
import logging
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).parent.parent / "darwin/backend/kec_unified_api"))

from app.services.microct_processor import MicroCTProcessor
from app.services.kec_algorithms_v2 import KEC2Algorithms
import networkx as nx

logging.basicConfig(level=logging.INFO, format='%(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def main():
    print("\n" + "="*80)
    print("TESTE PIPELINE KEC 2.0: MicroCT → Grafo de Poros → KEC Metrics")
    print("="*80 + "\n")
    
    # 1. Gerar scaffold
    print("[1/4] Gerando scaffold sintético (50³ voxels)...")
    processor = MicroCTProcessor(voxel_size_um=10.0)
    np.random.seed(42)
    scaffold = processor.generate_synthetic_scaffold(
        size=(50, 50, 50),
        porosity=0.7,
        structure_type="blobs"
    )
    print(f"✓ Scaffold: ε={np.sum(scaffold)/scaffold.size:.3f}\n")
    
    # 2. Processar
    print("[2/4] Processando imagem MicroCT...")
    microct_data = processor.process_image(scaffold, filter_sigma=0.5)
    print(f"✓ Processado: ε={microct_data.porosity:.3f}\n")
    
    # 3. Extrair grafo
    print("[3/4] Extraindo grafo de poros (SNOW)...")
    pore_network = processor.extract_pore_network(microct_data, r_max=3)
    print(f"✓ Grafo: {pore_network.n_pores} poros, {pore_network.n_throats} gargantas\n")
    
    # 4. KEC Metrics
    print("[4/4] Calculando KEC 2.0...")
    graph = pore_network.graph
    
    print(f"  Grafo: n={graph.number_of_nodes()}, m={graph.number_of_edges()}")
    print(f"  Conectado: {nx.is_connected(graph)}")
    print(f"  Grau médio: {np.mean([d for _, d in graph.degree()]):.2f}\n")
    
    # Entropia
    H = KEC2Algorithms.calculate_spectral_entropy(graph)
    print(f"  H_espectral = {H:.3f} bits")
    
    # Forman
    forman = KEC2Algorithms.calculate_forman_curvature(graph)
    print(f"  Forman: mean={forman['mean_forman']:.2f}, neg%={forman['negative_fraction']*100:.1f}%")
    
    # d_perc
    d_perc = KEC2Algorithms.calculate_percolation_diameter(graph, pore_network.throat_diameters)
    print(f"  d_perc = {d_perc:.1f} μm")
    
    # Small-worldness (básico - sem grafos aleatórios)
    C = nx.average_clustering(graph)
    print(f"  Clustering = {C:.3f}")
    
    # Validações rápidas
    print("\n" + "-"*80)
    print("VALIDAÇÃO:")
    passed = 0
    total = 0
    
    total += 1
    if H > 0.3:
        print(f"  ✓ H_espectral > 0.3 bits: {H:.3f}")
        passed += 1
    else:
        print(f"  ✗ H_espectral BAIXA: {H:.3f}")
    
    total += 1
    if nx.is_connected(graph):
        print(f"  ✓ Grafo conectado")
        passed += 1
    else:
        print(f"  ✗ Grafo desconectado")
    
    total += 1
    if d_perc > 0:
        print(f"  ✓ Percolação presente: d_perc={d_perc:.1f} μm")
        passed += 1
    else:
        print(f"  ✗ Sem percolação")
    
    total += 1
    if pore_network.n_pores > 50:
        print(f"  ✓ Poros suficientes: {pore_network.n_pores}")
        passed += 1
    else:
        print(f"  ✗ Poucos poros: {pore_network.n_pores}")
    
    total += 1
    if forman['negative_fraction'] < 0.5:
        print(f"  ✓ Forman aceitável: {forman['negative_fraction']*100:.1f}% negativas")
        passed += 1
    else:
        print(f"  ✗ Muitas arestas negativas: {forman['negative_fraction']*100:.1f}%")
    
    print("-"*80)
    print(f"\nRESULTADO: {passed}/{total} testes passaram ({passed/total*100:.0f}%)")
    
    if passed >= 4:
        print("\n✓✓✓ PIPELINE KEC 2.0 FUNCIONANDO ✓✓✓\n")
        return 0
    else:
        print("\n✗✗✗ PIPELINE FALHOU ✗✗✗\n")
        return 1

if __name__ == "__main__":
    try:
        exit_code = main()
        sys.exit(exit_code)
    except Exception as e:
        logger.error(f"ERRO: {e}", exc_info=True)
        sys.exit(1)




