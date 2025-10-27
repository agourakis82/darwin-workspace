#!/usr/bin/env python3
"""
Download TDC (Therapeutics Data Commons) ADMET datasets

TDC contém datasets curados de ADMET properties:
- Clearance (multiple assays)
- Volume of distribution  
- Protein binding
- Permeability
- Solubility
- Drug-likeness
- Toxicity

Website: https://tdcommons.ai/
Install: pip install PyTDC
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

import pandas as pd
import numpy as np
from tqdm import tqdm
import logging
from rdkit import Chem
from rdkit.Chem import Descriptors
import pickle

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class TDCDownloader:
    """Download e processa TDC ADMET datasets"""
    
    def __init__(self, output_dir='data/external/tdc'):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
    
    def download_all_admet(self):
        """Download todos os datasets ADMET relevantes do TDC"""
        
        try:
            from tdc.single_pred import ADME, Tox
            logger.info("✅ PyTDC installed")
        except ImportError:
            logger.error("❌ PyTDC not installed!")
            logger.error("   Install with: pip install PyTDC")
            return None
        
        # Datasets ADMET disponíveis no TDC
        admet_datasets = {
            # Clearance related
            'clearance_hepatocyte_az': ('ADME', 'Clearance_Hepatocyte_AZ'),
            'clearance_microsome_az': ('ADME', 'Clearance_Microsome_AZ'),
            'half_life_obach': ('ADME', 'Half_Life_Obach'),
            
            # Distribution related
            'vdss_lombardo': ('ADME', 'VDss_Lombardo'),
            'ppbr_az': ('ADME', 'PPBR_AZ'),  # Plasma protein binding ratio
            'protein_binding_small': ('ADME', 'ppb'),  # Added this
            
            # Permeability
            'caco2_wang': ('ADME', 'Caco2_Wang'),
            'bioavailability_ma': ('ADME', 'Bioavailability_Ma'),
            
            # Solubility
            'solubility_aqsoldb': ('ADME', 'Solubility_AqSolDB'),
            'lipophilicity_astrazeneca': ('ADME', 'Lipophilicity_AstraZeneca'),
            
            # Toxicity (útil para constraints)
            'herg': ('Tox', 'hERG'),
            'ames': ('Tox', 'AMES'),
            'dili': ('Tox', 'DILI'),
        }
        
        all_data = {}
        
        for name, (category, dataset_name) in admet_datasets.items():
            logger.info(f"\n📥 Downloading: {name} ({dataset_name})")
            
            try:
                if category == 'ADME':
                    data = ADME(name=dataset_name)
                else:
                    data = Tox(name=dataset_name)
                
                df = data.get_data()
                
                logger.info(f"  ✅ Downloaded: {len(df)} samples")
                logger.info(f"     Columns: {list(df.columns)}")
                
                # Salvar individual
                output_file = self.output_dir / f'{name}.csv'
                df.to_csv(output_file, index=False)
                logger.info(f"     Saved to: {output_file}")
                
                all_data[name] = df
                
            except Exception as e:
                logger.error(f"  ❌ Error downloading {name}: {e}")
        
        return all_data
    
    def create_combined_dataset(self, all_data: dict):
        """
        Combina múltiplos datasets ADMET em um único dataset
        para pre-training multi-task
        """
        logger.info("\n" + "=" * 60)
        logger.info("CREATING COMBINED DATASET")
        logger.info("=" * 60)
        
        # Encontrar todos os SMILES únicos
        all_smiles = set()
        for name, df in all_data.items():
            if 'Drug' in df.columns:
                all_smiles.update(df['Drug'].values)
            elif 'SMILES' in df.columns:
                all_smiles.update(df['SMILES'].values)
        
        logger.info(f"Total unique SMILES: {len(all_smiles)}")
        
        # Criar DataFrame combinado
        combined_data = []
        
        for smiles in tqdm(all_smiles, desc="Combining datasets"):
            # Validar SMILES
            mol = Chem.MolFromSmiles(smiles)
            if mol is None:
                continue
            
            row = {'smiles': smiles}
            
            # Buscar valores em cada dataset
            for name, df in all_data.items():
                # Identificar coluna de SMILES
                smiles_col = 'Drug' if 'Drug' in df.columns else 'SMILES'
                value_col = 'Y' if 'Y' in df.columns else df.columns[-1]
                
                # Buscar valor
                matches = df[df[smiles_col] == smiles]
                if len(matches) > 0:
                    value = matches[value_col].values[0]
                    row[name] = value
                else:
                    row[name] = np.nan
            
            combined_data.append(row)
        
        combined_df = pd.DataFrame(combined_data)
        
        logger.info(f"\n📊 Combined dataset stats:")
        logger.info(f"  Total compounds: {len(combined_df)}")
        logger.info(f"  Total properties: {len(combined_df.columns) - 1}")
        
        # Coverage por propriedade
        logger.info("\n  Coverage per property:")
        for col in combined_df.columns:
            if col != 'smiles':
                n_valid = combined_df[col].notna().sum()
                coverage = n_valid / len(combined_df) * 100
                logger.info(f"    {col:30s}: {n_valid:6d} ({coverage:5.1f}%)")
        
        # Salvar
        output_file = self.output_dir / 'combined_admet.csv'
        combined_df.to_csv(output_file, index=False)
        logger.info(f"\n✅ Combined dataset saved: {output_file}")
        
        return combined_df
    
    def generate_embeddings(self, df: pd.DataFrame, embedding_type='chemberta'):
        """
        Gerar embeddings para os SMILES
        
        Args:
            embedding_type: 'chemberta' (default), 'morgan', 'rdkit'
        """
        logger.info("\n" + "=" * 60)
        logger.info(f"GENERATING {embedding_type.upper()} EMBEDDINGS")
        logger.info("=" * 60)
        
        if embedding_type == 'chemberta':
            # Usar transformers ChemBERTa
            try:
                from transformers import AutoTokenizer, AutoModel
                import torch
                
                logger.info("📥 Loading ChemBERTa model...")
                tokenizer = AutoTokenizer.from_pretrained("seyonec/ChemBERTa-zinc-base-v1")
                model = AutoModel.from_pretrained("seyonec/ChemBERTa-zinc-base-v1")
                model.eval()
                
                device = 'cuda' if torch.cuda.is_available() else 'cpu'
                model = model.to(device)
                logger.info(f"  Device: {device}")
                
                embeddings = []
                batch_size = 32
                
                for i in tqdm(range(0, len(df), batch_size), desc="Generating embeddings"):
                    batch_smiles = df['smiles'].values[i:i+batch_size].tolist()
                    
                    # Tokenize
                    inputs = tokenizer(batch_smiles, return_tensors='pt', padding=True, truncation=True)
                    inputs = {k: v.to(device) for k, v in inputs.items()}
                    
                    # Generate embeddings
                    with torch.no_grad():
                        outputs = model(**inputs)
                        batch_embeddings = outputs.last_hidden_state[:, 0, :].cpu().numpy()
                    
                    embeddings.append(batch_embeddings)
                
                embeddings = np.vstack(embeddings)
                logger.info(f"✅ Embeddings shape: {embeddings.shape}")
                
            except ImportError:
                logger.error("❌ transformers not installed!")
                logger.error("   Install with: pip install transformers torch")
                return None
        
        elif embedding_type == 'morgan':
            # Morgan fingerprints (fast, good baseline)
            from rdkit.Chem import AllChem
            
            embeddings = []
            for smiles in tqdm(df['smiles'], desc="Generating Morgan FPs"):
                mol = Chem.MolFromSmiles(smiles)
                if mol:
                    fp = AllChem.GetMorganFingerprintAsBitVect(mol, radius=2, nBits=2048)
                    embeddings.append(np.array(fp))
                else:
                    embeddings.append(np.zeros(2048))
            
            embeddings = np.array(embeddings)
            logger.info(f"✅ Embeddings shape: {embeddings.shape}")
        
        else:
            raise ValueError(f"Unknown embedding type: {embedding_type}")
        
        # Salvar
        output_file = self.output_dir / f'embeddings_{embedding_type}.npz'
        np.savez(
            output_file,
            embeddings=embeddings,
            smiles=df['smiles'].values
        )
        logger.info(f"✅ Embeddings saved: {output_file}")
        
        return embeddings


def main():
    """Main execution"""
    logger.info("=" * 60)
    logger.info("TDC DOWNLOADER - Transfer Learning Data")
    logger.info("=" * 60)
    
    downloader = TDCDownloader()
    
    # Step 1: Download all ADMET datasets
    logger.info("\n[STEP 1] Downloading TDC ADMET datasets...")
    all_data = downloader.download_all_admet()
    
    if all_data is None:
        logger.error("\n❌ Failed to download data. Install PyTDC first:")
        logger.error("   pip install PyTDC")
        return
    
    # Step 2: Combine datasets
    logger.info("\n[STEP 2] Combining datasets...")
    combined_df = downloader.create_combined_dataset(all_data)
    
    # Step 3: Generate embeddings (Morgan fingerprints primeiro - rápido)
    logger.info("\n[STEP 3] Generating embeddings...")
    logger.info("  Starting with Morgan fingerprints (fast)...")
    embeddings_morgan = downloader.generate_embeddings(combined_df, 'morgan')
    
    # ChemBERTa (opcional, mais lento mas melhor)
    logger.info("\n  ChemBERTa embeddings (optional, slower)...")
    logger.info("  Pode pular por enquanto e usar Morgan FPs.")
    
    # Step 4: Summary
    logger.info("\n" + "=" * 60)
    logger.info("✅ TDC DOWNLOAD COMPLETE!")
    logger.info("=" * 60)
    logger.info(f"\n📁 Files created:")
    logger.info(f"  - data/external/tdc/combined_admet.csv")
    logger.info(f"  - data/external/tdc/embeddings_morgan.npz")
    logger.info(f"\n📊 Dataset info:")
    logger.info(f"  - Compounds: {len(combined_df)}")
    logger.info(f"  - Properties: {len(combined_df.columns) - 1}")
    logger.info(f"  - Embedding dim: {embeddings_morgan.shape[1] if embeddings_morgan is not None else 'N/A'}")
    logger.info(f"\n🚀 Next step:")
    logger.info(f"  python scripts/transfer_learning/pretrain_model.py")


if __name__ == '__main__':
    main()

