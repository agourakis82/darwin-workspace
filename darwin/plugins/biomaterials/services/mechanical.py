"""
Mechanical Property Analysis

Implements:
- Gibson-Ashby model (calibrated by anisotropy)
- Simplified FEA (stress-strain)
- Elastic modulus, yield strength, toughness
- Material-specific parameters (PCL, PLA, PLGA)

References:
- Gibson & Ashby 1997 (Cellular Solids)
- Ashby 2006 (Materials Selection)
"""
import numpy as np
from typing import Dict, Tuple, Optional
import logging

logger = logging.getLogger(__name__)

# Material properties database
MATERIAL_DB = {
    'PCL': {
        'E_solid_MPa': 400.0,  # Elastic modulus of solid PCL
        'yield_solid_MPa': 16.0,  # Yield strength of solid PCL
        'density_g_cm3': 1.145,
        'poisson_ratio': 0.4,
        'C1': 1.0,  # Gibson-Ashby constant for E
        'C2': 0.3,  # Gibson-Ashby constant for σ
        'n': 2.0    # Gibson-Ashby exponent
    },
    'PLA': {
        'E_solid_MPa': 3500.0,
        'yield_solid_MPa': 60.0,
        'density_g_cm3': 1.24,
        'poisson_ratio': 0.36,
        'C1': 1.0,
        'C2': 0.3,
        'n': 2.0
    },
    'PLGA': {
        'E_solid_MPa': 2000.0,
        'yield_solid_MPa': 45.0,
        'density_g_cm3': 1.30,
        'poisson_ratio': 0.38,
        'C1': 1.0,
        'C2': 0.3,
        'n': 2.0
    },
    'Collagen': {
        'E_solid_MPa': 10.0,
        'yield_solid_MPa': 1.5,
        'density_g_cm3': 1.35,
        'poisson_ratio': 0.49,
        'C1': 1.0,
        'C2': 0.3,
        'n': 2.0
    },
    'Hydroxyapatite': {
        'E_solid_MPa': 115000.0,  # 115 GPa
        'yield_solid_MPa': 100.0,
        'density_g_cm3': 3.16,
        'poisson_ratio': 0.27,
        'C1': 1.0,
        'C2': 0.3,
        'n': 2.0
    }
}


def analyze_mechanical_properties(
    binary_vol: np.ndarray,
    porosity: float,
    material: str = "PCL",
    anisotropy: Optional[Dict] = None,
    include_fea: bool = False
) -> Dict:
    """
    Analyze mechanical properties using Gibson-Ashby model.
    
    Args:
        binary_vol: Binary 3D volume
        porosity: Porosity fraction (0-1)
        material: Material name (PCL/PLA/PLGA/Collagen/Hydroxyapatite)
        anisotropy: Anisotropy dict from morphometry (optional)
        include_fea: Run simplified FEA (expensive)
        
    Returns:
        {
            'material': str,
            'porosity': float,
            'relative_density': float,  # ρ*/ρs
            'elastic_modulus_MPa': float,  # E*
            'yield_strength_MPa': float,   # σy*
            'gibson_ashby': {
                'E_solid_MPa': float,
                'E_star_MPa': float,
                'anisotropy_factor': float
            },
            'stress_strain': {...} if include_fea,
            'toughness_J_m3': float,
            'resilience_J_m3': float,
            'quality_metrics': {...}
        }
    """
    results = {}
    
    # Get material properties
    if material not in MATERIAL_DB:
        logger.warning(f"Material {material} not in database, using PCL")
        material = "PCL"
    
    mat_props = MATERIAL_DB[material]
    results['material'] = material
    results['material_properties'] = mat_props
    
    # Relative density
    relative_density = 1.0 - porosity
    results['relative_density'] = relative_density
    results['porosity'] = porosity
    
    # Anisotropy correction factor
    anisotropy_factor = _calculate_anisotropy_factor(anisotropy)
    results['anisotropy_factor'] = anisotropy_factor
    
    # Gibson-Ashby predictions
    E_star, sigma_y_star = _gibson_ashby_model(
        relative_density,
        mat_props,
        anisotropy_factor
    )
    
    results['elastic_modulus_MPa'] = E_star
    results['yield_strength_MPa'] = sigma_y_star
    
    results['gibson_ashby'] = {
        'E_solid_MPa': mat_props['E_solid_MPa'],
        'E_star_MPa': E_star,
        'yield_solid_MPa': mat_props['yield_solid_MPa'],
        'yield_star_MPa': sigma_y_star,
        'relative_density': relative_density,
        'anisotropy_correction': anisotropy_factor
    }
    
    # Estimate toughness and resilience
    # Toughness ≈ σy × εy (energy to fracture)
    # Resilience ≈ 0.5 × σy² / E (energy to yield)
    
    epsilon_y = sigma_y_star / E_star if E_star > 0 else 0
    toughness = sigma_y_star * epsilon_y * 1e6  # J/m³
    resilience = 0.5 * (sigma_y_star ** 2) / E_star * 1e6 if E_star > 0 else 0
    
    results['toughness_J_m3'] = toughness
    results['resilience_J_m3'] = resilience
    results['strain_at_yield'] = epsilon_y
    
    # FEA (optional, expensive)
    if include_fea:
        try:
            fea_results = _simplified_fea(binary_vol, E_star, mat_props['poisson_ratio'])
            results['fea'] = fea_results
            logger.info("FEA completed")
        except Exception as e:
            logger.warning(f"FEA failed: {e}")
            results['fea'] = {'error': str(e)}
    
    # Quality metrics
    results['quality_metrics'] = _calculate_quality_metrics(
        E_star, sigma_y_star, relative_density, material
    )
    
    logger.info(
        f"Mechanical: E* = {E_star:.1f} MPa, "
        f"σy* = {sigma_y_star:.2f} MPa, "
        f"ρ*/ρs = {relative_density:.3f}"
    )
    
    return results


def _calculate_anisotropy_factor(anisotropy: Optional[Dict]) -> float:
    """
    Calculate anisotropy correction factor for Gibson-Ashby.
    
    Isotropic scaffolds: factor ≈ 1.0
    Highly anisotropic: factor < 1.0 (weaker in transverse direction)
    
    Args:
        anisotropy: Dict with 'degree_of_anisotropy' (0=isotropic, 1=anisotropic)
        
    Returns:
        Correction factor (0.5 - 1.0)
    """
    if anisotropy is None:
        return 1.0
    
    DA = anisotropy.get('degree_of_anisotropy', 0.0)
    
    # Empirical correction: highly anisotropic scaffolds are ~50% weaker transversely
    # factor = 1.0 - 0.5 * DA
    factor = 1.0 - 0.5 * DA
    
    return max(0.5, min(1.0, factor))


def _gibson_ashby_model(
    relative_density: float,
    mat_props: Dict,
    anisotropy_factor: float = 1.0
) -> Tuple[float, float]:
    """
    Gibson-Ashby model for cellular solids.
    
    E*/Es = C1 × (ρ*/ρs)^n
    σy*/σys = C2 × (ρ*/ρs)^(n/2)
    
    Where:
    - E*, σy*: scaffold properties
    - Es, σys: solid material properties
    - ρ*/ρs: relative density
    - C1, C2: constants (~1.0, 0.3)
    - n: exponent (2 for open-cell, 3 for closed-cell)
    
    Args:
        relative_density: ρ*/ρs (0-1)
        mat_props: Material properties dict
        anisotropy_factor: Correction for anisotropy (0.5-1.0)
        
    Returns:
        (E_star_MPa, sigma_y_star_MPa)
        
    References:
        Gibson & Ashby (1997) "Cellular Solids: Structure and Properties"
    """
    E_s = mat_props['E_solid_MPa']
    sigma_ys = mat_props['yield_solid_MPa']
    C1 = mat_props['C1']
    C2 = mat_props['C2']
    n = mat_props['n']
    
    # Ensure relative density is in valid range
    rho_rel = max(0.01, min(0.99, relative_density))
    
    # Elastic modulus
    E_star = C1 * E_s * (rho_rel ** n) * anisotropy_factor
    
    # Yield strength
    sigma_y_star = C2 * sigma_ys * (rho_rel ** (n / 2)) * anisotropy_factor
    
    return E_star, sigma_y_star


def _simplified_fea(
    binary_vol: np.ndarray,
    E_star: float,
    poisson_ratio: float,
    strain_levels: np.ndarray = None
) -> Dict:
    """
    Simplified FEA simulation (analytical approximation).
    
    This is a screening-level simulation, NOT production FEA.
    For actual engineering, use ABAQUS/ANSYS.
    
    Args:
        binary_vol: Binary volume
        E_star: Elastic modulus (MPa)
        poisson_ratio: Poisson's ratio
        strain_levels: Strain levels to evaluate (default: 0-10%)
        
    Returns:
        {
            'strain': array,
            'stress_MPa': array,
            'elastic_region': {...},
            'plastic_region': {...}
        }
    """
    if strain_levels is None:
        strain_levels = np.linspace(0, 0.10, 50)  # 0-10% strain
    
    # Simplified linear elastic response
    stress_elastic = E_star * strain_levels
    
    # Estimate yield point (simplified)
    epsilon_y = 0.02  # Typical ~2% strain at yield for porous scaffolds
    sigma_y = E_star * epsilon_y
    
    # Beyond yield: plastic deformation (simplified bilinear)
    # Post-yield modulus ~10% of elastic modulus
    E_plastic = 0.1 * E_star
    
    stress = np.where(
        strain_levels <= epsilon_y,
        stress_elastic,
        sigma_y + E_plastic * (strain_levels - epsilon_y)
    )
    
    return {
        'strain': strain_levels.tolist(),
        'stress_MPa': stress.tolist(),
        'elastic_region': {
            'strain_range': [0, epsilon_y],
            'modulus_MPa': E_star
        },
        'plastic_region': {
            'strain_range': [epsilon_y, strain_levels[-1]],
            'modulus_MPa': E_plastic
        },
        'yield_point': {
            'strain': epsilon_y,
            'stress_MPa': sigma_y
        },
        'note': 'Simplified FEA - use ABAQUS/ANSYS for production'
    }


def _calculate_quality_metrics(
    E_star: float,
    sigma_y_star: float,
    relative_density: float,
    material: str
) -> Dict:
    """
    Calculate scaffold quality metrics.
    
    Returns:
        {
            'stiffness_to_weight_ratio': float,  # E*/ρ*
            'strength_to_weight_ratio': float,   # σ*/ρ*
            'efficiency': float,  # How close to ideal Gibson-Ashby
            'rating': str  # 'excellent' / 'good' / 'fair' / 'poor'
        }
    """
    # Stiffness-to-weight ratio (specific modulus)
    # Higher is better
    stiffness_to_weight = E_star / relative_density if relative_density > 0 else 0
    
    # Strength-to-weight ratio (specific strength)
    strength_to_weight = sigma_y_star / relative_density if relative_density > 0 else 0
    
    # Efficiency: compare to ideal Gibson-Ashby
    # For open-cell foams, ideal E*/Es ≈ (ρ*/ρs)^2
    mat_props = MATERIAL_DB[material]
    E_ideal = mat_props['E_solid_MPa'] * (relative_density ** 2)
    efficiency = (E_star / E_ideal) if E_ideal > 0 else 0
    
    # Rating based on efficiency
    if efficiency >= 0.8:
        rating = 'excellent'
    elif efficiency >= 0.6:
        rating = 'good'
    elif efficiency >= 0.4:
        rating = 'fair'
    else:
        rating = 'poor'
    
    return {
        'stiffness_to_weight_ratio_MPa_g_cm3': stiffness_to_weight,
        'strength_to_weight_ratio_MPa_g_cm3': strength_to_weight,
        'gibson_ashby_efficiency': efficiency,
        'rating': rating,
        'interpretation': {
            'excellent': 'Scaffold approaches ideal cellular solid behavior',
            'good': 'Scaffold has good structural efficiency',
            'fair': 'Scaffold acceptable but could be improved',
            'poor': 'Scaffold has structural deficiencies (defects, poor connectivity)'
        }[rating]
    }


def predict_degradation(
    material: str,
    porosity: float,
    pore_size_um: float,
    time_weeks: np.ndarray = None
) -> Dict:
    """
    Predict mechanical degradation over time (simplified).
    
    Args:
        material: Material name
        porosity: Initial porosity
        pore_size_um: Average pore size
        time_weeks: Time points (default: 0-52 weeks)
        
    Returns:
        {
            'time_weeks': array,
            'E_star_MPa': array,  # Modulus over time
            'mass_remaining_pct': array,
            'half_life_weeks': float
        }
    """
    if time_weeks is None:
        time_weeks = np.linspace(0, 52, 20)  # 0-52 weeks
    
    # Degradation half-lives (approximate)
    half_lives = {
        'PCL': 104,  # ~2 years
        'PLA': 52,   # ~1 year
        'PLGA': 26,  # ~6 months
        'Collagen': 8,  # ~2 months
        'Hydroxyapatite': 520  # ~10 years (very slow)
    }
    
    t_half = half_lives.get(material, 52)
    
    # Exponential decay
    mass_remaining = np.exp(-np.log(2) * time_weeks / t_half)
    
    # Initial properties
    mat_props = MATERIAL_DB.get(material, MATERIAL_DB['PCL'])
    relative_density_0 = 1.0 - porosity
    E_0, _ = _gibson_ashby_model(relative_density_0, mat_props)
    
    # Degradation reduces modulus faster than mass
    # (surface erosion → increased porosity → E scales as ρ^2)
    E_degraded = E_0 * (mass_remaining ** 2)
    
    return {
        'time_weeks': time_weeks.tolist(),
        'E_star_MPa': E_degraded.tolist(),
        'mass_remaining_pct': (mass_remaining * 100).tolist(),
        'half_life_weeks': t_half,
        'note': 'Simplified model - actual degradation depends on pH, temperature, enzymes'
    }

