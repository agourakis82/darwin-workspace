#!/usr/bin/env python3
"""
FASE I.1: Create Rich Embeddings
- ChemBERTa 768d
- RDKit descriptors (20 selected)
- Total: 788d
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

import numpy as np
import pandas as pd
import pickle
from tqdm import tqdm
import logging
from rdkit import Chem
from rdkit.Chem import Descriptors, Lipinski, Crippen, QED

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def extract_rdkit_descriptors(smiles):
    """Extract key RDKit descriptors (20 features)"""
    mol = Chem.MolFromSmiles(smiles)
    if mol is None:
        return None
    
    try:
        desc = {
            # Basic properties (5)
            'MolWt': Descriptors.MolWt(mol),
            'LogP': Crippen.MolLogP(mol),
            'TPSA': Descriptors.TPSA(mol),
            'NumHDonors': Lipinski.NumHDonors(mol),
            'NumHAcceptors': Lipinski.NumHAcceptors(mol),
            
            # Structural (5)
            'NumRotatableBonds': Lipinski.NumRotatableBonds(mol),
            'NumAromaticRings': Lipinski.NumAromaticRings(mol),
            'NumSaturatedRings': Lipinski.NumSaturatedRings(mol),
            'NumAliphaticRings': Lipinski.NumAliphaticRings(mol),
            'FractionCsp3': Lipinski.FractionCSP3(mol),
            
            # Drug-likeness (5)
            'QED': QED.qed(mol),
            'MolMR': Crippen.MolMR(mol),
            'BertzCT': Descriptors.BertzCT(mol),
            'Chi0': Descriptors.Chi0(mol),
            'Chi1': Descriptors.Chi1(mol),
            
            # Electronic (5)
            'HallKierAlpha': Descriptors.HallKierAlpha(mol),
            'Kappa1': Descriptors.Kappa1(mol),
            'Kappa2': Descriptors.Kappa2(mol),
            'NumValenceElectrons': Descriptors.NumValenceElectrons(mol),
            'NumRadicalElectrons': Descriptors.NumRadicalElectrons(mol),
        }
        
        return np.array(list(desc.values()), dtype=np.float32)
    
    except Exception as e:
        logger.warning(f"Error extracting descriptors for {smiles}: {e}")
        return None


def create_rich_embeddings():
    """
    Create rich embeddings combining:
    - ChemBERTa (768d) - already computed
    - RDKit descriptors (20d) - compute now
    """
    
    logger.info("=" * 60)
    logger.info("FASE I.1: CREATE RICH EMBEDDINGS")
    logger.info("=" * 60)
    
    # Load dataset with SMILES
    logger.info("\n📊 Loading dataset...")
    with open('data/processed/kec_dataset_split.pkl', 'rb') as f:
        data_splits = pickle.load(f)
    
    # Load existing ChemBERTa embeddings (by split)
    logger.info("\n📥 Loading ChemBERTa embeddings...")
    chemberta_data = np.load('data/embeddings/chemberta_768d.npz')
    
    # Combine all splits
    all_chemberta_embs = []
    all_smiles = []
    
    for split in ['train', 'val', 'test']:
        split_embs = chemberta_data[split]
        split_smiles = data_splits[split]['dataframe']['smiles'].tolist()
        
        all_chemberta_embs.append(split_embs)
        all_smiles.extend(split_smiles)
        
        logger.info(f"  {split}: {split_embs.shape}")
    
    all_chemberta_embs = np.vstack(all_chemberta_embs)
    logger.info(f"  Total ChemBERTa: {all_chemberta_embs.shape}")
    logger.info(f"  Total SMILES: {len(all_smiles)}")
    
    # Verify unique SMILES (should match)
    assert len(all_smiles) == all_chemberta_embs.shape[0], "Mismatch between SMILES and embeddings!"
    
    # Create SMILES to ChemBERTa index mapping
    smiles_to_idx = {s: i for i, s in enumerate(all_smiles)}
    
    # Generate RDKit descriptors
    logger.info("\n🧪 Generating RDKit descriptors...")
    
    rich_embeddings = []
    valid_indices = []
    skipped = 0
    
    for idx, smiles in enumerate(tqdm(all_smiles, desc="Processing")):
        # Get ChemBERTa embedding (already in order)
        chemberta_emb = all_chemberta_embs[idx]
        
        # Get RDKit descriptors
        rdkit_desc = extract_rdkit_descriptors(smiles)
        if rdkit_desc is None:
            skipped += 1
            continue
        
        # Concatenate: 768 + 20 = 788 dimensions
        rich_emb = np.concatenate([chemberta_emb, rdkit_desc])
        
        rich_embeddings.append(rich_emb)
        valid_indices.append(idx)
    
    rich_embeddings = np.array(rich_embeddings, dtype=np.float32)
    valid_smiles = [all_smiles[i] for i in valid_indices]
    
    logger.info(f"\n✅ Created rich embeddings:")
    logger.info(f"  Shape: {rich_embeddings.shape}")
    logger.info(f"  Valid: {len(valid_smiles)}")
    logger.info(f"  Skipped: {skipped}")
    
    # Normalize RDKit features (last 20 dimensions)
    logger.info("\n⚙️  Normalizing RDKit features...")
    from sklearn.preprocessing import StandardScaler
    
    scaler = StandardScaler()
    rich_embeddings[:, 768:] = scaler.fit_transform(rich_embeddings[:, 768:])
    
    # Save
    logger.info("\n💾 Saving...")
    output_path = 'data/embeddings/rich_embeddings_788d.npz'
    np.savez_compressed(
        output_path,
        embeddings=rich_embeddings,
        smiles=np.array(valid_smiles),
        feature_names=np.array([
            f'chemberta_{i}' for i in range(768)
        ] + [
            'MolWt', 'LogP', 'TPSA', 'NumHDonors', 'NumHAcceptors',
            'NumRotatableBonds', 'NumAromaticRings', 'NumSaturatedRings',
            'NumAliphaticRings', 'FractionCsp3', 'QED', 'MolMR',
            'BertzCT', 'Chi0', 'Chi1', 'HallKierAlpha', 'Kappa1',
            'Kappa2', 'NumValenceElectrons', 'NumRadicalElectrons'
        ])
    )
    
    # Save scaler for later use
    import joblib
    joblib.dump(scaler, 'data/embeddings/rdkit_scaler.pkl')
    
    logger.info(f"✅ Saved: {output_path}")
    logger.info(f"✅ Scaler: data/embeddings/rdkit_scaler.pkl")
    
    logger.info("\n" + "=" * 60)
    logger.info("FASE I.1 COMPLETE!")
    logger.info("=" * 60)
    logger.info(f"Rich embeddings: 768 (ChemBERTa) + 20 (RDKit) = 788d")
    logger.info(f"Ready for Phase I.2 (Advanced Transforms)")


if __name__ == '__main__':
    create_rich_embeddings()

