#!/usr/bin/env python3
"""
Add PyG graphs to existing pickle file.
"""

import sys
import pickle
import logging
from pathlib import Path

import torch
from torch_geometric.data import Data
from rdkit import Chem
from rdkit.Chem import AllChem
import numpy as np
from tqdm import tqdm

# Setup logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


def smiles_to_graph(smiles: str) -> Data:
    """Convert SMILES to PyTorch Geometric Data object."""
    mol = Chem.MolFromSmiles(smiles)
    if mol is None:
        return None
    
    # Node features
    node_features = []
    for atom in mol.GetAtoms():
        # 9 features: atomic number, degree, formal charge, hybridization, aromaticity, H count, in ring, chirality, mass
        features = [
            atom.GetAtomicNum(),
            atom.GetDegree(),
            atom.GetFormalCharge(),
            int(atom.GetHybridization()),
            int(atom.GetIsAromatic()),
            atom.GetTotalNumHs(),
            int(atom.IsInRing()),
            int(atom.GetChiralTag()),
            atom.GetMass()
        ]
        node_features.append(features)
    
    # Edge index
    edge_index = []
    for bond in mol.GetBonds():
        i = bond.GetBeginAtomIdx()
        j = bond.GetEndAtomIdx()
        edge_index.append([i, j])
        edge_index.append([j, i])  # Undirected graph
    
    # Convert to tensors
    x = torch.tensor(node_features, dtype=torch.float)
    edge_index = torch.tensor(edge_index, dtype=torch.long).t().contiguous() if edge_index else torch.empty((2, 0), dtype=torch.long)
    
    return Data(x=x, edge_index=edge_index)


def main():
    pkl_path = "data/processed/kec_dataset_split.pkl"
    
    logger.info(f"Loading pickle from {pkl_path}...")
    with open(pkl_path, 'rb') as f:
        data = pickle.load(f)
    
    logger.info(f"Keys in pickle: {list(data.keys())}")
    
    # Generate graphs for train, val, test
    for split in ['train', 'val', 'test']:
        if split not in data:
            logger.warning(f"Split '{split}' not found in pickle!")
            continue
        
        df = data[split]
        logger.info(f"Generating graphs for {split} ({len(df)} molecules)...")
        
        graphs = []
        for idx, row in tqdm(df.iterrows(), total=len(df), desc=f"{split} graphs"):
            smiles = row['canonical_smiles']
            graph = smiles_to_graph(smiles)
            if graph is not None:
                graphs.append(graph)
            else:
                # Fallback: empty graph
                logger.warning(f"Failed to generate graph for SMILES: {smiles}")
                graphs.append(Data(x=torch.zeros((1, 9)), edge_index=torch.empty((2, 0), dtype=torch.long)))
        
        data[f'{split}_graphs'] = graphs
        logger.info(f"  Generated {len(graphs)} graphs for {split}")
    
    # Save updated pickle
    logger.info(f"Saving updated pickle to {pkl_path}...")
    with open(pkl_path, 'wb') as f:
        pickle.dump(data, f)
    
    logger.info("✓ Done!")


if __name__ == '__main__':
    main()

