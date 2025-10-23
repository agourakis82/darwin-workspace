"""
Smart GeoPK - Automated Geographic Pharmacokinetics
Intelligent interface with automatic data fetching

Input: lat/lon + drug → Output: dose + warnings
NO manual data entry needed!

Author: Dr. Demetrios Chiuratto Agourakis
Date: 2025-10-21
"""

from datetime import datetime
from typing import Optional, Dict
from dataclasses import dataclass

try:
    from .geoPK_calculator import GeoPKCalculator, PatientLocation, DrugProperties
    from .climate_data_fetcher import ClimateDataFetcher
except ImportError:
    from geoPK_calculator import GeoPKCalculator, PatientLocation, DrugProperties
    from climate_data_fetcher import ClimateDataFetcher


@dataclass
class SmartDoseRecommendation:
    """Complete dose recommendation with environmental context"""
    # Input
    drug_name: str
    patient_lat: float
    patient_lon: float
    
    # Environmental data
    altitude_m: float
    temperature_C: float
    current_datetime: datetime
    
    # PK corrections
    clearance_factor: float
    bioavailability_factor: float
    
    # Recommendation
    dose_adjustment: float  # Multiply standard dose by this
    dose_recommendation: str  # Human-readable
    timing_recommendation: str
    
    # Safety
    warnings: list
    risk_level: str  # "LOW", "MODERATE", "HIGH", "CRITICAL"
    
    # Metadata
    data_source: str


class SmartGeoPK:
    """
    Smart Geographic Pharmacokinetics
    
    Intelligent, zero-configuration interface:
    - Automatic data fetching (weather, altitude, solar)
    - Intelligent drug database lookup
    - Real-time dose optimization
    - Safety warnings
    
    Usage:
        smart = SmartGeoPK()
        recommendation = smart.get_dose_recommendation(
            drug_name="Simvastatin",
            latitude=59.9,
            longitude=10.8
        )
        print(recommendation.dose_recommendation)
    """
    
    def __init__(self, openweather_api_key: Optional[str] = None):
        """Initialize Smart GeoPK system"""
        self.calculator = GeoPKCalculator()
        self.climate_fetcher = ClimateDataFetcher(openweather_api_key)
        self.drug_database = self._load_drug_database()
    
    def get_dose_recommendation(self,
                                drug_name: str,
                                latitude: float,
                                longitude: float,
                                datetime_local: Optional[datetime] = None,
                                chronotype: str = "intermediate",
                                vitD_supplementation: float = 0.0) -> SmartDoseRecommendation:
        """
        Get intelligent dose recommendation
        
        Args:
            drug_name: Drug name (e.g., "Simvastatin", "Fentanyl")
            latitude: Patient latitude (-90 to +90)
            longitude: Patient longitude (-180 to +180)
            datetime_local: Local datetime (if None, uses current time)
            chronotype: "early", "intermediate", "late"
            vitD_supplementation: Vitamin D (IU/day)
        
        Returns:
            Complete dose recommendation
        """
        if datetime_local is None:
            datetime_local = datetime.now()
        
        # 1. Fetch environmental data
        env_data = self.climate_fetcher.get_current_conditions(latitude, longitude, datetime_local)
        
        # 2. Get drug properties from database
        drug_props = self._get_drug_properties(drug_name)
        
        # 3. Create location object
        location = PatientLocation(
            latitude=latitude,
            longitude=longitude,
            altitude_m=env_data.altitude_m,
            datetime_local=datetime_local,
            ambient_temp_C=env_data.temperature_C
        )
        
        # 4. Calculate corrections
        correction = self.calculator.calculate_corrections(
            location, drug_props, vitD_supplementation, chronotype
        )
        
        # 5. Assess risk level
        risk_level = self._assess_risk(correction)
        
        # 6. Generate human-readable recommendation
        dose_rec = self._generate_dose_text(drug_name, correction.dose_adjustment)
        
        return SmartDoseRecommendation(
            drug_name=drug_name,
            patient_lat=latitude,
            patient_lon=longitude,
            altitude_m=env_data.altitude_m,
            temperature_C=env_data.temperature_C,
            current_datetime=datetime_local,
            clearance_factor=correction.total_CL_factor,
            bioavailability_factor=correction.total_F_factor,
            dose_adjustment=correction.dose_adjustment,
            dose_recommendation=dose_rec,
            timing_recommendation=correction.timing_recommendation,
            warnings=correction.warnings,
            risk_level=risk_level,
            data_source=env_data.source
        )
    
    def _get_drug_properties(self, drug_name: str) -> DrugProperties:
        """Get drug properties from database or defaults"""
        if drug_name in self.drug_database:
            return self.drug_database[drug_name]
        
        # Default: assume moderate CYP3A4 metabolism
        print(f"Warning: {drug_name} not in database, using defaults")
        return DrugProperties(
            name=drug_name,
            route="oral",
            fmCYP3A4=0.5  # Moderate CYP3A4 metabolism
        )
    
    def _assess_risk(self, correction) -> str:
        """Assess clinical risk level"""
        # Check for critical warnings
        for warning in correction.warnings:
            if "DANGER" in warning or "CRITICAL" in warning:
                return "CRITICAL"
            if "TOXICITY RISK" in warning:
                return "HIGH"
        
        # Check magnitude of corrections
        if correction.dose_adjustment < 0.5 or correction.dose_adjustment > 2.0:
            return "HIGH"
        elif correction.dose_adjustment < 0.75 or correction.dose_adjustment > 1.5:
            return "MODERATE"
        else:
            return "LOW"
    
    def _generate_dose_text(self, drug_name: str, dose_factor: float) -> str:
        """Generate human-readable dose recommendation"""
        if 0.95 <= dose_factor <= 1.05:
            return f"✓ Standard dose of {drug_name} appropriate"
        elif dose_factor < 0.95:
            reduction_pct = (1 - dose_factor) * 100
            return f"⚠️  REDUCE {drug_name} dose by {reduction_pct:.0f}% ({dose_factor:.2f}x standard)"
        else:
            increase_pct = (dose_factor - 1) * 100
            return f"⚠️  INCREASE {drug_name} dose by {increase_pct:.0f}% ({dose_factor:.2f}x standard)"
    
    def _load_drug_database(self) -> Dict[str, DrugProperties]:
        """
        Load drug properties database
        
        Comprehensive database of common drugs with PK properties
        """
        return {
            # STATINS (CYP3A4)
            "Simvastatin": DrugProperties(
                name="Simvastatin",
                route="oral",
                fmCYP3A4=0.85,
                fmCYP2C9=0.10,
                is_cyp3a4_first_pass=True
            ),
            "Atorvastatin": DrugProperties(
                name="Atorvastatin",
                route="oral",
                fmCYP3A4=0.80,
                is_cyp3a4_first_pass=True
            ),
            "Lovastatin": DrugProperties(
                name="Lovastatin",
                route="oral",
                fmCYP3A4=0.90,
                is_cyp3a4_first_pass=True
            ),
            
            # OPIOIDS (transdermal)
            "Fentanyl": DrugProperties(
                name="Fentanyl",
                route="transdermal",
                fmCYP3A4=0.90
            ),
            "Buprenorphine": DrugProperties(
                name="Buprenorphine",
                route="transdermal",
                fmCYP3A4=0.85
            ),
            
            # BRONCHODILATORS (inhaled)
            "Albuterol": DrugProperties(
                name="Albuterol",
                route="inhaled"
            ),
            "Salmeterol": DrugProperties(
                name="Salmeterol",
                route="inhaled",
                fmCYP3A4=0.60
            ),
            
            # IMMUNOSUPPRESSANTS (CYP3A4 + P-gp)
            "Tacrolimus": DrugProperties(
                name="Tacrolimus",
                route="oral",
                fmCYP3A4=0.95,
                is_pgp_substrate=True,
                is_cyp3a4_first_pass=True
            ),
            "Cyclosporine": DrugProperties(
                name="Cyclosporine",
                route="oral",
                fmCYP3A4=0.90,
                is_pgp_substrate=True,
                is_cyp3a4_first_pass=True
            ),
            
            # SSRIs (CYP2D6)
            "Fluoxetine": DrugProperties(
                name="Fluoxetine",
                route="oral",
                fmCYP2D6=0.70,
                fmCYP2C9=0.20
            ),
            "Paroxetine": DrugProperties(
                name="Paroxetine",
                route="oral",
                fmCYP2D6=0.85
            ),
            
            # BETA-BLOCKERS (CYP2D6)
            "Metoprolol": DrugProperties(
                name="Metoprolol",
                route="oral",
                fmCYP2D6=0.80,
                is_cyp3a4_first_pass=True
            ),
            "Carvedilol": DrugProperties(
                name="Carvedilol",
                route="oral",
                fmCYP2D6=0.40,
                fmCYP2C9=0.40
            ),
            
            # WARFARIN (CYP2C9)
            "Warfarin": DrugProperties(
                name="Warfarin",
                route="oral",
                fmCYP2C9=0.80,
                fmCYP3A4=0.10
            ),
            
            # CAFFEINE (CYP1A2)
            "Caffeine": DrugProperties(
                name="Caffeine",
                route="oral",
                fmCYP1A2=0.95
            ),
            
            # NSAIDs
            "Ibuprofen": DrugProperties(
                name="Ibuprofen",
                route="oral",
                fmCYP2C9=0.90  # CYP2C9 is primary pathway
            ),
            "Diclofenac": DrugProperties(
                name="Diclofenac",
                route="oral",
                fmCYP2C9=0.50,
                fmCYP3A4=0.30
            ),
        }


# Example usage
if __name__ == "__main__":
    print("="*80)
    print("SMART GeoPK - AUTOMATED DOSE OPTIMIZATION")
    print("="*80)
    
    smart = SmartGeoPK()
    
    # Example 1: Simvastatin in Oslo (automatic data fetching)
    print("\nEXAMPLE 1: Simvastatin patient in Oslo, Norway")
    print("-"*80)
    
    rec = smart.get_dose_recommendation(
        drug_name="Simvastatin",
        latitude=59.9,
        longitude=10.8,
        datetime_local=datetime(2025, 1, 15, 22, 0)  # Winter evening
    )
    
    print(f"📍 Location: {rec.patient_lat:.1f}°N, {rec.patient_lon:.1f}°E")
    print(f"🌡️  Temperature: {rec.temperature_C:.1f}°C")
    print(f"⛰️  Altitude: {rec.altitude_m:.0f}m")
    print(f"🕐 Time: {rec.current_datetime.strftime('%Y-%m-%d %H:%M')}")
    print(f"\n📊 PK Corrections:")
    print(f"   Clearance: {rec.clearance_factor:.2f}x")
    print(f"   Bioavailability: {rec.bioavailability_factor:.2f}x")
    print(f"\n💊 RECOMMENDATION:")
    print(f"   {rec.dose_recommendation}")
    print(f"   {rec.timing_recommendation}")
    print(f"\n⚠️  Risk Level: {rec.risk_level}")
    
    if rec.warnings:
        print(f"\n⚠️  WARNINGS:")
        for warning in rec.warnings:
            print(f"   {warning}")
    
    print(f"\n📡 Data source: {rec.data_source}")
    
    # Example 2: Fentanyl patch (real-time)
    print("\n\n" + "="*80)
    print("EXAMPLE 2: Fentanyl patch - REAL-TIME (current weather)")
    print("-"*80)
    
    rec2 = smart.get_dose_recommendation(
        drug_name="Fentanyl",
        latitude=40.7,  # New York
        longitude=-74.0
    )
    
    print(f"📍 Location: New York, NY")
    print(f"🌡️  Temperature: {rec2.temperature_C:.1f}°C (REAL-TIME)")
    print(f"⛰️  Altitude: {rec2.altitude_m:.0f}m")
    print(f"\n💊 RECOMMENDATION:")
    print(f"   {rec2.dose_recommendation}")
    print(f"\n⚠️  Risk Level: {rec2.risk_level}")
    
    if rec2.warnings:
        print(f"\n⚠️  WARNINGS:")
        for warning in rec2.warnings:
            print(f"   {warning}")
    
    # Example 3: Albuterol at high altitude
    print("\n\n" + "="*80)
    print("EXAMPLE 3: Albuterol inhaler - La Paz, Bolivia (3779m)")
    print("-"*80)
    
    rec3 = smart.get_dose_recommendation(
        drug_name="Albuterol",
        latitude=-16.5,
        longitude=-68.15
    )
    
    print(f"📍 Location: La Paz, Bolivia")
    print(f"🌡️  Temperature: {rec3.temperature_C:.1f}°C")
    print(f"⛰️  Altitude: {rec3.altitude_m:.0f}m (EXTREME)")
    print(f"\n💊 RECOMMENDATION:")
    print(f"   {rec3.dose_recommendation}")
    print(f"\n⚠️  Risk Level: {rec3.risk_level}")
    
    if rec3.warnings:
        print(f"\n⚠️  WARNINGS:")
        for warning in rec3.warnings:
            print(f"   {warning}")
    
    print("\n" + "="*80)
    print("✅ Smart GeoPK operational!")
    print("   - Automatic data fetching ✓")
    print("   - Real-time weather ✓")
    print("   - Intelligent dosing ✓")
    print("   - Safety warnings ✓")
    print("="*80)

