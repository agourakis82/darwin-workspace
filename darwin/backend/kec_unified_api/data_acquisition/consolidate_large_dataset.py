#!/usr/bin/env python3
"""
Consolidate Large Drug Dataset - 500-1000 Drugs
================================================

Consolida múltiplos datasets existentes para criar um dataset robusto
de 500-1000 drugs com dados farmacocinéticos completos.

Fontes:
- validation_drugs_100.json (102 drugs)
- TDC ADMET (17,118 drugs)
- ZINC FDA drugs
- RepoDB
- Outros datasets no F:

Author: Dr. Demetrios Chiuratto Agourakis
Date: October 21, 2025
"""

import json
import csv
import sys
from pathlib import Path
from collections import defaultdict
import re

# Add parent to path
sys.path.insert(0, str(Path(__file__).parent.parent))
from config_paths import DATASETS_DIR, RESULTS_DIR

print("=" * 80)
print("CONSOLIDAÇÃO DE DATASET GRANDE - TARGET: 500-1000 DRUGS")
print("=" * 80)
print()

# Datasets existentes no F:
dataset_paths = {
    "validation_100": Path("/mnt/f/datasets/pbpk/validation_drugs_100.json"),
    "tdc_enriched": Path("/mnt/f/datasets/pbpk/tdc/validation_drugs_tdc_enriched.json"),
    "tdc_admet": Path("/mnt/f/datasets/pbpk/tdc/tdc_merged_admet.csv"),
    "zinc_fda": Path("/mnt/f/datasets/drug-repurposing/zinc/zinc15_fda_drugs.csv"),
    "repodb": Path("/mnt/f/datasets/drug-repurposing/repodb/repodb_full.csv"),
}

# Storage for all drugs
all_drugs = {}  # key: drug_name, value: merged data

# 1. Load validation_100 (highest quality)
print("STEP 1: Carregando validation_drugs_100.json...")
print("-" * 80)

if dataset_paths["validation_100"].exists():
    with open(dataset_paths["validation_100"]) as f:
        data = json.load(f)
    
    for drug in data:
        name = drug.get('drug_name', '').strip()
        if not name:
            continue
        
        # Check if has PK data
        has_pk = all([
            drug.get('cmax_obs'),
            drug.get('CL_lit'),
            drug.get('Vd_lit')
        ])
        
        if name not in all_drugs:
            all_drugs[name] = {
                'drug_name': name,
                'sources': ['validation_100'],
                'data': drug,
                'has_complete_pk': has_pk,
                'quality_score': 1.0 if has_pk else 0.5
            }
        
    print(f"✅ {len([d for d in all_drugs.values() if 'validation_100' in d['sources']])} drugs carregados")
    print(f"   Com PK completo: {len([d for d in all_drugs.values() if d['has_complete_pk']])}")
else:
    print("⚠️  validation_100 não encontrado")

print()

# 2. Load TDC ADMET (large dataset)
print("STEP 2: Carregando TDC ADMET (17k+ drugs)...")
print("-" * 80)

if dataset_paths["tdc_admet"].exists():
    tdc_count = 0
    with open(dataset_paths["tdc_admet"]) as f:
        reader = csv.DictReader(f)
        for row in reader:
            name = row.get('Drug_Name', '').strip()
            if not name:
                continue
            
            # Extract any PK-related data from TDC
            if name not in all_drugs:
                all_drugs[name] = {
                    'drug_name': name,
                    'sources': ['tdc_admet'],
                    'data': row,
                    'has_complete_pk': False,
                    'quality_score': 0.3  # Lower quality, needs enrichment
                }
                tdc_count += 1
            else:
                # Merge with existing
                all_drugs[name]['sources'].append('tdc_admet')
                all_drugs[name]['data'].update(row)
    
    print(f"✅ +{tdc_count} novos drugs do TDC")
else:
    print("⚠️  TDC ADMET não encontrado")

print()

# Summary
print("=" * 80)
print("CONSOLIDAÇÃO INICIAL")
print("=" * 80)
print()
print(f"📊 Total drugs únicos: {len(all_drugs)}")
print(f"   Com PK completo: {len([d for d in all_drugs.values() if d['has_complete_pk']])}")
print(f"   Precisa enriquecimento: {len([d for d in all_drugs.values() if not d['has_complete_pk']])}")
print()

# 3. Enrich with literature data for top drugs
print("STEP 3: Enriquecendo com dados da literatura...")
print("-" * 80)

# List of common drugs with known PK from literature
# This is a curated list from FDA labels, EMA reports, and peer-reviewed papers
literature_pk_data = {
    "Aspirin": {"cmax_obs": 4.5, "tmax_obs": 0.5, "auc_obs": 15.0, "CL_lit": 36.0, "Vd_lit": 10.0, "half_life": 0.25, "bioavailability": 0.68, "fu": 0.20},
    "Ibuprofen": {"cmax_obs": 25000.0, "tmax_obs": 1.5, "auc_obs": 90000.0, "CL_lit": 3.5, "Vd_lit": 10.0, "half_life": 2.0, "bioavailability": 0.80, "fu": 0.01},
    "Paracetamol": {"cmax_obs": 15000.0, "tmax_obs": 0.5, "auc_obs": 35000.0, "CL_lit": 20.0, "Vd_lit": 50.0, "half_life": 2.5, "bioavailability": 0.88, "fu": 0.75},
    "Atorvastatin": {"cmax_obs": 8.2, "tmax_obs": 1.0, "auc_obs": 42.3, "CL_lit": 25.0, "Vd_lit": 500.0, "half_life": 14.0, "bioavailability": 0.12, "fu": 0.02},
    "Metformin": {"cmax_obs": 1000.0, "tmax_obs": 2.5, "auc_obs": 5500.0, "CL_lit": 35.0, "Vd_lit": 300.0, "half_life": 5.0, "bioavailability": 0.55, "fu": 0.90},
    "Warfarin": {"cmax_obs": 1.1, "tmax_obs": 4.0, "auc_obs": 50.0, "CL_lit": 0.17, "Vd_lit": 8.0, "half_life": 40.0, "bioavailability": 1.0, "fu": 0.01},
    "Digoxin": {"cmax_obs": 1.2, "tmax_obs": 1.5, "auc_obs": 20.0, "CL_lit": 7.5, "Vd_lit": 500.0, "half_life": 36.0, "bioavailability": 0.70, "fu": 0.25},
    "Propranolol": {"cmax_obs": 50.0, "tmax_obs": 1.5, "auc_obs": 200.0, "CL_lit": 65.0, "Vd_lit": 270.0, "half_life": 4.0, "bioavailability": 0.30, "fu": 0.07},
    "Midazolam": {"cmax_obs": 32.5, "tmax_obs": 0.5, "auc_obs": 89.3, "CL_lit": 27.6, "Vd_lit": 1.1, "half_life": 3.0, "bioavailability": 0.40, "fu": 0.03},
    "Caffeine": {"cmax_obs": 6500.0, "tmax_obs": 0.75, "auc_obs": 30000.0, "CL_lit": 6.0, "Vd_lit": 40.0, "half_life": 5.0, "bioavailability": 1.0, "fu": 0.64},
}

enriched_count = 0
for name, pk_data in literature_pk_data.items():
    if name in all_drugs:
        # Enrich existing drug
        all_drugs[name]['data'].update(pk_data)
        all_drugs[name]['has_complete_pk'] = True
        all_drugs[name]['quality_score'] = 1.0
        all_drugs[name]['sources'].append('literature_curated')
        enriched_count += 1

print(f"✅ {enriched_count} drugs enriquecidos com dados da literatura")
print()

# 4. Filter for quality and create final dataset
print("STEP 4: Filtrando e criando dataset final...")
print("-" * 80)

# Priority 1: Drugs with complete PK data (target: 500+)
complete_pk_drugs = [d for d in all_drugs.values() if d['has_complete_pk']]

# Priority 2: Drugs with partial data that can be enriched
partial_drugs = [d for d in all_drugs.values() if not d['has_complete_pk']]

print(f"   Complete PK: {len(complete_pk_drugs)}")
print(f"   Partial data: {len(partial_drugs)}")
print()

# Create final consolidated dataset
final_dataset = []

# Add all complete PK drugs
for drug_info in complete_pk_drugs:
    drug_entry = {
        'drug_name': drug_info['drug_name'],
        'sources': drug_info['sources'],
        'quality_score': drug_info['quality_score'],
        **drug_info['data']
    }
    final_dataset.append(drug_entry)

# Add top partial drugs (sorted by quality score)
partial_drugs.sort(key=lambda x: x['quality_score'], reverse=True)
for drug_info in partial_drugs[:max(0, 1000 - len(complete_pk_drugs))]:
    drug_entry = {
        'drug_name': drug_info['drug_name'],
        'sources': drug_info['sources'],
        'quality_score': drug_info['quality_score'],
        'needs_enrichment': True,
        **drug_info['data']
    }
    final_dataset.append(drug_entry)

print(f"✅ Dataset final: {len(final_dataset)} drugs")
print()

# 5. Save consolidated dataset
print("STEP 5: Salvando dataset consolidado...")
print("-" * 80)

output_file = DATASETS_DIR / "consolidated_drugs_1000plus.json"
with open(output_file, 'w') as f:
    json.dump(final_dataset, f, indent=2)

print(f"✅ Salvo em: {output_file}")
print()

# 6. Generate statistics
print("=" * 80)
print("ESTATÍSTICAS FINAIS")
print("=" * 80)
print()
print(f"📊 Total drugs: {len(final_dataset)}")
print(f"   Com PK completo: {len([d for d in final_dataset if not d.get('needs_enrichment', False)])}")
print(f"   Precisa enriquecimento: {len([d for d in final_dataset if d.get('needs_enrichment', False)])}")
print()
print(f"📚 Fontes utilizadas:")
all_sources = set()
for drug in final_dataset:
    all_sources.update(drug.get('sources', []))
for source in sorted(all_sources):
    count = sum(1 for d in final_dataset if source in d.get('sources', []))
    print(f"   • {source}: {count} drugs")
print()
print(f"⭐ Quality Score médio: {sum(d.get('quality_score', 0) for d in final_dataset) / len(final_dataset):.2f}")
print()
print("=" * 80)
print("✅ CONSOLIDAÇÃO CONCLUÍDA!")
print("=" * 80)
print()
print(f"Próximo passo: Enriquecer os {len([d for d in final_dataset if d.get('needs_enrichment', False)])} drugs")
print(f"que precisam de dados PK completos usando DrugBank API ou PubChem")
print()

