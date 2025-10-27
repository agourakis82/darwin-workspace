#!/usr/bin/env python3
"""
Fine-tuning com MASKS (igual ao Optuna!)
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

import torch
import torch.nn as nn
from torch.utils.data import Dataset, DataLoader
import numpy as np
import pandas as pd
import pickle
from tqdm import tqdm
import logging

from scripts.transfer_learning.pretrain_with_tdc import PretrainEncoder

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class PKDatasetWithMasks(Dataset):
    """Dataset com MASKS (igual ao Optuna)"""
    
    def __init__(self, df, embeddings_dict):
        self.df = df.reset_index(drop=True)
        self.embeddings_dict = embeddings_dict
    
    def __len__(self):
        return len(self.df)
    
    def __getitem__(self, idx):
        row = self.df.iloc[idx]
        
        # Get Morgan FP embedding
        smiles = row['smiles']
        x = torch.tensor(self.embeddings_dict[smiles], dtype=torch.float32)
        
        # Targets with safe transforms
        fu_val = row['fu']
        if pd.notna(fu_val):
            fu_val = np.clip(fu_val, 1e-7, 1 - 1e-7)
            y_fu = torch.tensor(np.log(fu_val / (1 - fu_val)), dtype=torch.float32)
        else:
            y_fu = torch.tensor(0.0, dtype=torch.float32)
        
        y_vd = torch.tensor(
            np.log1p(row['vd']) if pd.notna(row['vd']) else 0.0,
            dtype=torch.float32
        )
        y_cl = torch.tensor(
            np.log1p(row['clearance']) if pd.notna(row['clearance']) else 0.0,
            dtype=torch.float32
        )
        
        # Masks
        mask_fu = torch.tensor(pd.notna(row['fu']), dtype=torch.bool)
        mask_vd = torch.tensor(pd.notna(row['vd']), dtype=torch.bool)
        mask_cl = torch.tensor(pd.notna(row['clearance']), dtype=torch.bool)
        
        return {
            'x': x,
            'y_fu': y_fu,
            'y_vd': y_vd,
            'y_cl': y_cl,
            'mask_fu': mask_fu,
            'mask_vd': mask_vd,
            'mask_cl': mask_cl
        }


class PKFineTuneModel(nn.Module):
    """Model para fine-tuning"""
    
    def __init__(
        self,
        pretrained_encoder: PretrainEncoder,
        latent_dim: int = 256,
        hidden_dim: int = 128,
        n_layers: int = 2,
        dropout: float = 0.1,
        freeze_encoder: bool = True
    ):
        super().__init__()
        
        self.encoder = pretrained_encoder
        
        if freeze_encoder:
            for param in self.encoder.parameters():
                param.requires_grad = False
        
        # Task-specific head
        layers = []
        in_dim = latent_dim
        
        for _ in range(n_layers):
            layers.extend([
                nn.Linear(in_dim, hidden_dim),
                nn.GELU(),
                nn.Dropout(dropout),
                nn.LayerNorm(hidden_dim),
            ])
            in_dim = hidden_dim
        
        self.head = nn.Sequential(*layers)
        self.output = nn.Linear(hidden_dim, 3)
    
    def forward(self, x):
        z = self.encoder(x)
        h = self.head(z)
        pred = self.output(h)
        return pred


def main():
    logger.info("=" * 60)
    logger.info("TRANSFER LEARNING - FINE-TUNING COM MASKS")
    logger.info("=" * 60)
    
    device = 'cuda' if torch.cuda.is_available() else 'cpu'
    logger.info(f"Device: {device}")
    
    # Load pre-trained encoder
    logger.info("\n📥 Loading pre-trained encoder...")
    encoder = PretrainEncoder(input_dim=2048, hidden_dim=512, latent_dim=256, n_layers=4)
    
    try:
        encoder.load_state_dict(torch.load('checkpoints/pretrained_encoder_tdc_ssl.pt'))
        logger.info("✅ Loaded pre-trained encoder")
    except:
        logger.error("❌ Failed to load pre-trained encoder!")
        return
    
    # Load dataset
    logger.info("\n📊 Loading dataset...")
    
    with open('data/processed/kec_dataset_split.pkl', 'rb') as f:
        data_splits = pickle.load(f)
    
    # Generate Morgan FPs for ALL molecules
    logger.info("\n🧪 Generating Morgan Fingerprints...")
    from rdkit import Chem
    from rdkit.Chem import AllChem
    
    def smiles_to_morgan(smiles_list):
        fps_dict = {}
        
        for smi in smiles_list:
            mol = Chem.MolFromSmiles(smi)
            if mol is not None:
                fp = AllChem.GetMorganFingerprintAsBitVect(mol, radius=2, nBits=2048)
                fps_dict[smi] = np.array(fp, dtype=np.float32)
        
        return fps_dict
    
    all_smiles = []
    for split in ['train', 'val', 'test']:
        all_smiles.extend(data_splits[split]['dataframe']['smiles'].tolist())
    
    unique_smiles = list(set(all_smiles))
    embeddings_dict = smiles_to_morgan(unique_smiles)
    
    logger.info(f"  Generated {len(embeddings_dict)} Morgan FPs")
    
    # Prepare datasets (NO DROPPING!)
    train_df = data_splits['train']['dataframe']
    val_df = data_splits['val']['dataframe']
    test_df = data_splits['test']['dataframe']
    
    logger.info(f"\n📊 Dataset sizes:")
    logger.info(f"  Train: {len(train_df)} samples")
    logger.info(f"  Val:   {len(val_df)} samples")
    logger.info(f"  Test:  {len(test_df)} samples")
    
    # Missing data analysis
    for name, df in [('Train', train_df), ('Val', val_df), ('Test', test_df)]:
        fu_valid = df['fu'].notna().sum()
        vd_valid = df['vd'].notna().sum()
        cl_valid = df['clearance'].notna().sum()
        logger.info(f"  {name} valid counts: fu={fu_valid}, vd={vd_valid}, cl={cl_valid}")
    
    # Create data loaders
    train_dataset = PKDatasetWithMasks(train_df, embeddings_dict)
    val_dataset = PKDatasetWithMasks(val_df, embeddings_dict)
    test_dataset = PKDatasetWithMasks(test_df, embeddings_dict)
    
    train_loader = DataLoader(train_dataset, batch_size=32, shuffle=True)
    val_loader = DataLoader(val_dataset, batch_size=32, shuffle=False)
    test_loader = DataLoader(test_dataset, batch_size=32, shuffle=False)
    
    # Build model
    logger.info("\n🏗️  Building model...")
    
    model = PKFineTuneModel(
        pretrained_encoder=encoder,
        latent_dim=256,
        hidden_dim=178,  # Optuna's best
        n_layers=2,
        dropout=0.1022,  # Optuna's best
        freeze_encoder=True  # Start frozen
    )
    
    model = model.to(device)
    
    trainable_params = sum(p.numel() for p in model.parameters() if p.requires_grad)
    total_params = sum(p.numel() for p in model.parameters())
    logger.info(f"  Total params: {total_params:,}")
    logger.info(f"  Trainable params: {trainable_params:,}")
    
    # Training setup
    logger.info("\n🎯 Starting training...")
    
    loss_fn = nn.HuberLoss(delta=1.93)
    optimizer = torch.optim.AdamW(model.parameters(), lr=3e-4, weight_decay=1e-4)
    scheduler = torch.optim.lr_scheduler.ReduceLROnPlateau(
        optimizer, mode='max', factor=0.5, patience=10
    )
    
    best_val_r2 = -float('inf')
    patience_counter = 0
    MAX_PATIENCE = 20
    N_EPOCHS = 100
    
    for epoch in range(N_EPOCHS):
        # Train
        model.train()
        train_loss = 0.0
        
        pbar = tqdm(train_loader, desc=f"Epoch {epoch+1}/{N_EPOCHS}")
        for batch in pbar:
            x = batch['x'].to(device)
            y_fu = batch['y_fu'].to(device)
            y_vd = batch['y_vd'].to(device)
            y_cl = batch['y_cl'].to(device)
            mask_fu = batch['mask_fu'].to(device)
            mask_vd = batch['mask_vd'].to(device)
            mask_cl = batch['mask_cl'].to(device)
            
            optimizer.zero_grad()
            preds = model(x)
            
            # Loss com masks (IGUAL AO OPTUNA!)
            loss = 0
            if mask_fu.sum() > 0:
                loss += loss_fn(preds[mask_fu, 0], y_fu[mask_fu])
            if mask_vd.sum() > 0:
                loss += loss_fn(preds[mask_vd, 1], y_vd[mask_vd])
            if mask_cl.sum() > 0:
                loss += loss_fn(preds[mask_cl, 2], y_cl[mask_cl])
            
            loss.backward()
            nn.utils.clip_grad_norm_(model.parameters(), 1.0)
            optimizer.step()
            
            train_loss += loss.item()
            pbar.set_postfix({'loss': loss.item()})
        
        train_loss /= len(train_loader)
        
        # Validation
        model.eval()
        val_loss = 0.0
        all_preds = [[], [], []]
        all_targets = [[], [], []]
        
        with torch.no_grad():
            for batch in val_loader:
                x = batch['x'].to(device)
                y_fu = batch['y_fu'].to(device)
                y_vd = batch['y_vd'].to(device)
                y_cl = batch['y_cl'].to(device)
                mask_fu = batch['mask_fu'].to(device)
                mask_vd = batch['mask_vd'].to(device)
                mask_cl = batch['mask_cl'].to(device)
                
                preds = model(x)
                
                loss = 0
                if mask_fu.sum() > 0:
                    loss += loss_fn(preds[mask_fu, 0], y_fu[mask_fu])
                if mask_vd.sum() > 0:
                    loss += loss_fn(preds[mask_vd, 1], y_vd[mask_vd])
                if mask_cl.sum() > 0:
                    loss += loss_fn(preds[mask_cl, 2], y_cl[mask_cl])
                
                val_loss += loss.item()
                
                # Collect for R²
                all_preds[0].extend(preds[mask_fu, 0].cpu().numpy())
                all_preds[1].extend(preds[mask_vd, 1].cpu().numpy())
                all_preds[2].extend(preds[mask_cl, 2].cpu().numpy())
                
                all_targets[0].extend(y_fu[mask_fu].cpu().numpy())
                all_targets[1].extend(y_vd[mask_vd].cpu().numpy())
                all_targets[2].extend(y_cl[mask_cl].cpu().numpy())
        
        val_loss /= len(val_loader)
        
        # Compute R² (transformed space, like Optuna)
        from sklearn.metrics import r2_score
        
        r2_scores = []
        for i, name in enumerate(['fu', 'vd', 'cl']):
            if len(all_targets[i]) > 0:
                preds_arr = np.array(all_preds[i])
                targets_arr = np.array(all_targets[i])
                valid_mask = ~(np.isnan(preds_arr) | np.isnan(targets_arr))
                
                if valid_mask.sum() > 0:
                    r2 = r2_score(targets_arr[valid_mask], preds_arr[valid_mask])
                    r2_scores.append(r2)
                else:
                    r2_scores.append(0.0)
            else:
                r2_scores.append(0.0)
        
        avg_r2 = np.mean(r2_scores)
        
        logger.info(
            f"Epoch {epoch+1}/{N_EPOCHS}: "
            f"Train Loss = {train_loss:.4f}, "
            f"Val Loss = {val_loss:.4f}, "
            f"Val R² = {avg_r2:.4f} "
            f"(fu={r2_scores[0]:.3f}, vd={r2_scores[1]:.3f}, cl={r2_scores[2]:.3f})"
        )
        
        scheduler.step(avg_r2)
        
        # Save best
        if avg_r2 > best_val_r2:
            best_val_r2 = avg_r2
            torch.save(model.state_dict(), 'checkpoints/finetuned_model_masks_best.pt')
            logger.info(f"  ✅ New best! Val R² = {best_val_r2:.4f}")
            patience_counter = 0
        else:
            patience_counter += 1
        
        # Unfreeze encoder after 20 epochs if still frozen
        if epoch == 20 and model.encoder.parameters().__next__().requires_grad == False:
            logger.info("\n🔓 Unfreezing encoder...")
            for param in model.encoder.parameters():
                param.requires_grad = True
            # Lower LR for stability
            for param_group in optimizer.param_groups:
                param_group['lr'] = 1e-5
        
        if patience_counter >= MAX_PATIENCE:
            logger.info(f"\n⏹️  Early stopping at epoch {epoch+1}")
            break
    
    # Final test evaluation
    logger.info("\n📊 Final test evaluation...")
    
    model.load_state_dict(torch.load('checkpoints/finetuned_model_masks_best.pt'))
    model.eval()
    
    all_preds = [[], [], []]
    all_targets = [[], [], []]
    
    with torch.no_grad():
        for batch in test_loader:
            x = batch['x'].to(device)
            y_fu = batch['y_fu'].to(device)
            y_vd = batch['y_vd'].to(device)
            y_cl = batch['y_cl'].to(device)
            mask_fu = batch['mask_fu'].to(device)
            mask_vd = batch['mask_vd'].to(device)
            mask_cl = batch['mask_cl'].to(device)
            
            preds = model(x)
            
            all_preds[0].extend(preds[mask_fu, 0].cpu().numpy())
            all_preds[1].extend(preds[mask_vd, 1].cpu().numpy())
            all_preds[2].extend(preds[mask_cl, 2].cpu().numpy())
            
            all_targets[0].extend(y_fu[mask_fu].cpu().numpy())
            all_targets[1].extend(y_vd[mask_vd].cpu().numpy())
            all_targets[2].extend(y_cl[mask_cl].cpu().numpy())
    
    # Compute test R²
    test_r2_scores = []
    for i, name in enumerate(['fu', 'vd', 'cl']):
        if len(all_targets[i]) > 0:
            preds_arr = np.array(all_preds[i])
            targets_arr = np.array(all_targets[i])
            valid_mask = ~(np.isnan(preds_arr) | np.isnan(targets_arr))
            
            if valid_mask.sum() > 0:
                r2 = r2_score(targets_arr[valid_mask], preds_arr[valid_mask])
                test_r2_scores.append(r2)
                logger.info(f"  {name}: R² = {r2:.4f} ({valid_mask.sum()} samples)")
            else:
                test_r2_scores.append(0.0)
        else:
            test_r2_scores.append(0.0)
    
    test_r2 = np.mean(test_r2_scores)
    
    logger.info("=" * 60)
    logger.info(f"🎉 FINAL TEST R² = {test_r2:.4f}")
    logger.info("=" * 60)
    
    # Compare with baseline
    baseline_r2 = 0.2466
    improvement = ((test_r2 - baseline_r2) / baseline_r2) * 100
    
    logger.info(f"\nBaseline (Trial 37 + Physics): R² = {baseline_r2:.4f}")
    logger.info(f"Transfer Learning:             R² = {test_r2:.4f}")
    logger.info(f"Improvement:                   {improvement:+.1f}%")
    
    if improvement > 0:
        logger.info("\n✅ TRANSFER LEARNING FUNCIONOU! 🎉🎉🎉")
    else:
        logger.info("\n⚠️  Sem melhoria vs baseline")
        logger.info("    Possíveis razões:")
        logger.info("    - Morgan FPs (2048d) vs ChemBERTa (768d)")
        logger.info("    - Pre-training domain mismatch")
        logger.info("    - Fine-tuning hiperparâmetros precisam ajuste")


if __name__ == '__main__':
    main()

