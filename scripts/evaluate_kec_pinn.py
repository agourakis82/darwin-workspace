#!/usr/bin/env python3
"""
KEC-PINN Evaluation Script
===========================

Evaluate trained KEC-PINN model on test set and calculate:
- R² scores for fu, Vd, CL
- Expected Calibration Error (ECE)
- Reliability diagrams
- Uncertainty analysis
- Physics compliance metrics

Author: Dr. Agourakis
Date: October 26, 2025
"""

import os
import sys
import pickle
import logging
from pathlib import Path
from typing import Dict, Tuple
import json

import numpy as np
import pandas as pd
import torch
import torch.nn as nn
from torch.utils.data import Dataset, DataLoader
from tqdm import tqdm
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.metrics import r2_score, mean_squared_error, mean_absolute_error

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from darwin_pbpk.ml.kec_pinn import KECPINN
from darwin_pbpk.embeddings import GINEncoder, compute_kec_features
from rdkit import Chem

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class KEC_PINN_Dataset(Dataset):
    """Dataset for KEC-PINN evaluation."""
    
    def __init__(
        self,
        dataframe: pd.DataFrame,
        chemberta_embeddings: np.ndarray,
        graphs: list,
        split_name: str = "test"
    ):
        self.df = dataframe.reset_index(drop=True)
        self.chemberta_embeddings = chemberta_embeddings
        self.graphs = graphs
        self.split_name = split_name
        
        # Initialize GIN encoder
        self.gin_encoder = GINEncoder(
            node_features=9,
            edge_features=3,
            hidden_dim=128,
            output_dim=256,
            num_layers=3
        ).eval()
        
        logger.info(f"Initialized {split_name} dataset with {len(self.df)} samples")
    
    def __len__(self):
        return len(self.df)
    
    def __getitem__(self, idx: int) -> Dict:
        row = self.df.iloc[idx]
        
        # ChemBERTa embedding
        x_chemberta = torch.tensor(self.chemberta_embeddings[idx], dtype=torch.float32)
        
        # GIN embedding
        graph = self.graphs[idx]
        with torch.no_grad():
            x_gin = self.gin_encoder(graph)
        
        # KEC features
        smiles = row['canonical_smiles']
        mol = Chem.MolFromSmiles(smiles)
        kec_features = compute_kec_features(mol)
        x_kec = torch.tensor(kec_features, dtype=torch.float32)
        
        # Molecular properties
        from rdkit.Chem import Descriptors
        x_props = torch.tensor([
            Descriptors.MolWt(mol),
            Descriptors.MolLogP(mol),
            Descriptors.TPSA(mol),
            Descriptors.NumHAcceptors(mol)
        ], dtype=torch.float32)
        
        # PK targets and masks
        y_fu = torch.tensor(row['fu'] if pd.notna(row['fu']) else float('nan'), dtype=torch.float32)
        y_vd = torch.tensor(
            np.log1p(row['vd']) if pd.notna(row['vd']) else float('nan'),
            dtype=torch.float32
        )
        y_cl = torch.tensor(
            np.log1p(row['clearance']) if pd.notna(row['clearance']) else float('nan'),
            dtype=torch.float32
        )
        
        mask_fu = torch.tensor(pd.notna(row['fu']), dtype=torch.bool)
        mask_vd = torch.tensor(pd.notna(row['vd']), dtype=torch.bool)
        mask_cl = torch.tensor(pd.notna(row['clearance']), dtype=torch.bool)
        
        return {
            'x_chemberta': x_chemberta,
            'x_gin': x_gin.squeeze(0),
            'x_kec': x_kec,
            'x_props': x_props,
            'y_fu': y_fu,
            'y_vd': y_vd,
            'y_cl': y_cl,
            'mask_fu': mask_fu,
            'mask_vd': mask_vd,
            'mask_cl': mask_cl
        }


def collate_fn(batch: list) -> Dict:
    """Custom collate function."""
    return {
        'x_chemberta': torch.stack([item['x_chemberta'] for item in batch]),
        'x_gin': torch.stack([item['x_gin'] for item in batch]),
        'x_kec': torch.stack([item['x_kec'] for item in batch]),
        'x_props': torch.stack([item['x_props'] for item in batch]),
        'y_fu': torch.stack([item['y_fu'] for item in batch]),
        'y_vd': torch.stack([item['y_vd'] for item in batch]),
        'y_cl': torch.stack([item['y_cl'] for item in batch]),
        'mask_fu': torch.stack([item['mask_fu'] for item in batch]),
        'mask_vd': torch.stack([item['mask_vd'] for item in batch]),
        'mask_cl': torch.stack([item['mask_cl'] for item in batch])
    }


def compute_ece(y_true, y_pred, uncertainties, n_bins=10):
    """
    Compute Expected Calibration Error.
    
    Args:
        y_true: True values
        y_pred: Predicted values
        uncertainties: Predicted uncertainties (std)
        n_bins: Number of calibration bins
        
    Returns:
        ECE score
    """
    # Remove NaN values
    mask = ~np.isnan(y_true)
    y_true = y_true[mask]
    y_pred = y_pred[mask]
    uncertainties = uncertainties[mask]
    
    # Compute absolute errors
    errors = np.abs(y_true - y_pred)
    
    # Bin by uncertainty
    bin_boundaries = np.linspace(uncertainties.min(), uncertainties.max(), n_bins + 1)
    
    ece = 0.0
    for i in range(n_bins):
        # Find samples in this bin
        in_bin = (uncertainties >= bin_boundaries[i]) & (uncertainties < bin_boundaries[i + 1])
        
        if in_bin.sum() > 0:
            # Expected error (uncertainty)
            expected_error = uncertainties[in_bin].mean()
            
            # Observed error
            observed_error = errors[in_bin].mean()
            
            # Weighted contribution to ECE
            bin_weight = in_bin.sum() / len(uncertainties)
            ece += bin_weight * np.abs(expected_error - observed_error)
    
    return ece


def evaluate_model(model, dataloader, device="cuda"):
    """
    Evaluate model on test set.
    
    Args:
        model: Trained KEC-PINN model
        dataloader: Test DataLoader
        device: Device to use
        
    Returns:
        Dictionary with predictions and metrics
    """
    model.eval()
    
    # Storage for predictions
    results = {
        'fu': {'true': [], 'pred': [], 'epistemic': [], 'aleatoric': [], 'mask': []},
        'vd': {'true': [], 'pred': [], 'epistemic': [], 'aleatoric': [], 'mask': []},
        'cl': {'true': [], 'pred': [], 'epistemic': [], 'aleatoric': [], 'mask': []}
    }
    
    with torch.no_grad():
        for batch in tqdm(dataloader, desc="Evaluating"):
            # Move to device
            batch = {k: v.to(device) if torch.is_tensor(v) else v 
                    for k, v in batch.items()}
            
            # Forward pass
            predictions = model(
                batch['x_chemberta'],
                batch['x_gin'],
                batch['x_kec'],
                batch['x_props']
            )
            
            # Extract predictions and uncertainties for each target
            for target in ['fu', 'vd', 'cl']:
                # Unpack evidential parameters (gamma, nu, alpha, beta)
                gamma, nu, alpha, beta = predictions[target]
                
                # Predictions
                pred_mean = gamma.cpu().numpy()
                epistemic = (1.0 / nu).sqrt().cpu().numpy()
                aleatoric = (beta / (alpha - 1)).sqrt().cpu().numpy()
                
                # True values
                true_vals = batch[f'y_{target}'].cpu().numpy()
                mask = batch[f'mask_{target}'].cpu().numpy()
                
                # Store
                results[target]['true'].extend(true_vals)
                results[target]['pred'].extend(pred_mean)
                results[target]['epistemic'].extend(epistemic)
                results[target]['aleatoric'].extend(aleatoric)
                results[target]['mask'].extend(mask)
    
    # Convert to numpy arrays
    for target in ['fu', 'vd', 'cl']:
        results[target]['true'] = np.array(results[target]['true'])
        results[target]['pred'] = np.array(results[target]['pred'])
        results[target]['epistemic'] = np.array(results[target]['epistemic'])
        results[target]['aleatoric'] = np.array(results[target]['aleatoric'])
        results[target]['mask'] = np.array(results[target]['mask'])
        results[target]['total_uncertainty'] = np.sqrt(
            results[target]['epistemic']**2 + results[target]['aleatoric']**2
        )
    
    return results


def compute_metrics(results):
    """Compute evaluation metrics."""
    metrics = {}
    
    for target in ['fu', 'vd', 'cl']:
        # Get observed samples only
        mask = results[target]['mask']
        y_true = results[target]['true'][mask]
        y_pred = results[target]['pred'][mask]
        uncertainty = results[target]['total_uncertainty'][mask]
        
        # R² score
        r2 = r2_score(y_true, y_pred)
        
        # RMSE
        rmse = np.sqrt(mean_squared_error(y_true, y_pred))
        
        # MAE
        mae = mean_absolute_error(y_true, y_pred)
        
        # ECE
        ece = compute_ece(y_true, y_pred, uncertainty)
        
        metrics[target] = {
            'n_samples': int(mask.sum()),
            'r2': float(r2),
            'rmse': float(rmse),
            'mae': float(mae),
            'ece': float(ece),
            'mean_epistemic': float(results[target]['epistemic'][mask].mean()),
            'mean_aleatoric': float(results[target]['aleatoric'][mask].mean())
        }
    
    return metrics


def main():
    """Main entry point."""
    logger.info("="*80)
    logger.info("KEC-PINN Evaluation on Test Set")
    logger.info("="*80)
    
    # Set device
    device = "cuda" if torch.cuda.is_available() else "cpu"
    logger.info(f"Using device: {device}")
    
    # Load processed dataset
    logger.info("\nLoading processed dataset...")
    with open("data/processed/kec_dataset_split.pkl", 'rb') as f:
        dataset = pickle.load(f)
    
    # Load ChemBERTa embeddings
    logger.info("Loading ChemBERTa embeddings...")
    embeddings = np.load("data/embeddings/chemberta_768d.npz")
    
    # Create test dataset
    logger.info("\nCreating test dataset...")
    test_dataset = KEC_PINN_Dataset(
        dataset['test']['dataframe'],
        embeddings['test'],
        dataset['test']['graphs'],
        split_name="test"
    )
    
    # Create dataloader
    test_loader = DataLoader(
        test_dataset,
        batch_size=64,
        shuffle=False,
        num_workers=4,
        collate_fn=collate_fn,
        pin_memory=True
    )
    
    logger.info(f"  Test samples: {len(test_dataset)}")
    logger.info(f"  Test batches: {len(test_loader)}")
    
    # Create model
    logger.info("\nInitializing KEC-PINN model...")
    model = KECPINN(
        chemberta_dim=768,
        gin_dim=256,
        kec_dim=10,
        props_dim=4,
        attention_nhead=6,
        attention_dim_ff=2048,
        shared_hidden_dims=[256, 128],
        evidential_hidden_dim=64,
        dropout=0.1
    )
    
    # Load best Phase 2 checkpoint (Phase 3 was worse)
    logger.info("\nLoading best Phase 2 checkpoint...")
    checkpoint_path = "checkpoints/phase2/best_model.pt"
    
    checkpoint = torch.load(checkpoint_path, weights_only=False)
    model.load_state_dict(checkpoint['model_state_dict'])
    model.to(device)
    logger.info(f"  Loaded from epoch {checkpoint['epoch']}")
    logger.info(f"  Best val loss: {checkpoint['best_val_loss']:.4f}")
    
    # Evaluate
    logger.info("\nEvaluating on test set...")
    results = evaluate_model(model, test_loader, device)
    
    # Compute metrics
    logger.info("\nComputing metrics...")
    metrics = compute_metrics(results)
    
    # Print results
    logger.info("\n" + "="*80)
    logger.info("TEST SET RESULTS")
    logger.info("="*80)
    
    for target in ['fu', 'vd', 'cl']:
        logger.info(f"\n{target.upper()}:")
        logger.info(f"  Samples: {metrics[target]['n_samples']}")
        logger.info(f"  R²: {metrics[target]['r2']:.4f}")
        logger.info(f"  RMSE: {metrics[target]['rmse']:.4f}")
        logger.info(f"  MAE: {metrics[target]['mae']:.4f}")
        logger.info(f"  ECE: {metrics[target]['ece']:.4f}")
        logger.info(f"  Mean Epistemic: {metrics[target]['mean_epistemic']:.4f}")
        logger.info(f"  Mean Aleatoric: {metrics[target]['mean_aleatoric']:.4f}")
    
    # Save results
    output_dir = Path("results/evaluation")
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # Save metrics
    with open(output_dir / "test_metrics.json", 'w') as f:
        json.dump(metrics, f, indent=2)
    
    # Save predictions
    np.savez(
        output_dir / "test_predictions.npz",
        **{f"{target}_{key}": results[target][key] 
           for target in ['fu', 'vd', 'cl'] 
           for key in ['true', 'pred', 'epistemic', 'aleatoric', 'mask']}
    )
    
    logger.info(f"\nSaved results to: {output_dir}")
    logger.info("="*80)
    
    # Decision Gate Check
    logger.info("\nDECISION GATE 1 CHECK:")
    logger.info("="*80)
    
    targets_met = []
    logger.info(f"R²(fu) = {metrics['fu']['r2']:.4f} (target: ≥0.52): {'✅ PASS' if metrics['fu']['r2'] >= 0.52 else '❌ FAIL'}")
    targets_met.append(metrics['fu']['r2'] >= 0.52)
    
    logger.info(f"R²(Vd) = {metrics['vd']['r2']:.4f} (target: ≥0.48): {'✅ PASS' if metrics['vd']['r2'] >= 0.48 else '❌ FAIL'}")
    targets_met.append(metrics['vd']['r2'] >= 0.48)
    
    logger.info(f"R²(CL) = {metrics['cl']['r2']:.4f} (target: ≥0.38): {'✅ PASS' if metrics['cl']['r2'] >= 0.38 else '❌ FAIL'}")
    targets_met.append(metrics['cl']['r2'] >= 0.38)
    
    # Average ECE
    avg_ece = np.mean([metrics[t]['ece'] for t in ['fu', 'vd', 'cl']])
    logger.info(f"ECE (avg) = {avg_ece:.4f} (target: <0.08): {'✅ PASS' if avg_ece < 0.08 else '❌ FAIL'}")
    targets_met.append(avg_ece < 0.08)
    
    logger.info("="*80)
    if all(targets_met):
        logger.info("✅ ALL TARGETS MET - DECISION GATE 1 PASSED!")
    else:
        logger.info(f"⚠️ {sum(targets_met)}/4 targets met - Further optimization may be needed")
    logger.info("="*80)


if __name__ == "__main__":
    main()

