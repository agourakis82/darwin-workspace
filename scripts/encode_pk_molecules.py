#!/usr/bin/env python3
"""
Encode PK Molecules with Multimodal Encoder - Week 3
====================================================

Encodes all molecules in train/val/test sets using the 981-dim
multimodal molecular encoder.

Features:
- Batch processing for efficiency
- Progress tracking
- Caching to disk
- Error handling for invalid molecules
- GPU acceleration

Output: .npy files with precomputed embeddings
"""

import sys
from pathlib import Path
workspace_root = Path(__file__).parent.parent
sys.path.insert(0, str(workspace_root / "src"))

import pandas as pd
import numpy as np
from rdkit import Chem
import logging
from typing import Dict, List
from tqdm import tqdm
import pickle

from darwin_pbpk.ml.multimodal import MultimodalMolecularEncoder

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class MolecularEncodingPipeline:
    """Encode molecules with multimodal encoder"""
    
    def __init__(self, data_dir: Path = None, output_dir: Path = None):
        self.data_dir = data_dir or Path("data/processed")
        self.output_dir = output_dir or Path("data/encoded")
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        logger.info("Initializing Multimodal Molecular Encoder...")
        self.encoder = MultimodalMolecularEncoder(verbose=False)
        logger.info(f"✅ Encoder ready (embedding_dim={self.encoder.encode_batch(['CCO']).shape[1]})")
    
    def load_dataset(self, split: str) -> pd.DataFrame:
        """Load train/val/test dataset"""
        path = self.data_dir / f"pk_{split}.csv"
        df = pd.read_csv(path)
        logger.info(f"Loaded {split}: {len(df)} molecules")
        return df
    
    def encode_batch(self, smiles_list: List[str], batch_size: int = 32) -> np.ndarray:
        """Encode molecules in batches"""
        embeddings = []
        
        for i in tqdm(range(0, len(smiles_list), batch_size), desc="Encoding"):
            batch = smiles_list[i:i+batch_size]
            try:
                batch_embeddings = self.encoder.encode_batch(batch, show_progress=False)
                embeddings.append(batch_embeddings)
            except Exception as e:
                logger.warning(f"Batch {i//batch_size} failed: {e}")
                # Encode one by one for failed batch
                for smi in batch:
                    try:
                        emb = self.encoder.encode_batch([smi], show_progress=False)
                        embeddings.append(emb)
                    except:
                        logger.warning(f"Failed to encode {smi}")
                        # Add zero embedding for failed molecule
                        embeddings.append(np.zeros((1, 981)))
        
        return np.vstack(embeddings)
    
    def encode_and_save(self, split: str, batch_size: int = 32):
        """Encode dataset and save to disk"""
        logger.info(f"\n{'='*80}")
        logger.info(f"ENCODING {split.upper()} SET")
        logger.info(f"{'='*80}")
        
        # Load dataset
        df = self.load_dataset(split)
        
        # Check if already encoded
        output_path = self.output_dir / f"pk_{split}_embeddings.npy"
        if output_path.exists():
            logger.info(f"✅ {split} already encoded: {output_path}")
            return
        
        # Encode
        logger.info(f"Encoding {len(df)} molecules...")
        embeddings = self.encode_batch(df['smiles'].tolist(), batch_size=batch_size)
        
        # Save embeddings
        np.save(output_path, embeddings)
        logger.info(f"✅ Saved embeddings: {output_path}")
        logger.info(f"   Shape: {embeddings.shape}")
        logger.info(f"   Size: {embeddings.nbytes / 1024 / 1024:.2f} MB")
        
        # Save SMILES index for reference
        smiles_path = self.output_dir / f"pk_{split}_smiles.pkl"
        with open(smiles_path, 'wb') as f:
            pickle.dump(df['smiles'].tolist(), f)
        logger.info(f"✅ Saved SMILES index: {smiles_path}")
    
    def run(self, batch_size: int = 32):
        """Encode all splits"""
        logger.info("\n" + "="*80)
        logger.info("🚀 MOLECULAR ENCODING PIPELINE")
        logger.info("="*80)
        logger.info(f"Encoding dimension: 981")
        logger.info(f"Batch size: {batch_size}")
        logger.info(f"Output directory: {self.output_dir}")
        
        for split in ['train', 'val', 'test']:
            self.encode_and_save(split, batch_size=batch_size)
        
        logger.info("\n" + "="*80)
        logger.info("✅ ALL MOLECULES ENCODED!")
        logger.info("="*80)
        
        # Print summary
        total_size = 0
        for split in ['train', 'val', 'test']:
            path = self.output_dir / f"pk_{split}_embeddings.npy"
            if path.exists():
                size_mb = path.stat().st_size / 1024 / 1024
                total_size += size_mb
                embeddings = np.load(path)
                logger.info(f"  {split:5s}: {embeddings.shape[0]:5d} molecules, {size_mb:6.2f} MB")
        
        logger.info(f"  Total: {total_size:.2f} MB")
        logger.info(f"\nEncoded data ready for PINN training!")


def main():
    import argparse
    
    parser = argparse.ArgumentParser(description="Encode PK molecules")
    parser.add_argument('--batch-size', type=int, default=32, help='Batch size for encoding')
    parser.add_argument('--data-dir', type=str, default='data/processed', help='Input data directory')
    parser.add_argument('--output-dir', type=str, default='data/encoded', help='Output directory')
    
    args = parser.parse_args()
    
    pipeline = MolecularEncodingPipeline(
        data_dir=Path(args.data_dir),
        output_dir=Path(args.output_dir)
    )
    
    pipeline.run(batch_size=args.batch_size)
    
    logger.info("\n🎯 Next steps:")
    logger.info("  1. python scripts/train_pinn_fu.py")
    logger.info("  2. python scripts/train_pinn_vd.py")
    logger.info("  3. python scripts/train_pinn_cl.py")


if __name__ == "__main__":
    main()

