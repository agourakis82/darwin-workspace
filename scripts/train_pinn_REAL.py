#!/usr/bin/env python3
"""
Train PINN with REAL Multimodal Embeddings
===========================================

Treina PINN usando os embeddings REAIS de 976 dimensões.

SEM MOCKS! 100% REAL DATA!

Autor: Dr. Demetrios Chiuratto Agourakis
Data: Outubro 2025
"""

import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../src')))

import numpy as np
import pandas as pd
import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import DataLoader, TensorDataset
import logging
from pathlib import Path
import json
from sklearn.metrics import r2_score, mean_squared_error, mean_absolute_error

from darwin_pbpk.ml.pinn import PBPKPhysicsInformedNN, PINNConfig, PINNTrainer, PhysicsLoss

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class RealPINNTrainer:
    """
    Trainer para PINN com embeddings REAIS.
    """
    
    def __init__(
        self,
        data_dir: Path,
        embeddings_dir: Path,
        output_dir: Path,
        device: str = None
    ):
        self.data_dir = data_dir
        self.embeddings_dir = embeddings_dir
        self.output_dir = output_dir
        self.device = device or ('cuda' if torch.cuda.is_available() else 'cpu')
        
        output_dir.mkdir(parents=True, exist_ok=True)
        
        logger.info("╔" + "="*78 + "╗")
        logger.info("║" + " "*20 + "TRAINING PINN WITH REAL DATA" + " "*29 + "║")
        logger.info("╚" + "="*78 + "╝")
        logger.info(f"\n🔧 Device: {self.device}")
    
    def load_data(self):
        """Carrega embeddings REAIS e targets."""
        logger.info("\n📦 Carregando dados...")
        
        # Load embeddings (REAL - 976 dim)
        train_emb = np.load(self.embeddings_dir / "train_embeddings_REAL.npy")
        val_emb = np.load(self.embeddings_dir / "val_embeddings_REAL.npy")
        test_emb = np.load(self.embeddings_dir / "test_embeddings_REAL.npy")
        
        logger.info(f"\n✅ Embeddings REAIS carregados:")
        logger.info(f"   Train: {train_emb.shape}")
        logger.info(f"   Val:   {val_emb.shape}")
        logger.info(f"   Test:  {test_emb.shape}")
        logger.info(f"   Dimensão: {train_emb.shape[1]} (100% REAL!)")
        
        # Load targets
        train_df = pd.read_csv(self.data_dir / "train.csv")
        val_df = pd.read_csv(self.data_dir / "val.csv")
        test_df = pd.read_csv(self.data_dir / "test.csv")
        
        # Extract targets: fu, vd (lowercase!), clearance
        target_cols = ['fu', 'vd', 'clearance']
        
        train_targets = train_df[target_cols].values.astype(np.float32)
        val_targets = val_df[target_cols].values.astype(np.float32)
        test_targets = test_df[target_cols].values.astype(np.float32)
        
        logger.info(f"\n✅ Targets carregados:")
        logger.info(f"   Train: {train_targets.shape}")
        logger.info(f"   Val:   {val_targets.shape}")
        logger.info(f"   Test:  {test_targets.shape}")
        logger.info(f"   Parâmetros: {target_cols}")
        
        return {
            'train': {'embeddings': train_emb, 'targets': train_targets},
            'val': {'embeddings': val_emb, 'targets': val_targets},
            'test': {'embeddings': test_emb, 'targets': test_targets}
        }
    
    def create_dataloaders(self, data, batch_size=16):
        """Cria DataLoaders."""
        train_dataset = TensorDataset(
            torch.FloatTensor(data['train']['embeddings']),
            torch.FloatTensor(data['train']['targets'])
        )
        val_dataset = TensorDataset(
            torch.FloatTensor(data['val']['embeddings']),
            torch.FloatTensor(data['val']['targets'])
        )
        test_dataset = TensorDataset(
            torch.FloatTensor(data['test']['embeddings']),
            torch.FloatTensor(data['test']['targets'])
        )
        
        train_loader = DataLoader(train_dataset, batch_size=batch_size, shuffle=True)
        val_loader = DataLoader(val_dataset, batch_size=batch_size, shuffle=False)
        test_loader = DataLoader(test_dataset, batch_size=batch_size, shuffle=False)
        
        return train_loader, val_loader, test_loader
    
    def train(self, epochs=50, batch_size=16, lr=1e-4):
        """Treina PINN com dados REAIS."""
        logger.info("\n" + "="*80)
        logger.info("INICIANDO TREINAMENTO PINN COM DADOS REAIS")
        logger.info("="*80)
        
        # Load data
        data = self.load_data()
        input_dim = data['train']['embeddings'].shape[1]
        
        logger.info(f"\n🎯 Configuração:")
        logger.info(f"   Input dim: {input_dim} (REAL embeddings)")
        logger.info(f"   Output: 3 (fu, Vd, CL)")
        logger.info(f"   Epochs: {epochs}")
        logger.info(f"   Batch size: {batch_size}")
        logger.info(f"   Learning rate: {lr}")
        
        # Create dataloaders
        train_loader, val_loader, test_loader = self.create_dataloaders(data, batch_size)
        
        # Create PINN model
        config = PINNConfig(
            input_dim=input_dim,
            hidden_dims=[256, 128, 64],
            predict_fu=True,
            predict_vd=True,
            predict_cl=True
        )
        
        model = PBPKPhysicsInformedNN(config).to(self.device)
        
        logger.info(f"\n🧠 Modelo PINN criado:")
        logger.info(f"   Parâmetros: {sum(p.numel() for p in model.parameters()):,}")
        logger.info(f"   Arquitetura: {config.hidden_dims}")
        
        # Loss and optimizer
        loss_fn = PhysicsLoss(alpha=1.0, beta=0.1, gamma=0.05)
        optimizer = optim.Adam(model.parameters(), lr=lr)
        scheduler = optim.lr_scheduler.ReduceLROnPlateau(
            optimizer, mode='min', factor=0.5, patience=10
        )
        
        # Training loop
        best_val_loss = float('inf')
        history = {'train_loss': [], 'val_loss': []}
        
        logger.info("\n" + "="*80)
        logger.info("TREINAMENTO")
        logger.info("="*80)
        
        for epoch in range(epochs):
            # Train
            model.train()
            train_losses = []
            
            for X_batch, y_batch in train_loader:
                X_batch = X_batch.to(self.device)
                y_batch = y_batch.to(self.device)
                
                optimizer.zero_grad()
                
                # Forward
                predictions = model(X_batch)
                
                # Prepare targets dict
                targets = {
                    'fu': y_batch[:, 0:1],
                    'vd': y_batch[:, 1:2],
                    'cl': y_batch[:, 2:3]
                }
                
                # Loss
                losses = loss_fn(predictions, targets, compute_physics=False)
                loss = losses['total']
                
                # Backward
                loss.backward()
                optimizer.step()
                
                train_losses.append(loss.item())
            
            # Validate
            model.eval()
            val_losses = []
            
            with torch.no_grad():
                for X_batch, y_batch in val_loader:
                    X_batch = X_batch.to(self.device)
                    y_batch = y_batch.to(self.device)
                    
                    predictions = model(X_batch)
                    
                    targets = {
                        'fu': y_batch[:, 0:1],
                        'vd': y_batch[:, 1:2],
                        'cl': y_batch[:, 2:3]
                    }
                    
                    losses = loss_fn(predictions, targets, compute_physics=False)
                    val_losses.append(losses['total'].item())
            
            # Metrics
            train_loss = np.mean(train_losses)
            val_loss = np.mean(val_losses)
            
            history['train_loss'].append(train_loss)
            history['val_loss'].append(val_loss)
            
            # Scheduler step
            scheduler.step(val_loss)
            
            # Logging
            if (epoch + 1) % 10 == 0 or epoch == 0:
                logger.info(
                    f"Epoch {epoch+1:3d}/{epochs} | "
                    f"Train Loss: {train_loss:.4f} | "
                    f"Val Loss: {val_loss:.4f}"
                )
            
            # Save best model
            if val_loss < best_val_loss:
                best_val_loss = val_loss
                torch.save(
                    model.state_dict(),
                    self.output_dir / "best_pinn_REAL.pt"
                )
        
        logger.info(f"\n✅ Treinamento completo!")
        logger.info(f"   Best val loss: {best_val_loss:.4f}")
        
        # Load best model for evaluation
        model.load_state_dict(torch.load(self.output_dir / "best_pinn_REAL.pt"))
        model.eval()
        
        # Test evaluation
        logger.info("\n" + "="*80)
        logger.info("AVALIAÇÃO NO TEST SET")
        logger.info("="*80)
        
        all_preds = []
        all_targets = []
        
        with torch.no_grad():
            for X_batch, y_batch in test_loader:
                X_batch = X_batch.to(self.device)
                predictions = model(X_batch)
                
                # Stack predictions
                pred_array = torch.stack([
                    predictions['fu'].squeeze(),
                    predictions['vd'].squeeze(),
                    predictions['cl'].squeeze()
                ], dim=1)
                
                all_preds.append(pred_array.cpu().numpy())
                all_targets.append(y_batch.numpy())
        
        all_preds = np.vstack(all_preds)
        all_targets = np.vstack(all_targets)
        
        # Calculate metrics
        metrics = {}
        param_names = ['fu', 'vd', 'cl']
        
        for i, name in enumerate(param_names):
            y_true = all_targets[:, i]
            y_pred = all_preds[:, i]
            
            # Filter NaN
            mask = ~np.isnan(y_true)
            y_true_clean = y_true[mask]
            y_pred_clean = y_pred[mask]
            
            if len(y_true_clean) > 0:
                r2 = r2_score(y_true_clean, y_pred_clean)
                mse = mean_squared_error(y_true_clean, y_pred_clean)
                mae = mean_absolute_error(y_true_clean, y_pred_clean)
                
                metrics[name] = {
                    'r2': float(r2),
                    'mse': float(mse),
                    'mae': float(mae),
                    'n_samples': int(len(y_true_clean))
                }
                
                logger.info(f"\n📊 {name.upper()}:")
                logger.info(f"   R²:  {r2:.4f}")
                logger.info(f"   MSE: {mse:.4f}")
                logger.info(f"   MAE: {mae:.4f}")
                logger.info(f"   N:   {len(y_true_clean)}")
        
        # Save results
        results = {
            'config': {
                'input_dim': input_dim,
                'hidden_dims': config.hidden_dims,
                'epochs': epochs,
                'batch_size': batch_size,
                'lr': lr
            },
            'training': {
                'best_val_loss': float(best_val_loss),
                'final_train_loss': float(history['train_loss'][-1]),
                'final_val_loss': float(history['val_loss'][-1])
            },
            'test_metrics': metrics,
            'history': history
        }
        
        with open(self.output_dir / "training_results_REAL.json", 'w') as f:
            json.dump(results, f, indent=2)
        
        logger.info(f"\n💾 Resultados salvos em: {self.output_dir}")
        
        return results


def main():
    trainer = RealPINNTrainer(
        data_dir=Path("data/multitask"),
        embeddings_dir=Path("data/encoded_REAL"),
        output_dir=Path("results/pinn_REAL")
    )
    
    results = trainer.train(epochs=50, batch_size=16, lr=1e-4)
    
    logger.info("\n" + "="*80)
    logger.info("✅ TREINAMENTO PINN COM DADOS REAIS COMPLETO!")
    logger.info("="*80)
    logger.info("\n🎯 Resultados:")
    logger.info(f"   Best val loss: {results['training']['best_val_loss']:.4f}")
    logger.info("\n📊 Test metrics:")
    for param, metrics in results['test_metrics'].items():
        logger.info(f"   {param.upper()}: R²={metrics['r2']:.4f}, MAE={metrics['mae']:.4f}")
    
    logger.info("\n🚀 PINN treinado com embeddings REAIS de 976 dimensões!")
    logger.info("   Incluindo KEC descriptors NOVEL do mestrado!")


if __name__ == "__main__":
    main()

