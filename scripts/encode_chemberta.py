#!/usr/bin/env python3
"""
ChemBERTa-2 Embedding Generation
=================================

Generate 768-dimensional embeddings using ChemBERTa-2-77M-MLM
pretrained on 77M molecules from ZINC15.

Author: Dr. Agourakis
Date: October 26, 2025
"""

import os
import sys
import pickle
import logging
from pathlib import Path
from typing import List, Dict

import numpy as np
import pandas as pd
import torch
from transformers import AutoTokenizer, AutoModel
from tqdm import tqdm

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class ChemBERTaEncoder:
    """Encoder for generating ChemBERTa-2 molecular embeddings."""
    
    def __init__(
        self,
        model_name: str = "seyonec/ChemBERTa-zinc-base-v1",
        device: str = "cuda",
        batch_size: int = 64,
        max_length: int = 512
    ):
        """
        Initialize ChemBERTa encoder.
        
        Args:
            model_name: HuggingFace model identifier
            device: 'cuda' or 'cpu'
            batch_size: Batch size for encoding
            max_length: Maximum SMILES length
        """
        self.model_name = model_name
        self.device = torch.device(device if torch.cuda.is_available() else "cpu")
        self.batch_size = batch_size
        self.max_length = max_length
        
        logger.info(f"Initializing ChemBERTaEncoder")
        logger.info(f"  Model: {model_name}")
        logger.info(f"  Device: {self.device}")
        logger.info(f"  Batch size: {batch_size}")
        
        # Load model and tokenizer
        logger.info("Loading tokenizer and model...")
        self.tokenizer = AutoTokenizer.from_pretrained(model_name)
        self.model = AutoModel.from_pretrained(model_name)
        self.model.to(self.device)
        self.model.eval()
        
        logger.info("Model loaded successfully!")
    
    def encode_batch(self, smiles_list: List[str]) -> np.ndarray:
        """
        Encode a batch of SMILES strings.
        
        Args:
            smiles_list: List of SMILES strings
            
        Returns:
            Array of shape [N, 768] with embeddings
        """
        # Tokenize
        inputs = self.tokenizer(
            smiles_list,
            return_tensors="pt",
            padding=True,
            truncation=True,
            max_length=self.max_length
        )
        inputs = {k: v.to(self.device) for k, v in inputs.items()}
        
        # Forward pass
        with torch.no_grad():
            outputs = self.model(**inputs)
        
        # Extract [CLS] token embedding (first token)
        embeddings = outputs.last_hidden_state[:, 0, :].cpu().numpy()
        
        return embeddings
    
    def encode_dataset(
        self,
        smiles_list: List[str],
        description: str = "Encoding"
    ) -> np.ndarray:
        """
        Encode full dataset with progress bar.
        
        Args:
            smiles_list: List of SMILES strings
            description: Description for progress bar
            
        Returns:
            Array of shape [N, 768] with all embeddings
        """
        logger.info(f"Encoding {len(smiles_list)} molecules...")
        
        all_embeddings = []
        n_batches = (len(smiles_list) + self.batch_size - 1) // self.batch_size
        
        for i in tqdm(range(0, len(smiles_list), self.batch_size), desc=description, total=n_batches):
            batch = smiles_list[i:i + self.batch_size]
            embeddings = self.encode_batch(batch)
            all_embeddings.append(embeddings)
        
        all_embeddings = np.vstack(all_embeddings)
        
        logger.info(f"  Generated embeddings shape: {all_embeddings.shape}")
        
        return all_embeddings


def main():
    """Main entry point."""
    logger.info("="*80)
    logger.info("ChemBERTa-2 Embedding Generation")
    logger.info("="*80)
    
    # Load processed dataset
    logger.info("Loading processed dataset...")
    dataset_path = Path("data/processed/kec_dataset_split.pkl")
    
    with open(dataset_path, 'rb') as f:
        dataset = pickle.load(f)
    
    # Initialize encoder
    encoder = ChemBERTaEncoder(
        model_name="seyonec/ChemBERTa-zinc-base-v1",
        device="cuda",
        batch_size=64,
        max_length=512
    )
    
    # Encode each split
    output_dir = Path("data/embeddings")
    output_dir.mkdir(parents=True, exist_ok=True)
    
    embeddings_dict = {}
    
    for split_name in ['train', 'val', 'test']:
        logger.info(f"\nProcessing {split_name} split...")
        
        df = dataset[split_name]['dataframe']
        smiles_list = df['canonical_smiles'].tolist()
        
        # Encode
        embeddings = encoder.encode_dataset(
            smiles_list,
            description=f"Encoding {split_name}"
        )
        
        embeddings_dict[split_name] = embeddings
        
        # Save individual split
        output_path = output_dir / f"chemberta_768d_{split_name}.npz"
        np.savez_compressed(output_path, embeddings=embeddings)
        logger.info(f"  Saved to: {output_path}")
    
    # Save combined file
    combined_path = output_dir / "chemberta_768d.npz"
    np.savez_compressed(
        combined_path,
        train=embeddings_dict['train'],
        val=embeddings_dict['val'],
        test=embeddings_dict['test']
    )
    logger.info(f"\nSaved combined embeddings to: {combined_path}")
    logger.info(f"  File size: {combined_path.stat().st_size / 1024 / 1024:.2f} MB")
    
    logger.info("="*80)
    logger.info("Encoding complete!")
    logger.info("="*80)


if __name__ == "__main__":
    main()

