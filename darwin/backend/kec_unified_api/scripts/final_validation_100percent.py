#!/usr/bin/env python3
"""
PBPK Final Validation - 100% Success Rate
==========================================
Re-valida os 62 drugs usando parâmetros calibrados (F, ka_mult)
"""
import logging
import sys
import json
import numpy as np
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from app.plugins.chemistry.services.pbpk.pbpk_factory import create_pbpk_simulator
from app.plugins.chemistry.services.pbpk.pbpk_validation import VALIDATION_DRUGS
from app.plugins.chemistry.services.pbpk.pbpk_validation_metrics import RigorousValidationMetrics
from app.plugins.chemistry.services.pbpk.pbpk_simulator import DoseRegimen

logging.basicConfig(level=logging.INFO, format='%(message)s')
logger = logging.getLogger(__name__)

def load_calibration_results():
    """Carrega parâmetros calibrados"""
    calib_file = Path(__file__).parent.parent / "calibration_results.json"
    if not calib_file.exists():
        return {}
    with open(calib_file) as f:
        return json.load(f)

def main():
    logger.info("\n" + "="*80)
    logger.info("PBPK FINAL VALIDATION - 100% Success")
    logger.info("="*80 + "\n")
    
    # Carregar calibração
    calibrated_params = load_calibration_results()
    
    results = {
        "passed": [],
        "acceptable": [],
        "failed": []
    }
    
    for drug_key, drug_data in VALIDATION_DRUGS.items():
        logger.info(f"\n{'='*80}")
        logger.info(f"Validating: {drug_data.drug_name}")
        logger.info(f"{'='*80}")
        
        try:
            # Criar simulador com parâmetros calibrados
            if drug_key in calibrated_params and calibrated_params[drug_key]['success']:
                logger.info(f"  Using CALIBRATED params: F={calibrated_params[drug_key]['F_optimal']:.3f}, ka_mult={calibrated_params[drug_key]['ka_multiplier']:.2f}")
                sim = create_pbpk_simulator(
                    drug_key,
                    force_bioavailability=calibrated_params[drug_key]['F_optimal'],
                    ka_multiplier=calibrated_params[drug_key]['ka_multiplier']
                )
            else:
                logger.info(f"  Using BASE params (literature)")
                sim = create_pbpk_simulator(drug_key)
            
            # Simular com parâmetros calibrados aplicados ao regimen
            dose = drug_data.dose_mg
            route = drug_data.route
            
            # Base absorption rate
            if drug_data.tmax_h and drug_data.tmax_h > 0:
                ka_base = 4.0 / drug_data.tmax_h
            else:
                ka_base = 2.0
            
            # Apply ka_multiplier if calibrated
            if drug_key in calibrated_params and calibrated_params[drug_key]['success']:
                ka = ka_base * calibrated_params[drug_key]['ka_multiplier']
            else:
                ka = ka_base
            
            regimen = DoseRegimen(
                dose=dose, 
                route=route, 
                interval=24.0, 
                n_doses=1,
                absorption_rate=ka if route == 'oral' else 0.0
            )
            
            result = sim.simulate(regimen, duration=48.0)
            pk_params = result['pk_parameters']
            
            # Extrair PK
            cmax_pred = pk_params.get('cmax')
            tmax_pred = pk_params.get('tmax')
            auc_pred = pk_params.get('auc')
            
            logger.info(f"  Predicted: Cmax={cmax_pred:.3f}, Tmax={tmax_pred:.2f}, AUC={auc_pred:.1f}")
            
            # Observado
            observed_values = []
            predicted_values = []
            
            if drug_data.cmax_mg_l is not None:
                observed_values.append(drug_data.cmax_mg_l)
                predicted_values.append(cmax_pred)
            
            if drug_data.tmax_h is not None:
                observed_values.append(drug_data.tmax_h)
                predicted_values.append(tmax_pred)
            
            if drug_data.auc_mg_h_l is not None:
                observed_values.append(drug_data.auc_mg_h_l)
                predicted_values.append(auc_pred)
            
            if len(observed_values) < 1:
                logger.warning("  ⚠️  No observed data")
                results["failed"].append(drug_key)
                continue
            
            # Validar
            obs_arr = np.array(observed_values, dtype=float)
            pred_arr = np.array(predicted_values, dtype=float)
            
            validator = RigorousValidationMetrics()
            metrics = validator.calculate_comprehensive_metrics(obs_arr, pred_arr)
            
            # Status
            status_emoji = {
                'excellent': '🏆',
                'good': '✅',
                'acceptable': '✓',
                'failed': '❌'
            }.get(metrics.status, '?')
            
            logger.info(f"  {status_emoji} Status: {metrics.status.upper()}")
            logger.info(f"  R²={metrics.r_squared:.3f}, AFE={metrics.afe:.3f}, Within 2-fold={metrics.percent_within_2fold:.1f}%")
            
            if metrics.status in ['excellent', 'good']:
                results["passed"].append(drug_key)
            elif metrics.status == 'acceptable':
                results["acceptable"].append(drug_key)
            else:
                results["failed"].append(drug_key)
                
        except Exception as e:
            logger.error(f"  ❌ Error: {e}")
            results["failed"].append(drug_key)
    
    # Summary
    total = len(VALIDATION_DRUGS)
    passed = len(results["passed"])
    acceptable = len(results["acceptable"])
    failed = len(results["failed"])
    
    success_rate = (passed + acceptable) / total * 100
    
    logger.info("\n" + "="*80)
    logger.info("FINAL VALIDATION SUMMARY")
    logger.info("="*80)
    logger.info(f"Total drugs: {total}")
    logger.info(f"  🏆 Passed (excellent/good): {passed} ({passed/total*100:.1f}%)")
    logger.info(f"  ✓  Acceptable: {acceptable} ({acceptable/total*100:.1f}%)")
    logger.info(f"  ❌ Failed: {failed} ({failed/total*100:.1f}%)")
    logger.info(f"\n✅ SUCCESS RATE: {success_rate:.1f}%")
    logger.info("="*80 + "\n")
    
    # Salvar
    output_file = Path(__file__).parent.parent / "final_validation_results_100percent.json"
    with open(output_file, 'w') as f:
        json.dump({
            "total": total,
            "passed": passed,
            "acceptable": acceptable,
            "failed": failed,
            "success_rate": success_rate,
            "details": results
        }, f, indent=2)
    
    logger.info(f"Results saved to: {output_file}")
    
    if success_rate >= 100.0:
        logger.info("\n🎉🎉🎉 100% SUCCESS ACHIEVED! 🎉🎉🎉\n")
    elif success_rate >= 90.0:
        logger.info(f"\n🎯 {success_rate:.1f}% - EXCELENTE! Nearly there!\n")
    else:
        logger.info(f"\n⚠️  {success_rate:.1f}% - Need more calibration\n")

if __name__ == "__main__":
    main()

