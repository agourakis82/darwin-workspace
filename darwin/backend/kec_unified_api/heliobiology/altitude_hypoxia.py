"""
Altitude & Hypoxia Effects on Drug Metabolism
Atmospheric pressure and PO2 effects on CYP450 and pharmacokinetics

Literature:
- Richalet et al (High Alt Med Biol 2012) - Altitude physiology
- Foti & Wagenaar (Pharmacotherapy 2006) - Drug metabolism at altitude
- Tobin et al (High Alt Med Biol 2018) - Theophylline at altitude

Author: Dr. Demetrios Chiuratto Agourakis
Date: 2025-10-20
"""

import math
from typing import Dict, Tuple


class AltitudeHypoxia:
    """
    Model altitude effects on pharmacokinetics
    
    Mechanisms:
    1. Hypoxia → HIF-1α → CYP450 downregulation
    2. Polycythemia → increased protein binding
    3. Hypoxia-induced diuresis → enhanced renal clearance
    4. Pulmonary function → inhaled drug absorption
    """
    
    def __init__(self):
        self.sea_level_pressure = 101.325  # kPa
        self.sea_level_po2 = 21.0  # kPa (21% of 101.325)
    
    def barometric_pressure(self, altitude_m: float) -> float:
        """
        Calculate barometric pressure at altitude
        
        Barometric formula: P = P0 * exp(-Mg*h / RT)
        
        Args:
            altitude_m: Altitude in meters above sea level
        
        Returns:
            Barometric pressure (kPa)
        """
        # Simplified barometric formula
        # P = P0 * (1 - 0.0065*h / 288.15)^5.255
        pressure = self.sea_level_pressure * (1 - 0.0065 * altitude_m / 288.15) ** 5.255
        
        return max(30.0, pressure)  # Floor at ~9000m (Mt Everest ~33 kPa)
    
    def partial_pressure_o2(self, altitude_m: float) -> float:
        """
        Calculate partial pressure of oxygen (PO2)
        
        Args:
            altitude_m: Altitude in meters
        
        Returns:
            PO2 (kPa)
        """
        pressure = self.barometric_pressure(altitude_m)
        po2 = 0.21 * pressure  # O2 is 21% of atmosphere
        
        return po2
    
    def arterial_o2_saturation(self, altitude_m: float) -> float:
        """
        Arterial oxygen saturation (SaO2) at altitude
        
        Oxyhemoglobin dissociation curve (sigmoid)
        
        Args:
            altitude_m: Altitude in meters
        
        Returns:
            SaO2 (fraction, 0-1)
        """
        po2 = self.partial_pressure_o2(altitude_m)
        
        # Sigmoid oxyhemoglobin dissociation curve
        # P50 = 3.6 kPa (PO2 at 50% saturation)
        p50 = 3.6
        hill = 2.7  # Hill coefficient
        
        sao2 = po2**hill / (p50**hill + po2**hill)
        
        return sao2
    
    def hif1alpha_activation(self, altitude_m: float) -> float:
        """
        HIF-1α (hypoxia-inducible factor) activation
        
        HIF-1α regulates gene expression under hypoxia
        → Downregulates CYP450
        
        Args:
            altitude_m: Altitude in meters
        
        Returns:
            HIF-1α activation (relative to sea level, 1.0 = baseline)
        """
        sao2 = self.arterial_o2_saturation(altitude_m)
        
        # HIF-1α inversely related to O2
        # Significant activation below 90% SaO2 (~2500m)
        if sao2 > 0.95:  # Normal
            return 1.0
        else:
            # Exponential increase as O2 drops
            hif_activation = 1.0 + 5.0 * (1 - sao2 / 0.95)
            return min(6.0, hif_activation)  # Cap at 6x
    
    def cyp450_expression(self, altitude_m: float, fmCYP: float = 1.0) -> float:
        """
        CYP450 expression at altitude
        
        Hypoxia → HIF-1α → CYP450 downregulation (20-40% at >2500m)
        
        Args:
            altitude_m: Altitude in meters
            fmCYP: Fraction metabolized by CYP
        
        Returns:
            CYP expression (relative to sea level)
        """
        hif = self.hif1alpha_activation(altitude_m)
        
        # CYP450 inversely related to HIF-1α
        # max 40% reduction at extreme altitude
        cyp_suppression = 0.40 * (hif - 1.0) / 5.0  # 5.0 is max HIF-1α - 1
        cyp_expression = 1.0 - min(0.40, cyp_suppression)
        
        return cyp_expression
    
    def hematocrit_increase(self, altitude_m: float) -> float:
        """
        Hematocrit (Hct) increase due to polycythemia
        
        Chronic altitude → erythropoiesis → ↑ Hct → ↑ protein binding
        
        Args:
            altitude_m: Altitude in meters
        
        Returns:
            Hematocrit (fraction, normal = 0.45)
        """
        # Acute (weeks) vs chronic (months) acclimatization
        # Assume chronic for this model
        
        if altitude_m < 1500:
            return 0.45  # Normal
        
        # Linear increase: ~0.01 per 500m above 1500m
        hct_increase = 0.01 * (altitude_m - 1500) / 500.0
        hct = 0.45 + hct_increase
        
        return min(0.60, hct)  # Cap at 60% (extreme polycythemia)
    
    def protein_binding_change(self, altitude_m: float, baseline_fu: float) -> float:
        """
        Free fraction change due to increased hematocrit
        
        ↑ Hct → ↑ blood proteins → ↓ free fraction (fu)
        
        Args:
            altitude_m: Altitude in meters
            baseline_fu: Baseline free fraction at sea level
        
        Returns:
            Free fraction at altitude
        """
        hct = self.hematocrit_increase(altitude_m)
        hct_baseline = 0.45
        
        # Approximate: fu ∝ 1 / (1 + Hct)
        fu_altitude = baseline_fu * (1 + hct_baseline) / (1 + hct)
        
        return fu_altitude
    
    def renal_clearance_change(self, altitude_m: float) -> float:
        """
        Renal clearance at altitude
        
        Hypoxia → diuresis → ↑ GFR → ↑ renal clearance (initially)
        Chronic → may normalize
        
        Args:
            altitude_m: Altitude in meters
        
        Returns:
            Renal clearance factor
        """
        if altitude_m < 2000:
            return 1.0
        
        # Acute altitude: 20% increase in GFR
        # Assume acute response for this model
        increase = 0.20 * (altitude_m - 2000) / 3000.0
        
        return 1.0 + min(0.20, increase)
    
    def pulmonary_absorption(self, altitude_m: float) -> float:
        """
        Pulmonary drug absorption (inhalers)
        
        ↓ Barometric pressure → ↓ drug delivery to lungs
        
        Args:
            altitude_m: Altitude in meters
        
        Returns:
            Absorption factor (relative to sea level)
        """
        pressure = self.barometric_pressure(altitude_m)
        pressure_ratio = pressure / self.sea_level_pressure
        
        # Absorption roughly proportional to pressure (drug dispersion)
        return pressure_ratio
    
    def clearance_correction(self, altitude_m: float, 
                            fmCYP: float = 1.0, 
                            fe_renal: float = 0.0) -> float:
        """
        Total clearance correction at altitude
        
        Args:
            altitude_m: Altitude in meters
            fmCYP: Fraction metabolized by CYP
            fe_renal: Fraction excreted renally
        
        Returns:
            Clearance correction factor
        """
        cyp_expr = self.cyp450_expression(altitude_m, fmCYP)
        renal_factor = self.renal_clearance_change(altitude_m)
        
        cl_total = fmCYP * cyp_expr + fe_renal * renal_factor + \
                   (1 - fmCYP - fe_renal) * 1.0
        
        return cl_total
    
    def get_altitude_profile(self) -> Dict:
        """
        Generate altitude profile (0-5000m)
        """
        altitudes = [0, 1000, 2000, 2500, 3000, 4000, 5000]
        
        return {
            'altitude_m': altitudes,
            'pressure_kPa': [self.barometric_pressure(a) for a in altitudes],
            'PO2_kPa': [self.partial_pressure_o2(a) for a in altitudes],
            'SaO2': [self.arterial_o2_saturation(a) for a in altitudes],
            'HIF1alpha': [self.hif1alpha_activation(a) for a in altitudes],
            'CYP450': [self.cyp450_expression(a) for a in altitudes],
            'Hematocrit': [self.hematocrit_increase(a) for a in altitudes],
        }


if __name__ == "__main__":
    print("="*80)
    print("ALTITUDE & HYPOXIA EFFECTS ON PHARMACOKINETICS")
    print("="*80)
    
    model = AltitudeHypoxia()
    
    # Famous altitude locations
    locations = [
        ("Sea level", 0),
        ("Denver, CO", 1609),
        ("La Paz, Bolivia", 3640),
        ("Cusco, Peru", 3400),
        ("Lhasa, Tibet", 3656),
        ("Mt. Everest Base Camp", 5364),
    ]
    
    print("\nPHYSIOLOGICAL CHANGES AT ALTITUDE:")
    print("-" * 80)
    
    for location, alt in locations:
        pressure = model.barometric_pressure(alt)
        po2 = model.partial_pressure_o2(alt)
        sao2 = model.arterial_o2_saturation(alt)
        cyp = model.cyp450_expression(alt)
        hct = model.hematocrit_increase(alt)
        
        print(f"\n{location} ({alt}m):")
        print(f"  Barometric pressure: {pressure:.1f} kPa ({pressure/model.sea_level_pressure*100:.0f}% of sea level)")
        print(f"  PO2: {po2:.1f} kPa")
        print(f"  SaO2: {sao2*100:.1f}%", end="")
        if sao2 < 0.90:
            print(" ⚠️  HYPOXEMIA")
        else:
            print()
        print(f"  CYP450 activity: {cyp*100:.0f}% of sea level")
        print(f"  Hematocrit: {hct*100:.0f}%")
    
    # Drug examples
    print("\n" + "="*80)
    print("DRUG EXAMPLES AT ALTITUDE:")
    print("="*80)
    
    # Theophylline (narrow therapeutic index, CYP1A2)
    print("\n1. THEOPHYLLINE (Asthma) at La Paz (3640m):")
    print("-" * 80)
    
    cl_sea = 1.0
    cl_altitude = model.clearance_correction(3640, fmCYP=0.90, fe_renal=0.10)
    
    print(f"  Clearance at sea level: 1.00x")
    print(f"  Clearance at altitude: {cl_altitude:.2f}x")
    print(f"  ⚠️  Dose adjustment: {1/cl_altitude:.2f}x (REDUCE dose by {(1-cl_altitude)*100:.0f}%)")
    
    # Inhaler
    print("\n2. ALBUTEROL INHALER at altitude:")
    print("-" * 80)
    
    for loc, alt in [("Denver", 1609), ("Cusco", 3400), ("Everest BC", 5364)]:
        absorption = model.pulmonary_absorption(alt)
        print(f"  {loc} ({alt}m): {absorption*100:.0f}% of sea level absorption")
    
    print("\n" + "="*80)
    print("✅ Altitude & hypoxia model functional!")
    print("="*80)

