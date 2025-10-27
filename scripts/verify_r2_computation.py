#!/usr/bin/env python3
"""
Verificar se R² computation do Optuna é idêntica à nossa.
Comparar linha por linha.
"""

import numpy as np
from sklearn.metrics import r2_score

# Dados de teste
y_true = np.array([1.0, 2.0, 3.0, 4.0, 5.0])
y_pred = np.array([1.1, 1.9, 3.2, 3.8, 5.1])

print("="*60)
print("R² COMPUTATION VERIFICATION")
print("="*60)

# Método 1: sklearn (nosso método)
r2_sklearn = r2_score(y_true, y_pred)
print(f"\n1. sklearn r2_score: {r2_sklearn:.6f}")

# Método 2: Manual computation (verificar fórmula)
ss_res = np.sum((y_true - y_pred) ** 2)
ss_tot = np.sum((y_true - np.mean(y_true)) ** 2)
r2_manual = 1 - (ss_res / ss_tot)
print(f"2. Manual computation: {r2_manual:.6f}")

# Método 3: Verificar código do Optuna
print("\n3. Verificando código Optuna...")
with open('scripts/optuna_hpo.py', 'r') as f:
    code = f.read()
    
if 'r2_score' in code:
    print("   ✓ Optuna usa sklearn.metrics.r2_score")
else:
    print("   ⚠️ Optuna NÃO usa sklearn.metrics.r2_score!")
    print("   → Pode estar calculando manualmente!")

# Método 4: Verificar se há weighted R²
if 'sample_weight' in code:
    print("   ⚠️ ALERTA: Optuna pode usar weighted R²!")
else:
    print("   ✓ Sem weighted R²")

# Método 5: Verificar se há normalização diferente
if 'StandardScaler' in code or 'normalize' in code:
    print("   ⚠️ ALERTA: Optuna pode normalizar targets!")
else:
    print("   ✓ Sem normalização de targets")

# Verificar diferença entre métodos
diff = abs(r2_sklearn - r2_manual)
print(f"\n4. Diferença sklearn vs manual: {diff:.10f}")
if diff < 1e-10:
    print("   ✓ Métodos são idênticos")
else:
    print("   ⚠️ ALERTA: Métodos diferem!")

print("\n" + "="*60)
print("CONCLUSÃO")
print("="*60)

# Extract R² computation from Optuna
import re
with open('scripts/optuna_hpo.py', 'r') as f:
    lines = f.readlines()

print("\nLinhas relevantes do Optuna:")
for i, line in enumerate(lines, 1):
    if 'r2_score' in line or 'r2 =' in line.lower():
        print(f"  Linha {i}: {line.strip()}")

