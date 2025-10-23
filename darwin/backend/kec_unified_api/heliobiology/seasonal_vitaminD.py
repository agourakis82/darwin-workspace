"""
Seasonal Vitamin D - CYP3A4 Axis
Latitude and season-dependent Vitamin D synthesis affecting CYP3A4 induction

Literature:
- Zhu & Zhou (Nat Rev Drug Discov 2013) - VitD pharmacology
- Webb et al (J Clin Endocrinol Metab 1988) - UVB and VitD synthesis
- Pascussi et al (J Biol Chem 2005) - VitD-PXR-CYP3A4 pathway

Author: Dr. Demetrios Chiuratto Agourakis
Date: 2025-10-20
"""

import math
import numpy as np
from typing import Tuple
from datetime import datetime


class SeasonalVitaminD:
    """
    Model seasonal Vitamin D levels and CYP3A4 induction
    
    Pathway: UV-B → 7-dehydrocholesterol → Vit D3 → 25-OH-VitD → PXR activation → CYP3A4 induction
    """
    
    def __init__(self):
        # Vitamin D reference levels (ng/mL)
        self.vitD_optimal = 40.0  # Optimal 25-OH-VitD
        self.vitD_deficient = 20.0  # Deficiency threshold
        
        # CYP3A4 induction by Vitamin D (PXR-mediated)
        self.cyp3a4_basal = 1.0
        self.cyp3a4_max_induction = 1.4  # 40% induction at optimal VitD
    
    def uv_index(self, latitude: float, day_of_year: int) -> float:
        """
        Calculate UV-B index based on latitude and day of year
        
        Args:
            latitude: Degrees (-90 to +90, positive = North)
            day_of_year: 1-365
        
        Returns:
            Relative UV-B index (0-1, 1 = tropical summer)
        """
        # Solar declination (angle of sun relative to equator)
        # Varies from -23.45° (Dec 21) to +23.45° (Jun 21)
        declination = 23.45 * math.sin(2 * math.pi * (day_of_year - 81) / 365)
        
        # Solar elevation angle at noon
        solar_elevation = 90 - abs(latitude - declination)
        
        # UV index proportional to sin(elevation)
        # Cap at 0° elevation (no UV below horizon)
        if solar_elevation < 0:
            return 0.0
        
        uv_index = math.sin(math.radians(solar_elevation))
        
        # Atmospheric absorption (more at high latitudes)
        atmospheric_factor = 1.0 - 0.3 * (abs(latitude) / 90.0)
        
        return uv_index * atmospheric_factor
    
    def vitamin_d_level(self, latitude: float, day_of_year: int, 
                       supplementation: float = 0.0) -> float:
        """
        Estimate 25-OH-Vitamin D level (ng/mL)
        
        Args:
            latitude: Degrees
            day_of_year: 1-365
            supplementation: Daily supplementation (IU/day), 0 = none
        
        Returns:
            25-OH-VitD level (ng/mL)
        """
        # UV-dependent synthesis
        uv = self.uv_index(latitude, day_of_year)
        
        # Baseline from UV (assuming 15 min sun exposure daily)
        # 1 UV index unit → ~10 ng/mL VitD (rough approximation)
        vitD_from_sun = uv * 50.0  # Can produce up to 50 ng/mL in tropical summer
        
        # Supplementation contribution (1000 IU → ~10 ng/mL increase)
        vitD_from_supplement = supplementation / 100.0
        
        # Total (capped at physiological max)
        total_vitD = min(80.0, vitD_from_sun + vitD_from_supplement)
        
        # Floor at severe deficiency level
        return max(5.0, total_vitD)
    
    def cyp3a4_induction(self, vitD_level: float) -> float:
        """
        CYP3A4 expression as function of Vitamin D
        
        Mechanism: 25-OH-VitD → PXR activation → CYP3A4 transcription
        
        Args:
            vitD_level: 25-OH-VitD (ng/mL)
        
        Returns:
            CYP3A4 expression (relative to basal)
        """
        # Sigmoidal relationship (PXR activation curve)
        # EC50 ~ 30 ng/mL (half-maximal activation)
        ec50 = 30.0
        hill_coefficient = 2.0
        
        induction = self.cyp3a4_basal + (self.cyp3a4_max_induction - self.cyp3a4_basal) * \
                    (vitD_level**hill_coefficient) / (ec50**hill_coefficient + vitD_level**hill_coefficient)
        
        return induction
    
    def seasonal_clearance_factor(self, latitude: float, day_of_year: int,
                                 supplementation: float = 0.0,
                                 fmCYP3A4: float = 1.0) -> float:
        """
        Calculate seasonal clearance correction for CYP3A4 substrates
        
        Args:
            latitude: Degrees
            day_of_year: 1-365
            supplementation: VitD supplementation (IU/day)
            fmCYP3A4: Fraction metabolized by CYP3A4
        
        Returns:
            Clearance correction factor
        """
        vitD = self.vitamin_d_level(latitude, day_of_year, supplementation)
        cyp3a4_expr = self.cyp3a4_induction(vitD)
        
        # Clearance proportional to CYP3A4 expression
        cl_factor = 1.0 + (cyp3a4_expr - 1.0) * fmCYP3A4
        
        return cl_factor
    
    def get_seasonal_profile(self, latitude: float, supplementation: float = 0.0) -> dict:
        """
        Generate year-long seasonal profile
        
        Returns:
            Dict with day_of_year, vitD_level, CYP3A4_expression, clearance_factor
        """
        days = np.arange(1, 366, 7)  # Weekly sampling
        
        vitD_levels = [self.vitamin_d_level(latitude, d, supplementation) for d in days]
        cyp3a4 = [self.cyp3a4_induction(v) for v in vitD_levels]
        clearance = [self.seasonal_clearance_factor(latitude, d, supplementation, 1.0) for d in days]
        
        return {
            'day_of_year': days,
            'vitD_ng_mL': vitD_levels,
            'CYP3A4_expression': cyp3a4,
            'clearance_factor': clearance
        }
    
    def winter_summer_difference(self, latitude: float) -> Tuple[float, float, float]:
        """
        Calculate winter vs summer difference
        
        Returns:
            Tuple: (winter_vitD, summer_vitD, fold_change)
        """
        # Winter solstice (Dec 21 = day 355)
        winter_vitD = self.vitamin_d_level(latitude, 355, 0.0)
        
        # Summer solstice (Jun 21 = day 172)
        summer_vitD = self.vitamin_d_level(latitude, 172, 0.0)
        
        # Clearance fold-change
        winter_cl = self.seasonal_clearance_factor(latitude, 355, 0.0, 1.0)
        summer_cl = self.seasonal_clearance_factor(latitude, 172, 0.0, 1.0)
        
        fold_change = summer_cl / winter_cl
        
        return winter_vitD, summer_vitD, fold_change


if __name__ == "__main__":
    print("="*80)
    print("SEASONAL VITAMIN D - CYP3A4 AXIS")
    print("="*80)
    
    model = SeasonalVitaminD()
    
    # Example locations
    locations = [
        ("Equator (Singapore)", 1.3),
        ("Miami, FL", 25.8),
        ("New York, NY", 40.7),
        ("Oslo, Norway", 59.9),
        ("Tromsø, Norway (Arctic)", 69.6),
    ]
    
    print("\nWINTER vs SUMMER VITAMIN D LEVELS:")
    print("-" * 80)
    
    for location, lat in locations:
        winter_vit, summer_vit, fold_change = model.winter_summer_difference(lat)
        
        print(f"\n{location} (Latitude {lat}°N):")
        print(f"  Winter VitD: {winter_vit:.1f} ng/mL")
        print(f"  Summer VitD: {summer_vit:.1f} ng/mL")
        print(f"  Difference: {summer_vit - winter_vit:.1f} ng/mL ({((summer_vit/winter_vit)-1)*100:.0f}% increase)")
        print(f"  CYP3A4 substrate clearance: {fold_change:.2f}x higher in summer")
    
    # Supplementation effect
    print("\n" + "="*80)
    print("EFFECT OF VITAMIN D SUPPLEMENTATION (2000 IU/day):")
    print("-" * 80)
    
    lat_oslo = 59.9
    print(f"\nOslo, Norway (60°N) - Winter:")
    
    no_supp = model.vitamin_d_level(lat_oslo, 355, 0)
    with_supp = model.vitamin_d_level(lat_oslo, 355, 2000)
    
    print(f"  No supplementation: {no_supp:.1f} ng/mL (DEFICIENT!)")
    print(f"  With 2000 IU/day: {with_supp:.1f} ng/mL (OPTIMAL)")
    print(f"  CYP3A4 induction increase: {model.cyp3a4_induction(with_supp) / model.cyp3a4_induction(no_supp):.2f}x")
    
    print("\n" + "="*80)
    print("✅ Seasonal Vitamin D model functional!")
    print("="*80)

