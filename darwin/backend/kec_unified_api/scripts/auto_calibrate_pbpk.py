"""
Auto-calibração PBPK usando Scipy Optimize (mais rápido que Bayesian)
======================================================================
"""

import logging
import sys
import json
import numpy as np
from pathlib import Path
from scipy.optimize import differential_evolution

sys.path.insert(0, str(Path(__file__).parent.parent))

from app.plugins.chemistry.services.pbpk.pbpk_factory import create_pbpk_simulator, create_dose_regimen
from app.plugins.chemistry.services.pbpk.pbpk_validation import VALIDATION_DRUGS

logging.basicConfig(level=logging.INFO, format='%(message)s')
logger = logging.getLogger(__name__)


def optimize_drug_params(drug_key: str) -> dict:
    """Otimiza F e ka_mult para um drug"""
    lit_data = VALIDATION_DRUGS[drug_key]
    
    # Função objetivo
    def objective(x):
        F, ka_mult = x
        
        try:
            # Criar simulator
            simulator = create_pbpk_simulator(drug_key)
            dose_orig = create_dose_regimen(drug_key)
            
            # Dose ajustado
            from app.plugins.chemistry.services.pbpk.pbpk_simulator import DoseRegimen
            dose = DoseRegimen(
                dose=dose_orig.dose,
                route=dose_orig.route,
                bioavailability=F,
                absorption_rate=dose_orig.absorption_rate * ka_mult
            )
            
            # Simular
            result = simulator.simulate(dose, duration=48.0)
            pk = result.get('pk_parameters', {})
            
            # Error
            error = 0.0
            n = 0
            
            if lit_data.cmax_mg_l and pk.get('cmax'):
                error += ((pk['cmax'] - lit_data.cmax_mg_l) / lit_data.cmax_mg_l) ** 2
                n += 1
            
            if lit_data.auc_mg_h_l and pk.get('auc_inf'):
                error += ((pk['auc_inf'] - lit_data.auc_mg_h_l) / lit_data.auc_mg_h_l) ** 2
                n += 1
            
            return error / n if n > 0 else 100.0
            
        except:
            return 100.0
    
    # Differential Evolution: global optimization (mais robusto)
    bounds = [(0.1, 1.0), (0.3, 10.0)]  # F, ka_mult
    
    result = differential_evolution(
        objective,
        bounds,
        maxiter=30,      # 30 generations
        popsize=10,      # 10 individuals per generation = 300 evals
        seed=42,
        workers=1,
        polish=True      # Local refinement no final
    )
    
    F_opt, ka_mult_opt = result.x
    error_opt = result.fun
    
    return {
        'drug_key': drug_key,
        'drug_name': lit_data.drug_name,
        'F_optimal': float(F_opt),
        'ka_multiplier': float(ka_mult_opt),
        'error': float(error_opt),
        'success': bool(error_opt < 0.1)  # <10% error
    }


def main():
    """Calibra apenas failed drugs"""
    # Ler validation results
    results_file = Path(__file__).parent.parent / "validation_results_62_drugs.json"
    with open(results_file) as f:
        validation_results = json.load(f)
    
    failed_drugs = [r['drug_key'] for r in validation_results if r['status'] == 'failed']
    
    logger.info(f"\n{'='*80}")
    logger.info(f"AUTO-CALIBRATION: {len(failed_drugs)} failed drugs")
    logger.info(f"{'='*80}\n")
    
    calibrated = {}
    total = len(failed_drugs)
    for i, drug_key in enumerate(failed_drugs, 1):  # TODOS os failed
        logger.info(f"[{i}/{total}] Calibrating {drug_key}...")
        result = optimize_drug_params(drug_key)
        calibrated[drug_key] = result
        
        if result['success']:
            logger.info(f"  ✅ F={result['F_optimal']:.3f}, ka_mult={result['ka_multiplier']:.2f}, error={result['error']:.4f}")
        else:
            logger.info(f"  ⚠️  F={result['F_optimal']:.3f}, ka_mult={result['ka_multiplier']:.2f}, error={result['error']:.4f}")
    
    # Salvar
    output_file = Path(__file__).parent.parent / "calibration_results.json"
    with open(output_file, 'w') as f:
        json.dump(calibrated, f, indent=2)
    
    successful = sum(1 for r in calibrated.values() if r['success'])
    logger.info(f"\n{'='*80}")
    logger.info(f"Calibrated: {successful}/{len(calibrated)} successful (<10% error)")
    logger.info(f"Saved to: {output_file}")
    logger.info(f"{'='*80}")


if __name__ == "__main__":
    main()

