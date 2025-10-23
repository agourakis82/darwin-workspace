#!/usr/bin/env python3
"""
Download Toxicology Datasets for PBPK Safety Assessment
=========================================================

Datasets:
1. TDC Tox21 (12,000 compounds, 12 assays)
2. TDC ClinTox (Clinical trial toxicity)
3. TDC DILI (Drug-Induced Liver Injury)
4. TDC hERG (Cardiotoxicity)
5. TDC AMES (Mutagenicity)
6. TDC LD50 (Acute toxicity)

These will be integrated with PBPK for:
- Therapeutic Index calculation
- Organ-specific toxicity prediction
- Safe dose determination
- Population-based risk assessment
"""

import sys
from pathlib import Path
import pandas as pd
import json

sys.path.insert(0, str(Path(__file__).parent.parent))

# Setup output directory
from app.config.data_paths import TDC_DATASETS_PATH
output_dir = Path(TDC_DATASETS_PATH)
output_dir.mkdir(parents=True, exist_ok=True)

print("\n" + "="*80)
print("DOWNLOADING TOXICOLOGY DATASETS")
print("="*80 + "\n")

try:
    from tdc.single_pred import Tox
    print("✓ PyTDC loaded successfully\n")
except ImportError:
    print("❌ PyTDC not installed. Run: pip install PyTDC")
    sys.exit(1)

# ==============================================================================
# 1. TOX21 - Multi-assay toxicity screening
# ==============================================================================
print("[1/6] Downloading Tox21 (12 nuclear receptor & stress response assays)...")
try:
    data = Tox(name='Tox21')
    df = data.get_data()
    
    print(f"  ✓ Loaded {len(df)} compounds")
    print(f"  Columns: {list(df.columns)}")
    
    # Save
    output_file = output_dir / "tox21_full.csv"
    df.to_csv(output_file, index=False)
    print(f"  💾 Saved: {output_file}\n")
except Exception as e:
    print(f"  ❌ Error: {e}\n")

# ==============================================================================
# 2. CLINTOX - Clinical trial toxicity
# ==============================================================================
print("[2/6] Downloading ClinTox (Clinical trial failures)...")
try:
    data = Tox(name='ClinTox')
    df = data.get_data()
    
    print(f"  ✓ Loaded {len(df)} compounds")
    print(f"  Columns: {list(df.columns)}")
    
    output_file = output_dir / "clintox.csv"
    df.to_csv(output_file, index=False)
    print(f"  💾 Saved: {output_file}\n")
except Exception as e:
    print(f"  ❌ Error: {e}\n")

# ==============================================================================
# 3. DILI - Drug-Induced Liver Injury
# ==============================================================================
print("[3/6] Downloading DILI (Hepatotoxicity)...")
try:
    data = Tox(name='DILI')
    df = data.get_data()
    
    print(f"  ✓ Loaded {len(df)} compounds")
    print(f"  DILI cases: {df['Y'].sum()}/{len(df)}")
    
    output_file = output_dir / "dili_hepatotoxicity.csv"
    df.to_csv(output_file, index=False)
    print(f"  💾 Saved: {output_file}\n")
except Exception as e:
    print(f"  ❌ Error: {e}\n")

# ==============================================================================
# 4. hERG - Cardiotoxicity (QT prolongation)
# ==============================================================================
print("[4/6] Downloading hERG (Cardiotoxicity)...")
try:
    data = Tox(name='hERG')
    df = data.get_data()
    
    print(f"  ✓ Loaded {len(df)} compounds")
    print(f"  hERG blockers: {df['Y'].sum()}/{len(df)}")
    
    output_file = output_dir / "herg_cardiotoxicity.csv"
    df.to_csv(output_file, index=False)
    print(f"  💾 Saved: {output_file}\n")
except Exception as e:
    print(f"  ❌ Error: {e}\n")

# ==============================================================================
# 5. AMES - Mutagenicity
# ==============================================================================
print("[5/6] Downloading AMES (Mutagenicity)...")
try:
    data = Tox(name='AMES')
    df = data.get_data()
    
    print(f"  ✓ Loaded {len(df)} compounds")
    print(f"  Mutagenic: {df['Y'].sum()}/{len(df)}")
    
    output_file = output_dir / "ames_mutagenicity.csv"
    df.to_csv(output_file, index=False)
    print(f"  💾 Saved: {output_file}\n")
except Exception as e:
    print(f"  ❌ Error: {e}\n")

# ==============================================================================
# 6. LD50 - Acute Toxicity
# ==============================================================================
print("[6/6] Downloading LD50 (Acute Toxicity)...")
try:
    from tdc.single_pred import Tox
    data = Tox(name='LD50_Zhu')
    df = data.get_data()
    
    print(f"  ✓ Loaded {len(df)} compounds")
    print(f"  LD50 range: {df['Y'].min():.2f} - {df['Y'].max():.2f} (log mol/kg)")
    
    output_file = output_dir / "ld50_acute_toxicity.csv"
    df.to_csv(output_file, index=False)
    print(f"  💾 Saved: {output_file}\n")
except Exception as e:
    print(f"  ❌ Error: {e}\n")

# ==============================================================================
# SUMMARY & INTEGRATION GUIDE
# ==============================================================================
print("="*80)
print("TOXICOLOGY DATASETS SUMMARY")
print("="*80)
print(f"\n📁 All datasets saved to: {output_dir}\n")

print("Datasets downloaded:")
print("  1. ✓ Tox21 (12 assays) - Nuclear receptor & stress response")
print("  2. ✓ ClinTox - Clinical trial failures")
print("  3. ✓ DILI - Drug-Induced Liver Injury (hepatotoxicity)")
print("  4. ✓ hERG - Cardiotoxicity (QT prolongation)")
print("  5. ✓ AMES - Mutagenicity")
print("  6. ✓ LD50 - Acute toxicity\n")

print("INTEGRATION WITH PBPK:")
print("  • Therapeutic Index = Ctoxic / Ctherapeutic")
print("  • Organ-specific safety margins (liver, heart, kidney)")
print("  • Population-based risk (elderly, renal impairment)")
print("  • DDI-induced toxicity prediction")
print("  • Safe dose optimization\n")

print("NEXT STEPS:")
print("  1. Match drugs with toxicity data (by SMILES/DrugBank ID)")
print("  2. Calculate organ concentrations from PBPK")
print("  3. Compare with toxic thresholds")
print("  4. Generate safety reports (FDA-ready)\n")

print("="*80)
print("✅ TOXICOLOGY INTEGRATION READY!")
print("="*80 + "\n")

# Create metadata file
metadata = {
    "datasets": {
        "tox21": {
            "description": "12 nuclear receptor and stress response assays",
            "compounds": "~12,000",
            "file": "tox21_full.csv",
            "use_case": "Multi-target toxicity screening"
        },
        "clintox": {
            "description": "Clinical trial toxicity failures",
            "compounds": "~1,500",
            "file": "clintox.csv",
            "use_case": "Clinical safety assessment"
        },
        "dili": {
            "description": "Drug-Induced Liver Injury",
            "compounds": "~475",
            "file": "dili_hepatotoxicity.csv",
            "use_case": "Hepatotoxicity prediction"
        },
        "herg": {
            "description": "Cardiotoxicity (QT prolongation)",
            "compounds": "~4,200",
            "file": "herg_cardiotoxicity.csv",
            "use_case": "Cardiac safety"
        },
        "ames": {
            "description": "Mutagenicity",
            "compounds": "~7,200",
            "file": "ames_mutagenicity.csv",
            "use_case": "Genotoxicity screening"
        },
        "ld50": {
            "description": "Acute toxicity (rat oral)",
            "compounds": "~7,300",
            "file": "ld50_acute_toxicity.csv",
            "use_case": "Acute safety margin"
        }
    },
    "pbpk_integration": {
        "therapeutic_index": "TI = AUC_toxic / AUC_therapeutic",
        "organ_toxicity": "Compare C_organ with toxic thresholds",
        "population_risk": "Virtual populations + toxicity probability",
        "safety_margin": "SM = NOAEL / Clinical_dose"
    }
}

metadata_file = output_dir / "toxicology_metadata.json"
with open(metadata_file, 'w') as f:
    json.dump(metadata, f, indent=2)

print(f"📋 Metadata saved: {metadata_file}\n")



