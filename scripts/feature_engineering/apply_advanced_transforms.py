#!/usr/bin/env python3
"""
FASE I.2: Apply Advanced Target Transformations
- Logit for fu (with safe clipping)
- Box-Cox for vd
- Yeo-Johnson for clearance
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

import numpy as np
import pandas as pd
import pickle
import logging
from scipy import stats
from scipy.special import logit, expit
import joblib

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def safe_logit_transform(y, epsilon=1e-6):
    """Safe logit transform with clipping"""
    y_clipped = np.clip(y, epsilon, 1 - epsilon)
    return logit(y_clipped)


def apply_box_cox(y):
    """Apply Box-Cox transformation"""
    # Box-Cox requires y > 0
    y_positive = y[y > 0]
    
    if len(y_positive) < len(y) * 0.5:
        logger.warning(f"Too many non-positive values ({len(y) - len(y_positive)}), using log1p instead")
        return np.log1p(y), None
    
    try:
        y_transformed, lambda_param = stats.boxcox(y_positive)
        
        # Apply to all data
        if lambda_param == 0:
            y_all = np.log(y)
        else:
            y_all = (y ** lambda_param - 1) / lambda_param
        
        return y_all, lambda_param
    
    except Exception as e:
        logger.warning(f"Box-Cox failed: {e}, using log1p")
        return np.log1p(y), None


def apply_yeo_johnson(y):
    """Apply Yeo-Johnson transformation (handles negative values)"""
    try:
        pt = stats.yeojohnson
        y_transformed, lambda_param = pt(y)
        return y_transformed, lambda_param
    except Exception as e:
        logger.warning(f"Yeo-Johnson failed: {e}, using log1p")
        return np.log1p(y + 1), None  # Shift to ensure positive


def main():
    logger.info("=" * 60)
    logger.info("FASE I.2: ADVANCED TARGET TRANSFORMATIONS")
    logger.info("=" * 60)
    
    # Load dataset
    logger.info("\n📥 Loading dataset...")
    with open('data/processed/kec_dataset_split.pkl', 'rb') as f:
        data_splits = pickle.load(f)
    
    # Collect all targets
    all_fu = []
    all_vd = []
    all_cl = []
    
    for split in ['train', 'val', 'test']:
        df = data_splits[split]['dataframe']
        all_fu.extend(df['fu'].dropna().values)
        all_vd.extend(df['vd'].dropna().values)
        all_cl.extend(df['clearance'].dropna().values)
    
    all_fu = np.array(all_fu)
    all_vd = np.array(all_vd)
    all_cl = np.array(all_cl)
    
    logger.info(f"  fu: {len(all_fu)} samples")
    logger.info(f"  vd: {len(all_vd)} samples")
    logger.info(f"  clearance: {len(all_cl)} samples")
    
    # Apply transformations
    transformers = {}
    
    # 1. fu: Logit (0-1 bounded)
    logger.info("\n🔄 Transforming fu (Logit)...")
    logger.info(f"  Original range: [{all_fu.min():.4f}, {all_fu.max():.4f}]")
    
    fu_transformed = safe_logit_transform(all_fu, epsilon=1e-6)
    
    logger.info(f"  Transformed range: [{fu_transformed.min():.4f}, {fu_transformed.max():.4f}]")
    
    transformers['fu'] = {
        'type': 'logit',
        'epsilon': 1e-6
    }
    
    # 2. vd: Box-Cox (positive values)
    logger.info("\n🔄 Transforming vd (Box-Cox)...")
    logger.info(f"  Original range: [{all_vd.min():.4f}, {all_vd.max():.4f}]")
    
    vd_transformed, vd_lambda = apply_box_cox(all_vd)
    
    logger.info(f"  Transformed range: [{vd_transformed.min():.4f}, {vd_transformed.max():.4f}]")
    logger.info(f"  Lambda: {vd_lambda if vd_lambda is not None else 'N/A (log1p)'}")
    
    transformers['vd'] = {
        'type': 'box_cox' if vd_lambda is not None else 'log1p',
        'lambda': vd_lambda
    }
    
    # 3. clearance: Yeo-Johnson (handles negative)
    logger.info("\n🔄 Transforming clearance (Yeo-Johnson)...")
    logger.info(f"  Original range: [{all_cl.min():.4f}, {all_cl.max():.4f}]")
    
    cl_transformed, cl_lambda = apply_yeo_johnson(all_cl)
    
    logger.info(f"  Transformed range: [{cl_transformed.min():.4f}, {cl_transformed.max():.4f}]")
    logger.info(f"  Lambda: {cl_lambda if cl_lambda is not None else 'N/A (log1p)'}")
    
    transformers['clearance'] = {
        'type': 'yeo_johnson' if cl_lambda is not None else 'log1p',
        'lambda': cl_lambda
    }
    
    # Save transformers
    logger.info("\n💾 Saving transformers...")
    output_path = 'data/processed/target_transformers_advanced.pkl'
    joblib.dump(transformers, output_path)
    
    logger.info(f"✅ Saved: {output_path}")
    
    # Summary
    logger.info("\n" + "=" * 60)
    logger.info("FASE I.2 COMPLETE!")
    logger.info("=" * 60)
    logger.info("Transformations:")
    logger.info("  fu: Logit (safe, ε=1e-6)")
    logger.info(f"  vd: Box-Cox (λ={vd_lambda})")
    logger.info(f"  clearance: Yeo-Johnson (λ={cl_lambda})")
    logger.info("\nReady for Phase I.3 (HPO with rich features)")


if __name__ == '__main__':
    main()

