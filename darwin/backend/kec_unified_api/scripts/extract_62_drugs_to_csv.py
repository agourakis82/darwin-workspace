#!/usr/bin/env python3
"""
Extract 62 drugs from pbpk_validation.py to CSV for R
"""
import sys
from pathlib import Path
import csv
import json

sys.path.insert(0, str(Path(__file__).parent.parent))

from app.plugins.chemistry.services.pbpk.pbpk_validation import VALIDATION_DRUGS

# Extract to list
drugs_list = []
for drug_key, drug_data in VALIDATION_DRUGS.items():
    drugs_list.append({
        'drug_key': drug_key,
        'drug_name': drug_data.drug_name,
        'dose': drug_data.dose_mg,
        'route': drug_data.route,
        'cmax_obs': drug_data.cmax_mg_l if drug_data.cmax_mg_l else None,
        'tmax_obs': drug_data.tmax_h if drug_data.tmax_h else None,
        'auc_obs': drug_data.auc_mg_h_l if drug_data.auc_mg_h_l else None,
        'CL_lit': drug_data.clearance_l_h if drug_data.clearance_l_h else None,
        'Vd_lit': drug_data.vd_l if drug_data.vd_l else None,
        'half_life': drug_data.half_life_h if drug_data.half_life_h else None,
        'reference': drug_data.reference[:100] if drug_data.reference else ""  # Truncate
    })

print(f"Extracted {len(drugs_list)} drugs")

# Save as CSV
csv_path = Path(__file__).parent / "validation_drugs_62.csv"
with open(csv_path, 'w', newline='') as f:
    writer = csv.DictWriter(f, fieldnames=drugs_list[0].keys())
    writer.writeheader()
    writer.writerows(drugs_list)

print(f"✓ Saved CSV: {csv_path}")

# Save as JSON (easier for R)
json_path = Path(__file__).parent / "validation_drugs_62.json"
with open(json_path, 'w') as f:
    json.dump(drugs_list, f, indent=2)

print(f"✓ Saved JSON: {json_path}")
print(f"\nSummary:")
print(f"  Total drugs: {len(drugs_list)}")
print(f"  With Cmax: {sum(1 for d in drugs_list if d['cmax_obs'])}")
print(f"  With AUC: {sum(1 for d in drugs_list if d['auc_obs'])}")
print(f"  With CL: {sum(1 for d in drugs_list if d['CL_lit'])}")
print(f"  With Vd: {sum(1 for d in drugs_list if d['Vd_lit'])}")



