#!/usr/bin/env python3
"""
Verify that embeddings are aligned with DataFrames.
This is CRITICAL for model performance.
"""

import pickle
import numpy as np
import pandas as pd

print("="*60)
print("EMBEDDING-DATAFRAME ALIGNMENT VERIFICATION")
print("="*60)

# Load data
print("\n1. Loading data splits...")
with open('data/processed/kec_dataset_split.pkl', 'rb') as f:
    data_splits = pickle.load(f)

train_df = data_splits['train']['dataframe']
val_df = data_splits['val']['dataframe']
test_df = data_splits['test']['dataframe']

print(f"   Train: {len(train_df)} samples")
print(f"   Val: {len(val_df)} samples")
print(f"   Test: {len(test_df)} samples")

# Load embeddings
print("\n2. Loading embeddings...")
embs = np.load('data/embeddings/chemberta_768d.npz')
chemberta_train = embs['train']
chemberta_val = embs['val']
chemberta_test = embs['test']

print(f"   Train embeddings: {chemberta_train.shape}")
print(f"   Val embeddings: {chemberta_val.shape}")
print(f"   Test embeddings: {chemberta_test.shape}")

# Check shapes
print("\n3. Checking shape alignment...")
if len(train_df) == chemberta_train.shape[0]:
    print(f"   ✅ Train: DataFrame={len(train_df)}, Embeddings={chemberta_train.shape[0]}")
else:
    print(f"   ❌ Train MISMATCH: DataFrame={len(train_df)}, Embeddings={chemberta_train.shape[0]}")

if len(val_df) == chemberta_val.shape[0]:
    print(f"   ✅ Val: DataFrame={len(val_df)}, Embeddings={chemberta_val.shape[0]}")
else:
    print(f"   ❌ Val MISMATCH: DataFrame={len(val_df)}, Embeddings={chemberta_val.shape[0]}")

if len(test_df) == chemberta_test.shape[0]:
    print(f"   ✅ Test: DataFrame={len(test_df)}, Embeddings={chemberta_test.shape[0]}")
else:
    print(f"   ❌ Test MISMATCH: DataFrame={len(test_df)}, Embeddings={chemberta_test.shape[0]}")

# Check embedding statistics
print("\n4. Checking embedding statistics...")
print(f"   Train embeddings mean: {chemberta_train.mean():.4f}")
print(f"   Train embeddings std: {chemberta_train.std():.4f}")
print(f"   Train embeddings min: {chemberta_train.min():.4f}")
print(f"   Train embeddings max: {chemberta_train.max():.4f}")

# Check for NaN/Inf
print("\n5. Checking for invalid values...")
train_nan = np.isnan(chemberta_train).sum()
train_inf = np.isinf(chemberta_train).sum()
print(f"   Train: {train_nan} NaN, {train_inf} Inf")

if train_nan > 0 or train_inf > 0:
    print(f"   ❌ FOUND INVALID VALUES!")
else:
    print(f"   ✅ No invalid values")

# Check first few SMILES
print("\n6. Checking first 5 SMILES in train...")
for idx in range(min(5, len(train_df))):
    smiles = train_df.iloc[idx]['smiles']
    emb_norm = np.linalg.norm(chemberta_train[idx])
    print(f"   Sample {idx}: {smiles[:30]}... | Embedding norm: {emb_norm:.4f}")

# Check for duplicate embeddings (would indicate misalignment)
print("\n7. Checking for duplicate embeddings...")
unique_train = np.unique(chemberta_train, axis=0)
print(f"   Train: {len(chemberta_train)} total, {len(unique_train)} unique")
if len(unique_train) < len(chemberta_train):
    print(f"   ⚠️ WARNING: {len(chemberta_train) - len(unique_train)} duplicate embeddings found!")
else:
    print(f"   ✅ All embeddings unique")

# Check embedding variance per dimension
print("\n8. Checking embedding variance...")
var_per_dim = chemberta_train.var(axis=0)
low_var_dims = (var_per_dim < 0.001).sum()
print(f"   Low variance dims (<0.001): {low_var_dims} / {chemberta_train.shape[1]}")
if low_var_dims > chemberta_train.shape[1] * 0.5:
    print(f"   ⚠️ WARNING: More than 50% dimensions have low variance!")
else:
    print(f"   ✅ Good variance distribution")

# Summary
print("\n" + "="*60)
print("SUMMARY")
print("="*60)

issues = []
if len(train_df) != chemberta_train.shape[0]:
    issues.append("Shape mismatch (train)")
if len(val_df) != chemberta_val.shape[0]:
    issues.append("Shape mismatch (val)")
if len(test_df) != chemberta_test.shape[0]:
    issues.append("Shape mismatch (test)")
if train_nan > 0 or train_inf > 0:
    issues.append("Invalid values (NaN/Inf)")
if len(unique_train) < len(chemberta_train):
    issues.append("Duplicate embeddings")
if low_var_dims > chemberta_train.shape[1] * 0.5:
    issues.append("Low variance in >50% dimensions")

if issues:
    print(f"❌ ISSUES FOUND: {len(issues)}")
    for i, issue in enumerate(issues, 1):
        print(f"   {i}. {issue}")
    print("\n⚠️ RECOMMENDATION: Regenerate embeddings")
else:
    print("✅ ALL CHECKS PASSED")
    print("\n💡 Embeddings appear properly aligned.")
    print("   If final model still fails, investigate:")
    print("   - Optuna training loop differences")
    print("   - Random seed effects")
    print("   - Learning rate schedule")

print("="*60)

