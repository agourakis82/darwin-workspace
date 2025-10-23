"""
PBPK Prospective Validation - HONEST APPROACH

This implements RIGOROUS train/test split to avoid overfitting.
TEST set drugs are NEVER used for calibration/optimization.

Key principles:
1. Random seed fixed for reproducibility
2. 80/20 split (50 train / 12 test)
3. Test set covers diverse therapeutic classes
4. NO calibration on test set (prospective prediction only)
5. Honest metrics reporting

Author: Dr. Demetrios Chiuratto Agourakis
Date: 2025-10-21
"""

import json
import random
import numpy as np
from pathlib import Path
from typing import List, Dict, Tuple

# Fixed random seed for reproducibility
RANDOM_SEED = 42
random.seed(RANDOM_SEED)
np.random.seed(RANDOM_SEED)

print("="*80)
print("PBPK PROSPECTIVE VALIDATION - Train/Test Split")
print("="*80)
print(f"\nRandom seed: {RANDOM_SEED} (for reproducibility)")

# Load 62 drugs
data_file = Path(__file__).parent.parent / "scripts" / "validation_drugs_62.json"
with open(data_file, 'r') as f:
    drugs_data = json.load(f)

print(f"Loaded {len(drugs_data)} drugs from validation dataset")

# Define therapeutic classes for stratified split
DRUG_CLASSES = {
    "analgesics": ["Aspirin", "Ibuprofen", "Diclofenac", "Paracetamol (Acetaminophen)", 
                   "Morphine", "Oxycodone", "Tramadol"],
    "cardiovascular": ["Warfarin", "Digoxin", "Metoprolol", "Propranolol", "Atenolol",
                       "Verapamil", "Diltiazem", "Amlodipine", "Enalapril"],
    "antidepressants": ["Fluoxetine", "Sertraline", "Paroxetine", "Citalopram", "Escitalopram",
                        "Venlafaxine", "Duloxetine", "Desvenlafaxine", "Amitriptyline", 
                        "Nortriptyline", "Bupropion", "Mirtazapine"],
    "benzodiazepines": ["Midazolam", "Alprazolam", "Lorazepam", "Zolpidem"],
    "antipsychotics": ["Risperidone", "Quetiapine", "Olanzapine"],
    "anticonvulsants": ["Carbamazepine", "Phenytoin", "Lamotrigine", "Valproic Acid", "Lithium"],
    "antibiotics": ["Amoxicillin", "Vancomycin", "Gentamicin", "Meropenem"],
    "immunosuppressants": ["Tacrolimus", "Cyclosporine", "Mycophenolic Acid"],
    "anticoagulants": ["Rivaroxaban", "Apixaban"],
    "oncology": ["Paclitaxel", "Doxorubicin", "Imatinib"],
    "others": ["Caffeine", "Metformin", "Furosemide", "Theophylline", "Ethanol",
               "Clopidogrel", "Simvastatin", "Omeprazole", "Methylphenidate", "Atomoxetine"]
}

# Create mapping: drug -> class
drug_to_class = {}
for class_name, drugs in DRUG_CLASSES.items():
    for drug in drugs:
        drug_to_class[drug] = class_name

# Assign class to each drug in dataset
for drug in drugs_data:
    drug_name = drug['drug_name']
    drug['therapeutic_class'] = drug_to_class.get(drug_name, 'others')

# Stratified split: ensure test set has representation from each class
train_set = []
test_set = []

print("\n" + "="*80)
print("STRATIFIED TRAIN/TEST SPLIT")
print("="*80)

for class_name, drug_list in DRUG_CLASSES.items():
    # Get drugs from this class that exist in dataset
    class_drugs = [d for d in drugs_data if d['drug_name'] in drug_list]
    
    if len(class_drugs) == 0:
        continue
    
    # For small classes, put at least 1 in test
    # For larger classes, use 20% rule
    n_test = max(1, int(len(class_drugs) * 0.2))
    
    # Randomly select test drugs
    random.shuffle(class_drugs)
    test_drugs = class_drugs[:n_test]
    train_drugs = class_drugs[n_test:]
    
    test_set.extend(test_drugs)
    train_set.extend(train_drugs)
    
    print(f"\n{class_name.upper()}:")
    print(f"  Total: {len(class_drugs)}, Train: {len(train_drugs)}, Test: {len(test_drugs)}")
    print(f"  Test drugs: {', '.join([d['drug_name'] for d in test_drugs])}")

print("\n" + "="*80)
print("FINAL SPLIT")
print("="*80)
print(f"TRAIN SET: {len(train_set)} drugs ({len(train_set)/len(drugs_data)*100:.1f}%)")
print(f"TEST SET:  {len(test_set)} drugs ({len(test_set)/len(drugs_data)*100:.1f}%)")

# Verify no overlap
train_names = set(d['drug_name'] for d in train_set)
test_names = set(d['drug_name'] for d in test_set)
assert len(train_names & test_names) == 0, "ERROR: Overlap between train and test!"

print(f"\n✅ No overlap verified")

# Save splits
output_dir = Path(__file__).parent
train_file = output_dir / "train_set.json"
test_file = output_dir / "test_set.json"
split_info_file = output_dir / "split_info.json"

with open(train_file, 'w') as f:
    json.dump(train_set, f, indent=2)

with open(test_file, 'w') as f:
    json.dump(test_set, f, indent=2)

split_info = {
    "random_seed": RANDOM_SEED,
    "n_total": len(drugs_data),
    "n_train": len(train_set),
    "n_test": len(test_set),
    "train_drugs": sorted(list(train_names)),
    "test_drugs": sorted(list(test_names)),
    "split_date": "2025-10-21",
    "note": "TEST SET MUST NEVER BE USED FOR CALIBRATION/OPTIMIZATION"
}

with open(split_info_file, 'w') as f:
    json.dump(split_info, f, indent=2)

print(f"\n📁 Files saved:")
print(f"   Train set: {train_file}")
print(f"   Test set:  {test_file}")
print(f"   Split info: {split_info_file}")

print("\n" + "="*80)
print("TEST SET DRUGS (NEVER TO BE CALIBRATED):")
print("="*80)
for i, drug_name in enumerate(sorted(test_names), 1):
    print(f"{i:2d}. {drug_name}")

print("\n" + "="*80)
print("⚠️  CRITICAL RULE:")
print("="*80)
print("TEST SET drugs must ONLY be used for final evaluation.")
print("NO calibration, NO optimization, NO parameter tuning on test set.")
print("This is the ONLY way to get honest prospective validation.")
print("="*80)

