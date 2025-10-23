"""
Normalize PK data units to consistent format (ng/mL)

Problem: Dataset has mixed units (mg/L, µg/mL, ng/mL)
Solution: Convert everything to ng/mL
"""

import json
import sys
from pathlib import Path
from typing import Dict, List

sys.path.insert(0, str(Path(__file__).parent.parent))
from config_paths import DATASETS_DIR


def detect_and_convert_units(value: float, dose_mg: float) -> float:
    """
    Detect likely units and convert to ng/mL
    
    Heuristic:
    - If Cmax > 10000: already in ng/mL
    - If Cmax < 0.01: in g/L (rare)
    - If 0.01 < Cmax < 1000: likely in mg/L (or µg/mL)
    - Relative to dose: Cmax should be ~0.1-10x dose in ng/mL for typical PK
    
    Conversion:
    - mg/L → ng/mL: multiply by 1000
    - µg/mL → ng/mL: multiply by 1000
    - g/L → ng/mL: multiply by 1,000,000
    """
    if value is None or value <= 0:
        return value
    
    # If already in ng/mL range (high values)
    if value > 5000:
        return value  # Already ng/mL
    
    # If in mg/L range (low values)
    if value < 1000:
        # Check if reasonable relative to dose
        # Typical Cmax in ng/mL is 10-1000x dose_mg (very rough)
        expected_ng_ml = dose_mg * 100  # rough estimate
        
        if value < expected_ng_ml / 100:
            # Too low, probably mg/L → convert to ng/mL
            return value * 1000
        else:
            # Already reasonable, assume ng/mL
            return value
    
    # Middle range (1000-5000): ambiguous, use dose heuristic
    expected_ng_ml = dose_mg * 100
    if value < expected_ng_ml / 10:
        return value * 1000  # Convert mg/L → ng/mL
    else:
        return value  # Already ng/mL


def normalize_dataset(input_file: Path, output_file: Path):
    """Normalize all PK values to ng/mL and ng*h/mL"""
    
    with open(input_file, 'r') as f:
        data = json.load(f)
    
    print(f"Loaded {len(data)} drugs")
    print(f"\nNormalizing units to ng/mL (Cmax) and ng*h/mL (AUC)...")
    
    converted_count = 0
    
    for drug in data:
        drug_name = drug.get('DrugName') or drug.get('name', 'Unknown')
        dose = drug.get('dose', 100.0)  # Default 100 mg
        
        # Get Cmax
        cmax_data = drug.get('cmax_obs') or drug.get('Cmax') or drug.get('cmax')
        if isinstance(cmax_data, dict):
            cmax = float(cmax_data.get('value', cmax_data.get('mean', 0)))
        else:
            cmax = float(cmax_data) if cmax_data else None
        
        # Get AUC
        auc_data = drug.get('auc_obs') or drug.get('AUC') or drug.get('auc')
        if isinstance(auc_data, dict):
            auc = float(auc_data.get('value', auc_data.get('mean', 0)))
        else:
            auc = float(auc_data) if auc_data else None
        
        if cmax and cmax > 0:
            original_cmax = cmax
            # Simple heuristic: if < 500, likely mg/L → ng/mL
            if cmax < 500:
                cmax = cmax * 1000
                converted_count += 1
                print(f"  {drug_name}: Cmax {original_cmax:.2f} → {cmax:.2f} ng/mL")
            
            # Update in drug dict
            if isinstance(drug.get('cmax_obs'), dict):
                drug['cmax_obs']['value'] = cmax
                drug['cmax_obs']['units'] = 'ng/mL'
            elif drug.get('cmax_obs'):
                drug['cmax_obs'] = {'value': cmax, 'units': 'ng/mL'}
            
            if isinstance(drug.get('Cmax'), dict):
                drug['Cmax']['value'] = cmax
                drug['Cmax']['units'] = 'ng/mL'
            elif drug.get('Cmax'):
                drug['Cmax'] = {'value': cmax, 'units': 'ng/mL'}
        
        if auc and auc > 0:
            original_auc = auc
            # Simple heuristic: if < 5000, likely mg*h/L → ng*h/mL
            if auc < 5000:
                auc = auc * 1000
            
            # Update in drug dict
            if isinstance(drug.get('auc_obs'), dict):
                drug['auc_obs']['value'] = auc
                drug['auc_obs']['units'] = 'ng*h/mL'
            elif drug.get('auc_obs'):
                drug['auc_obs'] = {'value': auc, 'units': 'ng*h/mL'}
            
            if isinstance(drug.get('AUC'), dict):
                drug['AUC']['value'] = auc
                drug['AUC']['units'] = 'ng*h/mL'
            elif drug.get('AUC'):
                drug['AUC'] = {'value': auc, 'units': 'ng*h/mL'}
    
    # Save normalized dataset
    with open(output_file, 'w') as f:
        json.dump(data, f, indent=2)
    
    print(f"\n✅ Normalized {converted_count} drugs")
    print(f"💾 Saved to: {output_file}")


if __name__ == "__main__":
    input_file = DATASETS_DIR / "ULTIMATE_DATASET_v1.json"
    output_file = DATASETS_DIR / "ULTIMATE_DATASET_v1_normalized.json"
    
    normalize_dataset(input_file, output_file)
    
    # Show sample
    print(f"\nSAMPLE (normalized):")
    with open(output_file, 'r') as f:
        data = json.load(f)
    
    for i, d in enumerate(data[:10]):
        name = d.get('DrugName') or d.get('name')
        cmax = d.get('cmax_obs') or d.get('Cmax')
        auc = d.get('auc_obs') or d.get('AUC')
        print(f"{name}: Cmax={cmax}, AUC={auc}")




