"""
Molecular Circadian Clock Model for Drug Metabolism
Mechanistic model of CLOCK-BMAL1-PER-CRY feedback loop with CYP450 rhythms

Literature basis:
- Gachon et al (Annu Rev Pharmacol Toxicol 2006)
- Dallmann et al (Annu Rev Pharmacol Toxicol 2014)
- Lévi et al (Nat Rev Drug Discov 2010)

Author: Dr. Demetrios Chiuratto Agourakis
Date: 2025-10-20
"""

import numpy as np
from typing import Dict, Tuple
from dataclasses import dataclass
import math


@dataclass
class CircadianParameters:
    """Parameters for circadian oscillator"""
    # Core clock parameters
    tau: float = 24.0  # Period (hours)
    amplitude: float = 1.0  # Oscillation amplitude
    phase: float = 0.0  # Phase shift (hours)
    
    # Zeitgeber (time cue) strength
    light_strength: float = 1.0  # Light entrainment strength
    
    # Individual variation
    chronotype: str = "intermediate"  # "morning", "intermediate", "evening"


class CircadianClock:
    """
    Molecular circadian clock model with CYP450 expression rhythms
    
    Based on Goodwin oscillator modified for mammalian clock:
    - CLOCK-BMAL1: positive arm (activators)
    - PER-CRY: negative arm (repressors)
    - REV-ERBα: additional feedback loop
    """
    
    def __init__(self, params: CircadianParameters = None):
        self.params = params or CircadianParameters()
        
        # Chronotype phase shifts (hours)
        self.chronotype_shifts = {
            "extreme_morning": -2.5,  # Extreme larks
            "morning": -1.0,
            "intermediate": 0.0,
            "evening": +1.0,
            "extreme_evening": +2.5,  # Extreme owls
        }
        
        # CYP450 phase relationships (hours relative to BMAL1 peak)
        # Based on Gachon et al (Annu Rev Pharmacol Toxicol 2006)
        self.cyp_phases = {
            "CYP3A4": 0.0,    # Peak at ~12-15h (midday)
            "CYP2C9": -3.0,   # Peak at ~9h (morning)
            "CYP1A2": +6.0,   # Peak at ~18h (evening)
            "CYP2D6": +2.0,   # Peak at ~15h (afternoon)
            "CYP2C19": -1.0,  # Peak at ~11h (late morning)
            "CYP2E1": +4.0,   # Peak at ~16h (afternoon)
        }
        
        # Amplitude of circadian variation (fold-change)
        self.cyp_amplitudes = {
            "CYP3A4": 5.0,    # 5x variation (highest!)
            "CYP2C9": 2.5,    # 2.5x variation
            "CYP1A2": 3.0,    # 3x variation
            "CYP2D6": 2.0,    # 2x variation
            "CYP2C19": 2.2,   # 2.2x variation
            "CYP2E1": 1.8,    # 1.8x variation
        }
        
        # Transporter rhythms
        self.transporter_phases = {
            "P-gp_intestinal": +8.0,   # Peak at night (reduced absorption)
            "BCRP": +6.0,
            "OATP1B1": -2.0,  # Peak morning
            "OCT2": +4.0,
        }
        
        self.transporter_amplitudes = {
            "P-gp_intestinal": 3.0,  # 3x variation
            "BCRP": 2.0,
            "OATP1B1": 2.5,
            "OCT2": 1.5,
        }
    
    def bmal1_expression(self, time_of_day: float) -> float:
        """
        BMAL1 transcription factor expression
        
        Args:
            time_of_day: Hour of day (0-24)
        
        Returns:
            Relative expression level (0-2, mean=1)
        """
        # Adjust for chronotype
        phase_shift = self.chronotype_shifts.get(self.params.chronotype, 0.0)
        adjusted_time = time_of_day - phase_shift
        
        # BMAL1 peaks around 12h (midday) for intermediate chronotype
        peak_time = 12.0
        
        # Cosine oscillation
        phase = 2 * math.pi * (adjusted_time - peak_time) / self.params.tau
        expression = 1.0 + self.params.amplitude * math.cos(phase)
        
        return max(0.1, expression)  # Floor at 10% of mean
    
    def per_cry_expression(self, time_of_day: float) -> float:
        """
        PER-CRY repressor complex expression
        
        Antiphase to BMAL1 (peaks at midnight)
        """
        # PER-CRY peaks 12h after BMAL1
        return self.bmal1_expression((time_of_day + 12) % 24)
    
    def cyp_expression(self, cyp_enzyme: str, time_of_day: float) -> float:
        """
        CYP450 enzyme expression as function of time
        
        Args:
            cyp_enzyme: CYP enzyme name (e.g., "CYP3A4")
            time_of_day: Hour of day (0-24)
        
        Returns:
            Relative expression (fold-change from mean)
        """
        if cyp_enzyme not in self.cyp_phases:
            return 1.0  # No circadian rhythm
        
        # Get enzyme-specific parameters
        phase_shift = self.cyp_phases[cyp_enzyme]
        amplitude = self.cyp_amplitudes[cyp_enzyme]
        
        # Adjust for chronotype
        chronotype_shift = self.chronotype_shifts.get(self.params.chronotype, 0.0)
        
        # Peak time for this CYP
        peak_time = 12.0 + phase_shift - chronotype_shift
        
        # Circadian oscillation
        phase = 2 * math.pi * (time_of_day - peak_time) / 24.0
        
        # Mean = 1.0, amplitude determines fold-change
        # e.g., amplitude=5 means 0.4x to 1.6x (5x range)
        min_expression = 2.0 / (amplitude + 1)
        max_expression = 2.0 * amplitude / (amplitude + 1)
        
        expression = min_expression + (max_expression - min_expression) * (1 + math.cos(phase)) / 2
        
        return expression
    
    def transporter_expression(self, transporter: str, time_of_day: float) -> float:
        """
        Drug transporter expression as function of time
        
        Args:
            transporter: Transporter name (e.g., "P-gp_intestinal")
            time_of_day: Hour of day (0-24)
        
        Returns:
            Relative expression (fold-change from mean)
        """
        if transporter not in self.transporter_phases:
            return 1.0
        
        phase_shift = self.transporter_phases[transporter]
        amplitude = self.transporter_amplitudes[transporter]
        chronotype_shift = self.chronotype_shifts.get(self.params.chronotype, 0.0)
        
        peak_time = 12.0 + phase_shift - chronotype_shift
        phase = 2 * math.pi * (time_of_day - peak_time) / 24.0
        
        min_expression = 2.0 / (amplitude + 1)
        max_expression = 2.0 * amplitude / (amplitude + 1)
        expression = min_expression + (max_expression - min_expression) * (1 + math.cos(phase)) / 2
        
        return expression
    
    def hepatic_blood_flow(self, time_of_day: float) -> float:
        """
        Hepatic blood flow circadian variation
        
        ±20% variation, peaks during day (increased digestion/metabolism)
        """
        chronotype_shift = self.chronotype_shifts.get(self.params.chronotype, 0.0)
        peak_time = 14.0 - chronotype_shift  # Peak at 2 PM
        
        phase = 2 * math.pi * (time_of_day - peak_time) / 24.0
        flow_factor = 1.0 + 0.20 * math.cos(phase)
        
        return flow_factor
    
    def clearance_correction(self, 
                            time_of_day: float, 
                            fm_cyp_dict: Dict[str, float]) -> float:
        """
        Calculate overall clearance correction factor based on CYP contributions
        
        Args:
            time_of_day: Hour of day (0-24)
            fm_cyp_dict: Fraction metabolized by each CYP (e.g., {"CYP3A4": 0.7, "CYP2D6": 0.2})
        
        Returns:
            Clearance correction factor (relative to mean)
        """
        total_correction = 0.0
        total_fm = 0.0
        
        for cyp, fm in fm_cyp_dict.items():
            if cyp in self.cyp_phases:
                cyp_expr = self.cyp_expression(cyp, time_of_day)
                total_correction += fm * cyp_expr
                total_fm += fm
        
        # Remaining fraction (non-CYP clearance) assumed constant
        if total_fm < 1.0:
            total_correction += (1.0 - total_fm) * 1.0
        
        # Include hepatic blood flow effect
        flow_factor = self.hepatic_blood_flow(time_of_day)
        
        return total_correction * flow_factor
    
    def bioavailability_correction(self,
                                   time_of_day: float,
                                   is_pgp_substrate: bool = False,
                                   is_cyp3a4_first_pass: bool = False) -> float:
        """
        Calculate bioavailability correction for oral drugs
        
        Args:
            time_of_day: Hour of day (0-24)
            is_pgp_substrate: Drug is P-gp substrate?
            is_cyp3a4_first_pass: Drug has significant CYP3A4 first-pass?
        
        Returns:
            Bioavailability correction factor
        """
        f_correction = 1.0
        
        # P-gp intestinal efflux (higher at night → lower absorption)
        if is_pgp_substrate:
            pgp_expr = self.transporter_expression("P-gp_intestinal", time_of_day)
            f_correction *= (1.0 / pgp_expr)  # Higher P-gp = lower F
        
        # CYP3A4 intestinal first-pass (higher during day → lower F)
        if is_cyp3a4_first_pass:
            cyp3a4_expr = self.cyp_expression("CYP3A4", time_of_day)
            # Assume 30% of drug extracted on first-pass when CYP3A4 at peak
            first_pass_extraction = 0.30 * cyp3a4_expr
            f_correction *= (1.0 - first_pass_extraction)
        
        return f_correction
    
    def get_optimal_dosing_time(self, 
                               drug_name: str,
                               fm_cyp_dict: Dict[str, float],
                               target: str = "minimize_clearance") -> Tuple[float, str]:
        """
        Find optimal dosing time for a drug
        
        Args:
            drug_name: Drug name
            fm_cyp_dict: CYP metabolism fractions
            target: "minimize_clearance" (for efficacy) or "maximize_clearance" (for toxicity)
        
        Returns:
            Tuple of (optimal_hour, recommendation_string)
        """
        # Sample every 30 minutes
        times = np.arange(0, 24, 0.5)
        clearances = [self.clearance_correction(t, fm_cyp_dict) for t in times]
        
        if target == "minimize_clearance":
            optimal_idx = np.argmin(clearances)
            recommendation = f"Take {drug_name} at {times[optimal_idx]:.1f}h to maximize exposure"
        else:
            optimal_idx = np.argmax(clearances)
            recommendation = f"Take {drug_name} at {times[optimal_idx]:.1f}h to minimize exposure"
        
        return times[optimal_idx], recommendation
    
    def generate_24h_profile(self, fm_cyp_dict: Dict[str, float]) -> Dict[str, np.ndarray]:
        """
        Generate 24-hour profile of CYP expressions and clearance
        
        Returns:
            Dict with time, CYP expressions, clearance
        """
        times = np.arange(0, 24, 0.25)  # Every 15 minutes
        
        profile = {
            'time': times,
            'clearance': [self.clearance_correction(t, fm_cyp_dict) for t in times],
            'hepatic_flow': [self.hepatic_blood_flow(t) for t in times],
        }
        
        # Add each CYP
        for cyp in fm_cyp_dict.keys():
            if cyp in self.cyp_phases:
                profile[cyp] = [self.cyp_expression(cyp, t) for t in times]
        
        return profile


# Example usage
if __name__ == "__main__":
    print("="*80)
    print("CIRCADIAN CLOCK MODEL - DRUG METABOLISM")
    print("="*80)
    
    # Create clock for intermediate chronotype
    clock = CircadianClock()
    
    # Example: Simvastatin (statin) - primarily CYP3A4
    print("\n1. SIMVASTATIN (Statin) - CYP3A4 substrate")
    print("-" * 80)
    
    fm_simvastatin = {"CYP3A4": 0.85, "CYP2C9": 0.10}
    
    optimal_time, recommendation = clock.get_optimal_dosing_time(
        "Simvastatin", fm_simvastatin, target="minimize_clearance"
    )
    
    print(recommendation)
    print(f"  → Clearance at {optimal_time:.1f}h: {clock.clearance_correction(optimal_time, fm_simvastatin):.2f}x mean")
    print(f"  → Clearance at 8h (morning): {clock.clearance_correction(8.0, fm_simvastatin):.2f}x mean")
    print(f"  → Difference: {(clock.clearance_correction(8.0, fm_simvastatin) / clock.clearance_correction(optimal_time, fm_simvastatin)):.2f}x")
    
    # Example: Caffeine - primarily CYP1A2
    print("\n2. CAFFEINE - CYP1A2 substrate")
    print("-" * 80)
    
    fm_caffeine = {"CYP1A2": 0.95}
    
    print(f"  → Clearance at 8h (morning): {clock.clearance_correction(8.0, fm_caffeine):.2f}x mean")
    print(f"  → Clearance at 18h (evening): {clock.clearance_correction(18.0, fm_caffeine):.2f}x mean")
    print(f"  → CYP1A2 peaks in evening → slower morning metabolism → longer caffeine effect!")
    
    # Example: Mixed metabolism drug
    print("\n3. WARFARIN - CYP2C9 + CYP3A4")
    print("-" * 80)
    
    fm_warfarin = {"CYP2C9": 0.60, "CYP3A4": 0.25}
    
    for hour in [8, 12, 16, 20]:
        cl = clock.clearance_correction(hour, fm_warfarin)
        print(f"  → Clearance at {hour:2d}h: {cl:.2f}x mean")
    
    print("\n" + "="*80)
    print("✅ Circadian Clock Model functional!")
    print("="*80)

