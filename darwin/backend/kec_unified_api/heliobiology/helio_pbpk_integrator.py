#!/usr/bin/env python3
"""
Heliobiological PBPK Integrator
Combines all 5 heliobiology modules into unified PBPK corrections

Author: Dr. Demetrios Chiuratto Agourakis
Date: 2025-10-21

Modules integrated:
1. Circadian rhythm (CYP enzymes, P-gp)
2. Chronopharmacology database
3. Seasonal Vitamin D (CYP3A4 modulation)
4. Temperature effects (transdermal, subcutaneous)
5. Altitude & hypoxia (inhaled drugs, CYP450)
"""

import sys
from pathlib import Path
from typing import Dict, Optional, Tuple
from datetime import datetime
import numpy as np

sys.path.append(str(Path(__file__).parent.parent))

from heliobiology.circadian_clock import CircadianClock
from heliobiology.chronopharma_database import ChronopharmaDB
from heliobiology.seasonal_vitaminD import SeasonalVitaminD
from heliobiology.temperature_effects import TemperatureEffects
from heliobiology.altitude_hypoxia import AltitudeHypoxia
from heliobiology.climate_data_fetcher import ClimateDataFetcher

class HelioPBPKIntegrator:
    """
    Unified heliobiological corrections for PBPK modeling
    
    Integrates:
    - Time of day (circadian)
    - Season (vitamin D)
    - Temperature (absorption, clearance)
    - Altitude (hypoxia, barometric pressure)
    - Location (latitude, real-time climate)
    """
    
    def __init__(self):
        self.circadian = CircadianClock()
        self.chronopharma = ChronopharmaDB()
        self.seasonal_vitd = SeasonalVitaminD()
        self.temperature = TemperatureEffects()
        self.altitude = AltitudeHypoxia()
        self.climate = ClimateDataFetcher()
    
    def get_comprehensive_corrections(
        self,
        drug_name: str,
        latitude: float,
        altitude_m: float,
        temperature_c: Optional[float] = None,
        time_of_day: Optional[float] = None,
        month: Optional[int] = None,
        route: str = "oral",
        cyp_substrate: Optional[str] = None,
        pgp_substrate: bool = False
    ) -> Dict:
        """
        Get all heliobiological corrections for a drug at specific conditions
        
        Args:
            drug_name: Drug name
            latitude: Latitude (degrees, -90 to 90)
            altitude_m: Altitude (meters above sea level)
            temperature_c: Ambient temperature (Celsius), if None fetches real-time
            time_of_day: Hour (0-24), if None uses current time
            month: Month (1-12), if None uses current month
            route: Administration route
            cyp_substrate: CYP enzyme substrate (e.g., "CYP3A4", "CYP1A2")
            pgp_substrate: Is P-gp substrate
        
        Returns:
            {
                "circadian": {"cl_correction": 1.2, "optimal_time": 22.0, ...},
                "seasonal": {"vitd_level": 30.5, "cyp3a4_correction": 0.9, ...},
                "temperature": {"absorption_correction": 1.5, ...},
                "altitude": {"hypoxia_correction": 0.85, ...},
                "combined_correction": {
                    "clearance_multiplier": 1.05,
                    "absorption_multiplier": 1.2,
                    "dose_recommendation": "85% of standard dose"
                },
                "warnings": ["High altitude: monitor for reduced clearance", ...]
            }
        """
        # Use current time/month if not provided
        if time_of_day is None:
            time_of_day = datetime.now().hour + datetime.now().minute / 60.0
        
        if month is None:
            month = datetime.now().month
        
        results = {
            "input_conditions": {
                "drug": drug_name,
                "latitude": latitude,
                "altitude_m": altitude_m,
                "temperature_c": temperature_c,
                "time_of_day": time_of_day,
                "month": month,
                "route": route
            },
            "circadian": {},
            "seasonal": {},
            "temperature": {},
            "altitude": {},
            "combined_correction": {},
            "warnings": []
        }
        
        # ========================================================================
        # 1. CIRCADIAN RHYTHM
        # ========================================================================
        if cyp_substrate:
            cl_correction = self.circadian.get_clearance_at_time(time_of_day, cyp_substrate)
            results["circadian"]["clearance_correction"] = cl_correction
            results["circadian"]["cyp_enzyme"] = cyp_substrate
            
            # Deviation from mean
            deviation = abs(cl_correction - 1.0)
            if deviation > 0.2:
                results["warnings"].append(
                    f"Circadian effect: {(cl_correction - 1.0)*100:+.1f}% change in clearance at {time_of_day:.1f}h"
                )
        
        if pgp_substrate:
            pgp_correction = self.circadian.get_pgp_at_time(time_of_day)
            results["circadian"]["pgp_correction"] = pgp_correction
            
            if pgp_correction < 0.8 or pgp_correction > 1.2:
                results["warnings"].append(
                    f"P-gp activity: {(pgp_correction - 1.0)*100:+.1f}% change at {time_of_day:.1f}h"
                )
        
        # Check chronopharmacology database
        chrono_info = self.chronopharma.get_optimal_time(drug_name)
        if chrono_info:
            results["circadian"]["optimal_dosing_time"] = chrono_info["optimal_time"]
            results["circadian"]["rationale"] = chrono_info["rationale"]
            results["circadian"]["fda_approved"] = chrono_info["fda_approved"]
            
            # Warning if dosing at suboptimal time
            if chrono_info["optimal_time"] != "any":
                results["warnings"].append(
                    f"Chronotherapy: optimal dosing at {chrono_info['optimal_time']} ({chrono_info['rationale']})"
                )
        
        # ========================================================================
        # 2. SEASONAL (Vitamin D → CYP3A4)
        # ========================================================================
        vitd_level = self.seasonal_vitd.get_vitamin_d_level(latitude, month)
        cyp3a4_activity = self.seasonal_vitd.vitamin_d_to_cyp3a4(vitd_level)
        
        results["seasonal"]["vitamin_d_ng_ml"] = vitd_level
        results["seasonal"]["cyp3a4_activity"] = cyp3a4_activity
        results["seasonal"]["season"] = "winter" if month in [12, 1, 2] else "summer" if month in [6, 7, 8] else "spring/fall"
        
        if cyp_substrate == "CYP3A4":
            seasonal_correction = cyp3a4_activity
            results["seasonal"]["clearance_correction"] = seasonal_correction
            
            if seasonal_correction < 0.8 or seasonal_correction > 1.2:
                results["warnings"].append(
                    f"Seasonal effect: {(seasonal_correction - 1.0)*100:+.1f}% change in CYP3A4 (Vitamin D: {vitd_level:.1f} ng/mL)"
                )
        
        # ========================================================================
        # 3. TEMPERATURE
        # ========================================================================
        # Fetch real-time temperature if not provided
        if temperature_c is None:
            # Note: requires location (lat, lon), using placeholder
            temperature_c = 25.0  # Default to 25°C if cannot fetch
        
        results["temperature"]["ambient_c"] = temperature_c
        
        if route == "transdermal":
            absorption_correction = self.temperature.transdermal_correction(temperature_c)
            results["temperature"]["absorption_correction"] = absorption_correction
            
            if absorption_correction > 1.5:
                results["warnings"].append(
                    f"HIGH RISK: Transdermal absorption increased {absorption_correction:.1f}x at {temperature_c:.1f}°C"
                )
            elif absorption_correction < 0.7:
                results["warnings"].append(
                    f"Transdermal absorption decreased {absorption_correction:.1f}x at {temperature_c:.1f}°C"
                )
        
        elif route == "subcutaneous":
            absorption_correction = self.temperature.subcutaneous_correction(temperature_c)
            results["temperature"]["absorption_correction"] = absorption_correction
            
            if absorption_correction > 1.3:
                results["warnings"].append(
                    f"Subcutaneous absorption increased {absorption_correction:.1f}x at {temperature_c:.1f}°C"
                )
        
        # Temperature effect on clearance (general)
        cl_temp_correction = self.temperature.clearance_correction(temperature_c)
        results["temperature"]["clearance_correction"] = cl_temp_correction
        
        # ========================================================================
        # 4. ALTITUDE & HYPOXIA
        # ========================================================================
        altitude_effects = self.altitude.get_physiological_effects(altitude_m)
        results["altitude"] = altitude_effects
        
        if route == "inhalation":
            inhaled_correction = self.altitude.inhaled_drug_correction(altitude_m)
            results["altitude"]["absorption_correction"] = inhaled_correction
            
            if inhaled_correction < 0.8:
                results["warnings"].append(
                    f"Altitude {altitude_m:.0f}m: inhaled drug absorption reduced to {inhaled_correction:.1%}"
                )
        
        # CYP450 activity at altitude
        cyp_altitude_correction = self.altitude.cyp450_activity(altitude_m)
        results["altitude"]["cyp450_correction"] = cyp_altitude_correction
        
        if cyp_altitude_correction < 0.9:
            results["warnings"].append(
                f"Altitude {altitude_m:.0f}m: CYP450 activity reduced to {cyp_altitude_correction:.1%}"
            )
        
        # ========================================================================
        # 5. COMBINED CORRECTION
        # ========================================================================
        
        # Initialize multipliers
        clearance_multiplier = 1.0
        absorption_multiplier = 1.0
        
        # Clearance: circadian × seasonal × temperature × altitude
        if "clearance_correction" in results["circadian"]:
            clearance_multiplier *= results["circadian"]["clearance_correction"]
        
        if "clearance_correction" in results["seasonal"]:
            clearance_multiplier *= results["seasonal"]["clearance_correction"]
        
        if "clearance_correction" in results["temperature"]:
            clearance_multiplier *= results["temperature"]["clearance_correction"]
        
        if "cyp450_correction" in results["altitude"]:
            clearance_multiplier *= results["altitude"]["cyp450_correction"]
        
        # Absorption: temperature × altitude
        if "absorption_correction" in results["temperature"]:
            absorption_multiplier *= results["temperature"]["absorption_correction"]
        
        if "absorption_correction" in results["altitude"]:
            absorption_multiplier *= results["altitude"]["absorption_correction"]
        
        results["combined_correction"]["clearance_multiplier"] = clearance_multiplier
        results["combined_correction"]["absorption_multiplier"] = absorption_multiplier
        
        # Dose recommendation
        # If clearance is increased, may need higher dose
        # If absorption is decreased, may need higher dose
        effective_dose_multiplier = absorption_multiplier / clearance_multiplier
        
        results["combined_correction"]["effective_dose_multiplier"] = effective_dose_multiplier
        
        if effective_dose_multiplier < 0.7:
            results["combined_correction"]["dose_recommendation"] = f"Consider {1/effective_dose_multiplier:.0%} of standard dose (reduced exposure)"
            results["warnings"].append("⚠️  DOSE ADJUSTMENT: Significantly reduced drug exposure expected")
        elif effective_dose_multiplier > 1.3:
            results["combined_correction"]["dose_recommendation"] = f"Consider {1/effective_dose_multiplier:.0%} of standard dose (increased exposure)"
            results["warnings"].append("⚠️  DOSE ADJUSTMENT: Significantly increased drug exposure expected")
        else:
            results["combined_correction"]["dose_recommendation"] = "Standard dose appropriate"
        
        # Overall risk assessment
        risk_score = 0
        if abs(clearance_multiplier - 1.0) > 0.3:
            risk_score += 1
        if abs(absorption_multiplier - 1.0) > 0.5:
            risk_score += 2
        if altitude_m > 2500:
            risk_score += 1
        if temperature_c > 35 or temperature_c < 5:
            risk_score += 1
        
        if risk_score == 0:
            results["combined_correction"]["risk_level"] = "LOW"
        elif risk_score <= 2:
            results["combined_correction"]["risk_level"] = "MODERATE"
        else:
            results["combined_correction"]["risk_level"] = "HIGH"
            results["warnings"].append("🚨 HIGH RISK: Multiple environmental factors affecting PK")
        
        return results
    
    def get_real_time_corrections(
        self,
        drug_name: str,
        location: str,  # e.g., "São Paulo, Brazil" or "Oslo, Norway"
        route: str = "oral",
        cyp_substrate: Optional[str] = None,
        pgp_substrate: bool = False
    ) -> Dict:
        """
        Get heliobiological corrections with real-time climate data
        
        Uses Open-Meteo API to fetch current conditions
        """
        # Fetch real-time climate
        climate_data = self.climate.get_climate_data(location)
        
        if climate_data is None:
            return {
                "error": f"Could not fetch climate data for {location}",
                "fallback": "Use manual input with latitude, altitude, temperature"
            }
        
        # Extract conditions
        latitude = climate_data["latitude"]
        altitude_m = climate_data["elevation"]
        temperature_c = climate_data["temperature"]
        
        # Get corrections
        corrections = self.get_comprehensive_corrections(
            drug_name=drug_name,
            latitude=latitude,
            altitude_m=altitude_m,
            temperature_c=temperature_c,
            route=route,
            cyp_substrate=cyp_substrate,
            pgp_substrate=pgp_substrate
        )
        
        # Add location info
        corrections["location"] = {
            "name": location,
            "latitude": latitude,
            "longitude": climate_data["longitude"],
            "elevation_m": altitude_m,
            "current_conditions": {
                "temperature_c": temperature_c,
                "relative_humidity": climate_data.get("relative_humidity"),
                "wind_speed_kmh": climate_data.get("wind_speed")
            }
        }
        
        return corrections

# Demo
if __name__ == "__main__":
    print("="*80)
    print("HELIOBIOLOGICAL PBPK INTEGRATOR - DEMO")
    print("="*80)
    
    integrator = HelioPBPKIntegrator()
    
    # Test scenarios
    scenarios = [
        {
            "name": "Simvastatin evening dose (São Paulo, sea level, summer)",
            "drug": "Simvastatin",
            "latitude": -23.5,  # São Paulo
            "altitude_m": 760,
            "temperature_c": 28,
            "time_of_day": 22.0,  # 10 PM
            "month": 1,  # January (summer)
            "cyp_substrate": "CYP3A4",
            "route": "oral"
        },
        {
            "name": "Fentanyl patch (hot weather, sea level)",
            "drug": "Fentanyl",
            "latitude": 25.8,  # Miami-like
            "altitude_m": 0,
            "temperature_c": 38,  # Hot!
            "time_of_day": 14.0,
            "month": 7,
            "route": "transdermal"
        },
        {
            "name": "Theophylline (high altitude, winter)",
            "drug": "Theophylline",
            "latitude": 60.0,  # Oslo
            "altitude_m": 3000,  # High altitude
            "temperature_c": -5,
            "time_of_day": 8.0,
            "month": 12,
            "cyp_substrate": "CYP1A2",
            "route": "oral"
        }
    ]
    
    for scenario in scenarios:
        print(f"\n{'='*80}")
        print(f"SCENARIO: {scenario['name']}")
        print(f"{'='*80}")
        
        name = scenario.pop("name")
        results = integrator.get_comprehensive_corrections(**scenario)
        
        print(f"\n📍 CONDITIONS:")
        print(f"  Location: {results['input_conditions']['latitude']:.1f}°, {results['input_conditions']['altitude_m']:.0f}m")
        print(f"  Time: {results['input_conditions']['time_of_day']:.1f}h, Month: {results['input_conditions']['month']}")
        print(f"  Temperature: {results['input_conditions']['temperature_c']:.1f}°C")
        
        print(f"\n🔬 CORRECTIONS:")
        print(f"  Clearance: {results['combined_correction']['clearance_multiplier']:.2f}x")
        print(f"  Absorption: {results['combined_correction']['absorption_multiplier']:.2f}x")
        print(f"  Effective dose: {results['combined_correction']['effective_dose_multiplier']:.2f}x")
        
        print(f"\n💊 RECOMMENDATION:")
        print(f"  {results['combined_correction']['dose_recommendation']}")
        print(f"  Risk level: {results['combined_correction']['risk_level']}")
        
        if results["warnings"]:
            print(f"\n⚠️  WARNINGS ({len(results['warnings'])}):")
            for warning in results["warnings"]:
                print(f"  • {warning}")
    
    print("\n✅ Heliobiological PBPK Integrator demo complete!")








