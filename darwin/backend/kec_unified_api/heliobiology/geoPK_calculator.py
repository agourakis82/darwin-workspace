"""
Geographic Pharmacokinetics Calculator
Main interface for heliobiological PBPK corrections

Integrates:
- Circadian rhythms
- Seasonal variations (Vitamin D)
- Temperature effects
- Altitude/hypoxia

Author: Dr. Demetrios Chiuratto Agourakis
Date: 2025-10-20
"""

from datetime import datetime
from typing import Dict, Optional
from dataclasses import dataclass

try:
    from .circadian_clock import CircadianClock, CircadianParameters
    from .seasonal_vitaminD import SeasonalVitaminD
    from .temperature_effects import TemperatureEffects
    from .altitude_hypoxia import AltitudeHypoxia
except ImportError:
    from circadian_clock import CircadianClock, CircadianParameters
    from seasonal_vitaminD import SeasonalVitaminD
    from temperature_effects import TemperatureEffects
    from altitude_hypoxia import AltitudeHypoxia


@dataclass
class PatientLocation:
    """Patient location and timing"""
    latitude: float  # Degrees (-90 to +90, + = North)
    longitude: float  # Degrees (-180 to +180, + = East)
    altitude_m: float  # Meters above sea level
    datetime_local: datetime  # Local time
    ambient_temp_C: Optional[float] = None  # If known


@dataclass
class DrugProperties:
    """Drug pharmacokinetic properties"""
    name: str
    route: str = "oral"  # oral, IV, transdermal, SC, inhaled
    
    # CYP metabolism
    fmCYP3A4: float = 0.0
    fmCYP2D6: float = 0.0
    fmCYP2C9: float = 0.0
    fmCYP2C19: float = 0.0
    fmCYP1A2: float = 0.0
    
    # Renal excretion
    fe_renal: float = 0.0
    
    # Transporters
    is_pgp_substrate: bool = False
    is_cyp3a4_first_pass: bool = False
    
    # Other
    baseline_fu: float = 0.1  # Free fraction (for protein binding)


@dataclass
class HelioPKCorrection:
    """Complete heliobiological PK correction"""
    # Individual corrections
    circadian_CL: float
    circadian_F: float
    seasonal_CL: float
    temperature_CL: float
    temperature_F: float
    altitude_CL: float
    altitude_F: float
    
    # Combined corrections
    total_CL_factor: float
    total_F_factor: float
    
    # Recommendations
    dose_adjustment: float  # Recommended dose as % of standard
    timing_recommendation: str
    warnings: list


class GeoPKCalculator:
    """
    Geographic Pharmacokinetics Calculator
    
    Main interface for heliobiological corrections
    """
    
    def __init__(self):
        self.circadian = CircadianClock()
        self.seasonal = SeasonalVitaminD()
        self.temperature = TemperatureEffects()
        self.altitude = AltitudeHypoxia()
    
    def calculate_corrections(self,
                            location: PatientLocation,
                            drug: DrugProperties,
                            vitD_supplementation: float = 0.0,
                            chronotype: str = "intermediate") -> HelioPKCorrection:
        """
        Calculate comprehensive heliobiological PK corrections
        
        Args:
            location: Patient location and timing
            drug: Drug properties
            vitD_supplementation: Vitamin D supplementation (IU/day)
            chronotype: Patient chronotype
        
        Returns:
            Complete correction factors
        """
        # Extract time components
        hour_of_day = location.datetime_local.hour + location.datetime_local.minute / 60.0
        day_of_year = location.datetime_local.timetuple().tm_yday
        
        # Set chronotype
        self.circadian.params.chronotype = chronotype
        
        # 1. CIRCADIAN CORRECTIONS
        fm_cyp_dict = {
            'CYP3A4': drug.fmCYP3A4,
            'CYP2D6': drug.fmCYP2D6,
            'CYP2C9': drug.fmCYP2C9,
            'CYP2C19': drug.fmCYP2C19,
            'CYP1A2': drug.fmCYP1A2,
        }
        
        circadian_CL = self.circadian.clearance_correction(hour_of_day, fm_cyp_dict)
        circadian_F = self.circadian.bioavailability_correction(
            hour_of_day, drug.is_pgp_substrate, drug.is_cyp3a4_first_pass
        )
        
        # 2. SEASONAL CORRECTIONS
        seasonal_CL = self.seasonal.seasonal_clearance_factor(
            location.latitude, day_of_year, vitD_supplementation, drug.fmCYP3A4
        )
        
        # 3. TEMPERATURE CORRECTIONS
        temp_C = location.ambient_temp_C if location.ambient_temp_C is not None else 22.0
        
        temp_pk = self.temperature.pk_correction(
            temp_C, drug.route, 
            sum(fm_cyp_dict.values()), drug.fe_renal
        )
        temperature_CL = temp_pk['CL_factor']
        temperature_F = temp_pk['F_factor']
        
        # 4. ALTITUDE CORRECTIONS
        altitude_CL = self.altitude.clearance_correction(
            location.altitude_m, sum(fm_cyp_dict.values()), drug.fe_renal
        )
        
        altitude_F = 1.0
        if drug.route == "inhaled":
            altitude_F = self.altitude.pulmonary_absorption(location.altitude_m)
        
        # 5. COMBINED CORRECTIONS
        total_CL = circadian_CL * seasonal_CL * temperature_CL * altitude_CL
        total_F = circadian_F * temperature_F * altitude_F
        
        # 6. DOSE ADJUSTMENT
        # Dose should be inversely proportional to bioavailability × 1/clearance
        # (to maintain same exposure)
        dose_adjustment = 1.0 / (total_F * (1.0 / total_CL))
        
        # 7. TIMING RECOMMENDATION
        timing_rec = self._get_timing_recommendation(hour_of_day, drug.name)
        
        # 8. WARNINGS
        warnings = self._generate_warnings(
            location, drug, temp_C, 
            circadian_CL, seasonal_CL, temperature_F, altitude_F
        )
        
        return HelioPKCorrection(
            circadian_CL=circadian_CL,
            circadian_F=circadian_F,
            seasonal_CL=seasonal_CL,
            temperature_CL=temperature_CL,
            temperature_F=temperature_F,
            altitude_CL=altitude_CL,
            altitude_F=altitude_F,
            total_CL_factor=total_CL,
            total_F_factor=total_F,
            dose_adjustment=dose_adjustment,
            timing_recommendation=timing_rec,
            warnings=warnings
        )
    
    def _get_timing_recommendation(self, current_hour: float, drug_name: str) -> str:
        """Get timing recommendation"""
        # Check chronopharma database
        try:
            from .chronopharma_database import ChronopharmaDatabase
        except ImportError:
            from chronopharma_database import ChronopharmaDatabase
        
        chrono_data = ChronopharmaDatabase.get_recommendation(drug_name)
        
        if chrono_data and chrono_data.specific_hour:
            optimal = chrono_data.specific_hour
            if abs(current_hour - optimal) > 2:
                return f"⚠️  Optimal time: {optimal:.0f}h (current: {current_hour:.1f}h)"
        
        return "✓ Current timing acceptable"
    
    def _generate_warnings(self, location, drug, temp_C, 
                          circ_CL, seas_CL, temp_F, alt_F) -> list:
        """Generate safety warnings"""
        warnings = []
        
        # Extreme CL reduction (toxicity risk)
        total_CL = circ_CL * seas_CL
        if total_CL < 0.6:
            warnings.append("⚠️  TOXICITY RISK: Clearance reduced >40%. Consider dose reduction.")
        
        # Extreme temperature (fentanyl)
        if drug.route == "transdermal" and temp_C > 38:
            warnings.append("🔥 DANGER: High temperature + transdermal = overdose risk! Remove patch if fever.")
        
        # Extreme altitude (inhalers)
        if drug.route == "inhaled" and alt_F < 0.7:
            warnings.append(f"⛰️  ALTITUDE: Inhaler absorption {alt_F*100:.0f}%. Consider dose increase or nebulizer.")
        
        # Winter + high latitude (vitamin D)
        if location.latitude > 50 and location.datetime_local.month in [11, 12, 1, 2]:
            if drug.fmCYP3A4 > 0.5:
                warnings.append("❄️  WINTER: Consider Vitamin D supplementation (affects CYP3A4).")
        
        return warnings
    
    def generate_report(self, location: PatientLocation, drug: DrugProperties) -> str:
        """Generate comprehensive report"""
        correction = self.calculate_corrections(location, drug)
        
        report = []
        report.append("="*80)
        report.append(f"HELIOBIOLOGICAL PHARMACOKINETICS REPORT")
        report.append("="*80)
        report.append(f"\nDrug: {drug.name}")
        report.append(f"Route: {drug.route}")
        report.append(f"\nLocation: {location.latitude:.2f}°, {location.longitude:.2f}°")
        report.append(f"Altitude: {location.altitude_m:.0f}m")
        report.append(f"Date/Time: {location.datetime_local.strftime('%Y-%m-%d %H:%M')}")
        report.append(f"Temperature: {location.ambient_temp_C}°C" if location.ambient_temp_C else "Temperature: Not specified")
        
        report.append("\n" + "-"*80)
        report.append("INDIVIDUAL CORRECTIONS:")
        report.append("-"*80)
        report.append(f"Circadian (time of day):   CL = {correction.circadian_CL:.2f}x,  F = {correction.circadian_F:.2f}x")
        report.append(f"Seasonal (vitamin D):      CL = {correction.seasonal_CL:.2f}x")
        report.append(f"Temperature:               CL = {correction.temperature_CL:.2f}x,  F = {correction.temperature_F:.2f}x")
        report.append(f"Altitude:                  CL = {correction.altitude_CL:.2f}x,  F = {correction.altitude_F:.2f}x")
        
        report.append("\n" + "-"*80)
        report.append("COMBINED EFFECT:")
        report.append("-"*80)
        report.append(f"Total Clearance Factor:        {correction.total_CL_factor:.2f}x")
        report.append(f"Total Bioavailability Factor:  {correction.total_F_factor:.2f}x")
        report.append(f"\n>>> DOSE ADJUSTMENT: {correction.dose_adjustment:.2f}x standard dose <<<")
        
        report.append("\n" + "-"*80)
        report.append("RECOMMENDATIONS:")
        report.append("-"*80)
        report.append(f"Timing: {correction.timing_recommendation}")
        
        if correction.warnings:
            report.append("\n⚠️  WARNINGS:")
            for warning in correction.warnings:
                report.append(f"  {warning}")
        else:
            report.append("\n✓ No warnings")
        
        report.append("\n" + "="*80)
        
        return "\n".join(report)


# Example usage
if __name__ == "__main__":
    calc = GeoPKCalculator()
    
    # Example 1: Simvastatin in Oslo, winter evening
    print("EXAMPLE 1: Simvastatin in Oslo (Norway), Winter Evening")
    print("="*80)
    
    location_oslo = PatientLocation(
        latitude=59.9,
        longitude=10.8,
        altitude_m=23,
        datetime_local=datetime(2025, 1, 15, 22, 0),  # Jan 15, 10 PM
        ambient_temp_C=-5
    )
    
    simvastatin = DrugProperties(
        name="Simvastatin",
        route="oral",
        fmCYP3A4=0.85,
        fmCYP2C9=0.10,
        is_cyp3a4_first_pass=True
    )
    
    report = calc.generate_report(location_oslo, simvastatin)
    print(report)
    
    # Example 2: Fentanyl patch with fever
    print("\n\nEXAMPLE 2: Fentanyl Patch with Fever")
    print("="*80)
    
    location_miami = PatientLocation(
        latitude=25.8,
        longitude=-80.2,
        altitude_m=2,
        datetime_local=datetime(2025, 7, 20, 14, 0),  # July 20, 2 PM
        ambient_temp_C=40  # FEVER!
    )
    
    fentanyl = DrugProperties(
        name="Fentanyl",
        route="transdermal",
        fmCYP3A4=0.90
    )
    
    report = calc.generate_report(location_miami, fentanyl)
    print(report)
    
    # Example 3: Albuterol inhaler at Everest Base Camp
    print("\n\nEXAMPLE 3: Albuterol Inhaler at Mt. Everest Base Camp")
    print("="*80)
    
    location_everest = PatientLocation(
        latitude=28.0,
        longitude=86.9,
        altitude_m=5364,
        datetime_local=datetime(2025, 10, 10, 8, 0),  # Oct 10, 8 AM
        ambient_temp_C=-10
    )
    
    albuterol = DrugProperties(
        name="Albuterol",
        route="inhaled"
    )
    
    report = calc.generate_report(location_everest, albuterol)
    print(report)
    
    print("\n" + "="*80)
    print("✅ GeoPK Calculator functional!")
    print("="*80)

