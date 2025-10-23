#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
TESTE COMPLETO KEC METRICS — v2 (KEC 2.0 aligned)
==================================================
Validação end-to-end das métricas KEC com controles reprodutíveis,
modelos nulos (Maslov–Sneppen), bootstrap e scaffold sintético.

Mudanças chave vs. versão anterior:
- Semente global (reprodutibilidade total).
- Modelos nulos por *connected_double_edge_swap* (grau preservado), com niter configurável.
- Registro de *runtimes* e ambiente (DoD/Q1).
- CLI (argparse) para n_bootstrap, n_nulls, include_orc, seed, sizes.
- *σ_Q* (coerência "quântica") opcional (--sigma-q), conforme Adendo KEC 2.0.
- Salvamento estruturado em JSON único com PASS/WARN/FAIL.

Autor: Dr. Demetrios Chiuratto Agourakis
Data: Outubro/2025
"""

from __future__ import annotations

import argparse
import json
import logging
import os
import platform
import sys
import time
from dataclasses import dataclass, asdict
from pathlib import Path
from typing import Any, Dict, Optional

import networkx as nx
import numpy as np

# Adapte se necessário: caminho local do projeto para importar serviços
sys.path.append(str(Path(__file__).parent))

# Serviços do seu projeto (mantidos como no seu script original)
from app.plugins.biomaterials.services.kec_metrics import (
    calculate_kec_metrics,
)
from app.plugins.biomaterials.services.mestrado_microct_pipeline import MicroCTPipeline

logging.basicConfig(level=logging.INFO, format='%(levelname)s:%(name)s:%(message)s')
log = logging.getLogger("kec_test_v2")

# ---------- Utilidades ----------

def set_global_seed(seed: int) -> np.random.Generator:
    np.random.seed(seed)
    rng = np.random.default_rng(seed)
    return rng


def maslov_sneppen_null(G: nx.Graph, niter: int = 10, seed: Optional[int] = None,
                        connectivity: bool = True) -> nx.Graph:
    """
    Gera um grafo nulo preservando a sequência de graus via *edge swaps*.
    - niter: múltiplo proporcional ao nº de arestas (nswap = niter * |E|)
    - Se networkx não suportar a função conectada, tenta *double_edge_swap* com fallback.
    """
    H = G.copy()
    nswap = max(1, niter * H.number_of_edges())
    try:
        if connectivity:
            nx.algorithms.swap.connected_double_edge_swap(
                H, nswap=nswap, max_tries=10 * nswap, seed=seed
            )
        else:
            nx.algorithms.swap.double_edge_swap(
                H, nswap=nswap, max_tries=10 * nswap, seed=seed
            )
        return H
    except Exception:
        # Fallback antigo (algumas versões do NX possuem random_reference)
        try:
            return nx.random_reference(G, niter=niter, connectivity=connectivity, seed=seed)
        except Exception as e:
            raise RuntimeError(f"Maslov–Sneppen falhou: {e}")


def safe_sigma_q_from_graph(G: nx.Graph, beta: float = 0.1, max_n: int = 250) -> Optional[float]:
    """
    σ_Q opcional (KEC 2.0): S(diag ρ) − S(ρ), com ρ = exp(-β L_norm) / Tr[exp(-β L_norm)].
    - Cálculo por autodecomposição densa; limita a grafos até max_n nós (para evitar alto custo).
    - Retorna None se indisponível.
    """
    try:
        n = G.number_of_nodes()
        if n > max_n:
            return None
        import numpy as np
        from numpy.linalg import eigh
        L = nx.normalized_laplacian_matrix(G).astype(float).toarray()
        w, U = eigh(L)                           # autovalores/auto-vetores
        ew = np.exp(-beta * w)
        Z = float(np.sum(ew))
        p = ew / Z                                # espectro de ρ
        # Entropia quântica S(ρ)
        S_q = float(-np.sum(np.where(p > 0, p * np.log(p), 0.0)))
        # diag(ρ) = sum_k p_k * (u_ik)^2
        diag_rho = (U**2) @ p
        diag_rho = diag_rho / float(np.sum(diag_rho))
        S_c = float(-np.sum(np.where(diag_rho > 0, diag_rho * np.log(diag_rho), 0.0)))
        return S_c - S_q
    except Exception:
        return None


def bits(x: float) -> float:
    """Converte nats → bits."""
    return x / np.log(2.0)


@dataclass
class CheckResult:
    label: str
    passed: bool
    value: Optional[float] = None
    threshold: Optional[float] = None


# ---------- Testes ----------

def test_synthetic_graphs(rng: np.random.Generator) -> Dict[str, Any]:
    t0 = time.perf_counter()
    results: Dict[str, Any] = {}

    print("\n" + "=" * 80)
    print("TESTE 1: GRAFOS SINTÉTICOS CONHECIDOS")
    print("=" * 80 + "\n")

    # 1) Lattice 3D
    print("1. LATTICE 3D (10×10×10 = 1000 nós)")
    print("-" * 80)
    G_lattice = nx.grid_graph(dim=[10, 10, 10])
    # Normalizar rótulos (inteiros) opcionalmente
    G_lattice = nx.convert_node_labels_to_integers(G_lattice, ordering="sorted")
    k_lattice = calculate_kec_metrics(G_lattice, include_ollivier_ricci=False)
    print(f"  Nós: {G_lattice.number_of_nodes()}, Arestas: {G_lattice.number_of_edges()}")
    print(f"  H_spectral:     {k_lattice['entropy']['H_spectral']:.3f} bits")
    print(f"  H_random_walk:  {k_lattice['entropy']['H_random_walk']:.3f} bits")
    print(f"  Forman mean:    {k_lattice['curvature']['forman']['mean']:.3f}")
    print(f"  Forman std:     {k_lattice['curvature']['forman']['std']:.3f}")
    print(f"  Sigma (σ):      {k_lattice['coherence']['sigma']:.3f}")
    print(f"  Phi (ϕ):        {k_lattice['coherence']['phi']:.3f}")
    print(f"  Eficiência:     {k_lattice['coherence']['global_efficiency']:.3f}")
    results['lattice'] = k_lattice

    # 2) Erdos–Rényi
    print("\n2. RANDOM GRAPH (Erdős–Rényi, n=100, p=0.05)")
    print("-" * 80)
    G_rand = nx.erdos_renyi_graph(100, 0.05, seed=42)
    if not nx.is_connected(G_rand):
        G_rand = G_rand.subgraph(max(nx.connected_components(G_rand), key=len)).copy()
    k_rand = calculate_kec_metrics(G_rand, include_ollivier_ricci=False)
    print(f"  Nós: {G_rand.number_of_nodes()}, Arestas: {G_rand.number_of_edges()}")
    print(f"  H_spectral:     {k_rand['entropy']['H_spectral']:.3f} bits")
    print(f"  H_random_walk:  {k_rand['entropy']['H_random_walk']:.3f} bits")
    print(f"  Forman mean:    {k_rand['curvature']['forman']['mean']:.3f}")
    print(f"  Sigma (σ):      {k_rand['coherence']['sigma']:.3f}")
    print(f"  Phi (ϕ):        {k_rand['coherence']['phi']:.3f}")
    results['random'] = k_rand

    # 3) Small-World
    print("\n3. SMALL-WORLD (Watts–Strogatz, n=100, k=6, p=0.3)")
    print("-" * 80)
    G_sw = nx.watts_strogatz_graph(100, 6, 0.3, seed=42)
    k_sw = calculate_kec_metrics(G_sw, include_ollivier_ricci=False)
    print(f"  Nós: {G_sw.number_of_nodes()}, Arestas: {G_sw.number_of_edges()}")
    print(f"  H_spectral:     {k_sw['entropy']['H_spectral']:.3f} bits")
    print(f"  H_random_walk:  {k_sw['entropy']['H_random_walk']:.3f} bits")
    print(f"  Forman mean:    {k_sw['curvature']['forman']['mean']:.3f}")
    print(f"  Sigma (σ):      {k_sw['coherence']['sigma']:.3f}")
    print(f"  Phi (ϕ):        {k_sw['coherence']['phi']:.3f}")
    results['small_world'] = k_sw

    # Validações esperadas
    checks = [
        CheckResult("Small-world σ > Random σ", k_sw['coherence']['sigma'] > k_rand['coherence']['sigma']),
        CheckResult("Small-world ϕ > 0.7", k_sw['coherence']['phi'] > 0.7, value=k_sw['coherence']['phi'], threshold=0.7),
        CheckResult("Random H_spectral > Lattice H_spectral", k_rand['entropy']['H_spectral'] > k_lattice['entropy']['H_spectral']),
    ]
    print("\n" + "=" * 80 + "\nVALIDAÇÃO:\n" + "=" * 80)
    for chk in checks:
        status = "✅ PASS" if chk.passed else "❌ FAIL"
        extra = "" if chk.value is None else f"  (valor {chk.value:.3f}; limiar {chk.threshold})"
        print(f"  {status}: {chk.label}{extra}")

    t1 = time.perf_counter()
    results['runtime_sec'] = t1 - t0
    return results


def test_bootstrap_robustness(rng: np.random.Generator, n_iterations: int = 10, removal_frac: float = 0.10) -> Dict[str, Any]:
    t0 = time.perf_counter()
    print("\n" + "=" * 80)
    print("TESTE 2: ROBUSTEZ (BOOTSTRAP)")
    print("=" * 80 + "\n")

    G = nx.watts_strogatz_graph(100, 6, 0.3, seed=42)
    print(f"Grafo original: {G.number_of_nodes()} nós, {G.number_of_edges()} arestas")

    k_orig = calculate_kec_metrics(G, include_ollivier_ricci=False)
    H0 = k_orig['entropy']['H_spectral']
    s0 = k_orig['coherence']['sigma']
    print(f"  H_spectral original: {H0:.3f}")
    print(f"  Sigma original:      {s0:.3f}")

    H_vals, s_vals = [], []
    print(f"\nBootstrap ({n_iterations} iterações, removendo {removal_frac*100:.0f}% dos nós)...")

    for i in range(n_iterations):
        nodes = np.array(list(G.nodes()))
        n_remove = max(1, int(len(nodes) * removal_frac))
        nodes_to_remove = rng.choice(nodes, size=n_remove, replace=False)
        Gb = G.copy()
        Gb.remove_nodes_from(nodes_to_remove)
        if not nx.is_connected(Gb):
            Gb = Gb.subgraph(max(nx.connected_components(Gb), key=len)).copy()
        kb = calculate_kec_metrics(Gb, include_ollivier_ricci=False)
        H_vals.append(kb['entropy']['H_spectral'])
        s_vals.append(kb['coherence']['sigma'])

    H_vals = np.array(H_vals); s_vals = np.array(s_vals)
    H_mean, H_std = float(H_vals.mean()), float(H_vals.std())
    s_mean, s_std = float(s_vals.mean()), float(s_vals.std())
    H_cv = 100.0 * H_std / H_mean if H_mean > 0 else 0.0
    s_cv = 100.0 * s_std / s_mean if s_mean > 0 else 0.0

    print(f"\nResultados Bootstrap:")
    print(f"  H_spectral:  {H_mean:.3f} ± {H_std:.3f} (CV = {H_cv:.1f}%)")
    print(f"  Sigma:       {s_mean:.3f} ± {s_std:.3f} (CV = {s_cv:.1f}%)")

    print("\n" + "=" * 80 + "\nVALIDAÇÃO:\n" + "=" * 80)
    print(f"  {'✅ PASS' if H_cv < 5.0 else '❌ FAIL'}: H_spectral CV < 5% (atual: {H_cv:.1f}%)")
    print(f"  {'✅ PASS' if s_cv < 10.0 else '⚠️  WARN'}: Sigma CV < 10% (atual: {s_cv:.1f}%)")

    t1 = time.perf_counter()
    return {
        'H_mean': H_mean, 'H_std': H_std, 'H_cv': H_cv,
        'sigma_mean': s_mean, 'sigma_std': s_std, 'sigma_cv': s_cv,
        'runtime_sec': t1 - t0,
    }


def test_null_models(rng: np.random.Generator, n_nulls: int = 20, niter_ms: int = 10) -> Dict[str, Any]:
    t0 = time.perf_counter()
    print("\n" + "=" * 80)
    print("TESTE 3: MODELOS NULOS (DEGREE-PRESERVING)")
    print("=" * 80 + "\n")

    G = nx.watts_strogatz_graph(100, 6, 0.3, seed=42)
    k_real = calculate_kec_metrics(G, include_ollivier_ricci=False)
    H_r = k_real['entropy']['H_spectral']
    s_r = k_real['coherence']['sigma']
    print(f"Grafo real (Small-World):")
    print(f"  H_spectral: {H_r:.3f}")
    print(f"  Sigma:      {s_r:.3f}")

    H_nulls, s_nulls = [], []
    print(f"\nGerando {n_nulls} grafos nulos (Maslov–Sneppen, niter={niter_ms})...")
    for i in range(n_nulls):
        G0 = maslov_sneppen_null(G, niter=niter_ms, seed=int(rng.integers(1, 10**9)), connectivity=True)
        k0 = calculate_kec_metrics(G0, include_ollivier_ricci=False)
        H_nulls.append(k0['entropy']['H_spectral'])
        s_nulls.append(k0['coherence']['sigma'])

    H_nulls = np.array(H_nulls); s_nulls = np.array(s_nulls)
    H_mu, H_sd = float(H_nulls.mean()), float(H_nulls.std(ddof=1) if len(H_nulls) > 1 else 0.0)
    s_mu, s_sd = float(s_nulls.mean()), float(s_nulls.std(ddof=1) if len(s_nulls) > 1 else 0.0)

    # Z-scores + p-valor empírico (unilateral por desvio na direção esperada para σ)
    z_H = (H_r - H_mu) / H_sd if H_sd > 0 else float('inf')
    z_s = (s_r - s_mu) / s_sd if s_sd > 0 else float('inf')
    p_emp_H = float(np.mean(H_nulls >= H_r))
    p_emp_s = float(np.mean(s_nulls <= s_r))  # esperamos σ real > nulo

    print(f"\nGrafos nulos:")
    print(f"  H_spectral: {H_mu:.3f} ± {H_sd:.3f}")
    print(f"  Sigma:      {s_mu:.3f} ± {s_sd:.3f}")

    print(f"\nDesvio do modelo nulo:")
    print(f"  H_spectral: z = {z_H:.2f}, p_emp = {p_emp_H:.3f}")
    print(f"  Sigma:      z = {z_s:.2f}, p_emp = {p_emp_s:.3f}")

    print("\n" + "=" * 80 + "\nVALIDAÇÃO:\n" + "=" * 80)
    print(f"  {'✅ PASS' if abs(z_s) > 2.0 else '❌ FAIL'}: Sigma significativamente diferente de nulo (|z|>2)")
    print(f"  {'✅ PASS' if abs(z_H) > 2.0 else '⚠️  INFO'}: H_spectral {'significativamente diferente' if abs(z_H)>2.0 else 'similar'} de nulo")

    t1 = time.perf_counter()
    return {
        'z_H': float(z_H), 'z_sigma': float(z_s),
        'p_emp_H': p_emp_H, 'p_emp_sigma': p_emp_s,
        'H_null_mean': H_mu, 'H_null_std': H_sd,
        'sigma_null_mean': s_mu, 'sigma_null_std': s_sd,
        'runtime_sec': t1 - t0,
    }


def test_scaffold_synthetic(rng: np.random.Generator, size: int = 50, porosity: float = 0.60,
                            include_orc: bool = False, output_dir: Path = Path("./test_output"),
                            sigma_q: bool = False) -> Dict[str, Any]:
    t0 = time.perf_counter()
    print("\n" + "=" * 80)
    print("TESTE 4: SCAFFOLD SINTÉTICO REALISTA")
    print("=" * 80 + "\n")

    print(f"Gerando scaffold sintético ({size}³ voxels)…")
    # Bernoulli porosity
    binary_img = rng.random((size, size, size)) < porosity
    poro = float(binary_img.mean())
    print(f"  Porosidade: {poro:.1%}")

    pipe = MicroCTPipeline(voxel_size_um=10.0)

    print("\nCalculando métricas KEC…")
    k_out = pipe.calculate_kec_metrics(
        binary_img,
        sample_id="test_scaffold_synthetic_v2",
        include_ollivier_ricci=include_orc,
        output_dir=output_dir,
    )

    pore_net = k_out['pore_network']
    kec = k_out['kec_metrics']

    print("\n" + "-" * 80)
    print("RESULTADOS REDE DE POROS:")
    print("-" * 80)
    print(f"  Poros (nós):              {pore_net['num_pores']}")
    print(f"  Gargantas (arestas):      {pore_net['num_throats']}")
    print(f"  Diâmetro médio poros:     {pore_net['avg_pore_diameter_um']:.1f} μm")
    print(f"  Diâmetro médio gargantas: {pore_net['avg_throat_diameter_um']:.1f} μm")
    print(f"  Número de coordenação:    {pore_net['avg_coordination_number']:.2f}")
    print(f"  Diâmetro de percolação:   {pore_net['percolation_diameter_um']:.1f} μm")
    print(f"  Percolante:               {'Sim' if pore_net['is_percolating'] else 'Não'}")

    print("\n" + "-" * 80)
    print("MÉTRICAS KEC:")
    print("-" * 80)
    print(f"  H_spectral:     {kec['entropy']['H_spectral']:.3f} bits")
    print(f"  H_random_walk:  {kec['entropy']['H_random_walk']:.3f} bits")
    print(f"  Forman mean:    {kec['curvature']['forman']['mean']:.3f}")
    print(f"  Forman std:     {kec['curvature']['forman']['std']:.3f}")
    print(f"  Negative edges: {kec['curvature']['forman']['negative_pct']:.1f}%")
    print(f"  Sigma (σ):      {kec['coherence']['sigma']:.3f}")
    print(f"  Phi (ϕ):        {kec['coherence']['phi']:.3f}")
    print(f"  Eficiência:     {kec['coherence']['global_efficiency']:.3f}")
    print(f"  Modularidade:   {kec['coherence']['modularity']:.3f}")

    sigma_q_val = None
    if sigma_q:
        try:
            # tenta calcular σ_Q no grafo de poros se disponível
            Gpn = k_out.get('graphs', {}).get('pore_graph')
            if isinstance(Gpn, nx.Graph):
                sigma_q_val = safe_sigma_q_from_graph(Gpn)
        except Exception:
            sigma_q_val = None

    print("\n" + "=" * 80)
    print("VALIDAÇÃO (vs valores esperados para osso — heurística):")
    print("=" * 80)
    checks = {
        "H_spectral > 0.5": kec['entropy']['H_spectral'] > 0.5,
        "Sigma > 0": kec['coherence']['sigma'] > 0.0,
        "Eficiência > 0.1": kec['coherence']['global_efficiency'] > 0.1,
        "Poros > 100": pore_net['num_pores'] > 100,
    }
    for lbl, ok in checks.items():
        print(f"  {'✅ PASS' if ok else '❌ FAIL'}: {lbl}")

    t1 = time.perf_counter()
    out = {
        'pore_network': pore_net,
        'kec_metrics': kec,
        'sigma_q': sigma_q_val,
        'porosity': poro,
        'runtime_sec': t1 - t0,
    }
    return out


# ---------- Main Runner ----------

def main(argv=None) -> None:
    ap = argparse.ArgumentParser(description="Teste completo KEC — v2 (KEC 2.0 aligned)")
    ap.add_argument("--seed", type=int, default=42, help="Semente global (default: 42)")
    ap.add_argument("--n-bootstrap", type=int, default=10, help="Iterações bootstrap (default: 10)")
    ap.add_argument("--removal-frac", type=float, default=0.10, help="Fraç. nós removidos no bootstrap (default: 0.10)")
    ap.add_argument("--n-nulls", type=int, default=20, help="Qtd de grafos nulos (default: 20)")
    ap.add_argument("--null-niter", type=int, default=10, help="Intensidade Maslov–Sneppen (nswap≈niter⋅|E|)")
    ap.add_argument("--scaffold-size", type=int, default=50, help="Cubo sintético: lado N (default: 50)")
    ap.add_argument("--scaffold-porosity", type=float, default=0.60, help="Porosidade alvo (default: 0.60)")
    ap.add_argument("--include-orc", action="store_true", help="Incluir Ollivier–Ricci (custo alto) onde aplicável")
    ap.add_argument("--sigma-q", action="store_true", help="Calcular σ_Q (opcional; N≤250) no grafo de poros")
    ap.add_argument("--output", type=Path, default=Path("./test_output/test_kec_complete_results_v2.json"),
                    help="Arquivo de saída JSON")
    args = ap.parse_args(argv)

    rng = set_global_seed(args.seed)

    print("\n" + "="*80)
    print("TESTE COMPLETO KEC METRICS — V2 (KEC 2.0)")
    print("="*80)
    meta = {
        'seed': args.seed,
        'nx_version': nx.__version__,
        'python': sys.version.split()[0],
        'platform': platform.platform(),
        'include_orc': bool(args.include_orc),
        'params': {
            'n_bootstrap': args.n_bootstrap,
            'removal_frac': args.removal_frac,
            'n_nulls': args.n_nulls,
            'null_niter': args.null_niter,
            'scaffold_size': args.scaffold_size,
            'scaffold_porosity': args.scaffold_porosity,
            'sigma_q': bool(args.sigma_q),
        }
    }

    all_results: Dict[str, Any] = {'meta': meta}

    # Teste 1
    all_results['synthetic_graphs'] = test_synthetic_graphs(rng)

    # Teste 2
    all_results['bootstrap'] = test_bootstrap_robustness(
        rng, n_iterations=args.n_bootstrap, removal_frac=args.removal_frac
    )

    # Teste 3
    all_results['null_models'] = test_null_models(
        rng, n_nulls=args.n_nulls, niter_ms=args.null_niter
    )

    # Teste 4
    all_results['scaffold'] = test_scaffold_synthetic(
        rng,
        size=args.scaffold_size,
        porosity=args.scaffold_porosity,
        include_orc=args.include_orc,
        output_dir=args.output.parent,
        sigma_q=args.sigma_q,
    )

    # Salvar
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with open(args.output, "w", encoding="utf-8") as f:
        json.dump(all_results, f, indent=2, default=str)

    print("\n" + "="*80)
    print("SUMÁRIO FINAL (v2)")
    print("="*80)
    print("  ✅ Todos os testes executados")
    print(f"  📁 Resultados salvos: {args.output}")
    print("="*80 + "\n")


if __name__ == "__main__":
    main()

