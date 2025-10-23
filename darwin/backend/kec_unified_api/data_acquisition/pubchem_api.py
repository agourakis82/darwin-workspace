#!/usr/bin/env python3
"""
PubChem API - Drug PK Data Extractor
=====================================

Extrai dados farmacocinéticos do PubChem via REST API.
API é gratuita, sem necessidade de registro.

API Docs: https://pubchemdocs.ncbi.nlm.nih.gov/pug-rest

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

class PubChemAPI:
    """Interface para PubChem PUG REST API"""
    
    BASE_URL = "https://pubchem.ncbi.nlm.nih.gov/rest/pug"
    
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'DARWIN-PBPK/1.0 (Research; contact: agourakis@kec.com)'
        })
    
    def search_drug(self, drug_name):
        """Busca drug por nome"""
        url = f"{self.BASE_URL}/compound/name/{drug_name}/cids/JSON"
        try:
            response = self.session.get(url, timeout=10)
            if response.status_code == 200:
                data = response.json()
                cids = data.get('IdentifierList', {}).get('CID', [])
                return cids[0] if cids else None
            return None
        except Exception as e:
            print(f"  Erro ao buscar {drug_name}: {e}")
            return None
    
    def get_drug_properties(self, cid):
        """Obtém propriedades do drug"""
        properties = [
            'MolecularFormula',
            'MolecularWeight',
            'CanonicalSMILES',
            'IUPACName',
            'XLogP',
            'TPSA',
            'Complexity'
        ]
        
        prop_string = ','.join(properties)
        url = f"{self.BASE_URL}/compound/cid/{cid}/property/{prop_string}/JSON"
        
        try:
            response = self.session.get(url, timeout=10)
            if response.status_code == 200:
                data = response.json()
                return data.get('PropertyTable', {}).get('Properties', [{}])[0]
            return {}
        except Exception as e:
            print(f"  Erro ao obter propriedades CID {cid}: {e}")
            return {}
    
    def get_bioassay_data(self, cid):
        """Busca dados de bioassays (pode conter PK data)"""
        url = f"{self.BASE_URL}/compound/cid/{cid}/assaysummary/JSON"
        
        try:
            response = self.session.get(url, timeout=10)
            if response.status_code == 200:
                return response.json()
            return {}
        except Exception as e:
            return {}
    
    def extract_pk_data(self, drug_name):
        """Pipeline completo para extrair dados PK"""
        print(f"  🔍 Buscando: {drug_name}")
        
        # 1. Get CID
        cid = self.search_drug(drug_name)
        if not cid:
            print(f"    ❌ Não encontrado")
            return None
        
        print(f"    ✓ CID: {cid}")
        
        # 2. Get properties
        properties = self.get_drug_properties(cid)
        
        # 3. Get bioassays (pode ter PK)
        bioassays = self.get_bioassay_data(cid)
        
        # 4. Construct result
        result = {
            'drug_name': drug_name,
            'pubchem_cid': cid,
            'molecular_weight': properties.get('MolecularWeight'),
            'smiles': properties.get('CanonicalSMILES'),
            'logp': properties.get('XLogP'),
            'tpsa': properties.get('TPSA'),
            'source': 'PubChem',
            'has_bioassays': len(bioassays) > 0
        }
        
        print(f"    ✓ Dados extraídos")
        return result


def download_pubchem_drugs(drug_list, output_file=None):
    """Download dados PubChem para lista de drugs"""
    
    print("=" * 80)
    print("PubChem API - Download de Dados")
    print("=" * 80)
    print()
    
    api = PubChemAPI()
    results = []
    
    print(f"📊 Total drugs: {len(drug_list)}")
    print()
    
    for i, drug_name in enumerate(drug_list, 1):
        print(f"[{i}/{len(drug_list)}]", end=" ")
        
        data = api.extract_pk_data(drug_name)
        if data:
            results.append(data)
        
        # Rate limiting (max 5 requests/second)
        time.sleep(0.25)
    
    print()
    print(f"✅ {len(results)}/{len(drug_list)} drugs encontrados no PubChem")
    
    # Save results
    if output_file:
        with open(output_file, 'w') as f:
            json.dump(results, f, indent=2)
        print(f"💾 Salvo em: {output_file}")
    
    return results


if __name__ == "__main__":
    # Test with common drugs
    test_drugs = [
        "Aspirin", "Ibuprofen", "Paracetamol", "Atorvastatin",
        "Metformin", "Lisinopril", "Amlodipine", "Metoprolol",
        "Omeprazole", "Simvastatin"
    ]
    
    output = DATASETS_DIR / "pubchem_data.json"
    results = download_pubchem_drugs(test_drugs, output)
    
    print()
    print("=" * 80)
    print(f"TESTE CONCLUÍDO: {len(results)} drugs baixados")
    print("=" * 80)

