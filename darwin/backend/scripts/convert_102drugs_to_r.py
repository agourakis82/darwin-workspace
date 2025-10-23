#!/usr/bin/env python3
"""
Convert 102 drugs JSON to R format for PBPK validation
Author: Dr. Demetrios Chiuratto Agourakis
Date: 2025-10-21
"""

import json
from pathlib import Path

# Load 102 drugs
json_path = Path("/mnt/f/datasets/pbpk/validation_drugs_100.json")
output_r_path = Path("/home/agourakis82/workspace/kec-biomaterials-scaffolds/darwin/backend/kec_unified_api/scripts/validation_drugs_102.R")

with open(json_path) as f:
    drugs = json.load(f)

print(f"✅ Loaded {len(drugs)} drugs")

# Convert to R data frame format
r_code = """# PBPK Validation Dataset - 102 Drugs
# Author: Dr. Demetrios Chiuratto Agourakis
# Date: 2025-10-21

library(dplyr)

validation_drugs <- data.frame(
  drug_name = c(
"""

# Add drug names
drug_names = [f'    "{drug["drug_name"]}"' for drug in drugs]
r_code += ",\n".join(drug_names) + "\n  ),\n"

# Add doses
r_code += "  dose_mg = c(\n"
doses = [f'    {drug["dose"]}' for drug in drugs]
r_code += ",\n".join(doses) + "\n  ),\n"

# Add routes
r_code += "  route = c(\n"
routes = [f'    "{drug["route"]}"' for drug in drugs]
r_code += ",\n".join(routes) + "\n  ),\n"

# Add Cmax
r_code += "  cmax_obs = c(\n"
cmax_vals = []
for drug in drugs:
    val = drug.get("cmax_obs")
    if val is not None:
        cmax_vals.append(f"    {val}")
    else:
        cmax_vals.append("    NA")
r_code += ",\n".join(cmax_vals) + "\n  ),\n"

# Add Tmax
r_code += "  tmax_obs = c(\n"
tmax_vals = []
for drug in drugs:
    val = drug.get("tmax_obs")
    if val is not None:
        tmax_vals.append(f"    {val}")
    else:
        tmax_vals.append("    NA")
r_code += ",\n".join(tmax_vals) + "\n  ),\n"

# Add AUC
r_code += "  auc_obs = c(\n"
auc_vals = []
for drug in drugs:
    val = drug.get("auc_obs")
    if val is not None:
        auc_vals.append(f"    {val}")
    else:
        auc_vals.append("    NA")
r_code += ",\n".join(auc_vals) + "\n  ),\n"

# Add CL
r_code += "  CL_lit = c(\n"
cl_vals = []
for drug in drugs:
    val = drug.get("CL_lit")
    if val is not None:
        cl_vals.append(f"    {val}")
    else:
        cl_vals.append("    NA")
r_code += ",\n".join(cl_vals) + "\n  ),\n"

# Add Vd
r_code += "  Vd_lit = c(\n"
vd_vals = []
for drug in drugs:
    val = drug.get("Vd_lit")
    if val is not None:
        vd_vals.append(f"    {val}")
    else:
        vd_vals.append("    NA")
r_code += ",\n".join(vd_vals) + "\n  ),\n"

# Add half-life
r_code += "  half_life = c(\n"
hl_vals = []
for drug in drugs:
    val = drug.get("half_life")
    if val is not None:
        hl_vals.append(f"    {val}")
    else:
        hl_vals.append("    NA")
r_code += ",\n".join(hl_vals) + "\n  ),\n"

# Add bioavailability (if present)
r_code += "  bioavailability = c(\n"
f_vals = []
for drug in drugs:
    val = drug.get("bioavailability", 1.0)  # Default to 1.0
    if val is not None:
        f_vals.append(f"    {val}")
    else:
        f_vals.append("    1.0")
r_code += ",\n".join(f_vals) + "\n  ),\n"

# Add reference
r_code += "  reference = c(\n"
refs = [f'    "{drug.get("reference", "Unknown")}"' for drug in drugs]
r_code += ",\n".join(refs) + "\n  ),\n"

# Add source
r_code += "  source = c(\n"
sources = [f'    "{drug.get("source", "Literature")}"' for drug in drugs]
r_code += ",\n".join(sources) + "\n  )\n"

r_code += ")\n\n"

# Add summary statistics
r_code += """
# Summary statistics
cat("\\n========================================\\n")
cat("VALIDATION DATASET SUMMARY\\n")
cat("========================================\\n")
cat(sprintf("Total drugs: %d\\n", nrow(validation_drugs)))
cat(sprintf("Complete PK profiles: %d\\n", sum(complete.cases(validation_drugs[, c("cmax_obs", "tmax_obs", "auc_obs", "CL_lit", "Vd_lit", "half_life")]))))
cat("\\nSource distribution:\\n")
print(table(validation_drugs$source))
cat("\\nRoute distribution:\\n")
print(table(validation_drugs$route))
"""

# Write to file
with open(output_r_path, "w") as f:
    f.write(r_code)

print(f"✅ Converted {len(drugs)} drugs to R format")
print(f"📁 Output: {output_r_path}")
print(f"\nFirst 5 drugs:")
for i, drug in enumerate(drugs[:5], 1):
    print(f"  {i}. {drug['drug_name']} ({drug['dose']} mg {drug['route']})")








