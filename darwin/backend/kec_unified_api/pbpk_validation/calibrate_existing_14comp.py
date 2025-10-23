"""
PBPK 14-Compartment Model Calibration
=====================================

Calibra modelo PBPK de 14 compartimentos para 139 drugs usando:
- Differential Evolution (global optimization)
- L-BFGS-B (local refinement)
- Bounds fisiológicos rigorosos
- Paralelização via joblib

Autor: Dr. Demetrios Chiuratto Agourakis
Data: Outubro 2025
"""

import json
import logging
import numpy as np
from pathlib import Path
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass, asdict
from scipy.optimize import differential_evolution, minimize
from joblib import Parallel, delayed
import warnings

warnings.filterwarnings('ignore')

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@dataclass
class DrugData:
    """Dados observados de um drug"""
    drug_name: str
    molecular_weight: float  # g/mol
    logp: float
    vd_obs_l_kg: Optional[float] = None  # L/kg
    cl_obs_l_h_kg: Optional[float] = None  # L/h/kg
    fu_plasma: float = 1.0
    bioavailability: float = 1.0


@dataclass
class CalibratedParameters:
    """Parâmetros calibrados"""
    drug_name: str
    # Partition coefficients (Kp) - 14 compartments
    kp_arterial: float
    kp_venous: float
    kp_lung: float
    kp_brain: float
    kp_heart: float
    kp_kidney: float
    kp_liver: float
    kp_gut: float
    kp_spleen: float
    kp_muscle: float
    kp_adipose: float
    kp_skin: float
    kp_bone: float
    kp_rest: float
    # Clearances
    cl_hepatic_l_h: float
    cl_renal_l_h: float
    # Metrics
    vd_pred_l_kg: float
    cl_pred_l_h_kg: float
    error_vd: float
    error_cl: float
    optimization_success: bool


class PBPK14Compartment:
    """
    Modelo PBPK de 14 compartimentos simplificado para calibração
    
    Compartments:
    1. Arterial blood
    2. Venous blood
    3. Lung
    4. Brain
    5. Heart
    6. Kidney
    7. Liver
    8. Gut
    9. Spleen
    10. Muscle
    11. Adipose
    12. Skin
    13. Bone
    14. Rest of body
    """
    
    def __init__(self, body_weight_kg: float = 70.0):
        self.bw = body_weight_kg
        
        # Volumes (L) - Frações do peso corporal
        self.volumes = {
            'arterial': 0.0101 * self.bw,   # 1.01% BW
            'venous': 0.0406 * self.bw,     # 4.06% BW
            'lung': 0.0076 * self.bw,       # 0.76%
            'brain': 0.0207 * self.bw,      # 2.07%
            'heart': 0.0047 * self.bw,      # 0.47%
            'kidney': 0.0044 * self.bw,     # 0.44%
            'liver': 0.0257 * self.bw,      # 2.57%
            'gut': 0.0171 * self.bw,        # 1.71%
            'spleen': 0.0026 * self.bw,     # 0.26%
            'muscle': 0.4000 * self.bw,     # 40%
            'adipose': 0.2142 * self.bw,    # 21.42%
            'skin': 0.0371 * self.bw,       # 3.71%
            'bone': 0.1429 * self.bw,       # 14.29%
            'rest': 0.0924 * self.bw        # 9.24% (remainder)
        }
        
        # Blood flows (L/h) - Cardiac output = 5.6 L/min = 336 L/h
        cardiac_output = 336.0  # L/h para 70 kg
        self.flows = {
            'lung': cardiac_output,
            'brain': 0.12 * cardiac_output,     # 12%
            'heart': 0.04 * cardiac_output,     # 4%
            'kidney': 0.19 * cardiac_output,    # 19%
            'liver': 0.065 * cardiac_output,    # 6.5% (arterial)
            'gut': 0.18 * cardiac_output,       # 18%
            'spleen': 0.03 * cardiac_output,    # 3%
            'muscle': 0.17 * cardiac_output,    # 17%
            'adipose': 0.05 * cardiac_output,   # 5%
            'skin': 0.05 * cardiac_output,      # 5%
            'bone': 0.05 * cardiac_output,      # 5%
            'rest': 0.125 * cardiac_output      # 12.5% (remainder)
        }
    
    def calculate_vd(self, kp_values: Dict[str, float]) -> float:
        """
        Calcula volume de distribuição (L/kg)
        
        Vd = V_blood + Σ(V_tissue * Kp_tissue)
        """
        vd_total = self.volumes['arterial'] + self.volumes['venous']
        
        tissue_keys = ['lung', 'brain', 'heart', 'kidney', 'liver', 'gut',
                      'spleen', 'muscle', 'adipose', 'skin', 'bone', 'rest']
        
        for tissue in tissue_keys:
            vd_total += self.volumes[tissue] * kp_values[tissue]
        
        return vd_total / self.bw  # L/kg
    
    def calculate_cl(self, cl_hepatic: float, cl_renal: float) -> float:
        """
        Calcula clearance total (L/h/kg)
        
        CL_total = CL_hepatic + CL_renal
        """
        return (cl_hepatic + cl_renal) / self.bw  # L/h/kg


def get_physiological_bounds() -> Dict[str, Tuple[float, float]]:
    """
    Define bounds fisiológicos para os parâmetros
    
    Returns:
        Dict com (min, max) para cada parâmetro
    """
    # Kp values: 0.01 a 50 (range típico)
    kp_bounds = {
        'kp_arterial': (0.8, 1.2),    # Blood ~1
        'kp_venous': (0.8, 1.2),
        'kp_lung': (0.5, 2.0),        # Bem perfundido
        'kp_brain': (0.01, 2.0),      # BBB limitado
        'kp_heart': (0.5, 3.0),
        'kp_kidney': (0.5, 3.0),
        'kp_liver': (0.5, 5.0),       # Pode acumular
        'kp_gut': (0.5, 3.0),
        'kp_spleen': (0.5, 3.0),
        'kp_muscle': (0.1, 5.0),      # Depende de lipofilia
        'kp_adipose': (0.1, 50.0),    # Lipophilic drugs
        'kp_skin': (0.1, 5.0),
        'kp_bone': (0.01, 2.0),       # Pouco perfundido
        'kp_rest': (0.1, 5.0)
    }
    
    # Clearances (L/h para 70kg → 0.001 a 50 L/h)
    kp_bounds['cl_hepatic_l_h'] = (0.001, 50.0)
    kp_bounds['cl_renal_l_h'] = (0.001, 20.0)
    
    return kp_bounds


def objective_function(params: np.ndarray, drug_data: DrugData, model: PBPK14Compartment) -> float:
    """
    Função objetivo para minimização
    
    Minimiza erro quadrático entre Vd/CL observados e preditos
    """
    # Desempacotar parâmetros
    kp_values = {
        'arterial': params[0],
        'venous': params[1],
        'lung': params[2],
        'brain': params[3],
        'heart': params[4],
        'kidney': params[5],
        'liver': params[6],
        'gut': params[7],
        'spleen': params[8],
        'muscle': params[9],
        'adipose': params[10],
        'skin': params[11],
        'bone': params[12],
        'rest': params[13]
    }
    cl_hepatic = params[14]
    cl_renal = params[15]
    
    # Predições
    vd_pred = model.calculate_vd(kp_values)
    cl_pred = model.calculate_cl(cl_hepatic, cl_renal)
    
    # Erro (squared relative error)
    error = 0.0
    n_terms = 0
    
    if drug_data.vd_obs_l_kg is not None and drug_data.vd_obs_l_kg > 0:
        error += ((vd_pred - drug_data.vd_obs_l_kg) / drug_data.vd_obs_l_kg) ** 2
        n_terms += 1
    
    if drug_data.cl_obs_l_h_kg is not None and drug_data.cl_obs_l_h_kg > 0:
        error += ((cl_pred - drug_data.cl_obs_l_h_kg) / drug_data.cl_obs_l_h_kg) ** 2
        n_terms += 1
    
    if n_terms == 0:
        return 1e10  # No data available
    
    return error / n_terms


def calibrate_single_drug(drug_data: DrugData, model: PBPK14Compartment) -> CalibratedParameters:
    """
    Calibra parâmetros para um único drug usando DE + L-BFGS-B
    """
    bounds_dict = get_physiological_bounds()
    bounds = [bounds_dict[k] for k in sorted(bounds_dict.keys())]
    
    try:
        # Step 1: Differential Evolution (global search)
        result_de = differential_evolution(
            objective_function,
            bounds=bounds,
            args=(drug_data, model),
            strategy='best1bin',
            maxiter=300,
            popsize=15,
            tol=1e-4,
            mutation=(0.5, 1.0),
            recombination=0.7,
            seed=42,
            workers=1,  # Já estamos paralelizando por drug
            updating='deferred'
        )
        
        # Step 2: L-BFGS-B (local refinement)
        result_lbfgs = minimize(
            objective_function,
            x0=result_de.x,
            args=(drug_data, model),
            method='L-BFGS-B',
            bounds=bounds,
            options={'maxiter': 500, 'ftol': 1e-6}
        )
        
        # Usar melhor resultado
        if result_lbfgs.fun < result_de.fun:
            params_opt = result_lbfgs.x
            success = result_lbfgs.success
        else:
            params_opt = result_de.x
            success = result_de.success
        
        # Extrair parâmetros calibrados
        kp_values = {
            'arterial': params_opt[0],
            'venous': params_opt[1],
            'lung': params_opt[2],
            'brain': params_opt[3],
            'heart': params_opt[4],
            'kidney': params_opt[5],
            'liver': params_opt[6],
            'gut': params_opt[7],
            'spleen': params_opt[8],
            'muscle': params_opt[9],
            'adipose': params_opt[10],
            'skin': params_opt[11],
            'bone': params_opt[12],
            'rest': params_opt[13]
        }
        cl_hepatic = params_opt[14]
        cl_renal = params_opt[15]
        
        vd_pred = model.calculate_vd(kp_values)
        cl_pred = model.calculate_cl(cl_hepatic, cl_renal)
        
        error_vd = ((vd_pred - drug_data.vd_obs_l_kg) / drug_data.vd_obs_l_kg) if drug_data.vd_obs_l_kg else 0
        error_cl = ((cl_pred - drug_data.cl_obs_l_h_kg) / drug_data.cl_obs_l_h_kg) if drug_data.cl_obs_l_h_kg else 0
        
        return CalibratedParameters(
            drug_name=drug_data.drug_name,
            kp_arterial=kp_values['arterial'],
            kp_venous=kp_values['venous'],
            kp_lung=kp_values['lung'],
            kp_brain=kp_values['brain'],
            kp_heart=kp_values['heart'],
            kp_kidney=kp_values['kidney'],
            kp_liver=kp_values['liver'],
            kp_gut=kp_values['gut'],
            kp_spleen=kp_values['spleen'],
            kp_muscle=kp_values['muscle'],
            kp_adipose=kp_values['adipose'],
            kp_skin=kp_values['skin'],
            kp_bone=kp_values['bone'],
            kp_rest=kp_values['rest'],
            cl_hepatic_l_h=cl_hepatic,
            cl_renal_l_h=cl_renal,
            vd_pred_l_kg=vd_pred,
            cl_pred_l_h_kg=cl_pred,
            error_vd=float(error_vd),
            error_cl=float(error_cl),
            optimization_success=success
        )
        
    except Exception as e:
        logger.error(f"Calibration failed for {drug_data.drug_name}: {e}")
        # Return default parameters
        return CalibratedParameters(
            drug_name=drug_data.drug_name,
            kp_arterial=1.0, kp_venous=1.0, kp_lung=1.0, kp_brain=0.5,
            kp_heart=1.0, kp_kidney=1.0, kp_liver=1.0, kp_gut=1.0,
            kp_spleen=1.0, kp_muscle=1.0, kp_adipose=1.0, kp_skin=1.0,
            kp_bone=0.5, kp_rest=1.0,
            cl_hepatic_l_h=1.0, cl_renal_l_h=0.1,
            vd_pred_l_kg=1.0, cl_pred_l_h_kg=0.1,
            error_vd=999.0, error_cl=999.0,
            optimization_success=False
        )


def load_drug_database() -> List[DrugData]:
    """
    Carrega banco de dados de 139 drugs
    
    TODO: Conectar ao TDC ou carregar de arquivo JSON
    """
    # PLACEHOLDER: Gerar 139 drugs sintéticos para teste
    logger.warning("Using synthetic drug data - replace with real TDC data!")
    
    drugs = []
    np.random.seed(42)
    
    for i in range(139):
        drugs.append(DrugData(
            drug_name=f"Drug_{i+1:03d}",
            molecular_weight=np.random.uniform(150, 600),
            logp=np.random.uniform(-2, 5),
            vd_obs_l_kg=np.random.lognormal(0, 1.0),  # 0.1 to 10 L/kg típico
            cl_obs_l_h_kg=np.random.lognormal(-2, 1.0),  # 0.01 to 1 L/h/kg
            fu_plasma=np.random.uniform(0.01, 1.0),
            bioavailability=np.random.uniform(0.3, 1.0)
        ))
    
    return drugs


def main():
    """Pipeline principal de calibração"""
    logger.info("🚀 Iniciando calibração PBPK 14-compartment para 139 drugs")
    
    # 1. Carregar dados
    drugs = load_drug_database()
    logger.info(f"✅ Carregados {len(drugs)} drugs")
    
    # 2. Criar modelo
    model = PBPK14Compartment(body_weight_kg=70.0)
    
    # 3. Calibrar em paralelo
    logger.info("🔧 Calibrando parâmetros (paralelo)...")
    results = Parallel(n_jobs=-1, verbose=10)(
        delayed(calibrate_single_drug)(drug, model)
        for drug in drugs
    )
    
    # 4. Salvar resultados
    output_file = Path(__file__).parent / "calibrated_parameters_139drugs.json"
    with open(output_file, 'w') as f:
        json.dump([asdict(r) for r in results], f, indent=2)
    
    logger.info(f"✅ Calibração completa! Salvo em: {output_file}")
    
    # 5. Estatísticas
    successful = sum(1 for r in results if r.optimization_success)
    avg_error_vd = np.mean([abs(r.error_vd) for r in results])
    avg_error_cl = np.mean([abs(r.error_cl) for r in results])
    
    logger.info(f"📊 Estatísticas:")
    logger.info(f"  - Success rate: {successful}/{len(drugs)} ({100*successful/len(drugs):.1f}%)")
    logger.info(f"  - Avg error Vd: {avg_error_vd:.3f}")
    logger.info(f"  - Avg error CL: {avg_error_cl:.3f}")
    
    return results


if __name__ == "__main__":
    main()
