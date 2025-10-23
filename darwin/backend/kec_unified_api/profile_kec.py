"""Profile KEC para identificar gargalos"""
import time
import networkx as nx
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).parent))
from app.plugins.biomaterials.services.kec_metrics import (
    EntropyCalculator,
    CurvatureCalculator,
    CoherenceCalculator
)

# Grafo de teste
G = nx.watts_strogatz_graph(100, 6, 0.3, seed=42)

print("Profiling KEC metrics...\n")

# 1. Entropia espectral
t0 = time.time()
H, _ = EntropyCalculator.spectral_entropy(G)
t1 = time.time()
print(f"✅ Entropia espectral: {t1-t0:.3f}s (H={H:.3f})")

# 2. Random walk entropy
t0 = time.time()
H_rw = EntropyCalculator.random_walk_entropy(G)
t1 = time.time()
print(f"✅ Random walk entropy: {t1-t0:.3f}s (H_rw={H_rw:.3f})")

# 3. Forman curvature
t0 = time.time()
forman = CurvatureCalculator.forman_curvature(G)
t1 = time.time()
print(f"✅ Forman curvature: {t1-t0:.3f}s")

# 4. Small-world sigma (O GARGALO!)
print("\n🔍 Testando small-world σ com diferentes n_random...")
for n in [3, 5, 10]:
    t0 = time.time()
    sigma = CoherenceCalculator.small_world_sigma(G, n_random=n)
    t1 = time.time()
    print(f"  n_random={n:2d}: {t1-t0:.3f}s (σ={sigma:.3f})")

# 5. Eficiência global
t0 = time.time()
eff = CoherenceCalculator.global_efficiency(G)
t1 = time.time()
print(f"\n✅ Eficiência global: {t1-t0:.3f}s (E={eff:.3f})")

# 6. Modularidade
t0 = time.time()
Q = CoherenceCalculator.modularity(G)
t1 = time.time()
print(f"✅ Modularidade: {t1-t0:.3f}s (Q={Q:.3f})")

print("\n" + "="*60)
print("CONCLUSÃO: σ com n_random=10 é o gargalo!")
print("Solução: Reduzir para n_random=3 (suficiente para estimativa)")
print("="*60)

