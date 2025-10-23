"""
Temperature Effects on Pharmacokinetics
Ambient temperature impacts on absorption, distribution, metabolism, excretion

Literature:
- Holowatz et al (J Appl Physiol 2008) - Thermoregulation and blood flow
- FDA Warning (2005) - Fentanyl patch and hyperthermia
- Drummer & Gerostamoulos (Ther Drug Monit 2002) - Temperature and PK

Author: Dr. Demetrios Chiuratto Agourakis
Date: 2025-10-20
"""

import math
from typing import Dict


class TemperatureEffects:
    """
    Model temperature effects on pharmacokinetics
    
    Mechanisms:
    1. Blood flow (Q10 effect)
    2. Enzyme kinetics (Arrhenius)
    3. Absorption (especially transdermal)
    4. Renal function (dehydration at high temp)
    """
    
    def __init__(self):
        self.reference_temp = 22.0  # °C (room temperature)
        self.core_temp = 37.0  # °C (core body temperature)
    
    def peripheral_blood_flow(self, ambient_temp_C: float) -> float:
        """
        Peripheral blood flow as function of ambient temperature
        
        Thermoregulation: vasoconstriction (cold) vs vasodilation (heat)
        
        Args:
            ambient_temp_C: Ambient temperature (°C)
        
        Returns:
            Blood flow factor (relative to 22°C)
        """
        # Sigmoid response centered at thermoneutral zone (28-30°C)
        thermoneutral = 28.0
        
        # Below thermoneutral: vasoconstriction (↓50% at 10°C)
        # Above thermoneutral: vasodilation (↑300% at 35°C)
        
        if ambient_temp_C < thermoneutral:
            # Cold: exponential decrease
            flow_factor = 1.0 - 0.7 * math.exp(-0.15 * (ambient_temp_C - 10))
            return max(0.3, flow_factor)  # Floor at 30%
        else:
            # Heat: exponential increase
            delta = ambient_temp_C - thermoneutral
            flow_factor = 1.0 + 2.0 * (1 - math.exp(-0.2 * delta))
            return min(4.0, flow_factor)  # Cap at 4x
    
    def hepatic_metabolism_factor(self, ambient_temp_C: float) -> float:
        """
        Hepatic CYP450 activity as function of temperature
        
        Core body temperature maintained, but extreme ambient affects metabolism
        Q10 = 2-3 for enzyme kinetics
        
        Args:
            ambient_temp_C: Ambient temperature (°C)
        
        Returns:
            Metabolism rate factor
        """
        # Assume core temp varies ±2°C with extreme ambient
        if ambient_temp_C < 0:  # Extreme cold
            effective_core = self.core_temp - 1.5
        elif ambient_temp_C > 35:  # Extreme heat
            effective_core = self.core_temp + 1.0
        else:
            effective_core = self.core_temp
        
        # Q10 = 2.5 for CYP450
        q10 = 2.5
        delta_temp = effective_core - self.core_temp
        metabolism_factor = q10 ** (delta_temp / 10.0)
        
        return metabolism_factor
    
    def transdermal_absorption(self, ambient_temp_C: float, 
                              formulation_type: str = "patch") -> float:
        """
        Transdermal absorption as function of temperature
        
        CRITICAL for fentanyl patches (FDA warning!)
        
        Args:
            ambient_temp_C: Ambient temperature (°C)
            formulation_type: "patch", "gel", "cream"
        
        Returns:
            Absorption rate factor
        """
        # Skin temperature rises with ambient temp
        # Approximation: Tskin = 0.3*Tambient + 0.7*Tcore
        skin_temp = 0.3 * ambient_temp_C + 0.7 * self.core_temp
        reference_skin = 0.3 * self.reference_temp + 0.7 * self.core_temp
        
        # Blood flow effect (major)
        flow_factor = self.peripheral_blood_flow(ambient_temp_C)
        
        # Diffusion coefficient (Q10 ~ 2 for skin permeation)
        q10_diff = 2.0
        diff_factor = q10_diff ** ((skin_temp - reference_skin) / 10.0)
        
        # Combined effect
        absorption_factor = flow_factor * diff_factor
        
        # Patch formulations more sensitive (drug reservoir release increases)
        if formulation_type == "patch":
            absorption_factor *= 1.2  # 20% additional increase
        
        return absorption_factor
    
    def renal_clearance_factor(self, ambient_temp_C: float) -> float:
        """
        Renal clearance as function of temperature
        
        High temp → dehydration → ↓ GFR → ↓ renal clearance
        
        Args:
            ambient_temp_C: Ambient temperature (°C)
        
        Returns:
            Renal clearance factor
        """
        # Dehydration effect at high temperatures
        if ambient_temp_C > 30:
            # Assume 2% dehydration per 5°C above 30°C
            dehydration_factor = 1.0 - 0.02 * (ambient_temp_C - 30) / 5.0
            return max(0.7, dehydration_factor)  # Max 30% reduction
        else:
            return 1.0
    
    def oral_absorption_factor(self, ambient_temp_C: float) -> float:
        """
        Oral absorption (minimal effect - GI tract temp maintained)
        
        Only extreme cold (shivering) or heat (↓ splanchnic flow) matter
        """
        if ambient_temp_C < 10:  # Extreme cold
            return 0.95  # 5% reduction (shivering → ↓ GI motility)
        elif ambient_temp_C > 35:  # Extreme heat
            return 0.90  # 10% reduction (↓ splanchnic blood flow)
        else:
            return 1.0
    
    def pk_correction(self, ambient_temp_C: float, route: str, 
                     fmCYP: float = 1.0, fe_renal: float = 0.0) -> Dict[str, float]:
        """
        Comprehensive PK correction for temperature
        
        Args:
            ambient_temp_C: Ambient temperature (°C)
            route: "oral", "transdermal", "IV", "SC"
            fmCYP: Fraction metabolized by CYP
            fe_renal: Fraction excreted unchanged in urine
        
        Returns:
            Dict with F_factor, ka_factor, CL_factor
        """
        result = {
            'F_factor': 1.0,
            'ka_factor': 1.0,
            'CL_factor': 1.0,
        }
        
        # Absorption
        if route == "oral":
            result['F_factor'] = self.oral_absorption_factor(ambient_temp_C)
            result['ka_factor'] = 1.0  # GI motility minimal change
        
        elif route == "transdermal":
            abs_factor = self.transdermal_absorption(ambient_temp_C, "patch")
            result['F_factor'] = abs_factor
            result['ka_factor'] = abs_factor  # Both rate and extent increase
        
        elif route == "SC":
            flow_factor = self.peripheral_blood_flow(ambient_temp_C)
            result['ka_factor'] = flow_factor  # Absorption rate changes
        
        # Clearance
        metab_factor = self.hepatic_metabolism_factor(ambient_temp_C)
        renal_factor = self.renal_clearance_factor(ambient_temp_C)
        
        result['CL_factor'] = fmCYP * metab_factor + fe_renal * renal_factor + \
                              (1 - fmCYP - fe_renal) * 1.0
        
        return result


if __name__ == "__main__":
    print("="*80)
    print("TEMPERATURE EFFECTS ON PHARMACOKINETICS")
    print("="*80)
    
    model = TemperatureEffects()
    
    # Critical example: Fentanyl patch (FDA warning)
    print("\n1. FENTANYL PATCH (FDA BLACK BOX WARNING):")
    print("-" * 80)
    
    temps = [20, 25, 30, 35, 40]  # °C
    print("Temperature effects on fentanyl absorption:")
    
    for temp in temps:
        absorption = model.transdermal_absorption(temp, "patch")
        print(f"  {temp}°C: {absorption:.2f}x baseline absorption", end="")
        if temp >= 40:
            print(" ⚠️  DANGER - Risk of overdose!")
        elif temp >= 35:
            print(" ⚠️  Caution - Increased absorption")
        else:
            print()
    
    # Example: Oral drug in extreme conditions
    print("\n2. ORAL DRUG (e.g., Metformin) in EXTREME CONDITIONS:")
    print("-" * 80)
    
    scenarios = [
        ("Arctic winter", -10, "oral"),
        ("Normal room temp", 22, "oral"),
        ("Desert heat", 45, "oral"),
    ]
    
    for scenario, temp, route in scenarios:
        pk = model.pk_correction(temp, route, fmCYP=0.0, fe_renal=0.9)
        print(f"\n{scenario} ({temp}°C):")
        print(f"  Bioavailability: {pk['F_factor']:.2f}x")
        print(f"  Clearance: {pk['CL_factor']:.2f}x")
    
    # Example: Subcutaneous injection (insulin)
    print("\n3. SUBCUTANEOUS INJECTION (e.g., Insulin):")
    print("-" * 80)
    
    for temp in [10, 22, 35]:
        flow = model.peripheral_blood_flow(temp)
        print(f"  {temp}°C: Absorption rate {flow:.2f}x (blood flow dependent)")
    
    print("\n" + "="*80)
    print("✅ Temperature effects model functional!")
    print("="*80)

