#!/usr/bin/env python3
"""
Download ChEMBL ADMET subset for transfer learning

ChEMBL contém ~2M+ compostos com propriedades farmacológicas.
Vamos focar em:
- Clearance (CL)
- Volume of distribution (Vd)
- Fraction unbound (fu)
- Propriedades relacionadas: solubilidade, permeabilidade, metabolismo
"""

import pandas as pd
import numpy as np
from pathlib import Path
import requests
import logging
from tqdm import tqdm
from rdkit import Chem
from rdkit.Chem import Descriptors
import time

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class ChEMBLDownloader:
    """Download e processa dados ADMET do ChEMBL"""
    
    def __init__(self, output_dir='data/external/chembl'):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        # ChEMBL API base URL
        self.base_url = "https://www.ebi.ac.uk/chembl/api/data"
        
        # ADMET assay types relevantes
        self.admet_assays = {
            'clearance': ['CLint', 'CLh', 'CLr', 'clearance'],
            'volume_distribution': ['Vd', 'Vss', 'volume'],
            'protein_binding': ['PPB', 'fu', 'fraction unbound', 'plasma protein binding'],
            'permeability': ['Caco-2', 'PAMPA', 'permeability'],
            'solubility': ['solubility', 'LogS'],
            'metabolism': ['CYP', 'metabolic stability'],
        }
    
    def search_assays(self, keywords):
        """Busca assays no ChEMBL por keywords"""
        url = f"{self.base_url}/assay.json"
        
        assays = []
        for keyword in keywords:
            params = {
                'assay_type__icontains': keyword,
                'limit': 1000
            }
            
            try:
                logger.info(f"Buscando assays: {keyword}")
                response = requests.get(url, params=params, timeout=30)
                
                if response.status_code == 200:
                    data = response.json()
                    if 'assays' in data:
                        assays.extend(data['assays'])
                        logger.info(f"  Encontrados: {len(data['assays'])} assays")
                
                time.sleep(0.5)  # Rate limiting
                
            except Exception as e:
                logger.error(f"Erro buscando {keyword}: {e}")
        
        return assays
    
    def download_activity_data(self, assay_ids, max_compounds=100000):
        """Download activity data para assays específicos"""
        
        all_activities = []
        
        for assay_id in tqdm(assay_ids[:50], desc="Downloading assays"):  # Limitar a 50 assays
            url = f"{self.base_url}/activity.json"
            params = {
                'assay_chembl_id': assay_id,
                'limit': 1000
            }
            
            try:
                response = requests.get(url, params=params, timeout=30)
                
                if response.status_code == 200:
                    data = response.json()
                    if 'activities' in data:
                        all_activities.extend(data['activities'])
                
                time.sleep(0.5)  # Rate limiting
                
                if len(all_activities) >= max_compounds:
                    break
                    
            except Exception as e:
                logger.error(f"Erro baixando {assay_id}: {e}")
        
        return all_activities
    
    def process_activities(self, activities):
        """Processa activities para dataset de treinamento"""
        
        records = []
        
        for activity in tqdm(activities, desc="Processing activities"):
            try:
                # Extrair informações
                mol_chembl_id = activity.get('molecule_chembl_id')
                smiles = activity.get('canonical_smiles')
                value = activity.get('standard_value')
                units = activity.get('standard_units')
                activity_type = activity.get('standard_type')
                
                if not all([mol_chembl_id, smiles, value]):
                    continue
                
                # Validar SMILES
                mol = Chem.MolFromSmiles(smiles)
                if mol is None:
                    continue
                
                records.append({
                    'chembl_id': mol_chembl_id,
                    'smiles': smiles,
                    'value': float(value),
                    'units': units,
                    'activity_type': activity_type,
                })
                
            except Exception as e:
                continue
        
        df = pd.DataFrame(records)
        logger.info(f"Processados {len(df)} compostos válidos")
        
        return df
    
    def download_papyrus(self):
        """
        Alternativa: usar Papyrus dataset (já curado)
        https://github.com/OlivierBeq/Papyrus-scripts
        
        Papyrus é uma versão curada de bioatividades de ChEMBL, BindingDB, etc.
        Contém ~60M+ atividades para ~440K compostos únicos.
        """
        logger.info("=" * 60)
        logger.info("PAPYRUS DATASET - Alternativa Mais Rápida")
        logger.info("=" * 60)
        
        papyrus_info = """
        Papyrus é um dataset curado de bioatividades:
        - 60M+ bioactivities
        - 440K+ compostos únicos
        - Quality-filtered (duplicate removal, standardization)
        - Inclui propriedades ADMET
        
        Para download:
        1. pip install papyrus-scripts
        2. papyrus download -V latest -o data/external/papyrus
        3. papyrus filter --property CL VD PPB -o data/external/papyrus/admet
        
        Vantagens:
        - Dados já curados e limpos
        - Fácil de usar
        - Propriedades ADMET anotadas
        - ~10GB comprimido
        """
        
        logger.info(papyrus_info)
        
        return papyrus_info
    
    def create_mock_dataset(self, n_samples=50000):
        """
        Cria dataset mock para testar pipeline
        (útil enquanto não baixamos ChEMBL real)
        """
        logger.info(f"Criando dataset mock com {n_samples} amostras...")
        
        # Gerar SMILES aleatórios (aqui usaríamos uma lib como STONED ou SELFIES)
        # Por simplicidade, vamos usar SMILES de um pequeno dataset público
        
        # ZINC-250K é um bom dataset público pequeno
        logger.info("Para dataset real, considere:")
        logger.info("1. ZINC-250K: https://github.com/aspuru-guzik-group/chemical_vae")
        logger.info("2. GuacaMol: https://github.com/BenevolentAI/guacamol")
        logger.info("3. Moses: https://github.com/molecularsets/moses")
        
        # Criar dataset sintético temporário
        np.random.seed(42)
        
        mock_data = {
            'smiles': [],
            'cl': [],
            'vd': [],
            'fu': [],
        }
        
        # Alguns SMILES de exemplo (drogas conhecidas)
        example_smiles = [
            'CC(C)Cc1ccc(cc1)C(C)C(O)=O',  # Ibuprofen
            'CC(=O)Oc1ccccc1C(=O)O',  # Aspirin
            'CN1C=NC2=C1C(=O)N(C(=O)N2C)C',  # Caffeine
            'CC(C)NCC(COc1ccccc1)O',  # Propranolol
            'CN(C)CC[C@H](c1ccc(cc1)OC)C2(CCCCC2)O',  # Venlafaxine
        ]
        
        for i in range(n_samples):
            smiles = example_smiles[i % len(example_smiles)]
            
            # Valores sintéticos (log-normal distribution)
            cl = np.random.lognormal(2.0, 1.0)
            vd = np.random.lognormal(3.0, 1.5)
            fu = np.random.beta(2, 5)  # Skewed towards low values
            
            mock_data['smiles'].append(smiles)
            mock_data['cl'].append(cl)
            mock_data['vd'].append(vd)
            mock_data['fu'].append(fu)
        
        df = pd.DataFrame(mock_data)
        
        # Salvar
        output_file = self.output_dir / 'mock_pretrain_data.csv'
        df.to_csv(output_file, index=False)
        logger.info(f"✅ Dataset mock salvo: {output_file}")
        
        return df


def main():
    """Main execution"""
    logger.info("=" * 60)
    logger.info("CHEMBL DOWNLOADER - Transfer Learning Data")
    logger.info("=" * 60)
    
    downloader = ChEMBLDownloader()
    
    # Opção 1: Download direto do ChEMBL (lento, ~GB)
    logger.info("\n[OPÇÃO 1] ChEMBL API Download")
    logger.info("  Prós: Dados direto da fonte")
    logger.info("  Contras: Lento, requer processamento pesado")
    logger.info("  Tempo estimado: 2-4 horas")
    
    # Opção 2: Papyrus (recomendado)
    logger.info("\n[OPÇÃO 2] Papyrus Dataset (RECOMENDADO)")
    downloader.download_papyrus()
    logger.info("  Tempo estimado: 30-60 min (download) + 10 min (filter)")
    
    # Opção 3: Datasets públicos menores
    logger.info("\n[OPÇÃO 3] Public Datasets (Quick Start)")
    logger.info("  - ZINC-250K: 250K moléculas, propriedades calculadas")
    logger.info("  - TDC (Therapeutics Data Commons): Curated ADMET benchmarks")
    logger.info("  - MoleculeNet: 700K+ moléculas, múltiplos endpoints")
    logger.info("  Tempo estimado: 5-15 min")
    
    # Opção 4: Mock dataset para testar pipeline
    logger.info("\n[OPÇÃO 4] Mock Dataset (Testing Pipeline)")
    logger.info("  Criar dataset sintético para validar código")
    logger.info("  Tempo estimado: 1 min")
    
    logger.info("\n" + "=" * 60)
    logger.info("RECOMENDAÇÃO:")
    logger.info("=" * 60)
    logger.info("1. Começar com MOCK dataset para validar pipeline (rápido)")
    logger.info("2. Enquanto isso, baixar TDC ou ZINC-250K (paralelo)")
    logger.info("3. Se funcionar bem, escalar para Papyrus ou ChEMBL (produção)")
    
    # Criar mock dataset agora
    logger.info("\n📊 Criando mock dataset...")
    mock_df = downloader.create_mock_dataset(n_samples=50000)
    
    logger.info("\n✅ Setup completo!")
    logger.info(f"   Mock data: {len(mock_df)} amostras")
    logger.info(f"   Próximo passo: Instalar papyrus-scripts ou TDC")


if __name__ == '__main__':
    main()

