#!/usr/bin/env python3
"""
PK-DB Data Parser
=================

Parse dados extraídos do PK-DB (pk-db.com)
Extrai estudos, drugs, e parâmetros PK de CSVs.

Author: Dr. Demetrios Chiuratto Agourakis
Date: October 21, 2025
"""

import pandas as pd
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent.parent))
from config_paths import DATASETS_DIR

print("=" * 80)
print("PK-DB Data Parser")
print("=" * 80)
print()

# Path to extracted PK-DB data
pkdb_path = DATASETS_DIR / "pkdb_extracted"

print(f"📁 Source: {pkdb_path}")
print()

# Load CSVs
print("STEP 1: Carregando CSVs...")
print("-" * 80)

studies = pd.read_csv(pkdb_path / "studies.csv")
interventions = pd.read_csv(pkdb_path / "interventions.csv")
# individuals = pd.read_csv(pkdb_path / "individuals.csv")  # 150k rows, load if needed

print(f"✅ {len(studies)} estudos carregados")
print(f"✅ {len(interventions)} intervenções carregadas")
print()

# Extract unique substances (drugs)
print("STEP 2: Extraindo drugs...")
print("-" * 80)

# Studies have 'substances' field
all_substances = set()
for substances_str in studies['substances'].dropna():
    # Parse list string: "['drug1', 'drug2']"
    try:
        substances = eval(substances_str)
        all_substances.update(substances)
    except:
        pass

print(f"✅ {len(all_substances)} substâncias únicas encontradas")
print()

# Show sample
print("📋 Amostra de substâncias (primeiras 20):")
for i, substance in enumerate(sorted(list(all_substances))[:20], 1):
    print(f"   {i:2d}. {substance}")
print()

# Extract study details
print("STEP 3: Processando estudos...")
print("-" * 80)

pk_studies = []
for idx, row in studies.iterrows():
    try:
        substances = eval(row['substances']) if pd.notna(row['substances']) else []
        
        study_data = {
            'study_id': row['sid'],
            'study_name': row['name'],
            'substances': substances,
            'pmid': row['reference_pmid'],
            'title': row['reference_title'],
            'date': row['reference_date'],
            'source': 'PK-DB'
        }
        pk_studies.append(study_data)
    except:
        continue

print(f"✅ {len(pk_studies)} estudos processados")
print()

# Save parsed data
print("STEP 4: Salvando dados parseados...")
print("-" * 80)

# Save studies
studies_output = DATASETS_DIR / "pkdb_studies_parsed.json"
with open(studies_output, 'w') as f:
    json.dump(pk_studies, f, indent=2)

print(f"✅ Estudos salvos: {studies_output}")

# Save substances list
substances_output = DATASETS_DIR / "pkdb_substances.json"
with open(substances_output, 'w') as f:
    json.dump(sorted(list(all_substances)), f, indent=2)

print(f"✅ Substâncias salvas: {substances_output}")
print()

# Statistics
print("=" * 80)
print("ESTATÍSTICAS PK-DB")
print("=" * 80)
print()
print(f"📊 Total:")
print(f"   Estudos: {len(pk_studies)}")
print(f"   Substâncias únicas: {len(all_substances)}")
print(f"   Intervenções: {len(interventions)}")
print()

# Top substances
substance_counts = {}
for study in pk_studies:
    for substance in study['substances']:
        substance_counts[substance] = substance_counts.get(substance, 0) + 1

print("📚 Top 20 substâncias mais estudadas:")
for i, (substance, count) in enumerate(sorted(substance_counts.items(), key=lambda x: -x[1])[:20], 1):
    print(f"   {i:2d}. {substance:40s}: {count:3d} estudos")
print()

print("=" * 80)
print("✅ PARSING CONCLUÍDO!")
print("=" * 80)
print()
print(f"📁 Arquivos gerados:")
print(f"   • {studies_output}")
print(f"   • {substances_output}")
print()
print(f"💡 Próximo passo: Integrar com dataset consolidado")
print()

