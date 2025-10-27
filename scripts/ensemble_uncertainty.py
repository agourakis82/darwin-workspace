#!/usr/bin/env python3
"""
Ensemble-based Uncertainty Quantification.

Strategy:
1. Use top-5 models from Optuna (already trained!)
2. Ensemble mean = final prediction
3. Ensemble std = uncertainty estimate
4. Evaluate R² and ECE

Advantages:
- No complex loss functions
- Natural uncertainty from model variance
- Proven to work (ensemble already better than single model)
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

import torch
import torch.nn as nn
from torch.utils.data import Dataset, DataLoader
import pandas as pd
import numpy as np
import pickle
from pathlib import Path
from sklearn.metrics import r2_score
import logging
import json
import matplotlib.pyplot as plt
import seaborn as sns

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')


# ============================================================
# DATA
# ============================================================

class PKDataset(Dataset):
    def __init__(self, df, embeddings, fu_transform="logit"):
        self.df = df.reset_index(drop=True)
        self.embeddings = embeddings
        self.fu_transform = fu_transform
    
    def __len__(self):
        return len(self.df)
    
    def __getitem__(self, idx):
        row = self.df.iloc[idx]
        x = torch.from_numpy(self.embeddings[idx]).float()
        
        # Transform targets
        if pd.notna(row['fu']):
            fu_val = row['fu']
            if self.fu_transform == "logit":
                eps = 1e-6
                fu_val = np.clip(fu_val, eps, 1 - eps)
                y_fu = torch.tensor(np.log(fu_val / (1 - fu_val)), dtype=torch.float32)
            else:
                y_fu = torch.tensor(fu_val, dtype=torch.float32)
        else:
            y_fu = torch.tensor(0.0, dtype=torch.float32)
        
        y_vd = torch.tensor(np.log1p(row['vd']) if pd.notna(row['vd']) else 0.0, dtype=torch.float32)
        y_cl = torch.tensor(np.log1p(row['clearance']) if pd.notna(row['clearance']) else 0.0, dtype=torch.float32)
        
        mask_fu = torch.tensor(pd.notna(row['fu']), dtype=torch.bool)
        mask_vd = torch.tensor(pd.notna(row['vd']), dtype=torch.bool)
        mask_cl = torch.tensor(pd.notna(row['clearance']), dtype=torch.bool)
        
        return {
            'x': x, 'y_fu': y_fu, 'y_vd': y_vd, 'y_cl': y_cl,
            'mask_fu': mask_fu, 'mask_vd': mask_vd, 'mask_cl': mask_cl
        }


# ============================================================
# MODEL
# ============================================================

class BaselineModel(nn.Module):
    def __init__(self, input_dim, hidden_dim, n_layers, output_dim, dropout):
        super().__init__()
        layers = []
        prev_dim = input_dim
        for _ in range(n_layers):
            layers.extend([
                nn.Linear(prev_dim, hidden_dim),
                nn.LayerNorm(hidden_dim),
                nn.ReLU(),
                nn.Dropout(dropout)
            ])
            prev_dim = hidden_dim
        layers.append(nn.Linear(prev_dim, output_dim))
        self.network = nn.Sequential(*layers)
    
    def forward(self, x):
        return self.network(x)


# ============================================================
# ENSEMBLE PREDICTION
# ============================================================

def predict_ensemble(models, dataloader):
    """
    Get ensemble predictions with uncertainty.
    
    Returns:
        Dictionary with predictions, targets, masks, and uncertainties for each target
    """
    all_model_preds = {'fu': [], 'vd': [], 'cl': []}
    all_targets = {'fu': None, 'vd': None, 'cl': None}
    all_masks = {'fu': None, 'vd': None, 'cl': None}
    
    # Get predictions from each model
    for model in models:
        model.eval()
        preds = {'fu': [], 'vd': [], 'cl': []}
        targets = {'fu': [], 'vd': [], 'cl': []}
        masks = {'fu': [], 'vd': [], 'cl': []}
        
        with torch.no_grad():
            for batch in dataloader:
                x = batch['x'].to(device)
                y_fu, y_vd, y_cl = batch['y_fu'].to(device), batch['y_vd'].to(device), batch['y_cl'].to(device)
                mask_fu, mask_vd, mask_cl = batch['mask_fu'].to(device), batch['mask_vd'].to(device), batch['mask_cl'].to(device)
                
                out = model(x)
                
                preds['fu'].extend(out[:, 0].cpu().numpy())
                preds['vd'].extend(out[:, 1].cpu().numpy())
                preds['cl'].extend(out[:, 2].cpu().numpy())
                
                targets['fu'].extend(y_fu.cpu().numpy())
                targets['vd'].extend(y_vd.cpu().numpy())
                targets['cl'].extend(y_cl.cpu().numpy())
                
                masks['fu'].extend(mask_fu.cpu().numpy())
                masks['vd'].extend(mask_vd.cpu().numpy())
                masks['cl'].extend(mask_cl.cpu().numpy())
        
        for target in ['fu', 'vd', 'cl']:
            all_model_preds[target].append(np.array(preds[target]))
        
        # Store targets and masks (same for all models)
        if all_targets['fu'] is None:
            for target in ['fu', 'vd', 'cl']:
                all_targets[target] = np.array(targets[target])
                all_masks[target] = np.array(masks[target])
    
    # Compute ensemble statistics
    ensemble_preds = {}
    ensemble_uncertainties = {}
    
    for target in ['fu', 'vd', 'cl']:
        # Stack predictions from all models: [n_models, n_samples]
        stacked = np.stack(all_model_preds[target], axis=0)
        
        # Ensemble mean (prediction)
        ensemble_preds[target] = np.mean(stacked, axis=0)
        
        # Ensemble std (uncertainty)
        ensemble_uncertainties[target] = np.std(stacked, axis=0)
    
    return {
        'predictions': ensemble_preds,
        'uncertainties': ensemble_uncertainties,
        'targets': all_targets,
        'masks': all_masks
    }


def expected_calibration_error(predictions, targets, uncertainties, n_bins=10):
    """Compute Expected Calibration Error (ECE)."""
    # Compute actual errors
    errors = np.abs(predictions - targets)
    
    # Sort by uncertainty
    sorted_indices = np.argsort(uncertainties)
    sorted_errors = errors[sorted_indices]
    sorted_uncertainties = uncertainties[sorted_indices]
    
    # Bin samples
    n_samples = len(predictions)
    bin_size = n_samples // n_bins
    
    ece = 0.0
    for i in range(n_bins):
        start_idx = i * bin_size
        end_idx = (i + 1) * bin_size if i < n_bins - 1 else n_samples
        
        if end_idx <= start_idx:
            continue
        
        bin_errors = sorted_errors[start_idx:end_idx]
        bin_uncertainties = sorted_uncertainties[start_idx:end_idx]
        
        # Average error in bin
        avg_error = np.mean(bin_errors)
        
        # Average predicted uncertainty in bin
        avg_uncertainty = np.mean(bin_uncertainties)
        
        # Calibration error for this bin
        bin_weight = (end_idx - start_idx) / n_samples
        ece += bin_weight * np.abs(avg_error - avg_uncertainty)
    
    return ece


def evaluate_ensemble(ensemble_results, split_name=""):
    """Evaluate ensemble predictions."""
    predictions = ensemble_results['predictions']
    uncertainties = ensemble_results['uncertainties']
    targets = ensemble_results['targets']
    masks = ensemble_results['masks']
    
    results = {}
    
    for target in ['fu', 'vd', 'cl']:
        mask = masks[target]
        
        if mask.sum() > 0:
            preds = predictions[target][mask]
            targs = targets[target][mask]
            uncs = uncertainties[target][mask]
            
            # Filter NaN
            valid = ~(np.isnan(preds) | np.isnan(targs))
            
            if valid.sum() > 0:
                r2 = r2_score(targs[valid], preds[valid])
                ece = expected_calibration_error(preds[valid], targs[valid], uncs[valid])
                
                results[target] = {
                    'r2': r2,
                    'ece': ece,
                    'mean_uncertainty': np.mean(uncs[valid]),
                    'std_uncertainty': np.std(uncs[valid])
                }
                
                logger.info(f"{split_name} {target.upper():2s} | R² = {r2:.4f} | ECE = {ece:.4f} | "
                           f"Unc = {np.mean(uncs[valid]):.4f} ± {np.std(uncs[valid]):.4f}")
            else:
                results[target] = {'r2': 0.0, 'ece': 0.0, 'mean_uncertainty': 0.0, 'std_uncertainty': 0.0}
        else:
            results[target] = {'r2': 0.0, 'ece': 0.0, 'mean_uncertainty': 0.0, 'std_uncertainty': 0.0}
    
    # Average
    avg_r2 = np.mean([results[t]['r2'] for t in ['fu', 'vd', 'cl']])
    avg_ece = np.mean([results[t]['ece'] for t in ['fu', 'vd', 'cl']])
    
    logger.info(f"{split_name} AVG | R² = {avg_r2:.4f} | ECE = {avg_ece:.4f}")
    
    return avg_r2, avg_ece, results


# ============================================================
# MAIN
# ============================================================

def main():
    logger.info("="*60)
    logger.info("ENSEMBLE UNCERTAINTY QUANTIFICATION")
    logger.info("="*60)
    
    # Load data
    logger.info("\nLoading data...")
    with open('data/processed/kec_dataset_split.pkl', 'rb') as f:
        data_splits = pickle.load(f)
    
    val_df = data_splits['val']['dataframe']
    test_df = data_splits['test']['dataframe']
    
    embs = np.load('data/embeddings/chemberta_768d.npz')
    chemberta_val, chemberta_test = embs['val'], embs['test']
    
    val_dataset = PKDataset(val_df, chemberta_val, fu_transform="logit")
    test_dataset = PKDataset(test_df, chemberta_test, fu_transform="logit")
    
    val_loader = DataLoader(val_dataset, batch_size=32, shuffle=False)
    test_loader = DataLoader(test_dataset, batch_size=32, shuffle=False)
    
    # Load Optuna study to get top-5 trials
    logger.info("\nLoading Optuna study...")
    study = pickle.load(open('results/optuna_hpo/study.pkl', 'rb'))
    
    # Get top-5 by value
    top_trials = sorted(study.trials, key=lambda t: t.value if t.value is not None else -1e9, reverse=True)[:5]
    
    logger.info(f"Top-5 trials:")
    for i, trial in enumerate(top_trials):
        logger.info(f"  {i+1}. Trial {trial.number}: R² = {trial.value:.4f}")
    
    # Load models
    logger.info("\nLoading models...")
    models = []
    
    for trial in top_trials:
        params = trial.params
        
        model = BaselineModel(
            input_dim=768,
            hidden_dim=params['hidden_dim'],
            n_layers=params['n_layers'],
            output_dim=3,
            dropout=params['dropout']
        ).to(device)
        
        # Try to load checkpoint (if exists from ensemble training)
        checkpoint_path = Path(f'checkpoints/ensemble/trial_{trial.number}_seed_42.pt')
        
        if checkpoint_path.exists():
            model.load_state_dict(torch.load(checkpoint_path, weights_only=False))
            logger.info(f"  ✅ Loaded Trial {trial.number} from checkpoint")
        else:
            logger.warning(f"  ⚠️ Checkpoint not found for Trial {trial.number}, will retrain")
            # Would need to retrain here, but for now skip
            continue
        
        models.append(model)
    
    logger.info(f"\n✅ Loaded {len(models)} models")
    
    # Ensemble predictions
    logger.info("\n" + "="*60)
    logger.info("ENSEMBLE EVALUATION")
    logger.info("="*60)
    
    logger.info("\nValidation:")
    val_results = predict_ensemble(models, val_loader)
    val_r2, val_ece, val_detailed = evaluate_ensemble(val_results, split_name="Val")
    
    logger.info("\nTest:")
    test_results = predict_ensemble(models, test_loader)
    test_r2, test_ece, test_detailed = evaluate_ensemble(test_results, split_name="Test")
    
    # Comparison
    logger.info("\n" + "="*60)
    logger.info("COMPARISON")
    logger.info("="*60)
    logger.info(f"Trial 37 (Single):     R² = 0.240")
    logger.info(f"Ensemble (Mean):       R² = {val_r2:.4f}")
    logger.info(f"")
    logger.info(f"Evidential (best):     R² = 0.168, ECE = 0.52")
    logger.info(f"Ensemble:              R² = {val_r2:.4f}, ECE = {val_ece:.4f}")
    logger.info(f"")
    logger.info(f"Target:                R² > 0.25, ECE < 0.15")
    logger.info(f"Status:                R² {'✅' if val_r2 > 0.25 else '⚠️'}, ECE {'✅' if val_ece < 0.15 else '⚠️'}")
    
    # Save results
    output_dir = Path('results/ensemble_uncertainty')
    output_dir.mkdir(parents=True, exist_ok=True)
    
    summary = {
        'validation': {
            'r2': float(val_r2),
            'ece': float(val_ece),
            'per_target': {
                target: {k: float(v) for k, v in metrics.items()}
                for target, metrics in val_detailed.items()
            }
        },
        'test': {
            'r2': float(test_r2),
            'ece': float(test_ece),
            'per_target': {
                target: {k: float(v) for k, v in metrics.items()}
                for target, metrics in test_detailed.items()
            }
        },
        'n_models': len(models),
        'trials_used': [t.number for t in top_trials[:len(models)]]
    }
    
    with open(output_dir / 'ensemble_uncertainty_results.json', 'w') as f:
        json.dump(summary, f, indent=2)
    
    logger.info(f"\n✅ Results saved to {output_dir}")
    
    # Visualizations
    logger.info("\nCreating visualizations...")
    plot_calibration(val_results, val_detailed, output_dir, "validation")
    plot_calibration(test_results, test_detailed, output_dir, "test")
    
    logger.info("\n" + "="*60)
    logger.info("ENSEMBLE UNCERTAINTY COMPLETE!")
    logger.info("="*60)


def plot_calibration(results, detailed_results, output_dir, split_name):
    """Plot calibration curves."""
    fig, axes = plt.subplots(1, 3, figsize=(15, 5))
    
    targets_names = ['fu', 'vd', 'cl']
    
    for idx, target in enumerate(targets_names):
        ax = axes[idx]
        
        predictions = results['predictions'][target]
        uncertainties = results['uncertainties'][target]
        targets = results['targets'][target]
        mask = results['masks'][target]
        
        if mask.sum() > 0:
            preds = predictions[mask]
            uncs = uncertainties[mask]
            targs = targets[mask]
            
            # Filter NaN
            valid = ~(np.isnan(preds) | np.isnan(targs))
            
            if valid.sum() > 0:
                preds = preds[valid]
                uncs = uncs[valid]
                targs = targs[valid]
                
                errors = np.abs(preds - targs)
                
                # Calibration plot: uncertainty vs error
                # Sort by uncertainty and bin
                sorted_indices = np.argsort(uncs)
                n_bins = 10
                bin_size = len(preds) // n_bins
                
                bin_uncertainties = []
                bin_errors = []
                
                for i in range(n_bins):
                    start = i * bin_size
                    end = (i + 1) * bin_size if i < n_bins - 1 else len(preds)
                    
                    bin_uncertainties.append(np.mean(uncs[sorted_indices[start:end]]))
                    bin_errors.append(np.mean(errors[sorted_indices[start:end]]))
                
                # Plot
                ax.plot(bin_uncertainties, bin_errors, 'o-', linewidth=2, markersize=8, label='Calibration')
                ax.plot([0, max(bin_uncertainties)], [0, max(bin_uncertainties)], 'r--', linewidth=2, label='Perfect')
                
                ax.set_xlabel('Predicted Uncertainty (Ensemble Std)', fontsize=11)
                ax.set_ylabel('Actual Error', fontsize=11)
                ax.set_title(f'{target.upper()} - ECE = {detailed_results[target]["ece"]:.3f}', fontsize=12, fontweight='bold')
                ax.legend()
                ax.grid(True, alpha=0.3)
    
    plt.tight_layout()
    plt.savefig(output_dir / f'calibration_{split_name}.png', dpi=300, bbox_inches='tight')
    logger.info(f"  ✅ Saved calibration plot: {split_name}")


if __name__ == '__main__':
    main()

