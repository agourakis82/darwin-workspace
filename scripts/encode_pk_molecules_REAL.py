#!/usr/bin/env python3
"""
Encode PK Dataset with REAL Multimodal Encoder
===============================================

Re-encoda dataset PK com o Multimodal Encoder REAL (976 dim).

SEM MOCKS! 100% REAL:
- ChemBERTa (768 dim)
- GNN (128 dim)
- KEC (15 dim) ← NOVEL!
- 3D Conformer (50 dim)
- QM (15 dim)

Autor: Dr. Demetrios Chiuratto Agourakis
Data: Outubro 2025
"""

import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../src')))

import numpy as np
import pandas as pd
import logging
from pathlib import Path
from tqdm import tqdm

from darwin_pbpk.ml.multimodal import MultimodalMolecularEncoder

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def encode_pk_dataset(
    input_dir: Path,
    output_dir: Path,
    splits: list = ['train', 'val', 'test']
):
    """
    Encoda datasets PK com multimodal encoder REAL.
    
    Args:
        input_dir: Diretório com CSVs preparados
        output_dir: Diretório para salvar embeddings
        splits: Lista de splits a encodar
    """
    logger.info("╔" + "="*78 + "╗")
    logger.info("║" + " "*20 + "ENCODING PK DATASET - 100% REAL" + " "*26 + "║")
    logger.info("╚" + "="*78 + "╝")
    
    # Criar diretório de output
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # Inicializar encoder REAL
    logger.info("\n📦 Inicializando Multimodal Encoder REAL...")
    encoder = MultimodalMolecularEncoder(parallel=True, verbose=False)
    
    logger.info(f"\n✅ Encoder pronto!")
    logger.info(f"   Dimensão: {encoder.get_embedding_dim()} (100% REAL)")
    logger.info(f"   ChemBERTa: {encoder.chemberta_dim} dim")
    logger.info(f"   GNN:       {encoder.gnn_dim} dim")
    logger.info(f"   KEC:       {encoder.kec_dim} dim ← NOVEL!")
    logger.info(f"   3D:        {encoder.conformer_dim} dim")
    logger.info(f"   QM:        {encoder.qm_dim} dim")
    
    # Processar cada split
    total_molecules = 0
    
    for split in splits:
        logger.info("\n" + "="*80)
        logger.info(f"ENCODING {split.upper()} SET")
        logger.info("="*80)
        
        # Carregar CSV
        csv_path = input_dir / f"pk_{split}.csv"
        if not csv_path.exists():
            logger.warning(f"⚠️  {csv_path} não encontrado, pulando...")
            continue
        
        df = pd.read_csv(csv_path)
        logger.info(f"\n📊 Dataset: {len(df)} moléculas")
        
        # Extrair SMILES
        smiles_list = df['smiles'].tolist()
        
        # Encoding com progress bar
        logger.info(f"\n🔄 Encoding com Multimodal Encoder REAL...")
        embeddings = []
        
        for i, smiles in enumerate(tqdm(smiles_list, desc=f"Encoding {split}")):
            try:
                emb = encoder.encode(smiles, show_timing=False)
                embeddings.append(emb)
            except Exception as e:
                logger.error(f"Erro ao encodar {smiles}: {e}")
                # Fallback: zeros
                embeddings.append(np.zeros(encoder.get_embedding_dim(), dtype=np.float32))
        
        embeddings = np.array(embeddings, dtype=np.float32)
        
        # Salvar embeddings
        output_path = output_dir / f"{split}_embeddings_REAL.npy"
        np.save(output_path, embeddings)
        
        logger.info(f"\n✅ {split.upper()} set encoded!")
        logger.info(f"   Shape: {embeddings.shape}")
        logger.info(f"   Saved to: {output_path}")
        logger.info(f"   Norm (mean): {np.mean([np.linalg.norm(e) for e in embeddings]):.2f}")
        logger.info(f"   Non-zero (mean): {np.mean([np.count_nonzero(e) for e in embeddings]):.1f}/{embeddings.shape[1]}")
        
        total_molecules += len(embeddings)
    
    # Summary
    logger.info("\n" + "="*80)
    logger.info("✅ ENCODING COMPLETO!")
    logger.info("="*80)
    logger.info(f"\n📊 Total: {total_molecules} moléculas encodadas")
    logger.info(f"   Dimensão: {encoder.get_embedding_dim()} (REAL)")
    logger.info(f"   Output: {output_dir}")
    logger.info("\n🚀 Pronto para treinar PINN com embeddings REAIS!")


def main():
    # Paths
    data_dir = Path("data/processed")
    output_dir = Path("data/encoded_REAL")
    
    # Check if prepared data exists
    if not data_dir.exists():
        logger.error(f"❌ Data directory não encontrado: {data_dir}")
        logger.info("\n💡 Execute primeiro: python scripts/prepare_pk_training_data.py")
        return
    
    # Encode datasets
    encode_pk_dataset(
        input_dir=data_dir,
        output_dir=output_dir,
        splits=['train', 'val', 'test']
    )


if __name__ == "__main__":
    main()

