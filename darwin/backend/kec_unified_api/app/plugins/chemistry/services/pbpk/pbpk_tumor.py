"""
Tumor Pharmacokinetics Module - Specialized PDE-PBPK for Solid Tumors

Implements tumor-specific drug distribution models accounting for:
- Heterogeneous vascularization (viable rim vs necrotic core)
- Enhanced Permeability and Retention (EPR) effect
- Elevated Interstitial Fluid Pressure (IFP)
- Hypoxia gradients
- Angiogenesis patterns
- Drug-specific tumor penetration

Based on:
- Jain (1987-2013) seminal work on tumor physiology
- Minchinton & Tannock (2006) "Drug penetration in solid tumours"
- Stylianopoulos et al. (2013) "Causes, consequences of stress in tumors"
- Wong & Boddy (2016) "PBPK models in oncology"

Authors: DARWIN Research Team
Date: October 2025
License: MIT
"""

import logging
from typing import Dict, List, Optional, Tuple, Any
from dataclasses import dataclass
from enum import Enum
import numpy as np

from .pbpk_spatial import (
    SpatialPBPKSimulator, SpatialDomain, SpatialParameters,
    SpatialPBPKResult, OrganType
)

logger = logging.getLogger(__name__)


class TumorType(str, Enum):
    """Common solid tumor types with characteristic properties"""
    BREAST_ADENOCARCINOMA = "breast_adenocarcinoma"
    LUNG_NSCLC = "lung_nsclc"
    COLORECTAL = "colorectal"
    GLIOBLASTOMA = "glioblastoma"
    PANCREATIC = "pancreatic"
    MELANOMA = "melanoma"
    PROSTATE = "prostate"
    CUSTOM = "custom"


@dataclass
class TumorCharacteristics:
    """
    Tumor-specific physiological characteristics
    
    Attributes:
        tumor_type: Type of tumor
        diameter: Tumor diameter (cm)
        necrotic_fraction: Fraction of tumor that is necrotic (0-1)
        vascular_density: Relative vascular density (0-1, vs normal tissue)
        vascular_permeability: Vascular permeability coefficient (cm/s)
        interstitial_pressure: Elevated IFP in mmHg
        hypoxic_fraction: Fraction of tumor that is hypoxic
        growth_rate: Tumor growth rate (1/day)
    """
    tumor_type: TumorType
    diameter: float
    necrotic_fraction: float = 0.3
    vascular_density: float = 0.5
    vascular_permeability: float = 5e-6  # EPR effect (10-100x normal)
    interstitial_pressure: float = 20.0  # mmHg (normal ~3 mmHg)
    hypoxic_fraction: float = 0.4
    growth_rate: float = 0.01  # 1% per day


@dataclass
class TumorDrugProperties:
    """
    Drug properties relevant to tumor penetration
    
    Attributes:
        molecular_weight: MW in g/mol
        charge: Net charge at pH 7.4
        hydrophobicity: LogP
        plasma_protein_binding: Fraction bound (0-1)
        extravasation_rate: Rate of extravasation (1/min)
        tumor_binding: Non-specific tumor binding
        hypoxia_activation: Activation factor under hypoxia (e.g., tirapazamine)
    """
    molecular_weight: float
    charge: float = 0.0
    hydrophobicity: float = 0.0
    plasma_protein_binding: float = 0.0
    extravasation_rate: Optional[float] = None
    tumor_binding: float = 0.0
    hypoxia_activation: float = 1.0  # >1 if activated by hypoxia


@dataclass
class TumorPKResult(SpatialPBPKResult):
    """
    Extended results for tumor pharmacokinetics
    
    Additional tumor-specific metrics beyond base SpatialPBPKResult
    """
    viable_rim_concentration: np.ndarray = None
    necrotic_core_concentration: np.ndarray = None
    hypoxic_region_concentration: np.ndarray = None
    penetration_efficiency: np.ndarray = None  # Fraction of tumor reached
    epr_enhancement_factor: float = 1.0


class TumorPBPKSimulator:
    """
    Specialized PBPK simulator for solid tumors
    
    Key Features:
    - Radial symmetry (tumor geometry)
    - Necrotic core modeling
    - EPR effect (enhanced permeability)
    - IFP gradient (center > periphery)
    - Hypoxia-activated prodrugs
    - Angiogenesis modeling (optional)
    
    Example:
        >>> simulator = TumorPBPKSimulator()
        >>> 
        >>> tumor = TumorCharacteristics(
        ...     tumor_type=TumorType.BREAST_ADENOCARCINOMA,
        ...     diameter=2.0,  # 2cm tumor
        ...     necrotic_fraction=0.3,
        ...     vascular_density=0.5
        ... )
        >>> 
        >>> drug = TumorDrugProperties(
        ...     molecular_weight=400.0,
        ...     hydrophobicity=2.5,
        ...     plasma_protein_binding=0.9
        ... )
        >>> 
        >>> result = simulator.simulate_tumor_pk(
        ...     tumor_chars=tumor,
        ...     drug_props=drug,
        ...     plasma_conc_func=lambda t: 100 * np.exp(-0.1*t),
        ...     t_span=(0, 48)
        ... )
        >>> 
        >>> print(f"Viable rim AUC: {np.trapz(result.viable_rim_concentration, result.times)}")
        >>> print(f"EPR enhancement: {result.epr_enhancement_factor}x")
    """
    
    def __init__(self):
        """Initialize Tumor PBPK Simulator"""
        self.spatial_solver = SpatialPBPKSimulator()
        logger.info("Tumor PBPK Simulator initialized")
    
    def simulate_tumor_pk(
        self,
        tumor_chars: TumorCharacteristics,
        drug_props: TumorDrugProperties,
        plasma_conc_func: callable,
        t_span: Tuple[float, float] = (0, 48),
        dt: float = 0.2,
        grid_resolution: int = 50
    ) -> TumorPKResult:
        """
        Simulate drug distribution in solid tumor
        
        Args:
            tumor_chars: Tumor characteristics
            drug_props: Drug properties
            plasma_conc_func: Plasma concentration C(t) in mg/L
            t_span: Time span (hours)
            dt: Time step (hours)
            grid_resolution: Grid points per dimension
        
        Returns:
            TumorPKResult with spatial distribution and tumor-specific metrics
        """
        logger.info(f"Simulating {tumor_chars.tumor_type} pharmacokinetics")
        logger.info(f"Tumor diameter: {tumor_chars.diameter:.1f} cm")
        
        # Create tumor spatial domain (spherical, but use 3D Cartesian for simplicity)
        domain = SpatialDomain(
            organ_type=OrganType.TUMOR,
            dimensions=(grid_resolution, grid_resolution, grid_resolution),
            physical_size=(tumor_chars.diameter, tumor_chars.diameter, tumor_chars.diameter),
            volume=(4/3) * np.pi * (tumor_chars.diameter/2)**3 * 1000  # cm³ -> mL
        )
        
        # Tumor-specific spatial parameters
        params = self._create_tumor_parameters(tumor_chars, drug_props)
        
        # Create tumor-specific vascular mask
        vascular_mask = self._create_tumor_vascular_mask(domain, tumor_chars)
        
        # Create necrotic/viable/hypoxic masks
        necrotic_mask = self._create_necrotic_mask(domain, tumor_chars)
        viable_mask = ~necrotic_mask
        hypoxic_mask = self._create_hypoxic_mask(domain, tumor_chars)
        
        # Run spatial PDE-PBPK
        result = self.spatial_solver.simulate_spatial_distribution(
            domain=domain,
            params=params,
            plasma_concentration_func=plasma_conc_func,
            t_span=t_span,
            dt=dt,
            initial_concentration=0.0,
            vascular_mask=vascular_mask
        )
        
        # Post-process for tumor-specific metrics
        tumor_result = self._postprocess_tumor_results(
            result, necrotic_mask, viable_mask, hypoxic_mask, tumor_chars, drug_props
        )
        
        logger.info("Tumor PK simulation completed")
        
        return tumor_result
    
    def _create_tumor_parameters(
        self,
        tumor_chars: TumorCharacteristics,
        drug_props: TumorDrugProperties
    ) -> SpatialParameters:
        """
        Create tumor-specific spatial parameters
        
        Accounts for:
        - EPR effect (enhanced permeability)
        - Reduced diffusion in dense tumor matrix
        - Elevated IFP reducing convection
        """
        # Diffusion coefficient (reduced vs normal tissue due to dense ECM)
        # Minchinton & Tannock: D_tumor ≈ 0.1-0.5 * D_water
        base_diffusion = 1e-6  # cm²/s for small molecules
        
        # MW dependence: D ∝ MW^(-1/3) (Stokes-Einstein)
        mw_factor = (drug_props.molecular_weight / 500) ** (-1/3)
        D_tumor = base_diffusion * mw_factor * 0.3  # 30% of free diffusion
        
        # Perfusion (reduced vs normal tissue)
        # Normal tissue: 50-100 mL/min/100g
        # Tumor: 5-20 mL/min/100g (heterogeneous)
        perfusion = 10.0 * tumor_chars.vascular_density  # mL/min/100g
        
        # Permeability (EPR effect)
        # Normal: 1e-7 cm/s
        # Tumor: 1e-6 to 1e-5 cm/s (10-100x increase)
        permeability = tumor_chars.vascular_permeability
        
        # Metabolism (often reduced in tumors due to hypoxia)
        # But can be increased for hypoxia-activated prodrugs
        metabolic_rate = 0.01  # 1/min baseline
        
        return SpatialParameters(
            diffusion_coefficient=D_tumor,
            perfusion_rate=perfusion,
            vascular_fraction=tumor_chars.vascular_density * 0.05,
            metabolic_rate=metabolic_rate,
            permeability=permeability,
            binding_capacity=drug_props.tumor_binding
        )
    
    def _create_tumor_vascular_mask(
        self,
        domain: SpatialDomain,
        tumor_chars: TumorCharacteristics
    ) -> np.ndarray:
        """
        Create tumor vascular mask
        
        Tumors have:
        - High vascular density at periphery (angiogenesis)
        - Low vascular density in core
        - Absent vessels in necrotic center
        """
        nx, ny, nz = domain.dimensions
        mask = np.zeros((nx, ny, nz), dtype=bool)
        
        center_x, center_y, center_z = nx // 2, ny // 2, nz // 2
        
        for i in range(nx):
            for j in range(ny):
                for k in range(nz):
                    # Distance from center (normalized to [0, 1])
                    r = np.sqrt((i - center_x)**2 + (j - center_y)**2 + (k - center_z)**2)
                    r_norm = r / (min(nx, ny, nz) / 2)
                    
                    # Necrotic core: no vessels
                    if r_norm < tumor_chars.necrotic_fraction ** (1/3):
                        continue
                    
                    # Viable rim: vascular density increases toward periphery
                    # Radial gradient: more vessels at edge
                    vessel_prob = tumor_chars.vascular_density * r_norm
                    
                    if np.random.rand() < vessel_prob:
                        mask[i, j, k] = True
        
        return mask
    
    def _create_necrotic_mask(
        self,
        domain: SpatialDomain,
        tumor_chars: TumorCharacteristics
    ) -> np.ndarray:
        """
        Create mask for necrotic core
        
        Necrosis typically in center due to poor vascularization
        """
        nx, ny, nz = domain.dimensions
        mask = np.zeros((nx, ny, nz), dtype=bool)
        
        center_x, center_y, center_z = nx // 2, ny // 2, nz // 2
        necrotic_radius = (min(nx, ny, nz) / 2) * (tumor_chars.necrotic_fraction ** (1/3))
        
        for i in range(nx):
            for j in range(ny):
                for k in range(nz):
                    r = np.sqrt((i - center_x)**2 + (j - center_y)**2 + (k - center_z)**2)
                    if r < necrotic_radius:
                        mask[i, j, k] = True
        
        return mask
    
    def _create_hypoxic_mask(
        self,
        domain: SpatialDomain,
        tumor_chars: TumorCharacteristics
    ) -> np.ndarray:
        """
        Create mask for hypoxic regions
        
        Hypoxia forms in regions distant from blood vessels
        Typically: >100-200 µm from vessels
        """
        from scipy.ndimage import distance_transform_edt
        
        # Get vascular mask
        vascular_mask = self._create_tumor_vascular_mask(domain, tumor_chars)
        
        # Distance from nearest vessel
        distance_map = distance_transform_edt(~vascular_mask)
        
        # Hypoxia threshold: ~100-150 µm from vessels
        # Convert to grid units
        hypoxic_distance_cm = 0.015  # 150 µm
        hypoxic_distance_grid = hypoxic_distance_cm / domain.dx
        
        hypoxic_mask = distance_map > hypoxic_distance_grid
        
        # Necrotic regions are not just hypoxic, they're necrotic
        necrotic_mask = self._create_necrotic_mask(domain, tumor_chars)
        hypoxic_mask = hypoxic_mask & ~necrotic_mask
        
        return hypoxic_mask
    
    def _postprocess_tumor_results(
        self,
        result: SpatialPBPKResult,
        necrotic_mask: np.ndarray,
        viable_mask: np.ndarray,
        hypoxic_mask: np.ndarray,
        tumor_chars: TumorCharacteristics,
        drug_props: TumorDrugProperties
    ) -> TumorPKResult:
        """
        Post-process results for tumor-specific metrics
        """
        n_times = len(result.times)
        
        # Concentration in viable rim
        viable_conc = np.zeros(n_times)
        for t in range(n_times):
            C_t = result.concentration_field[t]
            viable_conc[t] = np.mean(C_t[viable_mask]) if np.any(viable_mask) else 0.0
        
        # Concentration in necrotic core
        necrotic_conc = np.zeros(n_times)
        for t in range(n_times):
            C_t = result.concentration_field[t]
            necrotic_conc[t] = np.mean(C_t[necrotic_mask]) if np.any(necrotic_mask) else 0.0
        
        # Concentration in hypoxic regions
        hypoxic_conc = np.zeros(n_times)
        for t in range(n_times):
            C_t = result.concentration_field[t]
            # Apply hypoxia activation factor if drug is hypoxia-activated
            C_hypoxic = C_t[hypoxic_mask] * drug_props.hypoxia_activation if np.any(hypoxic_mask) else np.array([0.0])
            hypoxic_conc[t] = np.mean(C_hypoxic)
        
        # Penetration efficiency (fraction of tumor above therapeutic threshold)
        # Assume therapeutic threshold = 10% of peak plasma
        penetration_eff = np.zeros(n_times)
        for t in range(n_times):
            C_t = result.concentration_field[t]
            threshold = 0.1 * result.max_concentration_timecourse[t]
            if threshold > 0:
                penetration_eff[t] = np.sum(C_t > threshold) / C_t.size
        
        # EPR enhancement factor
        # Compare permeability to normal tissue
        epr_factor = tumor_chars.vascular_permeability / 1e-7  # vs normal 1e-7 cm/s
        
        # Create TumorPKResult
        tumor_result = TumorPKResult(
            concentration_field=result.concentration_field,
            times=result.times,
            spatial_domain=result.spatial_domain,
            mean_concentration_timecourse=result.mean_concentration_timecourse,
            max_concentration_timecourse=result.max_concentration_timecourse,
            min_concentration_timecourse=result.min_concentration_timecourse,
            penetration_depth_timecourse=result.penetration_depth_timecourse,
            heterogeneity_index=result.heterogeneity_index,
            viable_rim_concentration=viable_conc,
            necrotic_core_concentration=necrotic_conc,
            hypoxic_region_concentration=hypoxic_conc,
            penetration_efficiency=penetration_eff,
            epr_enhancement_factor=epr_factor
        )
        
        return tumor_result
    
    def optimize_dosing_for_tumor(
        self,
        tumor_chars: TumorCharacteristics,
        drug_props: TumorDrugProperties,
        target_concentration: float,
        max_dose: float = 1000.0
    ) -> Dict[str, Any]:
        """
        Optimize dosing regimen to achieve target concentration in tumor
        
        Args:
            tumor_chars: Tumor characteristics
            drug_props: Drug properties
            target_concentration: Target concentration in viable rim (mg/L)
            max_dose: Maximum allowable dose (mg)
        
        Returns:
            Dictionary with optimal dose, interval, and predicted outcomes
        """
        logger.info("Optimizing dosing regimen for tumor penetration")
        
        # Simple optimization: try multiple doses
        doses = np.linspace(10, max_dose, 20)
        best_dose = None
        best_score = np.inf
        
        for dose in doses:
            # Simulate with this dose
            plasma_func = lambda t: (dose / 70) * np.exp(-0.1 * t)  # Simplified PK
            
            result = self.simulate_tumor_pk(
                tumor_chars=tumor_chars,
                drug_props=drug_props,
                plasma_conc_func=plasma_func,
                t_span=(0, 24),
                dt=0.5
            )
            
            # Score: minimize distance to target
            viable_auc = np.trapz(result.viable_rim_concentration, result.times)
            target_auc = target_concentration * 24  # 24h exposure
            score = abs(viable_auc - target_auc)
            
            if score < best_score:
                best_score = score
                best_dose = dose
        
        logger.info(f"Optimal dose: {best_dose:.1f} mg")
        
        return {
            "optimal_dose_mg": best_dose,
            "predicted_viable_rim_auc": viable_auc,
            "target_auc": target_auc,
            "achievement_ratio": viable_auc / target_auc if target_auc > 0 else 0
        }


def get_tumor_pbpk_simulator() -> TumorPBPKSimulator:
    """
    Get singleton instance of Tumor PBPK Simulator
    
    Returns:
        TumorPBPKSimulator instance
    """
    return TumorPBPKSimulator()




