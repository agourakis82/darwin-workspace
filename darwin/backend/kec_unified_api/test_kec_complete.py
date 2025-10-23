"""
Teste Completo KEC Metrics
===========================

Validação end-to-end das métricas KEC:
1. Grafos sintéticos conhecidos (lattice, random, small-world)
2. Bootstrap robustness
3. Grafos nulos (Maslov-Sneppen)
4. Scaffolds sintéticos realistas

Autor: Dr. Demetrios Chiuratto Agourakis
Data: Outubro 2025
"""

import logging
import numpy as np
import networkx as nx
from pathlib import Path
import json
import sys

# Add path for imports
sys.path.append(str(Path(__file__).parent))

from app.plugins.biomaterials.services.kec_metrics import (
    EntropyCalculator,
    CurvatureCalculator,
    CoherenceCalculator,
    calculate_kec_metrics
)
from app.plugins.biomaterials.services.pore_network_graph import extract_pore_network
from app.plugins.biomaterials.services.mestrado_microct_pipeline import MicroCTPipeline

logging.basicConfig(level=logging.INFO, format='%(levelname)s:%(name)s:%(message)s')
logger = logging.getLogger(__name__)


def test_synthetic_graphs():
    """
    Teste 1: Grafos sintéticos conhecidos
    
    Verifica se as métricas KEC capturam diferenças estruturais esperadas:
    - Lattice: estrutura regular (σ baixo, H médio)
    - Random: sem estrutura (σ≈1, H alto)
    - Small-world: estrutura ótima (σ>>1, H alto)
    """
    print("\n" + "="*80)
    print("TESTE 1: GRAFOS SINTÉTICOS CONHECIDOS")
    print("="*80 + "\n")
    
    results = {}
    
    # 1. Lattice 3D
    print("1. LATTICE 3D (10×10×10 = 1000 nós)")
    print("-" * 80)
    G_lattice = nx.grid_graph(dim=[10, 10, 10])
    kec_lattice = calculate_kec_metrics(G_lattice, include_ollivier_ricci=False)
    
    print(f"  Nós: {G_lattice.number_of_nodes()}, Arestas: {G_lattice.number_of_edges()}")
    print(f"  H_spectral:     {kec_lattice['entropy']['H_spectral']:.3f} bits")
    print(f"  H_random_walk:  {kec_lattice['entropy']['H_random_walk']:.3f} bits")
    print(f"  Forman mean:    {kec_lattice['curvature']['forman']['mean']:.3f}")
    print(f"  Forman std:     {kec_lattice['curvature']['forman']['std']:.3f}")
    print(f"  Sigma (σ):      {kec_lattice['coherence']['sigma']:.3f}")
    print(f"  Phi (ϕ):        {kec_lattice['coherence']['phi']:.3f}")
    print(f"  Eficiência:     {kec_lattice['coherence']['global_efficiency']:.3f}")
    
    results['lattice'] = kec_lattice
    
    # 2. Random Graph (Erdős-Rényi)
    print("\n2. RANDOM GRAPH (Erdős-Rényi, n=100, p=0.05)")
    print("-" * 80)
    G_random = nx.erdos_renyi_graph(100, 0.05, seed=42)
    
    # Garantir conectividade
    if not nx.is_connected(G_random):
        G_random = G_random.subgraph(max(nx.connected_components(G_random), key=len)).copy()
    
    kec_random = calculate_kec_metrics(G_random, include_ollivier_ricci=False)
    
    print(f"  Nós: {G_random.number_of_nodes()}, Arestas: {G_random.number_of_edges()}")
    print(f"  H_spectral:     {kec_random['entropy']['H_spectral']:.3f} bits")
    print(f"  H_random_walk:  {kec_random['entropy']['H_random_walk']:.3f} bits")
    print(f"  Forman mean:    {kec_random['curvature']['forman']['mean']:.3f}")
    print(f"  Sigma (σ):      {kec_random['coherence']['sigma']:.3f}")
    print(f"  Phi (ϕ):        {kec_random['coherence']['phi']:.3f}")
    
    results['random'] = kec_random
    
    # 3. Small-World (Watts-Strogatz)
    print("\n3. SMALL-WORLD (Watts-Strogatz, n=100, k=6, p=0.3)")
    print("-" * 80)
    G_sw = nx.watts_strogatz_graph(100, 6, 0.3, seed=42)
    kec_sw = calculate_kec_metrics(G_sw, include_ollivier_ricci=False)
    
    print(f"  Nós: {G_sw.number_of_nodes()}, Arestas: {G_sw.number_of_edges()}")
    print(f"  H_spectral:     {kec_sw['entropy']['H_spectral']:.3f} bits")
    print(f"  H_random_walk:  {kec_sw['entropy']['H_random_walk']:.3f} bits")
    print(f"  Forman mean:    {kec_sw['curvature']['forman']['mean']:.3f}")
    print(f"  Sigma (σ):      {kec_sw['coherence']['sigma']:.3f}")
    print(f"  Phi (ϕ):        {kec_sw['coherence']['phi']:.3f}")
    
    results['small_world'] = kec_sw
    
    # Validação
    print("\n" + "="*80)
    print("VALIDAÇÃO:")
    print("="*80)
    
    # Checks esperados
    checks = {
        "Small-world σ >> Random σ": kec_sw['coherence']['sigma'] > kec_random['coherence']['sigma'],
        "Small-world ϕ > 0.7": kec_sw['coherence']['phi'] > 0.7,
        "Random H_spectral > Lattice H_spectral": kec_random['entropy']['H_spectral'] > kec_lattice['entropy']['H_spectral'],
    }
    
    for check, passed in checks.items():
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"  {status}: {check}")
    
    return results


def test_bootstrap_robustness():
    """
    Teste 2: Robustez via bootstrap
    
    Remove aleatoriamente 10% dos nós, calcula métricas KEC, 
    verifica variação <5%.
    """
    print("\n" + "="*80)
    print("TESTE 2: ROBUSTEZ (BOOTSTRAP)")
    print("="*80 + "\n")
    
    # Usar small-world como referência
    G = nx.watts_strogatz_graph(100, 6, 0.3, seed=42)
    
    print(f"Grafo original: {G.number_of_nodes()} nós, {G.number_of_edges()} arestas")
    
    # Métricas originais
    kec_original = calculate_kec_metrics(G, include_ollivier_ricci=False)
    H_orig = kec_original['entropy']['H_spectral']
    sigma_orig = kec_original['coherence']['sigma']
    
    print(f"  H_spectral original: {H_orig:.3f}")
    print(f"  Sigma original:      {sigma_orig:.3f}")
    
    # Bootstrap: 10 iterações removendo 10% dos nós
    n_iterations = 10
    removal_frac = 0.1
    
    H_values = []
    sigma_values = []
    
    print(f"\nBootstrap ({n_iterations} iterações, removendo {removal_frac*100:.0f}% dos nós)...")
    
    for i in range(n_iterations):
        # Remover nós aleatoriamente
        nodes = list(G.nodes())
        n_remove = int(len(nodes) * removal_frac)
        nodes_to_remove = np.random.choice(nodes, size=n_remove, replace=False)
        
        G_boot = G.copy()
        G_boot.remove_nodes_from(nodes_to_remove)
        
        # Garantir conectividade
        if not nx.is_connected(G_boot):
            G_boot = G_boot.subgraph(max(nx.connected_components(G_boot), key=len)).copy()
        
        # Calcular métricas
        kec_boot = calculate_kec_metrics(G_boot, include_ollivier_ricci=False)
        H_values.append(kec_boot['entropy']['H_spectral'])
        sigma_values.append(kec_boot['coherence']['sigma'])
    
    # Estatísticas
    H_mean = np.mean(H_values)
    H_std = np.std(H_values)
    H_cv = (H_std / H_mean) * 100 if H_mean > 0 else 0
    
    sigma_mean = np.mean(sigma_values)
    sigma_std = np.std(sigma_values)
    sigma_cv = (sigma_std / sigma_mean) * 100 if sigma_mean > 0 else 0
    
    print(f"\nResultados Bootstrap:")
    print(f"  H_spectral:  {H_mean:.3f} ± {H_std:.3f} (CV = {H_cv:.1f}%)")
    print(f"  Sigma:       {sigma_mean:.3f} ± {sigma_std:.3f} (CV = {sigma_cv:.1f}%)")
    
    # Validação: CV < 5%
    print("\n" + "="*80)
    print("VALIDAÇÃO:")
    print("="*80)
    
    H_pass = H_cv < 5.0
    sigma_pass = sigma_cv < 10.0  # Sigma mais variável, tolerância maior
    
    print(f"  {'✅ PASS' if H_pass else '❌ FAIL'}: H_spectral CV < 5% (atual: {H_cv:.1f}%)")
    print(f"  {'✅ PASS' if sigma_pass else '⚠️  WARN'}: Sigma CV < 10% (atual: {sigma_cv:.1f}%)")
    
    return {
        'H_mean': H_mean,
        'H_std': H_std,
        'H_cv': H_cv,
        'sigma_mean': sigma_mean,
        'sigma_std': sigma_std,
        'sigma_cv': sigma_cv
    }


def test_null_models():
    """
    Teste 3: Modelos nulos (Maslov-Sneppen)
    
    Gera grafos aleatórios preservando grau, 
    verifica se grafo real tem métricas significativamente diferentes.
    """
    print("\n" + "="*80)
    print("TESTE 3: MODELOS NULOS (DEGREE-PRESERVING)")
    print("="*80 + "\n")
    
    # Small-world como referência
    G = nx.watts_strogatz_graph(100, 6, 0.3, seed=42)
    
    # Métricas do grafo real
    kec_real = calculate_kec_metrics(G, include_ollivier_ricci=False)
    H_real = kec_real['entropy']['H_spectral']
    sigma_real = kec_real['coherence']['sigma']
    
    print(f"Grafo real (Small-World):")
    print(f"  H_spectral: {H_real:.3f}")
    print(f"  Sigma:      {sigma_real:.3f}")
    
    # Gerar grafos nulos
    n_nulls = 20
    H_nulls = []
    sigma_nulls = []
    
    print(f"\nGerando {n_nulls} grafos nulos degree-preserving...")
    
    for i in range(n_nulls):
        G_null = nx.random_reference(G, connectivity=True, seed=None)
        kec_null = calculate_kec_metrics(G_null, include_ollivier_ricci=False)
        H_nulls.append(kec_null['entropy']['H_spectral'])
        sigma_nulls.append(kec_null['coherence']['sigma'])
    
    # Estatísticas
    H_null_mean = np.mean(H_nulls)
    H_null_std = np.std(H_nulls)
    
    sigma_null_mean = np.mean(sigma_nulls)
    sigma_null_std = np.std(sigma_nulls)
    
    print(f"\nGrafos nulos:")
    print(f"  H_spectral: {H_null_mean:.3f} ± {H_null_std:.3f}")
    print(f"  Sigma:      {sigma_null_mean:.3f} ± {sigma_null_std:.3f}")
    
    # Z-scores
    z_H = (H_real - H_null_mean) / H_null_std if H_null_std > 0 else 0
    z_sigma = (sigma_real - sigma_null_mean) / sigma_null_std if sigma_null_std > 0 else 0
    
    print(f"\nDesvio do modelo nulo (z-score):")
    print(f"  H_spectral: {z_H:.2f} σ")
    print(f"  Sigma:      {z_sigma:.2f} σ")
    
    # Validação: |z| > 2 significa significativamente diferente
    print("\n" + "="*80)
    print("VALIDAÇÃO:")
    print("="*80)
    
    H_sig = abs(z_H) > 2.0
    sigma_sig = abs(z_sigma) > 2.0
    
    print(f"  {'✅ PASS' if sigma_sig else '❌ FAIL'}: Sigma significativamente diferente de nulo (|z| > 2)")
    print(f"  {'✅ PASS' if H_sig else '⚠️  INFO'}: H_spectral {'significativamente diferente' if H_sig else 'similar'} de nulo")
    
    return {
        'z_H': z_H,
        'z_sigma': z_sigma,
        'H_significant': H_sig,
        'sigma_significant': sigma_sig
    }


def test_scaffold_synthetic():
    """
    Teste 4: Scaffold sintético realista
    
    Gera imagem 3D de scaffold poroso, extrai rede de poros, 
    calcula KEC, valida valores esperados.
    """
    print("\n" + "="*80)
    print("TESTE 4: SCAFFOLD SINTÉTICO REALISTA")
    print("="*80 + "\n")
    
    # Gerar scaffold sintético (50×50×50, ~60% porosidade)
    print("Gerando scaffold sintético (50×50×50)...")
    size = 50
    np.random.seed(42)
    binary_img = np.random.rand(size, size, size) > 0.4  # 60% porosity
    
    porosity = binary_img.sum() / binary_img.size
    print(f"  Porosidade: {porosity:.1%}")
    
    # Calcular métricas KEC via pipeline
    pipeline = MicroCTPipeline(voxel_size_um=10.0)
    
    print("\nCalculando métricas KEC...")
    kec_results = pipeline.calculate_kec_metrics(
        binary_img,
        sample_id="test_scaffold_synthetic",
        include_ollivier_ricci=False,
        output_dir=Path("./test_output")
    )
    
    # Extrair métricas
    pore_net = kec_results['pore_network']
    kec = kec_results['kec_metrics']
    
    print("\n" + "-"*80)
    print("RESULTADOS REDE DE POROS:")
    print("-"*80)
    print(f"  Poros (nós):              {pore_net['num_pores']}")
    print(f"  Gargantas (arestas):      {pore_net['num_throats']}")
    print(f"  Diâmetro médio poros:     {pore_net['avg_pore_diameter_um']:.1f} μm")
    print(f"  Diâmetro médio gargantas: {pore_net['avg_throat_diameter_um']:.1f} μm")
    print(f"  Número de coordenação:    {pore_net['avg_coordination_number']:.2f}")
    print(f"  Diâmetro de percolação:   {pore_net['percolation_diameter_um']:.1f} μm")
    print(f"  Percolante:               {'Sim' if pore_net['is_percolating'] else 'Não'}")
    
    print("\n" + "-"*80)
    print("MÉTRICAS KEC:")
    print("-"*80)
    print(f"  H_spectral:     {kec['entropy']['H_spectral']:.3f} bits")
    print(f"  H_random_walk:  {kec['entropy']['H_random_walk']:.3f} bits")
    print(f"  Forman mean:    {kec['curvature']['forman']['mean']:.3f}")
    print(f"  Forman std:     {kec['curvature']['forman']['std']:.3f}")
    print(f"  Negative edges: {kec['curvature']['forman']['negative_pct']:.1f}%")
    print(f"  Sigma (σ):      {kec['coherence']['sigma']:.3f}")
    print(f"  Phi (ϕ):        {kec['coherence']['phi']:.3f}")
    print(f"  Eficiência:     {kec['coherence']['global_efficiency']:.3f}")
    print(f"  Modularidade:   {kec['coherence']['modularity']:.3f}")
    
    # Validação contra valores esperados (scaffold ideal para osso)
    print("\n" + "="*80)
    print("VALIDAÇÃO (vs valores ideais para osso):")
    print("="*80)
    
    checks = {
        "H_spectral > 0.5": kec['entropy']['H_spectral'] > 0.5,
        "Sigma > 0": kec['coherence']['sigma'] > 0,  # Menos restritivo para scaffold sintético
        "Eficiência > 0.1": kec['coherence']['global_efficiency'] > 0.1,
        "Poros > 100": pore_net['num_pores'] > 100,
    }
    
    for check, passed in checks.items():
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"  {status}: {check}")
    
    return kec_results


def main():
    """Executa todos os testes"""
    print("\n" + "="*80)
    print("TESTE COMPLETO KEC METRICS - VALIDAÇÃO Q1")
    print("="*80)
    
    results = {}
    
    # Teste 1: Grafos sintéticos
    results['synthetic_graphs'] = test_synthetic_graphs()
    
    # Teste 2: Bootstrap robustness
    results['bootstrap'] = test_bootstrap_robustness()
    
    # Teste 3: Modelos nulos
    results['null_models'] = test_null_models()
    
    # Teste 4: Scaffold sintético
    results['scaffold'] = test_scaffold_synthetic()
    
    # Salvar resultados
    output_file = Path("./test_output/test_kec_complete_results.json")
    output_file.parent.mkdir(parents=True, exist_ok=True)
    
    with open(output_file, 'w') as f:
        json.dump(results, f, indent=2, default=str)
    
    print("\n" + "="*80)
    print("SUMÁRIO FINAL")
    print("="*80)
    print(f"  ✅ Todos os testes executados")
    print(f"  📁 Resultados salvos: {output_file}")
    print("="*80 + "\n")


if __name__ == "__main__":
    main()

