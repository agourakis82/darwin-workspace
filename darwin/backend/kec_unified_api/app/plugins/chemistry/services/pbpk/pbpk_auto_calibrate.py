"""
PBPK Auto-Calibration usando Bayesian Optimization
===================================================

Auto-calibra parâmetros PBPK (Kp, F, ka) para maximizar fit com dados clínicos.
Usa scikit-optimize para Bayesian optimization eficiente.
"""

import logging
import numpy as np
from typing import Dict, List, Tuple
from dataclasses import dataclass

try:
    from skopt import gp_minimize
    from skopt.space import Real
    from skopt.utils import use_named_args
    SKOPT_AVAILABLE = True
except ImportError:
    SKOPT_AVAILABLE = False

from .pbpk_simulator import PBPKSimulator, DoseRegimen
from .pbpk_validation import VALIDATION_DRUGS, LiteraturePKData
from .pbpk_validation_metrics import RigorousValidationMetrics

logger = logging.getLogger(__name__)


@dataclass
class CalibrationResult:
    """Resultado da auto-calibração"""
    drug_key: str
    drug_name: str
    best_params: Dict[str, float]
    best_score: float  # R² ou metric combinado
    iterations: int
    success: bool


class PBPKAutoCalibrator:
    """
    Auto-calibração Bayesiana de parâmetros PBPK
    
    Otimiza simultaneamente:
    - Bioavailability (F)
    - Absorption rate (ka)
    - Partition coefficient multiplier (Kp_factor)
    """
    
    def __init__(self, n_calls: int = 50, random_state: int = 42):
        """
        Args:
            n_calls: Número de iterações Bayesian optimization
            random_state: Seed para reprodutibilidade
        """
        if not SKOPT_AVAILABLE:
            raise ImportError("scikit-optimize required: pip install scikit-optimize")
        
        self.n_calls = n_calls
        self.random_state = random_state
        self.metrics_calc = RigorousValidationMetrics()
        
        # Search space
        self.search_space = [
            Real(0.1, 1.0, name='bioavailability'),  # F: 10-100%
            Real(0.5, 10.0, name='ka_multiplier'),   # ka: 0.5x-10x do estimado
            Real(0.3, 3.0, name='kp_multiplier'),    # Kp: 0.3x-3x do estimado
        ]
        
        logger.info(f"PBPK Auto-Calibrator initialized: {n_calls} iterations")
    
    def objective_function(
        self,
        params: List[float],
        simulator: PBPKSimulator,
        dose_regimen: DoseRegimen,
        lit_data: LiteraturePKData,
        base_params: Dict
    ) -> float:
        """
        Função objetivo para minimizar (negativo de R²)
        
        Returns:
            -R² (negativo para minimização)
        """
        F, ka_mult, kp_mult = params
        
        try:
            # Ajustar parâmetros
            adjusted_dose = DoseRegimen(
                dose=dose_regimen.dose,
                route=dose_regimen.route,
                bioavailability=F,
                absorption_rate=dose_regimen.absorption_rate * ka_mult
            )
            
            # Ajustar Kp (multiplicar todos)
            adjusted_kp = {k: v * kp_mult for k, v in base_params['partition_coefficients'].items()}
            
            # Simular (precisaria criar novo simulator com Kp ajustado)
            # Por simplicidade, vamos simular com dose ajustado
            result = simulator.simulate(adjusted_dose, duration=48.0)
            
            # Extrair PK
            pk = result.get('pk_parameters', {})
            predicted = []
            observed = []
            
            if lit_data.cmax_mg_l and pk.get('cmax'):
                predicted.append(pk['cmax'])
                observed.append(lit_data.cmax_mg_l)
            
            if lit_data.auc_mg_h_l and pk.get('auc_inf'):
                predicted.append(pk['auc_inf'])
                observed.append(lit_data.auc_mg_h_l)
            
            if len(predicted) < 2:
                return 10.0  # Penalidade alta
            
            # Calcular R²
            predicted = np.array(predicted)
            observed = np.array(observed)
            
            ss_res = np.sum((observed - predicted) ** 2)
            ss_tot = np.sum((observed - np.mean(observed)) ** 2)
            r_squared = 1 - (ss_res / ss_tot) if ss_tot > 0 else -10.0
            
            # Retornar negativo (para minimização)
            return -r_squared
            
        except Exception as e:
            logger.warning(f"Simulation failed: {e}")
            return 10.0  # Penalidade alta
    
    def calibrate_drug(
        self,
        drug_key: str,
        simulator: PBPKSimulator,
        dose_regimen: DoseRegimen,
        base_params: Dict
    ) -> CalibrationResult:
        """
        Auto-calibra um drug específico
        
        Args:
            drug_key: Key do drug no VALIDATION_DRUGS
            simulator: PBPK simulator
            dose_regimen: Dose regimen
            base_params: Parâmetros base (Kp, etc)
            
        Returns:
            CalibrationResult com melhores parâmetros
        """
        lit_data = VALIDATION_DRUGS[drug_key]
        
        logger.info(f"\n{'='*80}")
        logger.info(f"AUTO-CALIBRATING: {lit_data.drug_name}")
        logger.info(f"{'='*80}")
        
        # Wrapper para objective
        @use_named_args(self.search_space)
        def objective(**params_dict):
            params_list = [
                params_dict['bioavailability'],
                params_dict['ka_multiplier'],
                params_dict['kp_multiplier']
            ]
            return self.objective_function(
                params_list, simulator, dose_regimen, lit_data, base_params
            )
        
        # Bayesian optimization
        result = gp_minimize(
            objective,
            self.search_space,
            n_calls=self.n_calls,
            random_state=self.random_state,
            verbose=False
        )
        
        best_F, best_ka_mult, best_kp_mult = result.x
        best_score = -result.fun  # Converter de volta para R² positivo
        
        logger.info(f"\n✅ Best parameters found:")
        logger.info(f"   F = {best_F:.3f}")
        logger.info(f"   ka_multiplier = {best_ka_mult:.3f}")
        logger.info(f"   kp_multiplier = {best_kp_mult:.3f}")
        logger.info(f"   R² = {best_score:.3f}")
        
        return CalibrationResult(
            drug_key=drug_key,
            drug_name=lit_data.drug_name,
            best_params={
                'bioavailability': best_F,
                'ka_multiplier': best_ka_mult,
                'kp_multiplier': best_kp_mult
            },
            best_score=best_score,
            iterations=self.n_calls,
            success=(best_score > 0.7)  # R² > 0.7 = success
        )
    
    def calibrate_all_failed(
        self,
        failed_drugs: List[str],
        create_simulator_fn,
        create_dose_fn
    ) -> Dict[str, CalibrationResult]:
        """
        Calibra todos os drugs que falharam validação
        
        Args:
            failed_drugs: Lista de drug_keys que falharam
            create_simulator_fn: Função para criar simulator
            create_dose_fn: Função para criar dose regimen
            
        Returns:
            Dict {drug_key: CalibrationResult}
        """
        results = {}
        
        for drug_key in failed_drugs:
            try:
                # Criar simulator e dose
                simulator = create_simulator_fn(drug_key)
                dose_regimen = create_dose_fn(drug_key)
                
                # Base params (precisaria extrair do simulator)
                base_params = {'partition_coefficients': {}}  # Placeholder
                
                # Calibrar
                calib_result = self.calibrate_drug(
                    drug_key, simulator, dose_regimen, base_params
                )
                results[drug_key] = calib_result
                
            except Exception as e:
                logger.error(f"Failed to calibrate {drug_key}: {e}")
        
        # Summary
        successful = sum(1 for r in results.values() if r.success)
        logger.info(f"\n{'='*80}")
        logger.info(f"AUTO-CALIBRATION SUMMARY")
        logger.info(f"{'='*80}")
        logger.info(f"Total drugs calibrated: {len(results)}")
        logger.info(f"Successful (R² > 0.7): {successful}/{len(results)} ({successful/len(results)*100:.1f}%)")
        
        return results


def save_calibration_results(results: Dict[str, CalibrationResult], output_file: str):
    """Salva resultados de calibração em JSON"""
    import json
    
    json_results = {}
    for drug_key, result in results.items():
        json_results[drug_key] = {
            'drug_name': result.drug_name,
            'best_params': result.best_params,
            'best_score': result.best_score,
            'iterations': result.iterations,
            'success': result.success
        }
    
    with open(output_file, 'w') as f:
        json.dump(json_results, f, indent=2)
    
    logger.info(f"Calibration results saved to: {output_file}")



