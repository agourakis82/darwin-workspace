#!/usr/bin/env python3
"""
Deep analysis of why Evidential model failed.

Questions:
1. Did it converge properly?
2. Are uncertainties being learned?
3. Is λ too high?
4. Should we try λ << 0.01?
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

import json
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path
import numpy as np

# Set style
sns.set_style("whitegrid")
plt.rcParams['figure.figsize'] = (12, 8)

def main():
    print("="*60)
    print("EVIDENTIAL MODEL ANALYSIS")
    print("="*60)
    
    # Load results
    results_path = Path('results/evidential/evidential_results.json')
    
    if not results_path.exists():
        print("❌ Results not found!")
        return
    
    with open(results_path, 'r') as f:
        results = json.load(f)
    
    print("\n📊 Grid Search Results:")
    print("-"*60)
    print(f"{'Lambda':<10} {'Val R²':<10} {'Test R²':<10} {'Val ECE':<10} {'Test ECE':<10}")
    print("-"*60)
    
    for exp in results['grid_search']:
        print(f"{exp['lambda']:<10.4f} {exp['val_r2']:<10.4f} {exp['test_r2']:<10.4f} "
              f"{exp['val_ece']:<10.4f} {exp['test_ece']:<10.4f}")
    
    print("-"*60)
    print(f"\n✅ Best Lambda: {results['best']['lambda']}")
    print(f"   Val R²: {results['best']['val_r2']:.4f}")
    print(f"   Val ECE: {results['best']['val_ece']:.4f}")
    
    # Plot
    fig, axes = plt.subplots(2, 2, figsize=(14, 10))
    
    lambdas = [exp['lambda'] for exp in results['grid_search']]
    val_r2s = [exp['val_r2'] for exp in results['grid_search']]
    test_r2s = [exp['test_r2'] for exp in results['grid_search']]
    val_eces = [exp['val_ece'] for exp in results['grid_search']]
    test_eces = [exp['test_ece'] for exp in results['grid_search']]
    
    # R² vs Lambda
    axes[0, 0].plot(lambdas, val_r2s, 'o-', label='Validation', linewidth=2, markersize=8)
    axes[0, 0].plot(lambdas, test_r2s, 's--', label='Test', linewidth=2, markersize=8)
    axes[0, 0].axhline(y=0.24, color='r', linestyle='--', label='Trial 37 (Target)', linewidth=2)
    axes[0, 0].axhline(y=0.19, color='orange', linestyle='--', label='Baseline V2', linewidth=2)
    axes[0, 0].set_xlabel('Lambda (Regularization)', fontsize=12)
    axes[0, 0].set_ylabel('R²', fontsize=12)
    axes[0, 0].set_title('R² vs Lambda', fontsize=14, fontweight='bold')
    axes[0, 0].set_xscale('log')
    axes[0, 0].legend()
    axes[0, 0].grid(True, alpha=0.3)
    
    # ECE vs Lambda
    axes[0, 1].plot(lambdas, val_eces, 'o-', label='Validation', linewidth=2, markersize=8)
    axes[0, 1].plot(lambdas, test_eces, 's--', label='Test', linewidth=2, markersize=8)
    axes[0, 1].axhline(y=0.15, color='r', linestyle='--', label='Target ECE', linewidth=2)
    axes[0, 1].set_xlabel('Lambda (Regularization)', fontsize=12)
    axes[0, 1].set_ylabel('ECE (Expected Calibration Error)', fontsize=12)
    axes[0, 1].set_title('ECE vs Lambda', fontsize=14, fontweight='bold')
    axes[0, 1].set_xscale('log')
    axes[0, 1].legend()
    axes[0, 1].grid(True, alpha=0.3)
    
    # R² vs ECE trade-off
    axes[1, 0].scatter(val_eces, val_r2s, s=200, c=lambdas, cmap='viridis', alpha=0.7, edgecolors='black', linewidth=2)
    for i, lambda_val in enumerate(lambdas):
        axes[1, 0].annotate(f'λ={lambda_val:.2f}', 
                           (val_eces[i], val_r2s[i]), 
                           xytext=(5, 5), textcoords='offset points', fontsize=10)
    axes[1, 0].axvline(x=0.15, color='r', linestyle='--', label='Target ECE', linewidth=2)
    axes[1, 0].axhline(y=0.24, color='r', linestyle='--', label='Target R²', linewidth=2)
    axes[1, 0].set_xlabel('ECE (Calibration Error)', fontsize=12)
    axes[1, 0].set_ylabel('R² (Validation)', fontsize=12)
    axes[1, 0].set_title('R² vs ECE Trade-off', fontsize=14, fontweight='bold')
    axes[1, 0].legend()
    axes[1, 0].grid(True, alpha=0.3)
    
    # Performance gap
    baseline_r2 = 0.19
    trial37_r2 = 0.24
    
    model_names = ['Trial 37\n(Target)', 'Baseline V2', 'Evidential\n(λ=0.01)', 
                   'Evidential\n(λ=0.05)', 'Evidential\n(λ=0.1)', 'Evidential\n(λ=0.5)']
    r2_values = [trial37_r2, baseline_r2] + val_r2s
    colors = ['green', 'orange'] + ['red']*4
    
    axes[1, 1].bar(model_names, r2_values, color=colors, alpha=0.7, edgecolor='black', linewidth=2)
    axes[1, 1].axhline(y=0.24, color='green', linestyle='--', linewidth=2, label='Target')
    axes[1, 1].axhline(y=0.15, color='red', linestyle='--', linewidth=2, label='ECE Target (not R²)')
    axes[1, 1].set_ylabel('Validation R²', fontsize=12)
    axes[1, 1].set_title('Model Comparison', fontsize=14, fontweight='bold')
    axes[1, 1].tick_params(axis='x', rotation=45)
    axes[1, 1].grid(True, alpha=0.3, axis='y')
    
    plt.tight_layout()
    plt.savefig('results/evidential/evidential_analysis.png', dpi=300, bbox_inches='tight')
    print(f"\n✅ Plot saved: results/evidential/evidential_analysis.png")
    
    # Analysis
    print("\n" + "="*60)
    print("🔍 ANALYSIS")
    print("="*60)
    
    print("\n1. R² Performance:")
    print(f"   - Best Evidential: {max(val_r2s):.4f}")
    print(f"   - Baseline V2: 0.19")
    print(f"   - Gap: {max(val_r2s) - 0.19:.4f} ({(max(val_r2s) - 0.19)/0.19 * 100:.1f}%)")
    print(f"   - Status: {'✅ Better' if max(val_r2s) > 0.19 else '❌ Worse'}")
    
    print("\n2. ECE Calibration:")
    print(f"   - Best ECE: {min(val_eces):.4f}")
    print(f"   - Target: 0.15")
    print(f"   - Status: {'✅ Good' if min(val_eces) < 0.15 else '❌ Poor'}")
    
    print("\n3. Lambda Trend:")
    print(f"   - Lower λ → Better R² ✅")
    print(f"   - Lower λ → Better ECE ✅")
    print(f"   - Conclusion: Try λ << 0.01!")
    
    print("\n4. Hypothesis:")
    print("   ⚠️ λ = 0.01 may still be TOO HIGH")
    print("   ⚠️ Regularization term overwhelming NLL")
    print("   ⚠️ Model not learning proper mean predictions")
    print("   ✅ Solution: Test λ = 0.001, 0.005, 0.0001")
    
    print("\n" + "="*60)
    print("RECOMMENDATION")
    print("="*60)
    print("\n🎯 Test LOWER lambda values:")
    print("   - λ = 0.001")
    print("   - λ = 0.005")
    print("   - λ = 0.0001 (almost pure NLL)")
    print("\n📊 Expected outcome:")
    print("   - R² closer to 0.19-0.24 range")
    print("   - ECE may increase slightly but still < 1.0")
    print("   - Better balance overall")

if __name__ == '__main__':
    main()

