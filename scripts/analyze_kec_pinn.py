#!/usr/bin/env python3
"""
KEC-PINN Deep Analysis Script
==============================

Comprehensive analysis of KEC-PINN training and performance:
1. Learning curves (per target, per phase)
2. Prediction scatter plots
3. Uncertainty calibration (reliability diagrams)
4. Physics compliance metrics
5. Error distribution analysis
6. Feature importance (if applicable)

Author: Dr. Agourakis
Date: October 26, 2025
"""

import os
import sys
import pickle
import logging
import json
from pathlib import Path
from typing import Dict, List, Tuple

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from scipy import stats

# Setup
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Set style
sns.set_style("whitegrid")
plt.rcParams['figure.figsize'] = (12, 8)
plt.rcParams['font.size'] = 10


class KEC_PINN_Analyzer:
    """Comprehensive analyzer for KEC-PINN results."""
    
    def __init__(self, results_dir: str = "results"):
        self.results_dir = Path(results_dir)
        self.analysis_dir = self.results_dir / "analysis"
        self.analysis_dir.mkdir(parents=True, exist_ok=True)
        
        logger.info(f"Initialized analyzer. Output: {self.analysis_dir}")
    
    def load_training_history(self) -> Dict:
        """Load training history from all phases."""
        history = {}
        
        for phase in ['phase1', 'phase2', 'phase3']:
            path = Path(f"checkpoints/{phase}/training_history.json")
            if path.exists():
                with open(path, 'r') as f:
                    history[phase] = json.load(f)
                logger.info(f"Loaded {phase} history: {len(history[phase]['train_loss'])} epochs")
            else:
                logger.warning(f"{phase} history not found")
        
        return history
    
    def load_predictions(self) -> Dict:
        """Load test set predictions."""
        path = self.results_dir / "evaluation/test_predictions.npz"
        if not path.exists():
            logger.error(f"Predictions file not found: {path}")
            return None
        
        data = np.load(path)
        
        predictions = {}
        for target in ['fu', 'vd', 'cl']:
            predictions[target] = {
                'true': data[f'{target}_true'],
                'pred': data[f'{target}_pred'],
                'epistemic': data[f'{target}_epistemic'],
                'aleatoric': data[f'{target}_aleatoric'],
                'mask': data[f'{target}_mask']
            }
        
        logger.info(f"Loaded predictions for {len(predictions)} targets")
        return predictions
    
    def plot_learning_curves(self, history: Dict):
        """Plot learning curves for all phases."""
        logger.info("Plotting learning curves...")
        
        fig, axes = plt.subplots(2, 2, figsize=(15, 10))
        fig.suptitle('KEC-PINN Learning Curves Across 3 Phases', fontsize=16, fontweight='bold')
        
        # Concatenate all phases
        all_train_loss = []
        all_val_loss = []
        phase_boundaries = [0]
        
        for phase in ['phase1', 'phase2', 'phase3']:
            if phase in history:
                all_train_loss.extend(history[phase]['train_loss'])
                all_val_loss.extend(history[phase]['val_loss'])
                phase_boundaries.append(len(all_train_loss))
        
        epochs = np.arange(len(all_train_loss))
        
        # Plot 1: Overall loss
        ax = axes[0, 0]
        ax.plot(epochs, all_train_loss, label='Train Loss', linewidth=2, alpha=0.8)
        ax.plot(epochs, all_val_loss, label='Val Loss', linewidth=2, alpha=0.8)
        
        # Mark phase boundaries
        for i, boundary in enumerate(phase_boundaries[1:-1], 1):
            ax.axvline(boundary, color='red', linestyle='--', alpha=0.5, linewidth=1)
            ax.text(boundary, ax.get_ylim()[1]*0.95, f'Phase {i+1}', 
                   rotation=90, verticalalignment='top', fontsize=9)
        
        ax.set_xlabel('Epoch')
        ax.set_ylabel('Loss')
        ax.set_title('Overall Training Progress')
        ax.legend()
        ax.grid(True, alpha=0.3)
        
        # Plot 2: Phase-wise comparison
        ax = axes[0, 1]
        phase_names = []
        phase_train = []
        phase_val = []
        
        for phase in ['phase1', 'phase2', 'phase3']:
            if phase in history:
                phase_names.append(phase.replace('phase', 'Phase '))
                phase_train.append(history[phase]['train_loss'][-1])
                phase_val.append(history[phase]['val_loss'][-1])
        
        x = np.arange(len(phase_names))
        width = 0.35
        ax.bar(x - width/2, phase_train, width, label='Train Loss', alpha=0.8)
        ax.bar(x + width/2, phase_val, width, label='Val Loss', alpha=0.8)
        ax.set_xlabel('Phase')
        ax.set_ylabel('Final Loss')
        ax.set_title('Final Loss by Phase')
        ax.set_xticks(x)
        ax.set_xticklabels(phase_names)
        ax.legend()
        ax.grid(True, alpha=0.3, axis='y')
        
        # Plot 3: Loss improvement
        ax = axes[1, 0]
        if 'phase2' in history:
            phase2_train = history['phase2']['train_loss']
            phase2_val = history['phase2']['val_loss']
            epochs2 = np.arange(len(phase2_train))
            
            ax.plot(epochs2, phase2_train, label='Train Loss', linewidth=2)
            ax.plot(epochs2, phase2_val, label='Val Loss', linewidth=2)
            ax.set_xlabel('Epoch (Phase 2)')
            ax.set_ylabel('Loss')
            ax.set_title('Phase 2: Physics Integration (β: 0.001→0.01)')
            ax.legend()
            ax.grid(True, alpha=0.3)
            
            # Add beta schedule
            if 'beta_schedule' in history['phase2']:
                ax2 = ax.twinx()
                ax2.plot(epochs2, history['phase2']['beta_schedule'], 
                        color='red', linestyle='--', alpha=0.5, label='β')
                ax2.set_ylabel('β (physics weight)', color='red')
                ax2.tick_params(axis='y', labelcolor='red')
        
        # Plot 4: Train/Val gap
        ax = axes[1, 1]
        if len(all_train_loss) > 0:
            gap = np.array(all_val_loss) - np.array(all_train_loss)
            ax.plot(epochs, gap, linewidth=2, color='purple')
            ax.axhline(0, color='black', linestyle='--', alpha=0.5)
            ax.set_xlabel('Epoch')
            ax.set_ylabel('Val Loss - Train Loss')
            ax.set_title('Generalization Gap')
            ax.grid(True, alpha=0.3)
            
            # Mark phase boundaries
            for boundary in phase_boundaries[1:-1]:
                ax.axvline(boundary, color='red', linestyle='--', alpha=0.5, linewidth=1)
        
        plt.tight_layout()
        plt.savefig(self.analysis_dir / 'learning_curves.png', dpi=300, bbox_inches='tight')
        plt.close()
        
        logger.info(f"Saved: {self.analysis_dir / 'learning_curves.png'}")
    
    def plot_predictions(self, predictions: Dict):
        """Plot prediction scatter plots."""
        logger.info("Plotting prediction scatter plots...")
        
        fig, axes = plt.subplots(1, 3, figsize=(18, 5))
        fig.suptitle('KEC-PINN Test Set Predictions', fontsize=16, fontweight='bold')
        
        targets = ['fu', 'vd', 'cl']
        target_names = ['fu (Fraction Unbound)', 'Vd (Volume Distribution)', 'CL (Clearance)']
        
        for idx, (target, name) in enumerate(zip(targets, target_names)):
            ax = axes[idx]
            
            # Get observed samples
            mask = predictions[target]['mask']
            y_true = predictions[target]['true'][mask]
            y_pred = predictions[target]['pred'][mask]
            
            # Scatter plot
            ax.scatter(y_true, y_pred, alpha=0.5, s=30, edgecolors='black', linewidth=0.5)
            
            # Perfect prediction line
            min_val = min(y_true.min(), y_pred.min())
            max_val = max(y_true.max(), y_pred.max())
            ax.plot([min_val, max_val], [min_val, max_val], 
                   'r--', linewidth=2, label='Perfect Prediction')
            
            # R² score
            from sklearn.metrics import r2_score
            r2 = r2_score(y_true, y_pred)
            
            ax.set_xlabel('True Value')
            ax.set_ylabel('Predicted Value')
            ax.set_title(f'{name}\nR² = {r2:.4f}, N = {mask.sum()}')
            ax.legend()
            ax.grid(True, alpha=0.3)
            
            # Add diagonal shading for error zones
            ax.fill_between([min_val, max_val], 
                           [min_val - 0.1*(max_val-min_val), max_val - 0.1*(max_val-min_val)],
                           [min_val + 0.1*(max_val-min_val), max_val + 0.1*(max_val-min_val)],
                           alpha=0.1, color='green', label='±10% zone')
        
        plt.tight_layout()
        plt.savefig(self.analysis_dir / 'prediction_scatter.png', dpi=300, bbox_inches='tight')
        plt.close()
        
        logger.info(f"Saved: {self.analysis_dir / 'prediction_scatter.png'}")
    
    def plot_error_distribution(self, predictions: Dict):
        """Plot error distribution analysis."""
        logger.info("Plotting error distributions...")
        
        fig, axes = plt.subplots(2, 3, figsize=(18, 10))
        fig.suptitle('KEC-PINN Error Analysis', fontsize=16, fontweight='bold')
        
        targets = ['fu', 'vd', 'cl']
        target_names = ['fu', 'Vd', 'CL']
        
        for idx, (target, name) in enumerate(zip(targets, target_names)):
            # Get observed samples
            mask = predictions[target]['mask']
            y_true = predictions[target]['true'][mask]
            y_pred = predictions[target]['pred'][mask]
            errors = y_pred - y_true
            rel_errors = errors / (y_true + 1e-8)  # Avoid division by zero
            
            # Row 1: Absolute errors
            ax = axes[0, idx]
            ax.hist(errors, bins=50, edgecolor='black', alpha=0.7)
            ax.axvline(0, color='red', linestyle='--', linewidth=2)
            ax.axvline(errors.mean(), color='blue', linestyle='--', linewidth=2, 
                      label=f'Mean = {errors.mean():.3f}')
            ax.set_xlabel('Prediction Error')
            ax.set_ylabel('Count')
            ax.set_title(f'{name}: Absolute Error Distribution\nStd = {errors.std():.3f}')
            ax.legend()
            ax.grid(True, alpha=0.3, axis='y')
            
            # Row 2: Relative errors
            ax = axes[1, idx]
            # Clip extreme values for visualization
            rel_errors_clipped = np.clip(rel_errors, -2, 2)
            ax.hist(rel_errors_clipped, bins=50, edgecolor='black', alpha=0.7)
            ax.axvline(0, color='red', linestyle='--', linewidth=2)
            ax.set_xlabel('Relative Error (pred-true)/true')
            ax.set_ylabel('Count')
            ax.set_title(f'{name}: Relative Error Distribution')
            ax.grid(True, alpha=0.3, axis='y')
        
        plt.tight_layout()
        plt.savefig(self.analysis_dir / 'error_distribution.png', dpi=300, bbox_inches='tight')
        plt.close()
        
        logger.info(f"Saved: {self.analysis_dir / 'error_distribution.png'}")
    
    def plot_uncertainty_calibration(self, predictions: Dict):
        """Plot uncertainty calibration (reliability diagrams)."""
        logger.info("Plotting uncertainty calibration...")
        
        fig, axes = plt.subplots(1, 3, figsize=(18, 5))
        fig.suptitle('KEC-PINN Uncertainty Calibration', fontsize=16, fontweight='bold')
        
        targets = ['fu', 'vd', 'cl']
        target_names = ['fu', 'Vd', 'CL']
        
        for idx, (target, name) in enumerate(zip(targets, target_names)):
            ax = axes[idx]
            
            # Get observed samples
            mask = predictions[target]['mask']
            y_true = predictions[target]['true'][mask]
            y_pred = predictions[target]['pred'][mask]
            epistemic = predictions[target]['epistemic'][mask]
            aleatoric = predictions[target]['aleatoric'][mask]
            total_unc = np.sqrt(epistemic**2 + aleatoric**2)
            
            # Absolute errors
            errors = np.abs(y_pred - y_true)
            
            # Bin by uncertainty
            n_bins = 10
            bin_edges = np.linspace(total_unc.min(), total_unc.max(), n_bins + 1)
            
            expected_errors = []
            observed_errors = []
            bin_centers = []
            
            for i in range(n_bins):
                in_bin = (total_unc >= bin_edges[i]) & (total_unc < bin_edges[i + 1])
                if in_bin.sum() > 0:
                    expected_errors.append(total_unc[in_bin].mean())
                    observed_errors.append(errors[in_bin].mean())
                    bin_centers.append((bin_edges[i] + bin_edges[i + 1]) / 2)
            
            # Plot reliability diagram
            ax.scatter(expected_errors, observed_errors, s=100, alpha=0.7, 
                      edgecolors='black', linewidth=1.5)
            
            # Perfect calibration line
            max_val = max(max(expected_errors), max(observed_errors))
            ax.plot([0, max_val], [0, max_val], 'r--', linewidth=2, 
                   label='Perfect Calibration')
            
            ax.set_xlabel('Expected Error (Uncertainty)')
            ax.set_ylabel('Observed Error')
            ax.set_title(f'{name} Calibration')
            ax.legend()
            ax.grid(True, alpha=0.3)
        
        plt.tight_layout()
        plt.savefig(self.analysis_dir / 'uncertainty_calibration.png', dpi=300, bbox_inches='tight')
        plt.close()
        
        logger.info(f"Saved: {self.analysis_dir / 'uncertainty_calibration.png'}")
    
    def generate_summary_report(self, history: Dict, predictions: Dict):
        """Generate comprehensive summary report."""
        logger.info("Generating summary report...")
        
        report = []
        report.append("="*80)
        report.append("KEC-PINN DEEP ANALYSIS REPORT")
        report.append("="*80)
        report.append("")
        
        # Training summary
        report.append("## TRAINING SUMMARY")
        report.append("")
        
        for phase in ['phase1', 'phase2', 'phase3']:
            if phase in history:
                h = history[phase]
                report.append(f"### {phase.upper()}")
                report.append(f"  Epochs: {len(h['train_loss'])}")
                report.append(f"  Initial Train Loss: {h['train_loss'][0]:.4f}")
                report.append(f"  Final Train Loss: {h['train_loss'][-1]:.4f}")
                report.append(f"  Best Val Loss: {min(h['val_loss']):.4f}")
                report.append(f"  Final Val Loss: {h['val_loss'][-1]:.4f}")
                
                improvement = (h['train_loss'][0] - h['train_loss'][-1]) / h['train_loss'][0] * 100
                report.append(f"  Improvement: {improvement:.1f}%")
                report.append("")
        
        # Test set performance
        report.append("## TEST SET PERFORMANCE")
        report.append("")
        
        from sklearn.metrics import r2_score, mean_squared_error, mean_absolute_error
        
        for target in ['fu', 'vd', 'cl']:
            mask = predictions[target]['mask']
            y_true = predictions[target]['true'][mask]
            y_pred = predictions[target]['pred'][mask]
            
            r2 = r2_score(y_true, y_pred)
            rmse = np.sqrt(mean_squared_error(y_true, y_pred))
            mae = mean_absolute_error(y_true, y_pred)
            
            report.append(f"### {target.upper()}")
            report.append(f"  N samples: {mask.sum()}")
            report.append(f"  R²: {r2:.4f}")
            report.append(f"  RMSE: {rmse:.4f}")
            report.append(f"  MAE: {mae:.4f}")
            report.append(f"  Mean True: {y_true.mean():.4f} ± {y_true.std():.4f}")
            report.append(f"  Mean Pred: {y_pred.mean():.4f} ± {y_pred.std():.4f}")
            report.append("")
        
        # Save report
        report_text = "\n".join(report)
        with open(self.analysis_dir / 'analysis_summary.txt', 'w') as f:
            f.write(report_text)
        
        logger.info(f"Saved: {self.analysis_dir / 'analysis_summary.txt'}")
        print("\n" + report_text)
    
    def run_full_analysis(self):
        """Run complete analysis pipeline."""
        logger.info("="*80)
        logger.info("Starting comprehensive KEC-PINN analysis...")
        logger.info("="*80)
        
        # Load data
        history = self.load_training_history()
        predictions = self.load_predictions()
        
        if not predictions:
            logger.error("Cannot proceed without predictions")
            return
        
        # Generate plots
        self.plot_learning_curves(history)
        self.plot_predictions(predictions)
        self.plot_error_distribution(predictions)
        self.plot_uncertainty_calibration(predictions)
        
        # Generate summary
        self.generate_summary_report(history, predictions)
        
        logger.info("="*80)
        logger.info("Analysis complete!")
        logger.info(f"All results saved to: {self.analysis_dir}")
        logger.info("="*80)


def main():
    """Main entry point."""
    analyzer = KEC_PINN_Analyzer(results_dir="results")
    analyzer.run_full_analysis()


if __name__ == "__main__":
    main()

