#!/usr/bin/env python3
"""
ChEMBL API - Drug Data Extractor
=================================

Extrai dados de drugs do ChEMBL via REST API.
ChEMBL é gratuito, mantido pelo EBI (European Bioinformatics Institute).

API: https://www.ebi.ac.uk/chembl/api/data/docs

Author: Dr. Demetrios Chiuratto Agourakis  
Date: October 21, 2025
"""

import requests
import time
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent.parent))
from config_paths import DATASETS_DIR

class ChEMBLAPI:
    """Interface para ChEMBL REST API"""
    
    BASE_URL = "https://www.ebi.ac.uk/chembl/api/data"
    
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'DARWIN-PBPK/1.0 (Research)',
            'Accept': 'application/json'
        })
    
    def search_molecule(self, drug_name):
        """Busca molécula por nome"""
        url = f"{self.BASE_URL}/molecule/search.json"
        params = {'q': drug_name, 'limit': 5}
        
        try:
            response = self.session.get(url, params=params, timeout=15)
            if response.status_code == 200:
                data = response.json()
                molecules = data.get('molecules', [])
                return molecules[0] if molecules else None
            return None
        except Exception as e:
            print(f"  Erro ao buscar {drug_name}: {e}")
            return None
    
    def get_molecule_details(self, chembl_id):
        """Obtém detalhes da molécula"""
        url = f"{self.BASE_URL}/molecule/{chembl_id}.json"
        
        try:
            response = self.session.get(url, timeout=15)
            if response.status_code == 200:
                return response.json()
            return {}
        except Exception as e:
            return {}
    
    def get_activities(self, chembl_id):
        """Obtém atividades/assays da molécula"""
        url = f"{self.BASE_URL}/activity.json"
        params = {'molecule_chembl_id': chembl_id, 'limit': 100}
        
        try:
            response = self.session.get(url, params=params, timeout=15)
            if response.status_code == 200:
                data = response.json()
                return data.get('activities', [])
            return []
        except Exception as e:
            return []
    
    def extract_pk_data(self, drug_name):
        """Pipeline completo para extrair dados"""
        print(f"  🔍 Buscando: {drug_name}")
        
        # 1. Search molecule
        molecule = self.search_molecule(drug_name)
        if not molecule:
            print(f"    ❌ Não encontrado")
            return None
        
        chembl_id = molecule.get('molecule_chembl_id')
        print(f"    ✓ ChEMBL ID: {chembl_id}")
        
        # 2. Get details
        details = self.get_molecule_details(chembl_id)
        
        # 3. Get activities (pode ter dados ADME/PK)
        activities = self.get_activities(chembl_id)
        
        # 4. Extract PK-related activities
        pk_activities = [
            act for act in activities 
            if any(kw in act.get('assay_description', '').lower() 
                  for kw in ['clearance', 'half-life', 'bioavailability', 'volume', 'adme'])
        ]
        
        result = {
            'drug_name': drug_name,
            'chembl_id': chembl_id,
            'pref_name': details.get('pref_name'),
            'max_phase': details.get('max_phase'),  # 0-4 (4 = approved)
            'molecule_type': details.get('molecule_type'),
            'oral': details.get('oral'),
            'therapeutic_flag': details.get('therapeutic_flag'),
            'molecule_properties': details.get('molecule_properties', {}),
            'pk_activities_count': len(pk_activities),
            'total_activities': len(activities),
            'source': 'ChEMBL'
        }
        
        print(f"    ✓ Dados extraídos ({len(pk_activities)} PK activities)")
        return result


def download_chembl_drugs(drug_list, output_file=None):
    """Download dados ChEMBL para lista de drugs"""
    
    print("=" * 80)
    print("ChEMBL API - Download de Dados")
    print("=" * 80)
    print()
    
    api = ChEMBLAPI()
    results = []
    
    print(f"📊 Total drugs: {len(drug_list)}")
    print()
    
    for i, drug_name in enumerate(drug_list, 1):
        print(f"[{i}/{len(drug_list)}]", end=" ")
        
        data = api.extract_pk_data(drug_name)
        if data:
            results.append(data)
        
        # Rate limiting (be nice to the API)
        time.sleep(0.5)
    
    print()
    print(f"✅ {len(results)}/{len(drug_list)} drugs encontrados no ChEMBL")
    
    # Save results
    if output_file:
        with open(output_file, 'w') as f:
            json.dump(results, f, indent=2)
        print(f"💾 Salvo em: {output_file}")
    
    return results


if __name__ == "__main__":
    # Test with approved drugs
    test_drugs = [
        "Atorvastatin", "Metformin", "Lisinopril", "Amlodipine",
        "Metoprolol", "Omeprazole", "Simvastatin", "Losartan",
        "Levothyroxine", "Rosuvastatin"
    ]
    
    output = DATASETS_DIR / "chembl_data.json"
    results = download_chembl_drugs(test_drugs, output)
    
    print()
    print("=" * 80)
    print(f"TESTE CONCLUÍDO: {len(results)} drugs baixados")
    print("=" * 80)

