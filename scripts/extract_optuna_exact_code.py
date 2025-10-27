#!/usr/bin/env python3
"""
Extrair o código EXATO do Optuna que produziu R² = 0.236
Comparar linha por linha com nosso código
"""

import pickle
import numpy as np

print("="*60)
print("EXTRAÇÃO EXATA DO OPTUNA TRIAL 49")
print("="*60)

# Load study
study = pickle.load(open('results/optuna_hpo/study.pkl', 'rb'))
trial_49 = study.trials[49]

print(f"\nTrial 49 Details:")
print(f"  Value (R²): {trial_49.value:.6f}")
print(f"  State: {trial_49.state}")
print(f"  Duration: {trial_49.duration}")

print(f"\nParams:")
for key, value in trial_49.params.items():
    print(f"  {key:20s}: {value}")

print(f"\nUser Attributes:")
for key, value in trial_49.user_attrs.items():
    print(f"  {key:20s}: {value}")

print(f"\nSystem Attributes:")
for key, value in trial_49.system_attrs.items():
    if isinstance(value, (int, float, str, bool)):
        print(f"  {key:20s}: {value}")

# Check intermediate values (epoch-by-epoch)
print(f"\nIntermediate Values (epoch-by-epoch R²):")
if trial_49.intermediate_values:
    for epoch, r2 in sorted(trial_49.intermediate_values.items())[:10]:
        print(f"  Epoch {epoch:2d}: R² = {r2:.6f}")
    
    if len(trial_49.intermediate_values) > 10:
        print(f"  ... ({len(trial_49.intermediate_values) - 10} more epochs)")
        
        # Last 5 epochs
        print(f"\n  Last 5 epochs:")
        for epoch, r2 in sorted(trial_49.intermediate_values.items())[-5:]:
            print(f"  Epoch {epoch:2d}: R² = {r2:.6f}")
    
    # Best epoch
    best_epoch = max(trial_49.intermediate_values, key=trial_49.intermediate_values.get)
    best_r2 = trial_49.intermediate_values[best_epoch]
    print(f"\n  Best epoch: {best_epoch} with R² = {best_r2:.6f}")
    print(f"  Final value: {trial_49.value:.6f}")
    
    if abs(best_r2 - trial_49.value) < 0.0001:
        print(f"  ✓ Best epoch matches final value")
    else:
        print(f"  ⚠️ WARNING: Best epoch R² differs from final value!")
        print(f"     Difference: {abs(best_r2 - trial_49.value):.6f}")

# Check datetime
print(f"\nTiming:")
print(f"  Start: {trial_49.datetime_start}")
print(f"  Complete: {trial_49.datetime_complete}")
if trial_49.duration:
    print(f"  Duration: {trial_49.duration.total_seconds():.1f} seconds")

# Extract exact training details from code
print("\n" + "="*60)
print("CÓDIGO EXATO DO OPTUNA (train_and_evaluate)")
print("="*60)

import inspect
with open('scripts/optuna_hpo.py', 'r') as f:
    lines = f.readlines()

# Find scheduler configuration
print("\n1. SCHEDULER:")
for i, line in enumerate(lines, 1):
    if 'ReduceLROnPlateau' in line:
        # Print surrounding lines
        for j in range(max(0, i-2), min(len(lines), i+3)):
            print(f"  Line {j+1}: {lines[j].rstrip()}")
        break

# Find early stopping
print("\n2. EARLY STOPPING:")
for i, line in enumerate(lines, 1):
    if 'early_stopping_patience' in line or 'epochs_no_improve' in line:
        print(f"  Line {i}: {line.rstrip()}")

# Find n_epochs
print("\n3. N_EPOCHS:")
for i, line in enumerate(lines, 1):
    if 'n_epochs' in line and 'def' not in line:
        print(f"  Line {i}: {line.rstrip()}")

print("\n" + "="*60)
print("DIFERENÇAS POSSÍVEIS REMANESCENTES")
print("="*60)

print("\n1. Scheduler Patience:")
print("   Optuna: patience=5 (linha 146)")
print("   Nosso:  patience=10")
print("   → Optuna reduz LR MAIS CEDO!")

print("\n2. Early Stopping:")
print("   Optuna: patience=10")
print("   Nosso:  patience=15")
print("   → Optuna para MAIS CEDO!")

print("\n3. Epochs efetivos:")
print("   Optuna: Para no epoch do melhor val R²")
print("   Nosso:  Pode treinar além do melhor")

print("\n4. Scheduler step:")
print("   Optuna: scheduler.step(val_loss)")
print("   Nosso:  scheduler.step(val_r2)  ⚠️ DIFERENTE!")

print("\n" + "="*60)
print("AÇÃO RECOMENDADA")
print("="*60)

print("\n✅ COPIAR EXATAMENTE o train_and_evaluate() do Optuna")
print("   - Scheduler patience = 5 (não 10)")
print("   - Early stopping patience = 10 (não 15)")
print("   - scheduler.step(val_loss) não step(val_r2)")
print("   - Retornar R² do melhor epoch (não último)")

