#!/usr/bin/env python3
"""
FASE II.2: Generate ChemBERTa Embeddings (CPU-optimized)
Runs on maria@192.168.3.50 (16 cores Xeon Gold, CPU-only)

Strategy:
- CPU-only torch (no CUDA)
- Batch size 16 (optimized for CPU)
- 14 dataloader workers (parallel processing)
- Progress checkpointing every 10k compounds
"""

import sys
from pathlib import Path
import numpy as np
import pandas as pd
import torch
from transformers import AutoTokenizer, AutoModel
from torch.utils.data import Dataset, DataLoader
from tqdm import tqdm
import logging
import json

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('logs/embedding_generation.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# Paths
DATA_DIR = Path("data/pubchem/downloads")
OUTPUT_DIR = Path("data/pubchem/embeddings")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
CHECKPOINT_DIR = OUTPUT_DIR / "checkpoints"
CHECKPOINT_DIR.mkdir(parents=True, exist_ok=True)


class SMILESDataset(Dataset):
    """Dataset for SMILES strings"""
    def __init__(self, smiles_list, tokenizer, max_length=256):
        self.smiles_list = smiles_list
        self.tokenizer = tokenizer
        self.max_length = max_length
    
    def __len__(self):
        return len(self.smiles_list)
    
    def __getitem__(self, idx):
        smiles = self.smiles_list[idx]
        encoding = self.tokenizer(
            smiles,
            max_length=self.max_length,
            padding='max_length',
            truncation=True,
            return_tensors='pt'
        )
        return {
            'input_ids': encoding['input_ids'].squeeze(0),
            'attention_mask': encoding['attention_mask'].squeeze(0),
            'smiles': smiles
        }


def generate_embeddings_batch(model, dataloader, device, start_idx=0):
    """Generate embeddings with checkpointing"""
    embeddings = []
    smiles_list = []
    
    model.eval()
    
    with torch.no_grad():
        pbar = tqdm(dataloader, desc=f"Generating embeddings (from {start_idx})")
        
        for batch_idx, batch in enumerate(pbar):
            input_ids = batch['input_ids'].to(device)
            attention_mask = batch['attention_mask'].to(device)
            
            # Forward pass
            outputs = model(input_ids=input_ids, attention_mask=attention_mask)
            
            # Use [CLS] token embedding
            batch_embeddings = outputs.last_hidden_state[:, 0, :].cpu().numpy()
            
            embeddings.append(batch_embeddings)
            smiles_list.extend(batch['smiles'])
            
            # Checkpoint every 10k compounds
            global_idx = start_idx + (batch_idx + 1) * dataloader.batch_size
            if global_idx % 10000 == 0:
                save_checkpoint(
                    embeddings, 
                    smiles_list, 
                    global_idx,
                    CHECKPOINT_DIR / f"checkpoint_{global_idx}.npz"
                )
    
    embeddings = np.vstack(embeddings)
    return embeddings, smiles_list


def save_checkpoint(embeddings, smiles_list, idx, path):
    """Save progress checkpoint"""
    embeddings_array = np.vstack(embeddings)
    np.savez_compressed(
        path,
        embeddings=embeddings_array,
        smiles=np.array(smiles_list),
        index=idx
    )
    logger.info(f"💾 Checkpoint saved: {path} (idx={idx})")


def load_checkpoint():
    """Load latest checkpoint if exists"""
    checkpoints = sorted(CHECKPOINT_DIR.glob("checkpoint_*.npz"))
    
    if not checkpoints:
        return None, [], 0
    
    latest = checkpoints[-1]
    logger.info(f"📥 Loading checkpoint: {latest}")
    
    data = np.load(latest, allow_pickle=True)
    embeddings = data['embeddings']
    smiles = data['smiles'].tolist()
    idx = int(data['index'])
    
    return embeddings, smiles, idx


def main():
    logger.info("=" * 80)
    logger.info("FASE II.2: GENERATE CHEMBERTA EMBEDDINGS (CPU-OPTIMIZED)")
    logger.info("=" * 80)
    logger.info(f"Device: CPU (16 cores Xeon Gold)")
    logger.info(f"Model: seyonec/ChemBERTa-zinc-base-v1 (768d)")
    logger.info("")
    
    # Load SMILES
    logger.info("📥 Loading SMILES...")
    smiles_file = DATA_DIR / 'smiles_for_embedding.txt'
    
    with open(smiles_file, 'r') as f:
        all_smiles = [line.strip() for line in f if line.strip()]
    
    logger.info(f"  Total SMILES: {len(all_smiles)}")
    
    # Check for existing checkpoint
    checkpoint_embs, checkpoint_smiles, start_idx = load_checkpoint()
    
    if checkpoint_embs is not None:
        logger.info(f"✅ Resuming from checkpoint (processed: {start_idx})")
        remaining_smiles = all_smiles[start_idx:]
    else:
        logger.info("🆕 Starting fresh")
        remaining_smiles = all_smiles
        start_idx = 0
    
    if not remaining_smiles:
        logger.info("✅ All SMILES already processed!")
        return
    
    logger.info(f"  Remaining: {len(remaining_smiles)}")
    
    # Load model
    logger.info("\n🤖 Loading ChemBERTa model...")
    
    device = torch.device('cpu')
    logger.info(f"  Device: {device}")
    
    model_name = "seyonec/ChemBERTa-zinc-base-v1"
    tokenizer = AutoTokenizer.from_pretrained(model_name)
    model = AutoModel.from_pretrained(model_name)
    model = model.to(device)
    
    logger.info(f"  Model loaded: {model_name}")
    
    # Create dataset and dataloader
    logger.info("\n⚙️  Creating dataloader...")
    
    dataset = SMILESDataset(remaining_smiles, tokenizer, max_length=256)
    dataloader = DataLoader(
        dataset,
        batch_size=16,  # CPU-optimized batch size
        shuffle=False,
        num_workers=14,  # Use 14 cores for data loading
        pin_memory=False  # CPU-only
    )
    
    logger.info(f"  Batch size: 16")
    logger.info(f"  Num workers: 14")
    logger.info(f"  Total batches: {len(dataloader)}")
    
    # Estimate time
    est_time_hours = len(remaining_smiles) / (16 * 14 * 2)  # rough estimate
    logger.info(f"  Estimated time: ~{est_time_hours:.1f}h")
    
    # Generate embeddings
    logger.info(f"\n🚀 Starting embedding generation...")
    
    new_embeddings, new_smiles = generate_embeddings_batch(
        model, dataloader, device, start_idx
    )
    
    # Merge with checkpoint if exists
    if checkpoint_embs is not None:
        logger.info("\n🔄 Merging with checkpoint...")
        final_embeddings = np.vstack([checkpoint_embs, new_embeddings])
        final_smiles = checkpoint_smiles + new_smiles
    else:
        final_embeddings = new_embeddings
        final_smiles = new_smiles
    
    logger.info(f"  Final shape: {final_embeddings.shape}")
    
    # Save final embeddings
    logger.info("\n💾 Saving final embeddings...")
    
    output_file = OUTPUT_DIR / 'pubchem_chemberta_768d.npz'
    np.savez_compressed(
        output_file,
        embeddings=final_embeddings,
        smiles=np.array(final_smiles)
    )
    
    logger.info(f"✅ Saved: {output_file}")
    logger.info(f"  Size: {output_file.stat().st_size / 1e6:.1f} MB")
    
    # Cleanup checkpoints
    logger.info("\n🧹 Cleaning up checkpoints...")
    for checkpoint in CHECKPOINT_DIR.glob("checkpoint_*.npz"):
        checkpoint.unlink()
    logger.info("  ✅ Checkpoints deleted")
    
    # Summary
    logger.info("\n" + "=" * 80)
    logger.info("EMBEDDING GENERATION COMPLETE!")
    logger.info("=" * 80)
    logger.info(f"📊 Statistics:")
    logger.info(f"  Total SMILES: {len(final_smiles)}")
    logger.info(f"  Embedding dim: {final_embeddings.shape[1]}")
    logger.info(f"  Output: {output_file}")
    logger.info(f"\n🔄 Next: Transfer to main server")
    logger.info(f"  scp {output_file} agourakis82@<SERVER_IP>:~/workspace/kec-biomaterials-scaffolds/data/embeddings/pubchem_chemberta_768d.npz")


if __name__ == '__main__':
    main()

