#!/usr/bin/env python3
"""
DrugBank Data Extractor
========================

Extrai dados farmacocinéticos do DrugBank.
DrugBank oferece download gratuito para uso acadêmico.

Website: https://go.drugbank.com/
Data: Open Data (XML/CSV)

Author: Dr. Demetrios Chiuratto Agourakis
Date: October 21, 2025
"""

import requests
import xml.etree.ElementTree as ET
import json
import csv
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent.parent))
from config_paths import DATASETS_DIR

class DrugBankParser:
    """Parser para dados DrugBank (XML ou CSV)"""
    
    def __init__(self):
        self.namespace = {'db': 'http://www.drugbank.ca'}
    
    def parse_xml_file(self, xml_file):
        """Parse DrugBank XML file"""
        print(f"📄 Parsing XML: {xml_file}")
        
        try:
            tree = ET.parse(xml_file)
            root = tree.getroot()
            
            drugs = []
            for drug in root.findall('.//db:drug', self.namespace):
                drug_data = self.extract_drug_data(drug)
                if drug_data:
                    drugs.append(drug_data)
            
            print(f"✅ {len(drugs)} drugs extraídos do XML")
            return drugs
        except Exception as e:
            print(f"❌ Erro ao parsear XML: {e}")
            return []
    
    def extract_drug_data(self, drug_element):
        """Extrai dados relevantes de um drug"""
        ns = self.namespace
        
        try:
            # Basic info
            drugbank_id = drug_element.find('db:drugbank-id[@primary="true"]', ns)
            name = drug_element.find('db:name', ns)
            
            if drugbank_id is None or name is None:
                return None
            
            drug_data = {
                'drugbank_id': drugbank_id.text,
                'drug_name': name.text,
                'source': 'DrugBank'
            }
            
            # Pharmacology
            pharmacology = drug_element.find('db:pharmacology', ns)
            if pharmacology is not None:
                indication = pharmacology.find('db:indication', ns)
                if indication is not None:
                    drug_data['indication'] = indication.text
            
            # Calculated properties
            calc_props = drug_element.find('db:calculated-properties', ns)
            if calc_props is not None:
                for prop in calc_props.findall('db:property', ns):
                    kind = prop.find('db:kind', ns)
                    value = prop.find('db:value', ns)
                    if kind is not None and value is not None:
                        prop_name = kind.text.lower().replace(' ', '_')
                        drug_data[prop_name] = value.text
            
            # External identifiers
            ext_ids = drug_element.find('db:external-identifiers', ns)
            if ext_ids is not None:
                for ext_id in ext_ids.findall('db:external-identifier', ns):
                    resource = ext_id.find('db:resource', ns)
                    identifier = ext_id.find('db:identifier', ns)
                    if resource is not None and identifier is not None:
                        if resource.text == 'PubChem Compound':
                            drug_data['pubchem_cid'] = identifier.text
            
            return drug_data
        except Exception as e:
            return None
    
    def parse_csv_file(self, csv_file):
        """Parse DrugBank CSV export"""
        print(f"📄 Parsing CSV: {csv_file}")
        
        try:
            drugs = []
            with open(csv_file, 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                for row in reader:
                    drug_data = {
                        'drugbank_id': row.get('DrugBank ID'),
                        'drug_name': row.get('Name'),
                        'type': row.get('Type'),
                        'groups': row.get('Groups'),
                        'source': 'DrugBank_CSV'
                    }
                    
                    # Add available fields
                    for key, value in row.items():
                        if value and value.strip():
                            drug_data[key.lower().replace(' ', '_')] = value
                    
                    drugs.append(drug_data)
            
            print(f"✅ {len(drugs)} drugs extraídos do CSV")
            return drugs
        except Exception as e:
            print(f"❌ Erro ao parsear CSV: {e}")
            return []


def check_drugbank_file():
    """Verifica se há arquivo DrugBank disponível"""
    
    possible_files = [
        DATASETS_DIR / "drugbank_all_full_database.xml",
        DATASETS_DIR / "drugbank.xml",
        DATASETS_DIR / "drugbank_all.csv",
        DATASETS_DIR / "drugbank.csv",
        Path("/mnt/f/datasets/drugbank/full_database.xml"),
        Path("/mnt/f/datasets/drugbank/drugbank.csv"),
    ]
    
    for file_path in possible_files:
        if file_path.exists():
            return file_path, file_path.suffix
    
    return None, None


def download_instructions():
    """Instruções para download do DrugBank"""
    
    instructions = """
╔══════════════════════════════════════════════════════════════╗
║                                                              ║
║  DrugBank Download Instructions                              ║
║                                                              ║
╚══════════════════════════════════════════════════════════════╝

DrugBank requer registro gratuito para download.

PASSO 1: Registrar
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
1. Acesse: https://go.drugbank.com/releases/latest
2. Clique em "Sign Up" (canto superior direito)
3. Preencha: Nome, Email, Instituição
4. Selecione: "Academic/Research" como tipo de uso
5. Confirme email

PASSO 2: Download
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
1. Login em: https://go.drugbank.com/
2. Vá para: Downloads
3. Baixe: "All Drugs" (XML ou CSV)
   • XML: ~350MB (dados completos)
   • CSV: ~50MB (dados tabulares)
4. Salve em: /mnt/f/DARWIN_VALIDATION/datasets/

PASSO 3: Processar
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Execute:
  python drugbank_scraper.py --process

Resultado esperado:
  • 13,000+ drugs
  • Dados PK para ~1000+ drugs
  • Propriedades químicas
  • Indicações clínicas

═══════════════════════════════════════════════════════════════
"""
    
    print(instructions)
    
    # Save to file
    inst_file = DATASETS_DIR / "DRUGBANK_DOWNLOAD_INSTRUCTIONS.md"
    with open(inst_file, 'w') as f:
        f.write(instructions)
    
    print(f"💾 Instruções salvas em: {inst_file}")


if __name__ == "__main__":
    print("=" * 80)
    print("DrugBank Data Extractor")
    print("=" * 80)
    print()
    
    # Check for existing file
    file_path, file_type = check_drugbank_file()
    
    if file_path:
        print(f"✅ Arquivo DrugBank encontrado: {file_path}")
        print(f"   Tipo: {file_type}")
        print()
        
        parser = DrugBankParser()
        
        if file_type == '.xml':
            drugs = parser.parse_xml_file(file_path)
        elif file_type == '.csv':
            drugs = parser.parse_csv_file(file_path)
        else:
            print("❌ Formato não suportado")
            drugs = []
        
        if drugs:
            output_file = DATASETS_DIR / "drugbank_parsed.json"
            with open(output_file, 'w') as f:
                json.dump(drugs, f, indent=2)
            print(f"💾 Dados salvos: {output_file}")
            print(f"📊 Total: {len(drugs)} drugs")
    else:
        print("⚠️  Nenhum arquivo DrugBank encontrado")
        print()
        download_instructions()

