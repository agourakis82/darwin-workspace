#!/usr/bin/env python3
"""
Análise Completa das Curvas de Treinamento PINN

Analisa os resultados dos experimentos de debug e gera visualizações detalhadas.

Author: Dr. Demetrios Chiuratto Agourakis
Date: October 2025
"""

import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import json
from pathlib import Path
import logging

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

sns.set_style("whitegrid")


def load_experiment_history(exp_dir: Path):
    """Load training history from experiment."""
    history_file = exp_dir / "training_history.json"
    if not history_file.exists():
        return None
    
    with open(history_file, 'r') as f:
        return json.load(f)


def plot_experiments_comparison(output_dir: Path):
    """Create comprehensive comparison of all experiments."""
    logger.info("\n" + "="*80)
    logger.info("📈 ANÁLISE COMPLETA DAS CURVAS DE TREINAMENTO")
    logger.info("="*80)
    
    debug_dir = Path("results/pinn_debug_vd")
    
    experiments = {
        'Test 1: No Physics': debug_dir / "test1_no_physics",
        'Test 2: Small Physics (0.01)': debug_dir / "test2_small_physics",
        'Test 3: Normalized Targets': debug_dir / "test3_normalized"
    }
    
    # Load all histories
    histories = {}
    for name, exp_dir in experiments.items():
        history = load_experiment_history(exp_dir)
        if history:
            histories[name] = history
            logger.info(f"✅ Loaded: {name} ({len(history['train_loss'])} epochs)")
        else:
            logger.warning(f"❌ Not found: {name}")
    
    if not histories:
        logger.error("Nenhum histórico encontrado!")
        return
    
    # Create comprehensive figure
    fig = plt.figure(figsize=(20, 12))
    gs = fig.add_gridspec(3, 3, hspace=0.3, wspace=0.3)
    
    # Colors for each experiment
    colors = {
        'Test 1: No Physics': 'blue',
        'Test 2: Small Physics (0.01)': 'green',
        'Test 3: Normalized Targets': 'red'
    }
    
    # 1. Training Loss Comparison (Top Left)
    ax1 = fig.add_subplot(gs[0, 0])
    for name, history in histories.items():
        epochs = list(range(1, len(history['train_loss']) + 1))
        train_losses = history['train_loss']
        ax1.plot(epochs, train_losses, '-', color=colors[name], 
                label=name, linewidth=2, alpha=0.8)
    
    ax1.set_xlabel('Epoch', fontsize=12)
    ax1.set_ylabel('Training Loss', fontsize=12)
    ax1.set_title('Training Loss - Comparação', fontsize=14, fontweight='bold')
    ax1.legend(loc='best', fontsize=9)
    ax1.grid(True, alpha=0.3)
    ax1.set_yscale('log')
    
    # 2. Validation Loss Comparison (Top Middle)
    ax2 = fig.add_subplot(gs[0, 1])
    for name, history in histories.items():
        epochs = list(range(1, len(history['val_loss']) + 1))
        val_losses = history['val_loss']
        ax2.plot(epochs, val_losses, '--', color=colors[name],
                label=name, linewidth=2, alpha=0.8)
    
    ax2.set_xlabel('Epoch', fontsize=12)
    ax2.set_ylabel('Validation Loss', fontsize=12)
    ax2.set_title('Validation Loss - Comparação', fontsize=14, fontweight='bold')
    ax2.legend(loc='best', fontsize=9)
    ax2.grid(True, alpha=0.3)
    ax2.set_yscale('log')
    
    # 3. Train vs Val (Top Right)
    ax3 = fig.add_subplot(gs[0, 2])
    for name, history in histories.items():
        epochs = list(range(1, len(history['train_loss']) + 1))
        train_losses = history['train_loss']
        val_losses = history['val_loss']
        
        # Plot train
        ax3.plot(epochs, train_losses, '-', color=colors[name], 
                linewidth=2, alpha=0.6, label=f'{name.split(":")[0]} (train)')
        # Plot val
        ax3.plot(epochs, val_losses, '--', color=colors[name],
                linewidth=2, alpha=0.8, label=f'{name.split(":")[0]} (val)')
    
    ax3.set_xlabel('Epoch', fontsize=12)
    ax3.set_ylabel('Loss', fontsize=12)
    ax3.set_title('Train vs Val Loss', fontsize=14, fontweight='bold')
    ax3.legend(loc='best', fontsize=8)
    ax3.grid(True, alpha=0.3)
    ax3.set_yscale('log')
    
    # 4. Learning Rate Effect (Middle Left)
    ax4 = fig.add_subplot(gs[1, 0])
    for name, history in histories.items():
        epochs = list(range(1, len(history['train_loss']) + 1))
        train_losses = history['train_loss']
        
        # Calculate loss decrease rate
        if len(train_losses) > 1:
            loss_decrease = []
            for i in range(1, len(train_losses)):
                decrease = (train_losses[i-1] - train_losses[i]) / train_losses[i-1]
                loss_decrease.append(decrease)
            
            ax4.plot(epochs[1:], loss_decrease, '-', color=colors[name],
                    label=name, linewidth=2, alpha=0.8)
    
    ax4.set_xlabel('Epoch', fontsize=12)
    ax4.set_ylabel('Loss Decrease Rate', fontsize=12)
    ax4.set_title('Taxa de Diminuição da Loss', fontsize=14, fontweight='bold')
    ax4.legend(loc='best', fontsize=9)
    ax4.grid(True, alpha=0.3)
    ax4.axhline(y=0, color='black', linestyle='--', alpha=0.3)
    
    # 5. Convergence Speed (Middle Middle)
    ax5 = fig.add_subplot(gs[1, 1])
    
    conv_data = []
    labels = []
    
    for name, history in histories.items():
        val_losses = history['val_loss']
        best_val = min(val_losses)
        best_epoch = val_losses.index(best_val) + 1
        
        conv_data.append([best_epoch, best_val, len(val_losses)])
        labels.append(name.split(':')[0])
    
    conv_data = np.array(conv_data)
    x = np.arange(len(labels))
    width = 0.25
    
    ax5.bar(x - width, conv_data[:, 0], width, label='Best Epoch', color='skyblue')
    ax5.bar(x, conv_data[:, 2], width, label='Total Epochs', color='lightcoral')
    
    ax5.set_ylabel('Epochs', fontsize=12)
    ax5.set_title('Velocidade de Convergência', fontsize=14, fontweight='bold')
    ax5.set_xticks(x)
    ax5.set_xticklabels(labels, rotation=15, ha='right')
    ax5.legend(fontsize=10)
    ax5.grid(True, alpha=0.3, axis='y')
    
    # Add values on bars
    for i, (best, total) in enumerate(zip(conv_data[:, 0], conv_data[:, 2])):
        ax5.text(i - width, best + 0.5, f'{int(best)}', ha='center', va='bottom', fontweight='bold')
        ax5.text(i, total + 0.5, f'{int(total)}', ha='center', va='bottom', fontweight='bold')
    
    # 6. Final Performance Comparison (Middle Right)
    ax6 = fig.add_subplot(gs[1, 2])
    
    final_train = []
    final_val = []
    
    for name, history in histories.items():
        final_train.append(history['train_loss'][-1])
        final_val.append(history['val_loss'][-1])
    
    x = np.arange(len(labels))
    width = 0.35
    
    bars1 = ax6.bar(x - width/2, final_train, width, label='Train Loss', color='lightblue')
    bars2 = ax6.bar(x + width/2, final_val, width, label='Val Loss', color='lightgreen')
    
    ax6.set_ylabel('Final Loss', fontsize=12)
    ax6.set_title('Performance Final', fontsize=14, fontweight='bold')
    ax6.set_xticks(x)
    ax6.set_xticklabels(labels, rotation=15, ha='right')
    ax6.legend(fontsize=10)
    ax6.grid(True, alpha=0.3, axis='y')
    
    # Add value labels
    for bar in bars1:
        height = bar.get_height()
        ax6.text(bar.get_x() + bar.get_width()/2., height,
                f'{height:.3f}', ha='center', va='bottom', fontsize=9)
    for bar in bars2:
        height = bar.get_height()
        ax6.text(bar.get_x() + bar.get_width()/2., height,
                f'{height:.3f}', ha='center', va='bottom', fontsize=9, fontweight='bold')
    
    # 7. Overfitting Analysis (Bottom Left)
    ax7 = fig.add_subplot(gs[2, 0])
    
    for name, history in histories.items():
        epochs = list(range(1, len(history['train_loss']) + 1))
        train_losses = history['train_loss']
        val_losses = history['val_loss']
        
        # Calculate overfitting gap
        gap = [v - t for t, v in zip(train_losses, val_losses)]
        ax7.plot(epochs, gap, '-', color=colors[name], label=name, linewidth=2, alpha=0.8)
    
    ax7.set_xlabel('Epoch', fontsize=12)
    ax7.set_ylabel('Val Loss - Train Loss', fontsize=12)
    ax7.set_title('Análise de Overfitting', fontsize=14, fontweight='bold')
    ax7.legend(loc='best', fontsize=9)
    ax7.grid(True, alpha=0.3)
    ax7.axhline(y=0, color='black', linestyle='--', alpha=0.5, linewidth=2)
    
    # Add interpretation zone
    ax7.axhspan(-0.1, 0.1, alpha=0.1, color='green', label='Balanced')
    ax7.text(0.5, 0.95, 'Gap > 0: Overfitting\nGap < 0: Underfitting', 
            transform=ax7.transAxes, ha='center', va='top',
            bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5))
    
    # 8. Summary Statistics Table (Bottom Middle)
    ax8 = fig.add_subplot(gs[2, 1])
    ax8.axis('off')
    
    summary_text = "📊 RESUMO ESTATÍSTICO\n\n"
    summary_text += f"{'Experimento':<25} {'Epochs':>8} {'Best Val':>10} {'Final Val':>10}\n"
    summary_text += "-" * 58 + "\n"
    
    best_experiment = None
    best_val = float('inf')
    
    for name, history in histories.items():
        short_name = name.split(':')[0]
        n_epochs = len(history['val_loss'])
        val_losses = history['val_loss']
        best_val_loss = min(val_losses)
        final_val_loss = val_losses[-1]
        
        summary_text += f"{short_name:<25} {n_epochs:>8} {best_val_loss:>10.4f} {final_val_loss:>10.4f}\n"
        
        if best_val_loss < best_val:
            best_val = best_val_loss
            best_experiment = short_name
    
    summary_text += "\n" + "="*58 + "\n"
    summary_text += f"🏆 MELHOR: {best_experiment}\n"
    summary_text += f"   Val Loss = {best_val:.4f}"
    
    ax8.text(0.05, 0.95, summary_text, transform=ax8.transAxes,
            fontfamily='monospace', fontsize=10, va='top',
            bbox=dict(boxstyle='round', facecolor='lightblue', alpha=0.3))
    
    # 9. Recommendations (Bottom Right)
    ax9 = fig.add_subplot(gs[2, 2])
    ax9.axis('off')
    
    rec_text = "💡 RECOMENDAÇÕES\n\n"
    
    # Analyze each experiment
    if best_experiment == "Test 1":
        rec_text += "✅ Test 1 (No Physics) venceu!\n\n"
        rec_text += "Para Vd:\n"
        rec_text += "  • Remover physics loss\n"
        rec_text += "  • beta = 0.0\n"
        rec_text += "  • gamma = 0.0\n\n"
    elif best_experiment == "Test 2":
        rec_text += "✅ Test 2 (Small Physics) venceu!\n\n"
        rec_text += "Para Vd:\n"
        rec_text += "  • Physics loss pequeno\n"
        rec_text += "  • beta = 0.01\n"
        rec_text += "  • gamma = 0.01\n\n"
    else:
        rec_text += "✅ Test 3 (Normalized) venceu!\n\n"
        rec_text += "Para Vd:\n"
        rec_text += "  • Normalizar targets\n"
        rec_text += "  • Z-score antes treino\n\n"
    
    rec_text += "Para clearance:\n"
    rec_text += "  • Aplicar mesma config\n"
    rec_text += "  • Monitorar overfitting\n\n"
    
    rec_text += "Para fu:\n"
    rec_text += "  • Manter config original\n"
    rec_text += "  • Já funcionou bem!\n"
    
    ax9.text(0.05, 0.95, rec_text, transform=ax9.transAxes,
            fontfamily='monospace', fontsize=10, va='top',
            bbox=dict(boxstyle='round', facecolor='lightgreen', alpha=0.3))
    
    # Add main title
    fig.suptitle('ANÁLISE COMPLETA DAS CURVAS DE TREINAMENTO PINN - Vd Debug',
                fontsize=16, fontweight='bold', y=0.98)
    
    plt.savefig(output_dir / "complete_training_curves_analysis.png", 
               dpi=150, bbox_inches='tight')
    logger.info(f"\n✅ Gráfico completo salvo: {output_dir / 'complete_training_curves_analysis.png'}")
    plt.close()
    
    # Log detailed statistics
    logger.info("\n" + "="*80)
    logger.info("📊 ESTATÍSTICAS DETALHADAS")
    logger.info("="*80)
    
    for name, history in histories.items():
        logger.info(f"\n{name}:")
        train_losses = history['train_loss']
        val_losses = history['val_loss']
        
        logger.info(f"  Epochs: {len(train_losses)}")
        logger.info(f"  Train Loss: {train_losses[0]:.4f} → {train_losses[-1]:.4f}")
        logger.info(f"  Val Loss: {val_losses[0]:.4f} → {val_losses[-1]:.4f}")
        logger.info(f"  Best Val Loss: {min(val_losses):.4f} (epoch {val_losses.index(min(val_losses)) + 1})")
        logger.info(f"  Final Gap (Val-Train): {val_losses[-1] - train_losses[-1]:.4f}")
        
        # Convergence speed
        if len(train_losses) > 1:
            loss_decrease = (train_losses[0] - train_losses[-1]) / train_losses[0]
            logger.info(f"  Loss Decrease: {100*loss_decrease:.1f}%")


def main():
    logger.info("="*80)
    logger.info("📈 ANÁLISE COMPLETA DAS CURVAS DE TREINAMENTO")
    logger.info("="*80)
    
    output_dir = Path("analysis_results/complete_training_curves")
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # Generate comprehensive analysis
    plot_experiments_comparison(output_dir)
    
    logger.info("\n" + "="*80)
    logger.info("✅ ANÁLISE COMPLETA FINALIZADA")
    logger.info("="*80)
    logger.info(f"\nResultados em: {output_dir}")
    logger.info("\nGráfico gerado:")
    logger.info("  • complete_training_curves_analysis.png")


if __name__ == "__main__":
    main()

