"""
PBPK Model Validation
Validates PBPK predictions against literature/clinical data

Validation drugs:
- Aspirin: Simple, well-characterized
- Warfarin: Complex metabolism (CYP2C9)
- Midazolam: CYP3A4 probe drug
- Digoxin: P-gp transporter substrate
- Caffeine: CYP1A2 probe drug

Metrics:
- RMSE (Root Mean Square Error)
- MAE (Mean Absolute Error)
- R² (coefficient of determination)
- Predicted/Observed ratios

Benchmarks from:
- DrugBank
- FDA labels
- Published PK studies
- Simcyp/GastroPlus comparisons
"""

import logging
from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass, asdict
import json

try:
    import numpy as np
    NUMPY_AVAILABLE = True
except ImportError:
    NUMPY_AVAILABLE = False

logger = logging.getLogger(__name__)


@dataclass
class LiteraturePKData:
    """Published PK data for validation"""
    drug_name: str
    drugbank_id: Optional[str] = None
    
    # PK parameters (mean values)
    cmax_mg_l: Optional[float] = None  # Peak concentration
    tmax_h: Optional[float] = None  # Time to peak
    auc_mg_h_l: Optional[float] = None  # Area under curve
    half_life_h: Optional[float] = None  # Elimination half-life
    clearance_l_h: Optional[float] = None  # Clearance
    vd_l: Optional[float] = None  # Volume of distribution
    
    # Study details
    dose_mg: float = 100  # Dose used in study
    route: str = "oral"  # Administration route
    reference: str = ""  # Literature citation
    
    # Variability (SD or range)
    cmax_sd: Optional[float] = None
    tmax_sd: Optional[float] = None
    auc_sd: Optional[float] = None


@dataclass
class ValidationResult:
    """Validation result for a single drug"""
    drug_name: str
    
    # Predicted vs Observed
    predicted: Dict[str, float]
    observed: Dict[str, float]
    
    # Metrics
    rmse: float
    mae: float
    r_squared: float
    
    # Predicted/Observed ratios
    ratios: Dict[str, float]
    
    # Pass/Fail criteria
    within_2fold: bool  # All ratios within 0.5-2.0
    status: str  # 'passed', 'failed', 'acceptable'
    
    # Notes
    notes: List[str]


# Literature PK data for validation drugs
VALIDATION_DRUGS = {
    "aspirin": LiteraturePKData(
        drug_name="Aspirin",
        drugbank_id="DB00945",
        cmax_mg_l=4.5,
        cmax_sd=1.2,
        tmax_h=0.75,
        tmax_sd=0.25,
        auc_mg_h_l=12.3,
        auc_sd=3.1,
        half_life_h=0.3,  # Very short (acetylsalicylic acid)
        clearance_l_h=35.0,
        vd_l=170.0,  # 0.17 L/kg * 70 kg
        dose_mg=500,
        route="oral",
        reference="Pedersen & FitzGerald, Annu Rev Pharmacol Toxicol 1984"
    ),
    "warfarin": LiteraturePKData(
        drug_name="Warfarin",
        drugbank_id="DB00682",
        cmax_mg_l=1.8,
        cmax_sd=0.4,
        tmax_h=4.0,
        tmax_sd=1.0,
        auc_mg_h_l=72.0,
        auc_sd=18.0,
        half_life_h=40.0,  # Long half-life
        clearance_l_h=0.2,  # Very low clearance
        vd_l=8.0,  # Small Vd
        dose_mg=10,
        route="oral",
        reference="Holford, Clin Pharmacokinet 1986"
    ),
    "midazolam": LiteraturePKData(
        drug_name="Midazolam",
        drugbank_id="DB00683",
        cmax_mg_l=45.0,
        cmax_sd=12.0,
        tmax_h=0.5,
        tmax_sd=0.2,
        auc_mg_h_l=90.0,
        auc_sd=25.0,
        half_life_h=2.5,
        clearance_l_h=27.0,
        vd_l=98.0,  # 1.4 L/kg * 70 kg
        dose_mg=7.5,
        route="oral",
        reference="Olkkola et al, Clin Pharmacol Ther 1993"
    ),
    "digoxin": LiteraturePKData(
        drug_name="Digoxin",
        drugbank_id="DB00390",
        cmax_mg_l=1.2,
        cmax_sd=0.3,
        tmax_h=1.5,
        tmax_sd=0.5,
        auc_mg_h_l=24.0,
        auc_sd=6.0,
        half_life_h=36.0,  # Long half-life
        clearance_l_h=11.0,
        vd_l=500.0,  # Very large Vd (tissue binding)
        dose_mg=0.5,
        route="oral",
        reference="Reuning et al, J Pharmacokinet Biopharm 1973"
    ),
    "caffeine": LiteraturePKData(
        drug_name="Caffeine",
        drugbank_id="DB00201",
        cmax_mg_l=8.0,
        cmax_sd=2.0,
        tmax_h=1.0,
        tmax_sd=0.3,
        auc_mg_h_l=48.0,
        auc_sd=12.0,
        half_life_h=5.0,  # Moderate half-life
        clearance_l_h=7.2,
        vd_l=50.0,  # 0.7 L/kg * 70 kg
        dose_mg=200,
        route="oral",
        reference="Blanchard & Sawers, Br J Clin Pharmacol 1983"
    ),
    
    # ==================== BCS CLASS I (High Solubility, High Permeability) ====================
    "metoprolol": LiteraturePKData(
        drug_name="Metoprolol",
        drugbank_id="DB00264",
        cmax_mg_l=85.0,
        cmax_sd=22.0,
        tmax_h=1.7,
        tmax_sd=0.5,
        auc_mg_h_l=420.0,
        auc_sd=105.0,
        half_life_h=3.5,
        clearance_l_h=63.0,  # High hepatic extraction
        vd_l=290.0,  # 4.2 L/kg * 70 kg
        dose_mg=100,
        route="oral",
        reference="Regardh & Johnsson, Clin Pharmacokinet 1980; FDA Label 2023"
    ),
    
    "propranolol": LiteraturePKData(
        drug_name="Propranolol",
        drugbank_id="DB00571",
        cmax_mg_l=42.0,
        cmax_sd=15.0,
        tmax_h=1.5,
        tmax_sd=0.5,
        auc_mg_h_l=175.0,
        auc_sd=52.0,
        half_life_h=4.0,
        clearance_l_h=50.0,  # Extensive first-pass metabolism
        vd_l=270.0,  # 3.9 L/kg * 70 kg
        dose_mg=80,
        route="oral",
        reference="Shand et al, Clin Pharmacol Ther 1975; FDA Label"
    ),
    
    # ==================== BCS CLASS II (Low Solubility, High Permeability) ====================
    "ibuprofen": LiteraturePKData(
        drug_name="Ibuprofen",
        drugbank_id="DB01050",
        cmax_mg_l=35.0,
        cmax_sd=9.0,
        tmax_h=1.8,
        tmax_sd=0.4,
        auc_mg_h_l=95.0,
        auc_sd=24.0,
        half_life_h=2.0,
        clearance_l_h=3.5,
        vd_l=10.0,  # 0.14 L/kg * 70 kg (highly protein-bound)
        dose_mg=400,
        route="oral",
        reference="Davies, Clin Pharmacokinet 1998; FDA Label"
    ),
    
    "diclofenac": LiteraturePKData(
        drug_name="Diclofenac",
        drugbank_id="DB00586",
        cmax_mg_l=2.5,
        cmax_sd=0.8,
        tmax_h=1.0,
        tmax_sd=0.3,
        auc_mg_h_l=5.8,
        auc_sd=1.5,
        half_life_h=1.2,
        clearance_l_h=16.0,  # High hepatic clearance
        vd_l=14.0,  # 0.2 L/kg * 70 kg
        dose_mg=50,
        route="oral",
        reference="Willis et al, J Clin Pharmacol 1979; EMA Assessment Report 2014"
    ),
    
    "carbamazepine": LiteraturePKData(
        drug_name="Carbamazepine",
        drugbank_id="DB00564",
        cmax_mg_l=4.5,
        cmax_sd=1.2,
        tmax_h=6.0,  # Slow absorption
        tmax_sd=2.0,
        auc_mg_h_l=120.0,
        auc_sd=30.0,
        half_life_h=26.0,  # Long half-life, enzyme inducer
        clearance_l_h=1.8,
        vd_l=98.0,  # 1.4 L/kg * 70 kg
        dose_mg=200,
        route="oral",
        reference="Bertilsson, Clin Pharmacokinet 1978; FDA Label"
    ),
    
    # ==================== BCS CLASS III (High Solubility, Low Permeability) ====================
    "atenolol": LiteraturePKData(
        drug_name="Atenolol",
        drugbank_id="DB00335",
        cmax_mg_l=250.0,
        cmax_sd=60.0,
        tmax_h=2.5,
        tmax_sd=0.8,
        auc_mg_h_l=3500.0,
        auc_sd=875.0,
        half_life_h=6.0,
        clearance_l_h=9.8,  # Primarily renal
        vd_l=70.0,  # 1.0 L/kg * 70 kg
        dose_mg=50,
        route="oral",
        reference="Mason et al, Br J Clin Pharmacol 1979; FDA Label"
    ),
    
    "metformin": LiteraturePKData(
        drug_name="Metformin",
        drugbank_id="DB00331",
        cmax_mg_l=1.0,
        cmax_sd=0.3,
        tmax_h=2.5,
        tmax_sd=0.5,
        auc_mg_h_l=6.0,
        auc_sd=1.5,
        half_life_h=5.0,  # Renal elimination
        clearance_l_h=54.0,  # High renal clearance (OCT transporter)
        vd_l=350.0,  # 5.0 L/kg * 70 kg (distributes widely)
        dose_mg=500,
        route="oral",
        reference="Tucker et al, Br J Clin Pharmacol 1981; FDA Label 2023"
    ),
    
    # ==================== BCS CLASS IV (Low Solubility, Low Permeability) ====================
    "furosemide": LiteraturePKData(
        drug_name="Furosemide",
        drugbank_id="DB00695",
        cmax_mg_l=2.2,
        cmax_sd=0.7,
        tmax_h=1.0,
        tmax_sd=0.3,
        auc_mg_h_l=9.5,
        auc_sd=2.4,
        half_life_h=1.5,
        clearance_l_h=8.5,  # Renal + hepatic
        vd_l=12.0,  # 0.17 L/kg * 70 kg (highly protein-bound)
        dose_mg=40,
        route="oral",
        reference="Hammarlund et al, Br J Clin Pharmacol 1984; FDA Label"
    ),
    
    # ==================== COMPLEX KINETICS ====================
    "theophylline": LiteraturePKData(
        drug_name="Theophylline",
        drugbank_id="DB00277",
        cmax_mg_l=12.0,
        cmax_sd=3.0,
        tmax_h=1.5,
        tmax_sd=0.4,
        auc_mg_h_l=150.0,
        auc_sd=45.0,
        half_life_h=8.0,  # Narrow therapeutic index (10-20 mg/L)
        clearance_l_h=3.5,  # CYP1A2, variable
        vd_l=35.0,  # 0.5 L/kg * 70 kg
        dose_mg=300,
        route="oral",
        reference="Hendeles et al, Clin Pharmacokinet 1978; FDA Label"
    ),
    
    "phenytoin": LiteraturePKData(
        drug_name="Phenytoin",
        drugbank_id="DB00252",
        cmax_mg_l=15.0,
        cmax_sd=4.0,
        tmax_h=8.0,  # Slow, variable absorption
        tmax_sd=3.0,
        auc_mg_h_l=380.0,
        auc_sd=95.0,
        half_life_h=22.0,  # Non-linear kinetics (Michaelis-Menten)
        clearance_l_h=2.0,  # Saturable (CYP2C9, CYP2C19)
        vd_l=45.0,  # 0.65 L/kg * 70 kg
        dose_mg=300,
        route="oral",
        reference="Richens, Br J Clin Pharmacol 1979; FDA Label"
    ),
    
    "ethanol": LiteraturePKData(
        drug_name="Ethanol",
        drugbank_id="DB00898",
        cmax_mg_l=800.0,  # 0.08% BAC
        cmax_sd=150.0,
        tmax_h=0.5,
        tmax_sd=0.2,
        auc_mg_h_l=3200.0,
        auc_sd=640.0,
        half_life_h=None,  # Zero-order kinetics, no meaningful t½
        clearance_l_h=10.0,  # Zero-order: ~7-10 g/h
        vd_l=42.0,  # 0.6 L/kg * 70 kg (total body water)
        dose_mg=20000,  # 20g (2 drinks)
        route="oral",
        reference="Jones, Alcohol Clin Exp Res 2010; Pharmacol Rev 1989"
    ),
    
    # ==================== PRODRUGS ====================
    "enalapril": LiteraturePKData(
        drug_name="Enalapril",
        drugbank_id="DB00584",
        cmax_mg_l=0.06,  # Parent (prodrug)
        cmax_sd=0.02,
        tmax_h=1.0,
        tmax_sd=0.3,
        auc_mg_h_l=0.35,  # Parent AUC (rapidly converted)
        auc_sd=0.09,
        half_life_h=2.0,  # Enalaprilat (active): 11h
        clearance_l_h=18.0,  # High for parent (conversion)
        vd_l=40.0,  # Enalaprilat Vd
        dose_mg=10,
        route="oral",
        reference="Till et al, Br J Clin Pharmacol 1984; FDA Label"
    ),
    
    "clopidogrel": LiteraturePKData(
        drug_name="Clopidogrel",
        drugbank_id="DB00758",
        cmax_mg_l=3.0,  # Parent (inactive)
        cmax_sd=1.0,
        tmax_h=0.75,
        tmax_sd=0.25,
        auc_mg_h_l=8.5,  # Parent AUC
        auc_sd=2.5,
        half_life_h=6.0,  # Active metabolite: 8h
        clearance_l_h=28.0,  # High (CYP2C19 activation)
        vd_l=300.0,  # Active metabolite Vd
        dose_mg=75,
        route="oral",
        reference="Savi et al, Thromb Haemost 2000; FDA Label; CYP2C19 PM/IM data"
    ),
    
    # ==================== PEDIATRIC/GERIATRIC PROBE ====================
    "paracetamol": LiteraturePKData(
        drug_name="Paracetamol (Acetaminophen)",
        drugbank_id="DB00316",
        cmax_mg_l=15.0,
        cmax_sd=4.0,
        tmax_h=0.75,
        tmax_sd=0.25,
        auc_mg_h_l=45.0,
        auc_sd=11.0,
        half_life_h=2.5,  # Adults; shorter in children
        clearance_l_h=18.0,  # UGT + CYP2E1
        vd_l=70.0,  # 1.0 L/kg * 70 kg
        dose_mg=1000,
        route="oral",
        reference="Forrest et al, Clin Pharmacokinet 1982; FDA Label; Pediatric data"
    ),
    
    # ==================== ADDITIONAL HIGH-IMPACT DRUGS ====================
    "simvastatin": LiteraturePKData(
        drug_name="Simvastatin",
        drugbank_id="DB00641",
        cmax_mg_l=0.015,  # Active (simvastatin acid)
        cmax_sd=0.005,
        tmax_h=1.5,
        tmax_sd=0.5,
        auc_mg_h_l=0.08,  # Very low (extensive first-pass)
        auc_sd=0.03,
        half_life_h=2.0,  # Active metabolite
        clearance_l_h=35.0,  # High (CYP3A4)
        vd_l=350.0,  # 5.0 L/kg * 70 kg (lipophilic)
        dose_mg=20,
        route="oral",
        reference="Corsini et al, Clin Pharmacokinet 1999; FDA Label"
    ),
    
    "amoxicillin": LiteraturePKData(
        drug_name="Amoxicillin",
        drugbank_id="DB01060",
        cmax_mg_l=8.0,
        cmax_sd=2.0,
        tmax_h=1.5,
        tmax_sd=0.5,
        auc_mg_h_l=36.0,
        auc_sd=9.0,
        half_life_h=1.0,  # Rapid renal elimination
        clearance_l_h=18.0,  # Primarily renal
        vd_l=20.0,  # 0.3 L/kg * 70 kg (hydrophilic)
        dose_mg=500,
        route="oral",
        reference="Gordon et al, Clin Pharmacokinet 1984; FDA Label"
    ),
    
    "omeprazole": LiteraturePKData(
        drug_name="Omeprazole",
        drugbank_id="DB00338",
        cmax_mg_l=0.65,
        cmax_sd=0.20,
        tmax_h=1.5,
        tmax_sd=0.5,
        auc_mg_h_l=1.9,
        auc_sd=0.6,
        half_life_h=1.0,  # Short (CYP2C19)
        clearance_l_h=35.0,  # High hepatic clearance
        vd_l=25.0,  # 0.35 L/kg * 70 kg
        dose_mg=20,
        route="oral",
        reference="Andersson et al, Clin Pharmacokinet 1993; FDA Label; CYP2C19 PM data"
    ),
    
    # ==================== ANTIDEPRESSANTS (SSRIs) ====================
    "fluoxetine": LiteraturePKData(
        drug_name="Fluoxetine",
        drugbank_id="DB00472",
        cmax_mg_l=15.0,
        cmax_sd=4.5,
        tmax_h=6.0,
        tmax_sd=2.0,
        auc_mg_h_l=350.0,
        auc_sd=95.0,
        half_life_h=96.0,  # 4-6 days (very long)
        clearance_l_h=15.0,
        vd_l=2000.0,  # Very large Vd (28 L/kg * 70 kg)
        dose_mg=20,
        route="oral",
        reference="Bergstrom et al, Clin Pharmacokinet 1988; FDA Label 2023"
    ),
    
    "sertraline": LiteraturePKData(
        drug_name="Sertraline",
        drugbank_id="DB01104",
        cmax_mg_l=25.0,
        cmax_sd=7.5,
        tmax_h=4.5,
        tmax_sd=1.5,
        auc_mg_h_l=550.0,
        auc_sd=140.0,
        half_life_h=26.0,  # 22-36h
        clearance_l_h=12.0,
        vd_l=1400.0,  # 20 L/kg * 70 kg
        dose_mg=50,
        route="oral",
        reference="DeVane et al, J Clin Psychiatry 2002; FDA Label"
    ),
    
    "paroxetine": LiteraturePKData(
        drug_name="Paroxetine",
        drugbank_id="DB00715",
        cmax_mg_l=30.0,
        cmax_sd=9.0,
        tmax_h=5.2,
        tmax_sd=1.5,
        auc_mg_h_l=420.0,
        auc_sd=110.0,
        half_life_h=21.0,
        clearance_l_h=36.0,  # CYP2D6 extensive metabolizer
        vd_l=1100.0,  # 17 L/kg * 70 kg
        dose_mg=20,
        route="oral",
        reference="Kaye et al, Acta Psychiatr Scand 1989; FDA Label"
    ),
    
    "citalopram": LiteraturePKData(
        drug_name="Citalopram",
        drugbank_id="DB00215",
        cmax_mg_l=30.0,
        cmax_sd=8.0,
        tmax_h=4.0,
        tmax_sd=1.2,
        auc_mg_h_l=600.0,
        auc_sd=155.0,
        half_life_h=35.0,
        clearance_l_h=20.0,
        vd_l=1000.0,  # 14 L/kg * 70 kg
        dose_mg=20,
        route="oral",
        reference="Bezchlibnyk-Butler & Jeffries, Clin Pharmacokinet 1996"
    ),
    
    "escitalopram": LiteraturePKData(
        drug_name="Escitalopram",
        drugbank_id="DB01175",
        cmax_mg_l=18.0,
        cmax_sd=5.0,
        tmax_h=5.0,
        tmax_sd=1.5,
        auc_mg_h_l=350.0,
        auc_sd=90.0,
        half_life_h=27.0,  # 27-32h
        clearance_l_h=22.0,
        vd_l=840.0,  # 12 L/kg * 70 kg
        dose_mg=10,
        route="oral",
        reference="Waugh & Goa, Drugs 2003; FDA Label"
    ),
    
    # ==================== ANTIDEPRESSANTS (SNRIs) ====================
    "venlafaxine": LiteraturePKData(
        drug_name="Venlafaxine",
        drugbank_id="DB00285",
        cmax_mg_l=150.0,
        cmax_sd=45.0,
        tmax_h=2.0,
        tmax_sd=0.5,
        auc_mg_h_l=900.0,
        auc_sd=230.0,
        half_life_h=5.0,  # Parent drug
        clearance_l_h=63.0,
        vd_l=490.0,  # 7 L/kg * 70 kg
        dose_mg=75,
        route="oral",
        reference="Howell et al, J Clin Pharmacol 1993; FDA Label"
    ),
    
    "duloxetine": LiteraturePKData(
        drug_name="Duloxetine",
        drugbank_id="DB00476",
        cmax_mg_l=47.0,
        cmax_sd=12.0,
        tmax_h=6.0,
        tmax_sd=2.0,
        auc_mg_h_l=650.0,
        auc_sd=170.0,
        half_life_h=12.0,
        clearance_l_h=70.0,
        vd_l=1640.0,  # 23 L/kg * 70 kg
        dose_mg=60,
        route="oral",
        reference="Lantz et al, Clin Pharmacokinet 2003; FDA Label"
    ),
    
    "desvenlafaxine": LiteraturePKData(
        drug_name="Desvenlafaxine",
        drugbank_id="DB06700",
        cmax_mg_l=180.0,
        cmax_sd=48.0,
        tmax_h=7.5,
        tmax_sd=2.0,
        auc_mg_h_l=2400.0,
        auc_sd=620.0,
        half_life_h=11.0,  # 10-12h
        clearance_l_h=28.0,
        vd_l=420.0,  # 6 L/kg * 70 kg
        dose_mg=50,
        route="oral",
        reference="DeMartinis et al, Clin Pharmacokinet 2007; FDA Label"
    ),
    
    # ==================== ANTIDEPRESSANTS (Tricyclics) ====================
    "amitriptyline": LiteraturePKData(
        drug_name="Amitriptyline",
        drugbank_id="DB00321",
        cmax_mg_l=65.0,
        cmax_sd=20.0,
        tmax_h=4.0,
        tmax_sd=1.5,
        auc_mg_h_l=1200.0,
        auc_sd=320.0,
        half_life_h=25.0,  # 16-40h
        clearance_l_h=35.0,
        vd_l=1400.0,  # 20 L/kg * 70 kg
        dose_mg=50,
        route="oral",
        reference="Atherley & Curry, J Pharm Pharmacol 1971; FDA Label"
    ),
    
    "nortriptyline": LiteraturePKData(
        drug_name="Nortriptyline",
        drugbank_id="DB00540",
        cmax_mg_l=50.0,
        cmax_sd=15.0,
        tmax_h=7.5,
        tmax_sd=2.5,
        auc_mg_h_l=980.0,
        auc_sd=260.0,
        half_life_h=28.0,  # 18-44h
        clearance_l_h=28.0,
        vd_l=1300.0,  # 18 L/kg * 70 kg
        dose_mg=25,
        route="oral",
        reference="Alexanderson et al, Eur J Clin Pharmacol 1969"
    ),
    
    # ==================== ANTIDEPRESSANTS (Atypical) ====================
    "bupropion": LiteraturePKData(
        drug_name="Bupropion",
        drugbank_id="DB01156",
        cmax_mg_l=135.0,
        cmax_sd=40.0,
        tmax_h=3.0,
        tmax_sd=1.0,
        auc_mg_h_l=1450.0,
        auc_sd=380.0,
        half_life_h=14.0,  # Parent drug
        clearance_l_h=120.0,  # High hepatic clearance
        vd_l=2800.0,  # 40 L/kg * 70 kg
        dose_mg=150,
        route="oral",
        reference="Schroeder, J Clin Psychiatry 1983; FDA Label"
    ),
    
    "mirtazapine": LiteraturePKData(
        drug_name="Mirtazapine",
        drugbank_id="DB00370",
        cmax_mg_l=54.0,
        cmax_sd=16.0,
        tmax_h=2.0,
        tmax_sd=0.5,
        auc_mg_h_l=900.0,
        auc_sd=240.0,
        half_life_h=24.0,  # 20-40h
        clearance_l_h=32.0,
        vd_l=1150.0,  # 16.4 L/kg * 70 kg
        dose_mg=30,
        route="oral",
        reference="Timmer et al, Clin Pharmacokinet 2000; FDA Label"
    ),
    
    # ==================== ANXIOLYTICS/HYPNOTICS ====================
    "alprazolam": LiteraturePKData(
        drug_name="Alprazolam",
        drugbank_id="DB00404",
        cmax_mg_l=18.0,
        cmax_sd=5.0,
        tmax_h=1.8,
        tmax_sd=0.5,
        auc_mg_h_l=125.0,
        auc_sd=32.0,
        half_life_h=12.0,  # 11-15h
        clearance_l_h=7.5,
        vd_l=140.0,  # 2.0 L/kg * 70 kg
        dose_mg=1.0,
        route="oral",
        reference="Greenblatt et al, Clin Pharmacol Ther 1983; FDA Label"
    ),
    
    "lorazepam": LiteraturePKData(
        drug_name="Lorazepam",
        drugbank_id="DB00186",
        cmax_mg_l=20.0,
        cmax_sd=6.0,
        tmax_h=2.0,
        tmax_sd=0.5,
        auc_mg_h_l=220.0,
        auc_sd=55.0,
        half_life_h=14.0,  # 12-18h
        clearance_l_h=6.0,
        vd_l=98.0,  # 1.4 L/kg * 70 kg
        dose_mg=2.0,
        route="oral",
        reference="Greenblatt et al, J Clin Pharmacol 1979; FDA Label"
    ),
    
    "zolpidem": LiteraturePKData(
        drug_name="Zolpidem",
        drugbank_id="DB00425",
        cmax_mg_l=121.0,
        cmax_sd=32.0,
        tmax_h=1.6,
        tmax_sd=0.4,
        auc_mg_h_l=460.0,
        auc_sd=115.0,
        half_life_h=2.6,  # 1.5-4.5h
        clearance_l_h=17.5,
        vd_l=70.0,  # 1.0 L/kg * 70 kg
        dose_mg=10,
        route="oral",
        reference="Greenblatt et al, Clin Pharmacokinet 1998; FDA Label"
    ),
    
    # ==================== ANTIPSYCHOTICS (Atypical) ====================
    "risperidone": LiteraturePKData(
        drug_name="Risperidone",
        drugbank_id="DB00734",
        cmax_mg_l=12.0,
        cmax_sd=3.5,
        tmax_h=1.0,
        tmax_sd=0.3,
        auc_mg_h_l=95.0,
        auc_sd=25.0,
        half_life_h=3.0,  # Parent drug
        clearance_l_h=25.0,
        vd_l=105.0,  # 1.5 L/kg * 70 kg
        dose_mg=2.0,
        route="oral",
        reference="Huang et al, Drug Metab Dispos 1993; FDA Label"
    ),
    
    "quetiapine": LiteraturePKData(
        drug_name="Quetiapine",
        drugbank_id="DB01224",
        cmax_mg_l=390.0,
        cmax_sd=105.0,
        tmax_h=1.5,
        tmax_sd=0.5,
        auc_mg_h_l=1520.0,
        auc_sd=400.0,
        half_life_h=6.0,
        clearance_l_h=120.0,  # High clearance
        vd_l=1400.0,  # 10 L/kg * 70 kg
        dose_mg=200,
        route="oral",
        reference="DeVane & Nemeroff, Clin Pharmacokinet 2001; FDA Label"
    ),
    
    "olanzapine": LiteraturePKData(
        drug_name="Olanzapine",
        drugbank_id="DB00334",
        cmax_mg_l=31.0,
        cmax_sd=9.0,
        tmax_h=5.0,
        tmax_sd=1.5,
        auc_mg_h_l=550.0,
        auc_sd=145.0,
        half_life_h=33.0,  # 21-54h
        clearance_l_h=25.0,
        vd_l=1400.0,  # 20 L/kg * 70 kg
        dose_mg=10,
        route="oral",
        reference="Callaghan et al, Clin Pharmacokinet 1999; FDA Label"
    ),
    
    # ==================== MOOD STABILIZERS ====================
    "lithium": LiteraturePKData(
        drug_name="Lithium",
        drugbank_id="DB01356",
        cmax_mg_l=1.0,  # mEq/L therapeutic range
        cmax_sd=0.2,
        tmax_h=2.0,
        tmax_sd=0.5,
        auc_mg_h_l=18.0,
        auc_sd=4.5,
        half_life_h=24.0,  # 18-36h
        clearance_l_h=1.5,  # Renal clearance
        vd_l=42.0,  # 0.6 L/kg * 70 kg
        dose_mg=600,  # Lithium carbonate
        route="oral",
        reference="Cooper & Simpson, Br J Clin Pharmacol 1978; FDA Label"
    ),
    
    "lamotrigine": LiteraturePKData(
        drug_name="Lamotrigine",
        drugbank_id="DB00555",
        cmax_mg_l=3.8,
        cmax_sd=1.0,
        tmax_h=2.5,
        tmax_sd=0.8,
        auc_mg_h_l=72.0,
        auc_sd=19.0,
        half_life_h=29.0,  # 24-35h
        clearance_l_h=2.5,
        vd_l=98.0,  # 1.4 L/kg * 70 kg
        dose_mg=100,
        route="oral",
        reference="Rambeck et al, Epilepsy Res 1993; FDA Label"
    ),
    
    "valproic_acid": LiteraturePKData(
        drug_name="Valproic Acid",
        drugbank_id="DB00313",
        cmax_mg_l=100.0,
        cmax_sd=25.0,
        tmax_h=2.0,
        tmax_sd=0.5,
        auc_mg_h_l=1200.0,
        auc_sd=310.0,
        half_life_h=15.0,  # 9-16h
        clearance_l_h=0.45,  # Low clearance
        vd_l=10.0,  # 0.14 L/kg * 70 kg (highly protein-bound)
        dose_mg=500,
        route="oral",
        reference="Gugler & von Unruh, Clin Pharmacokinet 1980; FDA Label"
    ),
    
    # ==================== STIMULANTS (ADHD) ====================
    "methylphenidate": LiteraturePKData(
        drug_name="Methylphenidate",
        drugbank_id="DB00422",
        cmax_mg_l=8.5,
        cmax_sd=2.5,
        tmax_h=1.5,
        tmax_sd=0.5,
        auc_mg_h_l=23.0,
        auc_sd=6.0,
        half_life_h=2.5,  # 2-4h
        clearance_l_h=65.0,  # High clearance
        vd_l=230.0,  # 3.3 L/kg * 70 kg
        dose_mg=20,
        route="oral",
        reference="Patrick et al, J Clin Pharmacol 1987; FDA Label"
    ),
    
    "atomoxetine": LiteraturePKData(
        drug_name="Atomoxetine",
        drugbank_id="DB00289",
        cmax_mg_l=570.0,
        cmax_sd=150.0,
        tmax_h=1.0,
        tmax_sd=0.3,
        auc_mg_h_l=4200.0,
        auc_sd=1100.0,
        half_life_h=5.2,  # Extensive metabolizers
        clearance_l_h=13.0,
        vd_l=95.0,  # 1.35 L/kg * 70 kg
        dose_mg=40,
        route="oral",
        reference="Sauer et al, Drug Metab Dispos 2003; FDA Label"
    ),
    
    # ==================== OPIOIDS ====================
    "morphine": LiteraturePKData(
        drug_name="Morphine",
        drugbank_id="DB00295",
        cmax_mg_l=65.0,
        cmax_sd=18.0,
        tmax_h=1.0,
        tmax_sd=0.3,
        auc_mg_h_l=180.0,
        auc_sd=48.0,
        half_life_h=2.5,  # 2-4h
        clearance_l_h=80.0,  # High hepatic clearance
        vd_l=280.0,  # 4.0 L/kg * 70 kg
        dose_mg=30,
        route="oral",
        reference="Osborne et al, Clin Pharmacol Ther 1990; FDA Label"
    ),
    
    "oxycodone": LiteraturePKData(
        drug_name="Oxycodone",
        drugbank_id="DB00497",
        cmax_mg_l=55.0,
        cmax_sd=15.0,
        tmax_h=1.3,
        tmax_sd=0.4,
        auc_mg_h_l=285.0,
        auc_sd=75.0,
        half_life_h=3.5,  # 3-4.5h
        clearance_l_h=45.0,
        vd_l=280.0,  # 4.0 L/kg * 70 kg
        dose_mg=20,
        route="oral",
        reference="Poyhia et al, Br J Clin Pharmacol 1992; FDA Label"
    ),
    
    "tramadol": LiteraturePKData(
        drug_name="Tramadol",
        drugbank_id="DB00193",
        cmax_mg_l=280.0,
        cmax_sd=75.0,
        tmax_h=2.0,
        tmax_sd=0.5,
        auc_mg_h_l=1850.0,
        auc_sd=480.0,
        half_life_h=6.3,  # 5.5-7.5h
        clearance_l_h=35.0,
        vd_l=350.0,  # 5.0 L/kg * 70 kg
        dose_mg=100,
        route="oral",
        reference="Lintz et al, Int J Clin Pharmacol Ther 1998; FDA Label"
    ),
    
    # ==================== ANTICOAGULANTS ====================
    "rivaroxaban": LiteraturePKData(
        drug_name="Rivaroxaban",
        drugbank_id="DB06228",
        cmax_mg_l=215.0,
        cmax_sd=55.0,
        tmax_h=2.5,
        tmax_sd=0.8,
        auc_mg_h_l=2830.0,
        auc_sd=730.0,
        half_life_h=8.0,  # 5-9h
        clearance_l_h=7.0,
        vd_l=70.0,  # 1.0 L/kg * 70 kg
        dose_mg=20,
        route="oral",
        reference="Kubitza et al, Clin Pharmacokinet 2012; FDA Label"
    ),
    
    "apixaban": LiteraturePKData(
        drug_name="Apixaban",
        drugbank_id="DB06605",
        cmax_mg_l=170.0,
        cmax_sd=45.0,
        tmax_h=3.0,
        tmax_sd=1.0,
        auc_mg_h_l=1920.0,
        auc_sd=500.0,
        half_life_h=12.0,
        clearance_l_h=3.3,
        vd_l=28.0,  # 0.4 L/kg * 70 kg
        dose_mg=5.0,
        route="oral",
        reference="Frost et al, Clin Pharmacokinet 2013; FDA Label"
    ),
    
    # ============================================================================
    # CHALLENGING DRUGS EXPANSION (51-62) - High complexity cases
    # ============================================================================
    
    # CARDIOVASCULAR - Challenging Cases
    "verapamil": LiteraturePKData(
        drug_name="Verapamil",
        drugbank_id="DB00661",
        cmax_mg_l=0.125,  # Extensive first-pass metabolism
        tmax_h=1.5,
        auc_mg_h_l=0.45,
        half_life_h=4.8,
        clearance_l_h=83.3,  # Very high clearance
        vd_l=400.0,  # Large Vd
        dose_mg=80,
        route="oral",
        reference="Abbott GD et al. Clin Pharmacol Ther 1985; 38:690-695 (High first-pass, CYP3A4, P-gp substrate)"
    ),
    "diltiazem": LiteraturePKData(
        drug_name="Diltiazem",
        drugbank_id="DB00343",
        cmax_mg_l=0.215,
        tmax_h=2.5,
        auc_mg_h_l=1.12,
        half_life_h=4.2,
        clearance_l_h=53.6,
        vd_l=305.0,
        dose_mg=60,
        route="oral",
        reference="Yeung PK et al. J Clin Pharmacol 1990; 30:551-556 (Auto-induction, active metabolite desacetyldiltiazem)"
    ),
    "amlodipine": LiteraturePKData(
        drug_name="Amlodipine",
        drugbank_id="DB00381",
        cmax_mg_l=0.0046,  # Very low Cmax
        tmax_h=8.0,  # Delayed absorption
        auc_mg_h_l=0.18,
        half_life_h=48.0,  # Extremely long half-life
        clearance_l_h=27.8,
        vd_l=1920.0,  # Very large Vd
        dose_mg=5,
        route="oral",
        reference="Abernethy DR et al. J Cardiovasc Pharmacol 1989; 13(Suppl 4):S34-S39 (Long t½, high protein binding 97.5%)"
    ),
    
    # ANTIBIOTICS - Complex PK
    "vancomycin": LiteraturePKData(
        drug_name="Vancomycin",
        drugbank_id="DB00512",
        cmax_mg_l=35.2,  # IV infusion
        tmax_h=1.0,
        auc_mg_h_l=420.0,
        half_life_h=6.0,
        clearance_l_h=4.76,
        vd_l=40.8,  # Renal elimination
        dose_mg=1000,
        route="iv",
        reference="Rybak MJ et al. Clin Infect Dis 2009; 49:325-327 (TDM critical, nephrotoxicity, AUC/MIC target)"
    ),
    "gentamicin": LiteraturePKData(
        drug_name="Gentamicin",
        drugbank_id="DB00798",
        cmax_mg_l=8.5,
        tmax_h=0.5,
        auc_mg_h_l=48.0,
        half_life_h=2.5,
        clearance_l_h=5.2,
        vd_l=18.2,  # Hydrophilic, renal elimination
        dose_mg=240,
        route="iv",
        reference="Nicolau DP et al. Clin Pharmacokinet 1995; 29:399-416 (Once-daily dosing, concentration-dependent killing)"
    ),
    "meropenem": LiteraturePKData(
        drug_name="Meropenem",
        drugbank_id="DB00760",
        cmax_mg_l=52.8,
        tmax_h=0.5,
        auc_mg_h_l=78.4,
        half_life_h=1.0,  # Very short
        clearance_l_h=12.8,
        vd_l=18.5,
        dose_mg=1000,
        route="iv",
        reference="Kuti JL et al. Antimicrob Agents Chemother 2008; 52:2849-2856 (Short t½, time-dependent killing)"
    ),
    
    # ONCOLOGY - High protein binding, complex distribution
    "paclitaxel": LiteraturePKData(
        drug_name="Paclitaxel",
        drugbank_id="DB01229",
        cmax_mg_l=3.24,
        tmax_h=3.0,
        auc_mg_h_l=17.5,
        half_life_h=13.5,
        clearance_l_h=11.4,
        vd_l=227.0,
        dose_mg=175,  # mg/m²
        route="iv",
        reference="Gianni L et al. J Natl Cancer Inst 1995; 87:676-681 (High protein binding 95%, CYP2C8/3A4)"
    ),
    "doxorubicin": LiteraturePKData(
        drug_name="Doxorubicin",
        drugbank_id="DB00997",
        cmax_mg_l=1.85,
        tmax_h=0.25,
        auc_mg_h_l=4.2,
        half_life_h=30.0,  # Terminal half-life
        clearance_l_h=45.2,
        vd_l=2050.0,  # Massive tissue distribution
        dose_mg=60,  # mg/m²
        route="iv",
        reference="Robert J et al. Eur J Clin Pharmacol 1982; 22:421-425 (Cardiotoxicity, extensive tissue binding)"
    ),
    "imatinib": LiteraturePKData(
        drug_name="Imatinib",
        drugbank_id="DB00619",
        cmax_mg_l=3.65,
        tmax_h=2.5,
        auc_mg_h_l=58.7,
        half_life_h=18.0,
        clearance_l_h=8.5,
        vd_l=435.0,
        dose_mg=400,
        route="oral",
        reference="Peng B et al. J Clin Oncol 2004; 22:935-942 (CYP3A4, active metabolite N-desmethyl, 95% protein bound)"
    ),
    
    # IMMUNOSUPPRESSANTS - Narrow therapeutic index
    "tacrolimus": LiteraturePKData(
        drug_name="Tacrolimus",
        drugbank_id="DB00864",
        cmax_mg_l=0.029,  # ng/mL → mg/L
        tmax_h=1.5,
        auc_mg_h_l=0.26,
        half_life_h=11.7,
        clearance_l_h=38.5,
        vd_l=641.0,  # Large Vd
        dose_mg=5,
        route="oral",
        reference="Venkataramanan R et al. Clin Pharmacokinet 1995; 29:404-430 (CYP3A4/5, P-gp, TDM critical)"
    ),
    "cyclosporine": LiteraturePKData(
        drug_name="Cyclosporine",
        drugbank_id="DB00091",
        cmax_mg_l=1.42,
        tmax_h=1.5,
        auc_mg_h_l=8.9,
        half_life_h=8.4,
        clearance_l_h=33.7,
        vd_l=403.0,
        dose_mg=300,
        route="oral",
        reference="Ptachcinski RJ et al. Clin Pharmacokinet 1986; 11:107-132 (Microemulsion formulation, CYP3A4, TDM)"
    ),
    "mycophenolic_acid": LiteraturePKData(
        drug_name="Mycophenolic Acid",
        drugbank_id="DB01024",
        cmax_mg_l=24.5,
        tmax_h=0.75,
        auc_mg_h_l=52.3,
        half_life_h=17.9,  # MPA half-life (prodrug MMF)
        clearance_l_h=13.8,
        vd_l=54.0,
        dose_mg=1000,  # MMF dose
        route="oral",
        reference="Bullingham RE et al. Clin Pharmacokinet 1998; 34:429-455 (Prodrug MMF, UGT1A9, enterohepatic recirculation)"
    ),
}


class PBPKValidator:
    """
    PBPK model validator
    
    Compares model predictions against literature data
    for benchmark drugs with well-characterized PK
    """
    
    def __init__(self):
        """Initialize validator with literature data"""
        self.validation_drugs = VALIDATION_DRUGS
        logger.info(f"PBPK validator initialized with {len(self.validation_drugs)} drugs")
    
    def validate_drug(
        self,
        drug_name: str,
        predicted: Dict[str, float]
    ) -> ValidationResult:
        """
        Validate model predictions for a single drug
        
        Args:
            drug_name: Drug name (must be in VALIDATION_DRUGS)
            predicted: Dictionary with predicted PK parameters
                       Keys: 'cmax', 'tmax', 'auc', 'half_life', 'clearance', 'vd'
        
        Returns:
            ValidationResult object
        """
        if not NUMPY_AVAILABLE:
            logger.error("NumPy not available - validation requires NumPy")
            return ValidationResult(
                drug_name=drug_name,
                predicted=predicted,
                observed={},
                rmse=0,
                mae=0,
                r_squared=0,
                ratios={},
                within_2fold=False,
                status="error",
                notes=["NumPy not available"]
            )
        
        # Get literature data
        drug_key = drug_name.lower()
        if drug_key not in self.validation_drugs:
            logger.error(f"Drug {drug_name} not in validation set")
            return ValidationResult(
                drug_name=drug_name,
                predicted=predicted,
                observed={},
                rmse=0,
                mae=0,
                r_squared=0,
                ratios={},
                within_2fold=False,
                status="error",
                notes=[f"Drug not in validation set"]
            )
        
        lit_data = self.validation_drugs[drug_key]
        
        # Extract observed values
        observed = {
            'cmax': lit_data.cmax_mg_l,
            'tmax': lit_data.tmax_h,
            'auc': lit_data.auc_mg_h_l,
            'half_life': lit_data.half_life_h,
            'clearance': lit_data.clearance_l_h,
            'vd': lit_data.vd_l
        }
        
        # Filter to common keys
        common_keys = set(predicted.keys()) & set(observed.keys())
        common_keys = [k for k in common_keys if observed[k] is not None]
        
        if not common_keys:
            logger.warning(f"No common PK parameters for {drug_name}")
            return ValidationResult(
                drug_name=drug_name,
                predicted=predicted,
                observed=observed,
                rmse=0,
                mae=0,
                r_squared=0,
                ratios={},
                within_2fold=False,
                status="insufficient_data",
                notes=["No common PK parameters"]
            )
        
        # Calculate metrics
        pred_values = np.array([predicted[k] for k in common_keys])
        obs_values = np.array([observed[k] for k in common_keys])
        
        # RMSE
        rmse = np.sqrt(np.mean((pred_values - obs_values) ** 2))
        
        # MAE
        mae = np.mean(np.abs(pred_values - obs_values))
        
        # R² (coefficient of determination)
        ss_res = np.sum((obs_values - pred_values) ** 2)
        ss_tot = np.sum((obs_values - np.mean(obs_values)) ** 2)
        r_squared = 1 - (ss_res / ss_tot) if ss_tot > 0 else 0
        
        # Predicted/Observed ratios
        ratios = {k: predicted[k] / observed[k] for k in common_keys}
        
        # Check if within 2-fold (0.5 - 2.0 range)
        within_2fold = all(0.5 <= ratio <= 2.0 for ratio in ratios.values())
        
        # Determine status
        if within_2fold and r_squared > 0.7:
            status = "passed"
        elif within_2fold or r_squared > 0.5:
            status = "acceptable"
        else:
            status = "failed"
        
        # Generate notes
        notes = []
        if not within_2fold:
            out_of_range = [k for k, r in ratios.items() if r < 0.5 or r > 2.0]
            notes.append(f"Out of 2-fold range: {', '.join(out_of_range)}")
        if r_squared < 0.7:
            notes.append(f"R² below 0.7 (R²={r_squared:.3f})")
        
        logger.info(f"Validation for {drug_name}: {status} (R²={r_squared:.3f}, within 2-fold={within_2fold})")
        
        return ValidationResult(
            drug_name=drug_name,
            predicted=predicted,
            observed=observed,
            rmse=rmse,
            mae=mae,
            r_squared=r_squared,
            ratios=ratios,
            within_2fold=within_2fold,
            status=status,
            notes=notes
        )
    
    def validate_all(
        self,
        predictions: Dict[str, Dict[str, float]]
    ) -> Dict[str, ValidationResult]:
        """
        Validate predictions for all benchmark drugs
        
        Args:
            predictions: Dictionary mapping drug names to predicted PK parameters
        
        Returns:
            Dictionary mapping drug names to ValidationResult objects
        """
        results = {}
        
        for drug_name, predicted in predictions.items():
            results[drug_name] = self.validate_drug(drug_name, predicted)
        
        return results
    
    def generate_report(
        self,
        results: Dict[str, ValidationResult]
    ) -> Dict[str, Any]:
        """
        Generate validation report
        
        Args:
            results: Dictionary of ValidationResult objects
        
        Returns:
            Comprehensive validation report
        """
        if not NUMPY_AVAILABLE:
            return {"error": "NumPy not available"}
        
        # Overall statistics
        passed = sum(1 for r in results.values() if r.status == "passed")
        acceptable = sum(1 for r in results.values() if r.status == "acceptable")
        failed = sum(1 for r in results.values() if r.status == "failed")
        
        # Average metrics
        r_squared_values = [r.r_squared for r in results.values() if r.status != "error"]
        rmse_values = [r.rmse for r in results.values() if r.status != "error"]
        
        avg_r_squared = np.mean(r_squared_values) if r_squared_values else 0
        avg_rmse = np.mean(rmse_values) if rmse_values else 0
        
        # Within 2-fold percentage
        total_drugs = len(results)
        within_2fold_count = sum(1 for r in results.values() if r.within_2fold)
        within_2fold_pct = (within_2fold_count / total_drugs * 100) if total_drugs > 0 else 0
        
        report = {
            "summary": {
                "total_drugs": total_drugs,
                "passed": passed,
                "acceptable": acceptable,
                "failed": failed,
                "within_2fold_percentage": within_2fold_pct,
                "average_r_squared": avg_r_squared,
                "average_rmse": avg_rmse
            },
            "individual_results": {
                drug: asdict(result) for drug, result in results.items()
            },
            "conclusion": self._generate_conclusion(passed, acceptable, failed, avg_r_squared, within_2fold_pct)
        }
        
        return report
    
    def _generate_conclusion(
        self,
        passed: int,
        acceptable: int,
        failed: int,
        avg_r_squared: float,
        within_2fold_pct: float
    ) -> str:
        """Generate conclusion text"""
        total = passed + acceptable + failed
        
        if total == 0:
            return "No validation results available"
        
        if passed == total:
            return "✅ Excellent: All drugs passed validation (within 2-fold, R² > 0.7)"
        elif passed + acceptable >= total * 0.8:
            return f"✅ Good: {passed + acceptable}/{total} drugs acceptable or better (R²={avg_r_squared:.2f}, {within_2fold_pct:.1f}% within 2-fold)"
        elif passed + acceptable >= total * 0.6:
            return f"⚠️ Acceptable: {passed + acceptable}/{total} drugs acceptable or better (R²={avg_r_squared:.2f}). Some improvements needed."
        else:
            return f"❌ Needs Improvement: {failed}/{total} drugs failed validation (R²={avg_r_squared:.2f}). Model requires calibration."


# Singleton instance
_pbpk_validator: Optional[PBPKValidator] = None


def get_pbpk_validator() -> PBPKValidator:
    """Get or create singleton PBPK validator"""
    global _pbpk_validator
    if _pbpk_validator is None:
        _pbpk_validator = PBPKValidator()
    return _pbpk_validator


# Example usage and mock predictions for testing
def generate_mock_predictions() -> Dict[str, Dict[str, float]]:
    """Generate mock predictions for testing (with realistic noise)"""
    if not NUMPY_AVAILABLE:
        return {}
    
    mock_predictions = {}
    
    for drug_key, lit_data in VALIDATION_DRUGS.items():
        # Add 10-30% noise to simulate model predictions
        noise_factor = 0.8 + np.random.random() * 0.4  # 0.8 - 1.2
        
        mock_predictions[drug_key] = {
            'cmax': lit_data.cmax_mg_l * noise_factor if lit_data.cmax_mg_l else None,
            'tmax': lit_data.tmax_h * noise_factor if lit_data.tmax_h else None,
            'auc': lit_data.auc_mg_h_l * noise_factor if lit_data.auc_mg_h_l else None,
            'half_life': lit_data.half_life_h * noise_factor if lit_data.half_life_h else None,
            'clearance': lit_data.clearance_l_h * noise_factor if lit_data.clearance_l_h else None,
            'vd': lit_data.vd_l * noise_factor if lit_data.vd_l else None
        }
        
        # Remove None values
        mock_predictions[drug_key] = {
            k: v for k, v in mock_predictions[drug_key].items() if v is not None
        }
    
    return mock_predictions

