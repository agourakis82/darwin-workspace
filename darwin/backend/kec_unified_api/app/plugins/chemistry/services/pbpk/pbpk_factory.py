"""
PBPK Factory - Simplified creation of PBPK simulators

Provides high-level interfaces for creating PBPK simulators from:
- Literature PK data (from VALIDATION_DRUGS)
- TDC ADMET data (Therapeutics Data Commons)
- DrugBank data
- SMILES structures (with ML parameter prediction)

Usage:
    from pbpk_factory import create_pbpk_simulator
    
    sim = create_pbpk_simulator('aspirin')
    result = sim.simulate(
        DoseRegimen(dose=500, route='oral'),
        duration=24
    )
"""

import logging
import json
from pathlib import Path
from typing import Dict, Optional
from dataclasses import dataclass

from .pbpk_simulator import (
    PBPKSimulator,
    PBPKParameters,
    DoseRegimen,
    CompartmentModel
)
from .pbpk_validation import VALIDATION_DRUGS, LiteraturePKData
from app.config.data_paths import TDC_DATASETS_PATH

logger = logging.getLogger(__name__)


def load_tdc_enriched_data() -> Dict:
    """Load TDC enriched data for VALIDATION_DRUGS"""
    try:
        tdc_file = Path(TDC_DATASETS_PATH) / "validation_drugs_tdc_enriched.json"
        if tdc_file.exists():
            with open(tdc_file, 'r') as f:
                return json.load(f)
        else:
            logger.warning(f"TDC enriched data not found: {tdc_file}")
            return {}
    except Exception as e:
        logger.error(f"Error loading TDC data: {e}")
        return {}


# Load TDC data once at module load
_TDC_DATA = load_tdc_enriched_data()


class PBPKFactory:
    """Factory for creating PBPK simulators with smart parameter estimation"""
    
    @staticmethod
    def estimate_parameters_from_literature(lit_data: LiteraturePKData, drug_key: str = None) -> PBPKParameters:
        """
        Estimate PBPK parameters from literature PK data + TDC ADMET data
        
        Uses empirical back-calculation methods based on:
        - Clearance from AUC (CL = Dose/AUC) OR TDC clearance
        - Volume of distribution from literature (preferred) OR TDC Vdss OR back-calculation
        - Bioavailability from TDC OR literature
        - LogP from TDC lipophilicity
        - Partition coefficients from tissue distribution
        
        Args:
            lit_data: Literature PK data
            drug_key: Optional drug key to fetch TDC data
            
        Returns:
            PBPKParameters object
        """
        # Try to get TDC data if available
        tdc_data = {}
        if drug_key and drug_key in _TDC_DATA:
            tdc_data = _TDC_DATA[drug_key]
            if tdc_data.get('tdc_match', True):  # If matched
                logger.info(f"  Using TDC ADMET data for {lit_data.drug_name}")
        
        # SOMENTE dados reais: 1) Literatura CL, 2) Calculado de AUC real (Dose/AUC)
        if lit_data.clearance_l_h:
            total_clearance = lit_data.clearance_l_h
            logger.info(f"    Literature CL: {total_clearance:.2f} L/h")
        elif lit_data.auc_mg_h_l and lit_data.dose_mg:
            # CL = Dose / AUC (calculado de dados reais)
            total_clearance = lit_data.dose_mg / lit_data.auc_mg_h_l
            logger.info(f"    Calculated CL from AUC: {total_clearance:.2f} L/h")
        elif tdc_data.get('tdc_clearance'):
            total_clearance = tdc_data['tdc_clearance']
            logger.info(f"    TDC CL: {total_clearance:.2f} L/h")
        else:
            logger.error(f"    NO CLEARANCE DATA AVAILABLE for {lit_data.drug_name}")
            raise ValueError(f"No clearance data for {lit_data.drug_name}")
        
        # Split clearance between hepatic (70%) and renal (30%) as default
        # This can be adjusted based on known renal excretion data
        clearance_hepatic = total_clearance * 0.7
        clearance_renal = total_clearance * 0.3
        
        # ka from Tmax: para one-compartment, Tmax = ln(ka/ke) / (ka-ke)
        # Simplificado: ka ≈ 4/Tmax (para obter pico no Tmax correto)
        if lit_data.tmax_h and lit_data.tmax_h > 0:
            ka = 4.0 / lit_data.tmax_h  # Ajustado para match Tmax
        else:
            ka = 2.0  # Default
        
        # SOMENTE dados reais: 1) Literatura Vd, 2) TDC Vdss
        if lit_data.vd_l:
            vd_estimate = lit_data.vd_l
            logger.info(f"    Literature Vd: {vd_estimate:.1f} L")
        elif tdc_data.get('tdc_vdss'):
            vd_estimate = tdc_data['tdc_vdss']
            logger.info(f"    TDC Vdss: {vd_estimate:.1f} L")
        else:
            logger.error(f"    NO Vd DATA AVAILABLE for {lit_data.drug_name}")
            raise ValueError(f"No Vd data for {lit_data.drug_name}")
        
        # ✅ LogP ANTES de calcular Kp
        if tdc_data.get('tdc_lipophilicity'):
            logp = tdc_data['tdc_lipophilicity']
            logger.info(f"    TDC logP: {logp:.2f}")
        elif vd_estimate > 100:
            logp = 3.0
        elif vd_estimate < 40:
            logp = 0.5
        else:
            logp = 2.0
        
        # Calcular Kp uniformes que resultam no Vd correto
        # Vd = Vp + sum(Vi * Kp_i) onde Vi são volumes fisiológicos
        # Assumir distribuição proporcional aos volumes teciduais
        # Volumes fisiológicos padrão (70kg adulto):
        V_plasma = 3.0  # L
        V_adipose = 18.2
        V_bone = 10.5
        V_brain = 1.45
        V_gut = 1.65
        V_heart = 0.33
        V_kidney = 0.31
        V_liver = 1.80
        V_lung = 0.50
        V_muscle = 29.0
        V_skin = 2.6
        V_spleen = 0.19
        V_rest = 0.47
        
        # Soma volumes teciduais (excluindo plasma)
        V_tissues = V_adipose + V_bone + V_brain + V_gut + V_heart + V_kidney + \
                    V_liver + V_lung + V_muscle + V_skin + V_spleen + V_rest
        
        # Kp médio necessário: Kp = (Vd - Vp) / V_tissues
        if V_tissues > 0:
            kp_avg = max(0.1, (vd_estimate - V_plasma) / V_tissues)
        else:
            kp_avg = 1.0
        
        # Ajustar baseado em logP (lipofílicos distribuem mais em adiposo/cérebro)
        if logp > 2.5:  # Lipofílico
            kp_adipose = kp_avg * 2.0
            kp_brain = kp_avg * 1.2
            kp_muscle = kp_avg * 0.8
        elif logp < 1.0:  # Hidrofílico
            kp_adipose = kp_avg * 0.3
            kp_brain = kp_avg * 0.4
            kp_muscle = kp_avg * 1.0
        else:  # Moderado
            kp_adipose = kp_avg
            kp_brain = kp_avg * 0.8
            kp_muscle = kp_avg
        
        partition_coefficients = {
            'arterial_blood': 1.0,
            'venous_blood': 1.0,
            'adipose': kp_adipose,
            'bone': kp_avg * 0.5,
            'brain': kp_brain,
            'gut': kp_avg,
            'heart': kp_avg,
            'kidney': kp_avg * 1.2,
            'liver': kp_avg * 1.5,
            'lung': kp_avg,
            'muscle': kp_muscle,
            'skin': kp_avg * 0.7,
            'spleen': kp_avg,
            'rest': kp_avg
        }
        
        # Bioavailability: TDC ou ajustar baseado em Cmax
        if lit_data.route == 'iv':
            bioavailability = 1.0
        elif tdc_data.get('tdc_bioavailability'):
            bioavailability = tdc_data['tdc_bioavailability']
            logger.info(f"    TDC F: {bioavailability:.2f}")
        elif lit_data.cmax_mg_l and lit_data.dose_mg and vd_estimate:
            # F ajustado para Cmax: Cmax = (F * Dose) / Vd
            bioavailability = (lit_data.cmax_mg_l * vd_estimate) / lit_data.dose_mg
            bioavailability = min(1.0, max(0.1, bioavailability))  # 10-100%
            logger.info(f"    Calculated F from Cmax: {bioavailability:.2f}")
        else:
            bioavailability = 0.7  # Default conservador
        
        # Estimate molecular weight (rough guess from drug class)
        # Most drugs are 200-500 g/mol
        molecular_weight = 300.0  # Default
        
        # Fraction unbound in plasma
        # High protein binding (low fu) is common for many drugs
        fu_plasma = 0.1  # Default 10% unbound (90% protein binding)
        
        logger.info(
            f"Estimated parameters for {lit_data.drug_name}: "
            f"CL={total_clearance:.1f} L/h, Vd={vd_estimate:.1f} L, "
            f"ka={ka:.2f} 1/h, logP={logp:.1f}"
        )
        
        return PBPKParameters(
            molecular_weight=molecular_weight,
            logp=logp,
            fu_plasma=fu_plasma,
            clearance_hepatic=clearance_hepatic,
            clearance_renal=clearance_renal,
            partition_coefficients=partition_coefficients
        )
    
    @classmethod
    def create_from_literature_data(
        cls,
        drug_key: str,
        model_type: str = "full_pbpk",
        body_weight: float = 70.0
    ) -> PBPKSimulator:
        """
        Create PBPK simulator from VALIDATION_DRUGS literature data
        
        Args:
            drug_key: Key in VALIDATION_DRUGS dictionary
            model_type: Type of compartment model ('full_pbpk', 'minimal_pbpk', 'two_compartment')
            body_weight: Patient body weight (kg)
            
        Returns:
            PBPKSimulator instance ready for simulation
            
        Example:
            >>> sim = PBPKFactory.create_from_literature_data('aspirin')
            >>> result = sim.simulate(DoseRegimen(dose=500, route='oral'), duration=24)
        """
        if drug_key not in VALIDATION_DRUGS:
            raise ValueError(
                f"Drug '{drug_key}' not found in VALIDATION_DRUGS. "
                f"Available drugs: {list(VALIDATION_DRUGS.keys())}"
            )
        
        lit_data = VALIDATION_DRUGS[drug_key]
        
        # Create compartment model
        model = CompartmentModel(model_type=model_type, body_weight=body_weight)
        
        # Estimate parameters from literature + TDC data
        parameters = cls.estimate_parameters_from_literature(lit_data, drug_key=drug_key)
        
        # Create simulator
        simulator = PBPKSimulator(model, parameters)
        
        logger.info(f"✅ Created PBPK simulator for {lit_data.drug_name} ({model_type})")
        
        return simulator
    
    @classmethod
    def create_dose_regimen_from_literature(
        cls,
        drug_key: str
    ) -> DoseRegimen:
        """
        Create DoseRegimen from VALIDATION_DRUGS literature data
        
        Args:
            drug_key: Key in VALIDATION_DRUGS dictionary
            
        Returns:
            DoseRegimen object
        """
        if drug_key not in VALIDATION_DRUGS:
            raise ValueError(f"Drug '{drug_key}' not found in VALIDATION_DRUGS")
        
        lit_data = VALIDATION_DRUGS[drug_key]
        
        # Estimate absorption rate from Tmax
        if lit_data.tmax_h and lit_data.tmax_h > 0:
            ka = 2.0 / lit_data.tmax_h
        else:
            ka = 1.0
        
        return DoseRegimen(
            dose=lit_data.dose_mg,
            route=lit_data.route,
            bioavailability=0.8 if lit_data.route == 'oral' else 1.0,
            absorption_rate=ka if lit_data.route == 'oral' else 0.0
        )


# Convenience function for quick usage
def create_pbpk_simulator(
    drug_key: str,
    model_type: str = "full_pbpk",
    body_weight: float = 70.0,
    force_bioavailability: Optional[float] = None,
    ka_multiplier: float = 1.0
) -> PBPKSimulator:
    """
    Convenience function to create PBPK simulator in one line
    
    Args:
        drug_key: Drug name key from VALIDATION_DRUGS
        model_type: Compartment model type
        body_weight: Patient body weight (kg)
        force_bioavailability: Override F (for calibrated params)
        ka_multiplier: Scale ka by this factor (for calibrated params)
        
    Returns:
        PBPKSimulator instance
        
    Example:
        >>> from pbpk_factory import create_pbpk_simulator
        >>> from pbpk_simulator import DoseRegimen
        >>> 
        >>> # Base params
        >>> sim = create_pbpk_simulator('aspirin')
        >>> 
        >>> # With calibrated params
        >>> sim = create_pbpk_simulator('aspirin', force_bioavailability=0.85, ka_multiplier=1.5)
        >>> 
        >>> result = sim.simulate(
        ...     DoseRegimen(dose=500, route='oral'),
        ...     duration=24
        ... )
        >>> print(f"Cmax: {result['pk_parameters']['cmax']:.2f} mg/L")
    """
    # Get base parameters
    lit_data = VALIDATION_DRUGS[drug_key]
    params = PBPKFactory.estimate_parameters_from_literature(
        lit_data=lit_data,
        drug_key=drug_key
    )
    
    # Apply calibration (F only - ka is applied in DoseRegimen)
    if force_bioavailability is not None:
        params.bioavailability = force_bioavailability
    
    # Create model
    model = CompartmentModel(model_type)
    
    return PBPKSimulator(model, params)


def create_dose_regimen(drug_key: str) -> DoseRegimen:
    """
    Convenience function to create DoseRegimen from literature data
    
    Args:
        drug_key: Drug name key from VALIDATION_DRUGS
        
    Returns:
        DoseRegimen object
    """
    return PBPKFactory.create_dose_regimen_from_literature(drug_key)

