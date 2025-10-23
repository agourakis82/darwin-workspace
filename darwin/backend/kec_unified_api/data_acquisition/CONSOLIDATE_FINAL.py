#!/usr/bin/env python3
"""
Consolidador Final - TODOS os dados disponíveis
================================================

Consolida:
1. PK-DB (440 drugs)
2. Datasets existentes (141 drugs)
3. PubChem testados (10 drugs)
4. ChEMBL testados (10 drugs)

Target: 500-1000+ drugs únicos

Author: Dr. Demetrios Chiuratto Agourakis
Date: October 21, 2025
"""

import json
import csv
import ast
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent.parent))
from config_paths import DATASETS_DIR

print("=" * 80)
print("CONSOLIDADOR FINAL - Mega Dataset")
print("=" * 80)
print()

all_drugs_dict = {}

# SOURCE 1: Mega dataset existente
print("SOURCE 1: Mega dataset existente")
print("-" * 80)
file1 = DATASETS_DIR / "mega_pk_dataset_v1.json"
if file1.exists():
    with open(file1) as f:
        data1 = json.load(f)
    for drug in data1:
        name = drug.get('drug_name', '').lower().strip()
        if name:
            all_drugs_dict[name] = drug
    print(f"✅ {len(data1)} drugs carregados")
else:
    print("⚠️  Arquivo não encontrado")
print()

# SOURCE 2: PK-DB studies
print("SOURCE 2: PK-DB (440 drugs)")
print("-" * 80)
pkdb_studies = DATASETS_DIR / "pkdb_extracted" / "studies.csv"
if pkdb_studies.exists():
    pkdb_count = 0
    with open(pkdb_studies, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            substances_str = row.get('substances', '')
            if substances_str:
                try:
                    substances = ast.literal_eval(substances_str)
                    for substance in substances:
                        name = substance.lower().strip()
                        if name and name not in ['placebo', 'water', 'd-glucose']:
                            if name not in all_drugs_dict:
                                all_drugs_dict[name] = {
                                    'drug_name': substance,
                                    'source': 'PK-DB',
                                    'study_id': row.get('sid'),
                                    'pmid': row.get('reference_pmid'),
                                }
                                pkdb_count += 1
                except:
                    pass
    print(f"✅ {pkdb_count} novos drugs do PK-DB adicionados")
else:
    print("⚠️  PK-DB data não encontrado")
print()

# SOURCE 3: PubChem
print("SOURCE 3: PubChem")
print("-" * 80)
pubchem_file = DATASETS_DIR / "pubchem_data.json"
if pubchem_file.exists():
    with open(pubchem_file) as f:
        pubchem_data = json.load(f)
    pubchem_added = 0
    for drug in pubchem_data:
        name = drug.get('drug_name', '').lower().strip()
        if name:
            if name in all_drugs_dict:
                # Merge data
                all_drugs_dict[name].update({
                    'pubchem_cid': drug.get('pubchem_cid'),
                    'smiles': drug.get('smiles'),
                    'molecular_weight': drug.get('molecular_weight'),
                    'logp': drug.get('logp'),
                })
            else:
                all_drugs_dict[name] = drug
                pubchem_added += 1
    print(f"✅ {len(pubchem_data)} drugs do PubChem processados ({pubchem_added} novos)")
else:
    print("⚠️  PubChem data não encontrado")
print()

# SOURCE 4: ChEMBL
print("SOURCE 4: ChEMBL")
print("-" * 80)
chembl_file = DATASETS_DIR / "chembl_data.json"
if chembl_file.exists():
    with open(chembl_file) as f:
        chembl_data = json.load(f)
    chembl_added = 0
    for drug in chembl_data:
        name = drug.get('drug_name', '').lower().strip()
        if name:
            if name in all_drugs_dict:
                # Merge data
                all_drugs_dict[name].update({
                    'chembl_id': drug.get('chembl_id'),
                    'max_phase': drug.get('max_phase'),
                })
            else:
                all_drugs_dict[name] = drug
                chembl_added += 1
    print(f"✅ {len(chembl_data)} drugs do ChEMBL processados ({chembl_added} novos)")
else:
    print("⚠️  ChEMBL data não encontrado")
print()

# Convert to list
final_drugs = list(all_drugs_dict.values())

# Save
output_file = DATASETS_DIR / "FINAL_CONSOLIDATED_DATASET.json"
with open(output_file, 'w') as f:
    json.dump(final_drugs, f, indent=2)

print("=" * 80)
print("CONSOLIDAÇÃO CONCLUÍDA!")
print("=" * 80)
print()
print(f"📊 TOTAL DE DRUGS: {len(final_drugs)}")
print()
print(f"📁 Arquivo salvo: {output_file}")
print(f"💾 Tamanho: {output_file.stat().st_size / (1024*1024):.2f} MB")
print()

# Check target
if len(final_drugs) >= 500:
    print("🎉🎉🎉 TARGET 500 ATINGIDO!")
    if len(final_drugs) >= 1000:
        print("🎉🎉🎉 TARGET 1000 TAMBÉM ATINGIDO!")
elif len(final_drugs) >= 100:
    print(f"✅ Mais de 100 drugs consolidados")
    print(f"⏳ Gap para 500: {500 - len(final_drugs)} drugs")

print()
print("=" * 80)

