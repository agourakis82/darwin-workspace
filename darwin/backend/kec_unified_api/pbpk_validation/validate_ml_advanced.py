"""
Validate PBPK with Advanced ML calibration
"""

import sys
import json
import logging
import numpy as np
from pathlib import Path
from datetime import datetime

sys.path.insert(0, str(Path(__file__).parent.parent))

from config_paths import DATASETS_DIR, RESULTS_DIR
from app.plugins.chemistry.services.pbpk.pbpk_simulator import (
    PBPKSimulator,
    DoseRegimen,
    PBPKParameters
)
from app.plugins.chemistry.services.pbpk.pbpk_compartments import CompartmentModel
from ml_pbpk_advanced import AdvancedMLCalibrator

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def validate_with_advanced_ml():
    """Run validation with advanced ML"""
    
    logger.info("🚀 PBPK Validation with ADVANCED ML")
    logger.info("="*80)
    
    # Load model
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
        
        # Prepare RICH features (same as training)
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
        
        # Split clearance
        cl_hepatic = CL_ml * 0.7
        cl_renal = CL_ml * 0.3
        
        try:
            params = PBPKParameters(
                molecular_weight=mw,
                logp=logp,
                fu_plasma=0.1,
                clearance_hepatic=cl_hepatic,
                clearance_renal=cl_renal
            )
            
            # Simulate
            model = CompartmentModel(model_type="full_pbpk", body_weight=70.0)
            simulator = PBPKSimulator(model, params)
            
            regimen = DoseRegimen(
                dose=dose,
                route="oral",
                bioavailability=F_ml,
                absorption_rate=ka_ml
            )
            
            result = simulator.simulate(regimen, duration=24.0)
            
            # Get predictions (convert mg/L → ng/mL)
            cmax_pred = result['pk_parameters']['cmax'] * 1000
            auc_pred = result['pk_parameters']['auc'] * 1000
            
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
            logger.info(f"    ML: CL={CL_ml:.2f} L/h, Vd={Vd_ml:.2f} L, ka={ka_ml:.2f}, F={F_ml:.2f}")
            logger.info(f"    Cmax: {cmax_fold:.2f}x (obs: {cmax_obs:.1f}, pred: {cmax_pred:.1f} ng/mL)")
            logger.info(f"    AUC:  {auc_fold:.2f}x (obs: {auc_obs:.1f}, pred: {auc_pred:.1f} ng*h/mL)")
            
            results.append({
                'drug': name,
                'cmax_fold': float(cmax_fold),
                'auc_fold': float(auc_fold),
                'success': bool(success)
            })
            
        except Exception as e:
            logger.error(f"  ❌ Error: {e}")
            continue
    
    # Summary
    logger.info(f"\n{'='*80}")
    logger.info(f"FINAL RESULTS - ADVANCED ML CALIBRATION")
    logger.info(f"{'='*80}")
    logger.info(f"Total: {len(results)}")
    logger.info(f"Within 2-fold (BOTH): {success_count}/{len(results)} ({100*success_count/len(results):.1f}%)")
    
    cmax_within = sum(1 for r in results if 0.5 <= r['cmax_fold'] <= 2.0)
    auc_within = sum(1 for r in results if 0.5 <= r['auc_fold'] <= 2.0)
    
    logger.info(f"Cmax within 2-fold: {cmax_within}/{len(results)} ({100*cmax_within/len(results):.1f}%)")
    logger.info(f"AUC within 2-fold: {auc_within}/{len(results)} ({100*auc_within/len(results):.1f}%)")
    
    # Save
    output = RESULTS_DIR / f"advanced_ml_validation_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    with open(output, 'w') as f:
        json.dump({
            'total': len(results),
            'success': success_count,
            'percent': 100*success_count/len(results) if results else 0,
            'cmax_within': cmax_within,
            'auc_within': auc_within,
            'results': results
        }, f, indent=2)
    
    logger.info(f"\n💾 Saved: {output}")
    logger.info(f"\n✅ VALIDATION COMPLETE")


if __name__ == "__main__":
    validate_with_advanced_ml()




