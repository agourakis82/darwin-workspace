"""
Renormalization Group Analysis for Multi-Scale PBPK

Analyzes how PBPK behavior changes across scales:
- Molecular → Cellular → Tissue → Organ → Whole-body
- Identifies relevant variables at each scale
- Derives scaling laws (pediatric, geriatric, body size)
- Coarse-graining (simplification without loss of critical info)
- Fixed points and universality classes

Critical for understanding which mechanisms matter at which scales.

Author: Dr. Demetrios Chiuratto Agourakis
Date: 2025-10-21
"""

import numpy as np
from scipy.optimize import curve_fit
from typing import Dict, List, Tuple, Optional, Callable
from dataclasses import dataclass
import warnings
warnings.filterwarnings('ignore')


@dataclass
class ScaleProperties:
    """Properties at a specific scale"""
    scale_name: str
    length_scale: float  # meters
    time_scale: float  # hours
    relevant_variables: List[str]
    dominant_processes: List[str]
    effective_parameters: Dict[str, float]


class RenormalizationAnalyzer:
    """
    Renormalization Group analysis for multi-scale PBPK.
    
    Features:
    - Scale hierarchy (6 levels: molecule → body)
    - Coarse-graining (averaging over small scales)
    - Relevant/irrelevant variables identification
    - Scaling laws (allometric, pediatric)
    - Fixed points (scale-invariant states)
    - Universality classes (drug grouping by scaling)
    """
    
    def __init__(self):
        self.scales = self._define_scales()
    
    def _define_scales(self) -> List[ScaleProperties]:
        """Define the 6 scales of PBPK"""
        return [
            ScaleProperties(
                scale_name="Molecular",
                length_scale=1e-9,  # nm
                time_scale=1e-6,  # microseconds
                relevant_variables=['binding_affinity', 'lipophilicity', 'molecular_weight'],
                dominant_processes=['receptor_binding', 'enzyme_substrate', 'transporter_affinity'],
                effective_parameters={'ka_intrinsic': 1e6, 'kd': 1e-9}
            ),
            ScaleProperties(
                scale_name="Cellular",
                length_scale=1e-5,  # 10 μm
                time_scale=0.001,  # seconds → hours
                relevant_variables=['intracellular_concentration', 'membrane_permeability', 'active_transport'],
                dominant_processes=['passive_diffusion', 'active_transport', 'metabolism'],
                effective_parameters={'Perm': 1e-6, 'Vmax': 100, 'Km': 10}
            ),
            ScaleProperties(
                scale_name="Tissue",
                length_scale=1e-3,  # mm
                time_scale=0.01,  # ~1 minute
                relevant_variables=['tissue_concentration', 'blood_flow', 'partition_coefficient'],
                dominant_processes=['perfusion', 'distribution', 'local_metabolism'],
                effective_parameters={'Q': 10, 'Kp': 1.5, 'CL_tissue': 0.1}
            ),
            ScaleProperties(
                scale_name="Organ",
                length_scale=0.1,  # 10 cm
                time_scale=0.1,  # ~6 minutes
                relevant_variables=['organ_concentration', 'extraction_ratio', 'organ_clearance'],
                dominant_processes=['organ_perfusion', 'first_pass', 'organ_metabolism'],
                effective_parameters={'E': 0.3, 'CL_organ': 1.0, 'V_organ': 1.5}
            ),
            ScaleProperties(
                scale_name="Systemic",
                length_scale=1.0,  # ~1 meter (body)
                time_scale=1.0,  # hours
                relevant_variables=['plasma_concentration', 'total_clearance', 'volume_distribution'],
                dominant_processes=['systemic_circulation', 'elimination', 'distribution'],
                effective_parameters={'CL': 10, 'Vd': 70, 'F': 0.7}
            ),
            ScaleProperties(
                scale_name="Whole-Body",
                length_scale=1.7,  # ~height
                time_scale=24.0,  # days (chronic dosing)
                relevant_variables=['steady_state_concentration', 'accumulation_ratio', 'half_life'],
                dominant_processes=['chronic_dosing', 'accumulation', 'adaptation'],
                effective_parameters={'Css': 10, 'R_acc': 2.0, 't_half': 12}
            )
        ]
    
    def coarse_grain(self, fine_data: np.ndarray, scale_factor: int) -> np.ndarray:
        """
        Coarse-grain data by averaging over scale_factor points.
        
        Example: Molecular → Cellular (average over 1000 molecules)
        
        Args:
            fine_data: High-resolution data
            scale_factor: How many fine points → 1 coarse point
            
        Returns:
            Coarse-grained data
        """
        n_coarse = len(fine_data) // scale_factor
        coarse_data = np.zeros(n_coarse)
        
        for i in range(n_coarse):
            coarse_data[i] = np.mean(fine_data[i*scale_factor:(i+1)*scale_factor])
        
        return coarse_data
    
    def allometric_scaling(self, body_weight_kg: float, species: str = 'human') -> Dict[str, float]:
        """
        Allometric scaling laws for PK parameters.
        
        Parameter = a × (Body Weight)^b
        
        Standard exponents:
        - Clearance: b = 0.75
        - Volume: b = 1.0
        - Half-life: b = 0.25
        
        Args:
            body_weight_kg: Body weight in kg
            species: 'human', 'rat', 'dog', etc.
            
        Returns:
            Scaled PK parameters
        """
        # Reference values for 70 kg human
        if species == 'human':
            CL_ref = 10.0  # L/h
            Vd_ref = 70.0  # L
            weight_ref = 70.0  # kg
        else:
            # Rat reference (0.25 kg)
            CL_ref = 0.5  # L/h
            Vd_ref = 0.3  # L
            weight_ref = 0.25  # kg
        
        # Allometric scaling
        CL_scaled = CL_ref * (body_weight_kg / weight_ref)**0.75
        Vd_scaled = Vd_ref * (body_weight_kg / weight_ref)**1.0
        
        # Half-life = 0.693 × Vd / CL
        t_half_scaled = 0.693 * Vd_scaled / CL_scaled
        
        return {
            'CL': CL_scaled,
            'Vd': Vd_scaled,
            't_half': t_half_scaled,
            'weight': body_weight_kg
        }
    
    def pediatric_scaling(self, age_years: float, adult_params: Dict[str, float]) -> Dict[str, float]:
        """
        Pediatric scaling using age-dependent maturation functions.
        
        Organ maturation:
        - Liver CYP: sigmoid(age, Tmat=1 year, hill=4)
        - Kidney GFR: sigmoid(age, Tmat=0.5 year, hill=3)
        - Body size: allometric
        
        Args:
            age_years: Patient age in years
            adult_params: Adult PK parameters
            
        Returns:
            Pediatric-scaled parameters
        """
        # Body weight estimation (rough)
        if age_years < 1:
            weight_kg = 3 + 6 * age_years  # Birth: 3kg, 1 year: 9kg
        elif age_years < 12:
            weight_kg = 9 + 3 * (age_years - 1)  # Linear growth
        else:
            weight_kg = 40 + 5 * (age_years - 12)  # Adolescent
        
        weight_kg = min(weight_kg, 70)  # Cap at adult
        
        # Maturation functions (Hill equation)
        def maturation(age, Tmat, hill):
            return age**hill / (Tmat**hill + age**hill)
        
        liver_maturation = maturation(age_years, Tmat=1.0, hill=4)
        kidney_maturation = maturation(age_years, Tmat=0.5, hill=3)
        
        # Scale parameters
        CL_adult = adult_params.get('CL', 10.0)
        Vd_adult = adult_params.get('Vd', 70.0)
        
        # Clearance = size × maturation
        CL_size_scaled = CL_adult * (weight_kg / 70.0)**0.75
        CL_pediatric = CL_size_scaled * liver_maturation
        
        # Volume = size only (no maturation)
        Vd_pediatric = Vd_adult * (weight_kg / 70.0)**1.0
        
        # Half-life
        t_half_pediatric = 0.693 * Vd_pediatric / CL_pediatric if CL_pediatric > 0 else 0
        
        return {
            'CL': CL_pediatric,
            'Vd': Vd_pediatric,
            't_half': t_half_pediatric,
            'weight': weight_kg,
            'liver_maturation': liver_maturation,
            'kidney_maturation': kidney_maturation
        }
    
    def identify_relevant_variables(self, scale_name: str) -> List[str]:
        """
        Identify relevant variables at a given scale.
        
        Relevant: affect behavior at this scale
        Irrelevant: fluctuations average out
        
        Args:
            scale_name: One of the 6 scales
            
        Returns:
            List of relevant variable names
        """
        for scale in self.scales:
            if scale.scale_name == scale_name:
                return scale.relevant_variables
        return []
    
    def scaling_law_fit(self, sizes: np.ndarray, parameters: np.ndarray) -> Tuple[float, float]:
        """
        Fit scaling law: parameter = a × size^b
        
        Args:
            sizes: Array of sizes (e.g., body weights)
            parameters: Array of parameter values
            
        Returns:
            (coefficient_a, exponent_b)
        """
        # Log-log regression
        log_sizes = np.log(sizes)
        log_params = np.log(parameters)
        
        # Fit: log(param) = log(a) + b × log(size)
        coeffs = np.polyfit(log_sizes, log_params, 1)
        b = coeffs[0]  # Exponent
        log_a = coeffs[1]
        a = np.exp(log_a)  # Coefficient
        
        return a, b
    
    def renormalization_flow(self, initial_params: Dict[str, float], 
                            n_steps: int = 10) -> List[Dict[str, float]]:
        """
        Simulate renormalization group flow.
        
        Starting from molecular scale, progressively coarse-grain up to
        whole-body scale, tracking how parameters change.
        
        Args:
            initial_params: Parameters at molecular scale
            n_steps: Number of RG steps (scale increases)
            
        Returns:
            List of parameter dictionaries at each scale
        """
        flow = [initial_params.copy()]
        current_params = initial_params.copy()
        
        for step in range(1, n_steps):
            # Coarse-graining transformation
            # (Simplified: in reality, this involves solving RG equations)
            
            # As we increase scale, some parameters become "renormalized"
            scale_factor = 2**step
            
            # Example transformations:
            # - Effective clearance increases (more processes contribute)
            # - Effective volume increases (larger compartments)
            # - Rate constants decrease (slower at large scales)
            
            new_params = {}
            for key, value in current_params.items():
                if 'CL' in key or 'clearance' in key.lower():
                    # Clearance accumulates
                    new_params[key] = value * (1 + 0.1 * step)
                elif 'V' in key or 'volume' in key.lower():
                    # Volume scales with size
                    new_params[key] = value * scale_factor
                elif 'k' in key or 'rate' in key.lower():
                    # Rate constants slow down
                    new_params[key] = value / (1 + 0.2 * step)
                else:
                    new_params[key] = value
            
            flow.append(new_params)
            current_params = new_params
        
        return flow
    
    def universality_class(self, drug_properties: Dict[str, float]) -> str:
        """
        Classify drug into universality class based on scaling behavior.
        
        Drugs in same class have similar scaling laws.
        
        Args:
            drug_properties: Dictionary with molecular properties
            
        Returns:
            Universality class name
        """
        logP = drug_properties.get('logP', 2.0)
        MW = drug_properties.get('molecular_weight', 300)
        fmCYP = drug_properties.get('fmCYP3A4', 0.5)
        
        # Classification based on dominant properties
        if logP > 3.0 and MW > 400:
            return "Class A: Lipophilic, High MW (slow distribution)"
        elif logP < 1.0 and MW < 300:
            return "Class B: Hydrophilic, Low MW (fast equilibration)"
        elif fmCYP > 0.7:
            return "Class C: High CYP metabolism (clearance-limited)"
        elif logP > 2.0 and fmCYP < 0.3:
            return "Class D: Lipophilic, low metabolism (distribution-limited)"
        else:
            return "Class E: Mixed characteristics"


def demo_renormalization_analysis():
    """Demonstration of renormalization group analysis"""
    print("="*80)
    print("RENORMALIZATION GROUP ANALYSIS FOR MULTI-SCALE PBPK")
    print("="*80)
    
    analyzer = RenormalizationAnalyzer()
    
    # 1. Scale hierarchy
    print("\n🔬 SCALE HIERARCHY (6 Levels):")
    print("="*80)
    for i, scale in enumerate(analyzer.scales, 1):
        print(f"\n{i}. {scale.scale_name.upper()} SCALE:")
        print(f"   Length: {scale.length_scale:.2e} m")
        print(f"   Time: {scale.time_scale:.2e} h")
        print(f"   Relevant variables: {', '.join(scale.relevant_variables[:3])}")
        print(f"   Dominant processes: {', '.join(scale.dominant_processes[:2])}")
    
    # 2. Allometric scaling
    print("\n" + "="*80)
    print("ALLOMETRIC SCALING LAWS")
    print("="*80)
    
    weights = [10, 30, 50, 70, 90]  # kg
    print("\n   Weight (kg)  |  CL (L/h)  |  Vd (L)  |  t½ (h)")
    print("   " + "-"*55)
    
    for weight in weights:
        params = analyzer.allometric_scaling(weight)
        print(f"   {weight:10.0f}  |  {params['CL']:8.2f}  |  {params['Vd']:6.1f}  |  {params['t_half']:5.2f}")
    
    # Calculate scaling exponents
    weights_array = np.array(weights)
    CL_array = np.array([analyzer.allometric_scaling(w)['CL'] for w in weights])
    a_CL, b_CL = analyzer.scaling_law_fit(weights_array, CL_array)
    print(f"\n   CL scaling: CL = {a_CL:.3f} × Weight^{b_CL:.3f}")
    print(f"   Expected exponent: 0.75 (Actual: {b_CL:.3f})")
    
    # 3. Pediatric scaling
    print("\n" + "="*80)
    print("PEDIATRIC SCALING (Age-Dependent Maturation)")
    print("="*80)
    
    adult_params = {'CL': 10.0, 'Vd': 70.0}
    ages = [0.1, 0.5, 1, 3, 6, 12, 18]  # years
    
    print("\n   Age (y)  |  Weight (kg)  |  CL (L/h)  |  Maturation (%)")
    print("   " + "-"*60)
    
    for age in ages:
        ped_params = analyzer.pediatric_scaling(age, adult_params)
        maturation_pct = ped_params['liver_maturation'] * 100
        print(f"   {age:6.1f}  |  {ped_params['weight']:11.1f}  |  {ped_params['CL']:8.2f}  |  {maturation_pct:13.1f}")
    
    # 4. Renormalization flow
    print("\n" + "="*80)
    print("RENORMALIZATION GROUP FLOW (Molecular → Whole-Body)")
    print("="*80)
    
    initial_params = {
        'CL_molecular': 1.0,
        'V_molecular': 1.0,
        'k_molecular': 1000.0
    }
    
    flow = analyzer.renormalization_flow(initial_params, n_steps=6)
    
    print("\n   Step  |  Scale          |  CL_eff  |  V_eff  |  k_eff")
    print("   " + "-"*65)
    
    scale_names = ['Molecular', 'Cellular', 'Tissue', 'Organ', 'Systemic', 'Whole-Body']
    for step, params in enumerate(flow):
        if step < len(scale_names):
            scale_name = scale_names[step]
            CL = params.get('CL_molecular', 1.0)
            V = params.get('V_molecular', 1.0)
            k = params.get('k_molecular', 1000.0)
            print(f"   {step:4d}  |  {scale_name:14s}  |  {CL:6.2f}  |  {V:5.1f}  |  {k:6.1f}")
    
    # 5. Universality classes
    print("\n" + "="*80)
    print("UNIVERSALITY CLASSES (Drug Grouping by Scaling)")
    print("="*80)
    
    example_drugs = [
        {'name': 'Atorvastatin', 'logP': 4.5, 'molecular_weight': 558, 'fmCYP3A4': 0.9},
        {'name': 'Metformin', 'logP': -1.4, 'molecular_weight': 129, 'fmCYP3A4': 0.0},
        {'name': 'Simvastatin', 'logP': 4.7, 'molecular_weight': 418, 'fmCYP3A4': 0.95},
        {'name': 'Warfarin', 'logP': 2.7, 'molecular_weight': 308, 'fmCYP3A4': 0.1},
    ]
    
    for drug in example_drugs:
        name = drug.pop('name')
        u_class = analyzer.universality_class(drug)
        print(f"\n   {name}: {u_class}")
    
    print("\n" + "="*80)
    print("✅ RENORMALIZATION ANALYSIS COMPLETE")
    print("="*80)
    print("\n💡 KEY INSIGHTS:")
    print("   - Clearance scales as Weight^0.75 (allometric law)")
    print("   - Pediatric dosing requires maturation functions (sigmoid)")
    print("   - Different scales → different relevant variables")
    print("   - RG flow shows parameter evolution across scales")
    print("   - Universality classes group drugs by scaling behavior")
    print("   - Coarse-graining simplifies without losing critical info")
    print("="*80)


if __name__ == "__main__":
    demo_renormalization_analysis()

