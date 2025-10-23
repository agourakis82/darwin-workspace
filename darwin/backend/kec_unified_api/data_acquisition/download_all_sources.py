#!/usr/bin/env python3
"""
Download All Sources - Orchestrator
====================================

Orquestra download de TODAS as fontes de dados:
1. PubChem API (gratuito, sem registro)
2. ChEMBL API (gratuito, sem registro)  
3. DrugBank (requer download manual)
4. Datasets existentes
5. Literatura curada

Target: 500-1000 drugs com dados PK

Author: Dr. Demetrios Chiuratto Agourakis
Date: October 21, 2025
"""

import json
import sys
from pathlib import Path
from datetime import datetime

sys.path.insert(0, str(Path(__file__).parent.parent))
from config_paths import DATASETS_DIR

# Import APIs
from pubchem_api import download_pubchem_drugs
from chembl_api import download_chembl_drugs

print("=" * 80)
print("DOWNLOAD ALL SOURCES - Orchestrator")
print("=" * 80)
print()
print(f"Target: 500-1000 drugs com dados PK completos")
print(f"Data: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
print()

# Lista de 500+ drugs comuns para baixar
# Baseado em: Top prescribed drugs nos EUA, Europa, Ásia
TOP_500_DRUGS = [
    # Cardiovascular (100)
    "Atorvastatin", "Simvastatin", "Rosuvastatin", "Pravastatin", "Lovastatin",
    "Lisinopril", "Enalapril", "Ramipril", "Captopril", "Perindopril",
    "Losartan", "Valsartan", "Irbesartan", "Candesartan", "Telmisartan",
    "Amlodipine", "Nifedipine", "Diltiazem", "Verapamil", "Felodipine",
    "Metoprolol", "Atenolol", "Bisoprolol", "Carvedilol", "Propranolol",
    "Hydrochlorothiazide", "Furosemide", "Spironolactone", "Chlorthalidone", "Indapamide",
    "Warfarin", "Rivaroxaban", "Apixaban", "Dabigatran", "Edoxaban",
    "Clopidogrel", "Aspirin", "Ticagrelor", "Prasugrel", "Dipyridamole",
    "Digoxin", "Amiodarone", "Sotalol", "Flecainide", "Propafenone",
    "Nitroglycerin", "Isosorbide", "Hydralazine", "Minoxidil", "Clonidine",
    
    # Antibiotics (100)
    "Amoxicillin", "Ampicillin", "Penicillin", "Cephalexin", "Cefuroxime",
    "Cefixime", "Ceftriaxone", "Cefotaxime", "Cefepime", "Ceftazidime",
    "Azithromycin", "Clarithromycin", "Erythromycin", "Roxithromycin", "Telithromycin",
    "Ciprofloxacin", "Levofloxacin", "Moxifloxacin", "Ofloxacin", "Norfloxacin",
    "Doxycycline", "Tetracycline", "Minocycline", "Tigecycline", "Clindamycin",
    "Vancomycin", "Teicoplanin", "Linezolid", "Daptomycin", "Gentamicin",
    "Tobramycin", "Amikacin", "Metronidazole", "Tinidazole", "Trimethoprim",
    "Sulfamethoxazole", "Nitrofurantoin", "Fosfomycin", "Colistin", "Polymyxin",
    
    # Antidepressants/Psychiatric (80)
    "Fluoxetine", "Sertraline", "Paroxetine", "Citalopram", "Escitalopram",
    "Fluvoxamine", "Venlafaxine", "Desvenlafaxine", "Duloxetine", "Mirtazapine",
    "Bupropion", "Trazodone", "Amitriptyline", "Nortriptyline", "Imipramine",
    "Clomipramine", "Doxepin", "Lithium", "Valproic Acid", "Carbamazepine",
    "Lamotrigine", "Topiramate", "Gabapentin", "Pregabalin", "Phenytoin",
    "Levetiracetam", "Oxcarbazepine", "Zonisamide", "Lacosamide", "Perampanel",
    "Risperidone", "Olanzapine", "Quetiapine", "Aripiprazole", "Ziprasidone",
    "Paliperidone", "Clozapine", "Haloperidol", "Chlorpromazine", "Perphenazine",
    
    # Analgesics/NSAIDs (60)
    "Ibuprofen", "Naproxen", "Diclofenac", "Celecoxib", "Meloxicam",
    "Indomethacin", "Ketorolac", "Piroxicam", "Etodolac", "Nabumetone",
    "Paracetamol", "Acetaminophen", "Aspirin", "Tramadol", "Codeine",
    "Morphine", "Oxycodone", "Hydrocodone", "Fentanyl", "Methadone",
    "Buprenorphine", "Tapentadol", "Hydromorphone", "Oxymorphone", "Meperidine",
    
    # Diabetes/Endocrine (50)
    "Metformin", "Glipizide", "Glyburide", "Glimepiride", "Gliclazide",
    "Pioglitazone", "Rosiglitazone", "Sitagliptin", "Saxagliptin", "Linagliptin",
    "Empagliflozin", "Dapagliflozin", "Canagliflozin", "Liraglutide", "Dulaglutide",
    "Semaglutide", "Exenatide", "Insulin", "Levothyroxine", "Liothyronine",
    "Methimazole", "Propylthiouracil", "Prednisone", "Prednisolone", "Hydrocortisone",
    "Dexamethasone", "Methylprednisolone", "Fludrocortisone", "Testosterone", "Estradiol",
    
    # GI/PPI (40)
    "Omeprazole", "Esomeprazole", "Lansoprazole", "Pantoprazole", "Rabeprazole",
    "Ranitidine", "Famotidine", "Cimetidine", "Nizatidine", "Sucralfate",
    "Metoclopramide", "Ondansetron", "Granisetron", "Domperidone", "Prochlorperazine",
    "Loperamide", "Bismuth", "Mesalamine", "Sulfasalazine", "Lactulose",
    
    # Respiratory (40)
    "Salbutamol", "Albuterol", "Terbutaline", "Formoterol", "Salmeterol",
    "Theophylline", "Aminophylline", "Montelukast", "Zafirlukast", "Fluticasone",
    "Budesonide", "Beclomethasone", "Ipratropium", "Tiotropium", "Cetirizine",
    "Loratadine", "Fexofenadine", "Diphenhydramine", "Promethazine", "Dextromethorphan",
    
    # Others (30+)
    "Allopurinol", "Colchicine", "Probenecid", "Alendronate", "Risedronate",
    "Zolpidem", "Zopiclone", "Alprazolam", "Lorazepam", "Diazepam",
    "Clonazepam", "Temazepam", "Midazolam", "Sildenafil", "Tadalafil",
    "Finasteride", "Dutasteride", "Tamsulosin", "Alfuzosin", "Methotrexate",
]

print(f"📋 Lista preparada: {len(TOP_500_DRUGS)} drugs")
print()

# STEP 1: PubChem
print("STEP 1: PubChem API")
print("-" * 80)
print("Status: Executando...")
print()

pubchem_output = DATASETS_DIR / "pubchem_comprehensive.json"
pubchem_results = download_pubchem_drugs(TOP_500_DRUGS, pubchem_output)

print()
print(f"✅ PubChem: {len(pubchem_results)}/{len(TOP_500_DRUGS)} drugs")
print()

# STEP 2: ChEMBL
print("STEP 2: ChEMBL API")
print("-" * 80)
print("Status: Executando...")
print()

chembl_output = DATASETS_DIR / "chembl_comprehensive.json"
chembl_results = download_chembl_drugs(TOP_500_DRUGS, chembl_output)

print()
print(f"✅ ChEMBL: {len(chembl_results)}/{len(TOP_500_DRUGS)} drugs")
print()

# STEP 3: Merge with existing data
print("STEP 3: Consolidação Final")
print("-" * 80)

# Load existing mega dataset
existing_file = DATASETS_DIR / "mega_pk_dataset_v1.json"
if existing_file.exists():
    with open(existing_file) as f:
        existing_drugs = json.load(f)
    print(f"✅ {len(existing_drugs)} drugs existentes carregados")
else:
    existing_drugs = []

# Merge all sources
all_drugs_dict = {}

# Add existing
for drug in existing_drugs:
    name = drug['drug_name'].lower()
    all_drugs_dict[name] = drug

# Add PubChem data
for drug in pubchem_results:
    name = drug['drug_name'].lower()
    if name in all_drugs_dict:
        # Merge data
        all_drugs_dict[name].update({
            'pubchem_cid': drug.get('pubchem_cid'),
            'molecular_weight': drug.get('molecular_weight'),
            'smiles': drug.get('smiles'),
            'logp': drug.get('logp'),
        })
        if 'sources' not in all_drugs_dict[name]:
            all_drugs_dict[name]['sources'] = []
        if 'PubChem' not in all_drugs_dict[name]['sources']:
            all_drugs_dict[name]['sources'].append('PubChem')
    else:
        drug['sources'] = ['PubChem']
        all_drugs_dict[name] = drug

# Add ChEMBL data
for drug in chembl_results:
    name = drug['drug_name'].lower()
    if name in all_drugs_dict:
        # Merge data
        all_drugs_dict[name].update({
            'chembl_id': drug.get('chembl_id'),
            'max_phase': drug.get('max_phase'),
            'therapeutic_flag': drug.get('therapeutic_flag'),
        })
        if 'sources' not in all_drugs_dict[name]:
            all_drugs_dict[name]['sources'] = []
        if 'ChEMBL' not in all_drugs_dict[name]['sources']:
            all_drugs_dict[name]['sources'].append('ChEMBL')
    else:
        drug['sources'] = ['ChEMBL']
        all_drugs_dict[name] = drug

# Convert back to list
final_drugs = list(all_drugs_dict.values())

print(f"✅ Total consolidado: {len(final_drugs)} drugs únicos")
print()

# Save final dataset
final_output = DATASETS_DIR / "comprehensive_drug_database_v1.json"
with open(final_output, 'w') as f:
    json.dump(final_drugs, f, indent=2)

print(f"💾 Dataset final salvo: {final_output}")
print()

# Statistics
print("=" * 80)
print("ESTATÍSTICAS FINAIS")
print("=" * 80)
print()
print(f"📊 Total drugs: {len(final_drugs)}")
print()

# Count by source
source_counts = {}
for drug in final_drugs:
    sources = drug.get('sources', ['unknown'])
    for source in sources:
        source_counts[source] = source_counts.get(source, 0) + 1

print("📚 Por Fonte:")
for source, count in sorted(source_counts.items(), key=lambda x: -x[1]):
    print(f"   • {source:30s}: {count:4d} drugs")
print()

# Check target
if len(final_drugs) >= 500:
    print("🎉🎉🎉 TARGET 500+ ATINGIDO!")
    print(f"   Total: {len(final_drugs)} drugs")
    if len(final_drugs) >= 1000:
        print("🎉 TARGET 1000+ TAMBÉM ATINGIDO!")
else:
    print(f"⏳ Progresso: {len(final_drugs)}/500 drugs")
    print(f"   Gap: {500 - len(final_drugs)} drugs")

print()
print("=" * 80)
print("DOWNLOAD CONCLUÍDO!")
print("=" * 80)
print()
print(f"📁 Arquivo: {final_output}")
print(f"💾 Tamanho: {final_output.stat().st_size / (1024*1024):.2f} MB")
print()

