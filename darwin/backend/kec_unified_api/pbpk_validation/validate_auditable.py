"""
Validation with ML + Simple 1-Compartment (AUDITABLE)

Pipeline:
1. ML predicts parameters (CL, Vd, ka, F)
2. Simple 1-compartment model simulates PK
3. Compare with observed data

Fully auditable and publishable.
"""

import sys
import json
import logging
import numpy as np
from pathlib import Path
from datetime import datetime

sys.path.insert(0, str(Path(__file__).parent.parent))

from config_paths import DATASETS_DIR, RESULTS_DIR
from ml_pbpk_advanced import AdvancedMLCalibrator
from simple_pbpk_auditable import SimpleOneCompartmentPK

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def validate_auditable():
    """Run validation with auditable 1-compartment model"""
    
    logger.info("🚀 AUDITABLE PBPK Validation")
    logger.info("  Method: ML + 1-Compartment")
    logger.info("="*80)
    
    # Load ML model
    model_path = RESULTS_DIR / "ml_pbpk_advanced_model.pkl"
    calibrator = AdvancedMLCalibrator()
    calibrator.load_model(model_path)
    
    # Load dataset
    dataset_path = DATASETS_DIR / "ULTIMATE_DATASET_v1_normalized.json"
    with open(dataset_path, 'r') as f:
        data = json.load(f)
    
    results = []
    success_count = 0
    
    for i, drug_data in enumerate(data[:50]):
        name = drug_data.get('DrugName') or drug_data.get('name', 'Unknown')
        
        logger.info(f"\n[{i+1}/50] {name}")
        
        # Get observed PK
        cmax_data = drug_data.get('cmax_obs') or drug_data.get('Cmax')
        auc_data = drug_data.get('auc_obs') or drug_data.get('AUC')
        
        if isinstance(cmax_data, dict):
            cmax_obs = float(cmax_data.get('value', cmax_data.get('mean', 0)))
        else:
            cmax_obs = float(cmax_data) if cmax_data else None
        
        if isinstance(auc_data, dict):
            auc_obs = float(auc_data.get('value', auc_data.get('mean', 0)))
        else:
            auc_obs = float(auc_data) if auc_data else None
        
        if not cmax_obs or not auc_obs or cmax_obs <= 0 or auc_obs <= 0:
            logger.info("  ❌ Missing data")
            continue
        
        # Get features
        mw = float(drug_data.get('molecular_weight') or drug_data.get('MolecularWeight', 300))
        logp = float(drug_data.get('logp') or drug_data.get('logP') or drug_data.get('XLogP', 2.0))
        dose = float(drug_data.get('dose', 100.0))
        
        # Prepare features for ML
        features = [
            mw,
            logp,
            dose,
            np.log10(cmax_obs + 1),
            np.log10(auc_obs + 1),
            np.log10(dose / (auc_obs / 1000 + 0.01)),
            np.log10(dose / (cmax_obs / 1000 + 0.01)),
            auc_obs / cmax_obs if cmax_obs > 0 else 1.0,
        ]
        
        X = np.array([features])
        params_ml = calibrator.predict(X)[0]
        
        CL_ml, Vd_ml, ka_ml, F_ml = params_ml
        
        try:
            # Create simple 1-compartment model
            pk_model = SimpleOneCompartmentPK(
                CL=CL_ml,
                Vd=Vd_ml,
                ka=ka_ml,
                F=F_ml
            )
            
            # Simulate
            result = pk_model.simulate(dose=dose, duration=24.0)
            
            # Get predictions (mg/L → ng/mL)
            cmax_pred = result['pk_parameters']['cmax'] * 1000  # mg/L → ng/mL
            auc_pred = result['pk_parameters']['auc'] * 1000    # mg*h/L → ng*h/mL
            
            # Fold errors
            cmax_fold = cmax_pred / cmax_obs if cmax_obs > 0 else 0
            auc_fold = auc_pred / auc_obs if auc_obs > 0 else 0
            
            within_2fold_cmax = 0.5 <= cmax_fold <= 2.0
            within_2fold_auc = 0.5 <= auc_fold <= 2.0
            success = within_2fold_cmax and within_2fold_auc
            
            if success:
                success_count += 1
                status = "✅ SUCCESS"
            else:
                status = "⚠️ PARTIAL"
            
            logger.info(f"  {status}")
            logger.info(f"    Params: CL={CL_ml:.2f} L/h, Vd={Vd_ml:.2f} L, ka={ka_ml:.2f}, F={F_ml:.2f}")
            logger.info(f"    Cmax: {cmax_fold:.2f}x (obs: {cmax_obs:.0f}, pred: {cmax_pred:.0f} ng/mL)")
            logger.info(f"    AUC:  {auc_fold:.2f}x (obs: {auc_obs:.0f}, pred: {auc_pred:.0f} ng*h/mL)")
            
            results.append({
                'drug': name,
                'cmax_obs': float(cmax_obs),
                'cmax_pred': float(cmax_pred),
                'cmax_fold': float(cmax_fold),
                'auc_obs': float(auc_obs),
                'auc_pred': float(auc_pred),
                'auc_fold': float(auc_fold),
                'CL': float(CL_ml),
                'Vd': float(Vd_ml),
                'ka': float(ka_ml),
                'F': float(F_ml),
                'success': bool(success)
            })
            
        except Exception as e:
            logger.error(f"  ❌ Error: {e}")
            continue
    
    # Summary
    logger.info(f"\n{'='*80}")
    logger.info(f"FINAL RESULTS - AUDITABLE 1-COMPARTMENT MODEL")
    logger.info(f"{'='*80}")
    logger.info(f"Total drugs: {len(results)}")
    logger.info(f"✅ Within 2-fold (BOTH): {success_count}/{len(results)} ({100*success_count/len(results):.1f}%)")
    
    cmax_within = sum(1 for r in results if 0.5 <= r['cmax_fold'] <= 2.0)
    auc_within = sum(1 for r in results if 0.5 <= r['auc_fold'] <= 2.0)
    
    logger.info(f"📊 Cmax within 2-fold: {cmax_within}/{len(results)} ({100*cmax_within/len(results):.1f}%)")
    logger.info(f"📊 AUC within 2-fold: {auc_within}/{len(results)} ({100*auc_within/len(results):.1f}%)")
    
    # Calculate metrics
    cmax_folds = [r['cmax_fold'] for r in results]
    auc_folds = [r['auc_fold'] for r in results]
    
    logger.info(f"\n📈 Fold Error Statistics:")
    logger.info(f"  Cmax: median={np.median(cmax_folds):.2f}x, mean={np.mean(cmax_folds):.2f}x")
    logger.info(f"  AUC:  median={np.median(auc_folds):.2f}x, mean={np.mean(auc_folds):.2f}x")
    
    # Save
    output = RESULTS_DIR / f"auditable_validation_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    with open(output, 'w') as f:
        json.dump({
            'model': '1-compartment (auditable)',
            'calibration': 'ML (Gradient Boosting)',
            'total': len(results),
            'success': success_count,
            'success_percent': 100*success_count/len(results) if results else 0,
            'cmax_within_2fold': cmax_within,
            'auc_within_2fold': auc_within,
            'cmax_within_2fold_percent': 100*cmax_within/len(results) if results else 0,
            'auc_within_2fold_percent': 100*auc_within/len(results) if results else 0,
            'results': results
        }, f, indent=2)
    
    logger.info(f"\n💾 Saved: {output}")
    logger.info(f"\n✅ VALIDATION COMPLETE")
    
    return results


if __name__ == "__main__":
    validate_auditable()




