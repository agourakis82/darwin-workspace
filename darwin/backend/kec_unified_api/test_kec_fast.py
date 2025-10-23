#!/usr/bin/env python3
"""
Teste RÁPIDO KEC - Validação Funcional
======================================
Versão ultrarrápida para CI/CD e validação básica.

Autor: Dr. Demetrios Chiuratto Agourakis
Data: Outubro/2025
"""

import json
import time
import sys
from pathlib import Path
import networkx as nx
import numpy as np

sys.path.append(str(Path(__file__).parent))

from app.plugins.biomaterials.services.kec_metrics import calculate_kec_metrics
from app.plugins.biomaterials.services.mestrado_microct_pipeline import MicroCTPipeline

def main():
    print("\n" + "="*80)
    print("TESTE RÁPIDO KEC METRICS (Validação Funcional)")
    print("="*80 + "\n")
    
    results = {}
    t_total = time.time()
    
    # 1. Small-world (50 nós - RÁPIDO)
    print("1. SMALL-WORLD (n=50)")
    print("-" * 80)
    t0 = time.time()
    G_sw = nx.watts_strogatz_graph(50, 6, 0.3, seed=42)
    kec_sw = calculate_kec_metrics(G_sw, include_ollivier_ricci=False)
    t1 = time.time()
    
    print(f"  Tempo: {t1-t0:.2f}s")
    print(f"  H_spectral:     {kec_sw['entropy']['H_spectral']:.3f} bits")
    print(f"  H_random_walk:  {kec_sw['entropy']['H_random_walk']:.3f} bits")
    print(f"  Forman mean:    {kec_sw['curvature']['forman']['mean']:.3f}")
    print(f"  Sigma (σ):      {kec_sw['coherence']['sigma']:.3f}")
    print(f"  Phi (ϕ):        {kec_sw['coherence']['phi']:.3f}")
    results['small_world'] = {'kec': kec_sw, 'runtime_sec': t1-t0}
    
    # 2. Scaffold sintético (15³ = 3375 voxels - MUITO RÁPIDO)
    print("\n2. SCAFFOLD SINTÉTICO (15×15×15)")
    print("-" * 80)
    t0 = time.time()
    
    np.random.seed(42)
    size = 15
    binary_img = np.random.rand(size, size, size) > 0.4
    
    pipeline = MicroCTPipeline(voxel_size_um=10.0)
    kec_scaffold = pipeline.calculate_kec_metrics(
        binary_img,
        sample_id="test_fast",
        include_ollivier_ricci=False,
        output_dir=Path("./test_output")
    )
    t1 = time.time()
    
    pn = kec_scaffold['pore_network']
    kec = kec_scaffold['kec_metrics']
    
    print(f"  Tempo: {t1-t0:.2f}s")
    print(f"  Poros: {pn['num_pores']}, Gargantas: {pn['num_throats']}")
    print(f"  Diâmetro percolação: {pn['percolation_diameter_um']:.1f} μm")
    print(f"  H_spectral:     {kec['entropy']['H_spectral']:.3f} bits")
    print(f"  Forman mean:    {kec['curvature']['forman']['mean']:.3f}")
    print(f"  Sigma (σ):      {kec['coherence']['sigma']:.3f}")
    results['scaffold'] = {'kec': kec_scaffold, 'runtime_sec': t1-t0}
    
    t_total_end = time.time()
    
    # Validação
    print("\n" + "="*80)
    print("VALIDAÇÃO:")
    print("="*80)
    
    checks = {
        "Small-world σ > 2": kec_sw['coherence']['sigma'] > 2.0,
        "Small-world ϕ > 0.7": kec_sw['coherence']['phi'] > 0.7,
        "Scaffold H_spectral > 0": kec['entropy']['H_spectral'] > 0,
        "Scaffold tem poros": pn['num_pores'] > 0,
        "Tempo total < 30s": (t_total_end - t_total) < 30.0,
    }
    
    all_pass = True
    for check, passed in checks.items():
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"  {status}: {check}")
        if not passed:
            all_pass = False
    
    # Salvar
    output_file = Path("./test_output/test_kec_fast_results.json")
    output_file.parent.mkdir(parents=True, exist_ok=True)
    with open(output_file, 'w') as f:
        json.dump(results, f, indent=2, default=str)
    
    print("\n" + "="*80)
    print(f"{'✅ SUCESSO' if all_pass else '❌ FALHA'}: Teste completado em {t_total_end-t_total:.2f}s")
    print(f"📁 Resultados: {output_file}")
    print("="*80 + "\n")
    
    return 0 if all_pass else 1


if __name__ == "__main__":
    sys.exit(main())

