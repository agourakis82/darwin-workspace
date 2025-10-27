#!/usr/bin/env python3
"""
Test Evidential model with LOWER lambda values.

Hypothesis: λ = 0.01 is too high, preventing proper mean learning.
Test: λ = [0.0001, 0.001, 0.005]
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

# Import from previous script
from train_evidential import train_evidential_model
import json
import numpy as np
from pathlib import Path
import logging

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def main():
    logger.info("="*60)
    logger.info("EVIDENTIAL MODEL - LOW LAMBDA GRID SEARCH")
    logger.info("="*60)
    logger.info("\nHypothesis: Lower λ will improve R² while keeping ECE reasonable")
    logger.info("Testing: λ = [0.0001, 0.001, 0.005]\n")
    
    # Test lower lambdas
    lambdas = [0.0001, 0.001, 0.005]
    
    results = []
    
    for lambda_val in lambdas:
        config = {
            'lambda': lambda_val,
            'lr': 5.64e-05,  # Trial 37 best
            'weight_decay': 1.46e-05,
            'n_epochs': 100,
            'patience': 10,
            'seed': 42
        }
        
        result = train_evidential_model(config)
        results.append(result)
        
        logger.info(f"\n{'='*60}")
        logger.info(f"Lambda = {lambda_val}: Val R² = {result['best_val_r2']:.4f}, ECE = {result['val_ece']:.4f}")
        logger.info(f"{'='*60}\n")
    
    # Save results
    output_dir = Path('results/evidential')
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # Find best config
    best_idx = max(range(len(results)), key=lambda i: results[i]['best_val_r2'] - 0.5 * results[i]['val_ece'])
    best_result = results[best_idx]
    
    logger.info("\n" + "="*60)
    logger.info("BEST LOW-LAMBDA CONFIGURATION")
    logger.info("="*60)
    logger.info(f"Lambda: {best_result['config']['lambda']}")
    logger.info(f"Val R²: {best_result['best_val_r2']:.4f}")
    logger.info(f"Test R²: {best_result['test_r2']:.4f}")
    logger.info(f"Val ECE: {best_result['val_ece']:.4f}")
    logger.info(f"Test ECE: {best_result['test_ece']:.4f}")
    
    # Compare with baseline
    logger.info("\n" + "="*60)
    logger.info("COMPARISON")
    logger.info("="*60)
    logger.info(f"Trial 37 (Target):     R² = 0.2400")
    logger.info(f"Baseline V2:           R² = 0.1900")
    logger.info(f"Evidential (λ=0.01):   R² = 0.1546")
    logger.info(f"Evidential (best now): R² = {best_result['best_val_r2']:.4f}")
    
    if best_result['best_val_r2'] > 0.19:
        logger.info("\n✅ SUCCESS! Better than Baseline V2!")
    elif best_result['best_val_r2'] > 0.1546:
        logger.info("\n⚠️ IMPROVEMENT! Better than previous Evidential!")
    else:
        logger.info("\n❌ Still struggling...")
    
    # Save
    summary = {
        'low_lambda_search': [
            {
                'lambda': r['config']['lambda'],
                'val_r2': float(r['best_val_r2']),
                'test_r2': float(r['test_r2']),
                'val_ece': float(r['val_ece']),
                'test_ece': float(r['test_ece'])
            }
            for r in results
        ],
        'best_low_lambda': {
            'lambda': best_result['config']['lambda'],
            'val_r2': float(best_result['best_val_r2']),
            'test_r2': float(best_result['test_r2']),
            'val_ece': float(best_result['val_ece']),
            'test_ece': float(best_result['test_ece'])
        }
    }
    
    with open(output_dir / 'low_lambda_results.json', 'w') as f:
        json.dump(summary, f, indent=2)
    
    logger.info(f"\n✅ Results saved to {output_dir}/low_lambda_results.json")


if __name__ == '__main__':
    main()

