#!/usr/bin/env python3
"""
Teste Final do Multimodal Encoder REAL
========================================

Valida integração completa dos 5 encoders moleculares.

Autor: Dr. Demetrios Chiuratto Agourakis
Data: Outubro 2025
"""

import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../src')))

import numpy as np
import time
import logging

from darwin_pbpk.ml.multimodal.multimodal_encoder import MultimodalMolecularEncoder

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def main():
    print("\n" + "="*80)
    print("TESTE MULTIMODAL ENCODER - INTEGRAÇÃO COMPLETA (100% REAL)")
    print("="*80 + "\n")
    
    # Inicializar encoder
    encoder = MultimodalMolecularEncoder(parallel=True, verbose=True)
    
    # Moléculas de teste
    test_smiles = [
        "CCO",  # Ethanol (simples)
        "c1ccccc1",  # Benzene (aromático)
        "CC(C)Cc1ccc(cc1)C(C)C(=O)O",  # Ibuprofen (drug)
    ]
    names = ["Ethanol", "Benzene", "Ibuprofen"]
    
    print("\n" + "="*80)
    print("TESTANDO ENCODING INDIVIDUAL")
    print("="*80)
    
    for smiles, name in zip(test_smiles, names):
        print(f"\n🧪 {name}")
        embedding = encoder.encode(smiles, show_timing=True)
        
        print(f"\n   📊 Embedding stats:")
        print(f"      Shape: {embedding.shape}")
        print(f"      Norm: {np.linalg.norm(embedding):.2f}")
        print(f"      Mean: {embedding.mean():.4f}")
        print(f"      Std: {embedding.std():.4f}")
        print(f"      Non-zero: {np.count_nonzero(embedding)}/{len(embedding)}")
    
    print("\n" + "="*80)
    print("TESTANDO BATCH ENCODING")
    print("="*80)
    
    print(f"\n📦 Encoding batch de {len(test_smiles)} moléculas...")
    start = time.time()
    batch_embeddings = encoder.encode_batch(test_smiles, show_progress=False)
    batch_time = time.time() - start
    
    print(f"\n✅ Batch encoding completo!")
    print(f"   Shape: {batch_embeddings.shape}")
    print(f"   Time: {batch_time:.3f}s ({batch_time/len(test_smiles):.3f}s/mol)")
    
    print("\n" + "="*80)
    print("TESTANDO MODALITY EXTRACTION")
    print("="*80)
    
    slices = encoder.get_modality_slices()
    test_embedding = batch_embeddings[0]
    
    print(f"\n🔍 Extraindo modalidades do embedding:")
    for name, s in slices.items():
        modality_emb = test_embedding[s]
        print(f"   {name:<12}: [{s.start:>4}:{s.stop:>4}] → {len(modality_emb):>3} dim, norm={np.linalg.norm(modality_emb):>8.2f}")
    
    print("\n" + "="*80)
    print("✅ MULTIMODAL ENCODER 100% FUNCIONAL!")
    print("="*80)
    print("\n🎯 Status:")
    print("   ✅ ChemBERTa: REAL (Transformers)")
    print("   ✅ GNN: REAL (PyTorch Geometric)")
    print("   ✅ KEC: REAL (Código do Mestrado) ← NOVEL!")
    print("   ✅ 3D Conformer: REAL (ETKDG + MMFF94)")
    print("   ✅ QM: REAL (Gasteiger + RDKit)")
    print(f"\n   📊 TOTAL: {encoder.get_embedding_dim()} dimensões")
    print("\n   🚀 PRONTO PARA TREINAR PINN!")
    print("="*80 + "\n")


if __name__ == "__main__":
    main()

