#!/usr/bin/env python3
"""
KEC-PINN Data Preprocessing Script
===================================

This script preprocesses molecular data for the KEC-PINN model:
1. Load and merge PK data (fu, Vd, CL)
2. Canonicalize SMILES strings
3. Stratified train/val/test split by missingness pattern
4. Generate molecular graphs (PyTorch Geometric)
5. Save processed dataset

Author: Dr. Agourakis
Date: October 26, 2025
"""

import os
import sys
import pickle
import logging
from pathlib import Path
from typing import Dict, List, Tuple, Optional

import numpy as np
import pandas as pd
from rdkit import Chem
from rdkit.Chem import Descriptors
from sklearn.model_selection import train_test_split
import torch
from torch_geometric.data import Data

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class MolecularDataPreprocessor:
    """Preprocessor for molecular PBPK data with stratification by missingness."""
    
    def __init__(
        self,
        data_dir: str = "data/processed",
        output_dir: str = "data/processed",
        random_seed: int = 42
    ):
        """
        Initialize preprocessor.
        
        Args:
            data_dir: Directory containing raw PK data files
            output_dir: Directory to save processed data
            random_seed: Random seed for reproducibility
        """
        self.data_dir = Path(data_dir)
        self.output_dir = Path(output_dir)
        self.random_seed = random_seed
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        np.random.seed(random_seed)
        torch.manual_seed(random_seed)
        
        logger.info(f"Initialized MolecularDataPreprocessor")
        logger.info(f"  Data directory: {self.data_dir}")
        logger.info(f"  Output directory: {self.output_dir}")
        logger.info(f"  Random seed: {self.random_seed}")
    
    def load_pk_data(self) -> pd.DataFrame:
        """
        Load and merge PK data from train/val/test splits.
        
        Returns:
            Merged DataFrame with all PK data
        """
        logger.info("Loading PK data...")
        
        # Load train/val/test files
        pk_train = pd.read_csv(self.data_dir / "pk_train.csv")
        pk_val = pd.read_csv(self.data_dir / "pk_val.csv")
        pk_test = pd.read_csv(self.data_dir / "pk_test.csv")
        
        # Add split indicator
        pk_train['original_split'] = 'train'
        pk_val['original_split'] = 'val'
        pk_test['original_split'] = 'test'
        
        # Merge all data
        pk_data = pd.concat([pk_train, pk_val, pk_test], ignore_index=True)
        
        logger.info(f"  Loaded {len(pk_data)} molecules")
        logger.info(f"    Train: {len(pk_train)}, Val: {len(pk_val)}, Test: {len(pk_test)}")
        
        return pk_data
    
    def canonicalize_smiles(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Canonicalize SMILES strings using RDKit.
        
        Args:
            df: DataFrame with smiles column (lowercase)
            
        Returns:
            DataFrame with canonical SMILES
        """
        logger.info("Canonicalizing SMILES...")
        
        valid_smiles = []
        valid_indices = []
        invalid_count = 0
        
        for idx, row in df.iterrows():
            smiles = row.get('smiles', '')
            
            if pd.isna(smiles) or smiles == '':
                invalid_count += 1
                continue
            
            try:
                mol = Chem.MolFromSmiles(smiles)
                if mol is not None:
                    canonical = Chem.MolToSmiles(mol)
                    valid_smiles.append(canonical)
                    valid_indices.append(idx)
                else:
                    invalid_count += 1
            except Exception as e:
                logger.warning(f"  Error processing SMILES '{smiles}': {e}")
                invalid_count += 1
        
        # Filter to valid molecules
        df_valid = df.loc[valid_indices].copy()
        df_valid['canonical_smiles'] = valid_smiles
        
        logger.info(f"  Valid molecules: {len(df_valid)}")
        logger.info(f"  Invalid/removed: {invalid_count}")
        
        return df_valid
    
    def compute_missingness_pattern(self, df: pd.DataFrame) -> np.ndarray:
        """
        Compute missingness pattern for each molecule.
        
        Args:
            df: DataFrame with fu, vd, clearance columns
            
        Returns:
            Array of missingness patterns (integers 0-7)
        """
        # Column names (lowercase in actual data)
        fu_col = 'fu'
        vd_col = 'vd'
        cl_col = 'clearance'
        
        # Create binary pattern: fu=4, vd=2, cl=1 (if observed)
        pattern = np.zeros(len(df), dtype=int)
        pattern += (~df[fu_col].isna()).astype(int) * 4
        pattern += (~df[vd_col].isna()).astype(int) * 2
        pattern += (~df[cl_col].isna()).astype(int) * 1
        
        return pattern
    
    def stratified_split(
        self,
        df: pd.DataFrame,
        train_size: float = 0.70,
        val_size: float = 0.15,
        test_size: float = 0.15
    ) -> Tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
        """
        Perform stratified train/val/test split by missingness pattern.
        
        Args:
            df: DataFrame to split
            train_size: Fraction for training
            val_size: Fraction for validation
            test_size: Fraction for testing
            
        Returns:
            Tuple of (train_df, val_df, test_df)
        """
        assert abs(train_size + val_size + test_size - 1.0) < 1e-6, \
            "Split sizes must sum to 1.0"
        
        logger.info("Performing stratified split by missingness pattern...")
        
        # Compute missingness patterns
        patterns = self.compute_missingness_pattern(df)
        df['missingness_pattern'] = patterns
        
        # Log pattern distribution
        pattern_counts = pd.Series(patterns).value_counts().sort_index()
        logger.info("  Missingness pattern distribution:")
        for pattern, count in pattern_counts.items():
            binary = f"{pattern:03b}"
            logger.info(f"    Pattern {pattern} ({binary}): {count} molecules")
        
        # First split: train vs (val+test)
        train_df, temp_df = train_test_split(
            df,
            train_size=train_size,
            stratify=df['missingness_pattern'],
            random_state=self.random_seed
        )
        
        # Second split: val vs test
        val_fraction = val_size / (val_size + test_size)
        val_df, test_df = train_test_split(
            temp_df,
            train_size=val_fraction,
            stratify=temp_df['missingness_pattern'],
            random_state=self.random_seed
        )
        
        logger.info(f"  Train: {len(train_df)} molecules ({len(train_df)/len(df)*100:.1f}%)")
        logger.info(f"  Val: {len(val_df)} molecules ({len(val_df)/len(df)*100:.1f}%)")
        logger.info(f"  Test: {len(test_df)} molecules ({len(test_df)/len(df)*100:.1f}%)")
        
        return train_df, val_df, test_df
    
    def smiles_to_graph(self, smiles: str) -> Optional[Data]:
        """
        Convert SMILES to PyTorch Geometric Data object.
        
        Args:
            smiles: Canonical SMILES string
            
        Returns:
            PyG Data object with node/edge features, or None if conversion fails
        """
        try:
            mol = Chem.MolFromSmiles(smiles)
            if mol is None:
                return None
            
            # Node features (atom-level)
            node_features = []
            for atom in mol.GetAtoms():
                # 9 features: [atom_type (one-hot 5), degree, formal_charge, hybridization, is_aromatic]
                atom_type = atom.GetAtomicNum()
                # Simplified: map to 5 common types (C, N, O, S, Other)
                atom_onehot = [0, 0, 0, 0, 0]
                if atom_type == 6:  # C
                    atom_onehot[0] = 1
                elif atom_type == 7:  # N
                    atom_onehot[1] = 1
                elif atom_type == 8:  # O
                    atom_onehot[2] = 1
                elif atom_type == 16:  # S
                    atom_onehot[3] = 1
                else:
                    atom_onehot[4] = 1
                
                features = atom_onehot + [
                    atom.GetDegree() / 4.0,  # Normalized degree
                    atom.GetFormalCharge(),
                    atom.GetHybridization().real / 4.0,  # Normalized hybridization
                    int(atom.GetIsAromatic())
                ]
                node_features.append(features)
            
            node_features = torch.tensor(node_features, dtype=torch.float)
            
            # Edge index and features
            edge_indices = []
            edge_features = []
            for bond in mol.GetBonds():
                i = bond.GetBeginAtomIdx()
                j = bond.GetEndAtomIdx()
                
                # Bond features: [bond_type (1-4), is_conjugated, is_in_ring]
                bond_type = bond.GetBondTypeAsDouble()
                features = [
                    bond_type / 3.0,  # Normalized (single=1, double=2, triple=3, aromatic=1.5)
                    int(bond.GetIsConjugated()),
                    int(bond.IsInRing())
                ]
                
                # Add both directions (undirected graph)
                edge_indices.append([i, j])
                edge_indices.append([j, i])
                edge_features.append(features)
                edge_features.append(features)
            
            if len(edge_indices) == 0:
                # Molecule with no bonds (single atom)
                edge_index = torch.zeros((2, 0), dtype=torch.long)
                edge_attr = torch.zeros((0, 3), dtype=torch.float)
            else:
                edge_index = torch.tensor(edge_indices, dtype=torch.long).t().contiguous()
                edge_attr = torch.tensor(edge_features, dtype=torch.float)
            
            # Create PyG Data object
            data = Data(
                x=node_features,
                edge_index=edge_index,
                edge_attr=edge_attr,
                smiles=smiles
            )
            
            return data
        
        except Exception as e:
            logger.warning(f"  Error converting SMILES '{smiles}' to graph: {e}")
            return None
    
    def generate_molecular_graphs(
        self,
        df: pd.DataFrame,
        split_name: str
    ) -> List[Data]:
        """
        Generate PyTorch Geometric graphs for all molecules in DataFrame.
        
        Args:
            df: DataFrame with canonical_smiles column
            split_name: Name of split (for logging)
            
        Returns:
            List of PyG Data objects
        """
        logger.info(f"Generating molecular graphs for {split_name}...")
        
        graphs = []
        failed = 0
        
        for idx, row in df.iterrows():
            smiles = row['canonical_smiles']
            graph = self.smiles_to_graph(smiles)
            
            if graph is not None:
                # Add PK targets and mask (use lowercase column names)
                graph.fu = torch.tensor([row['fu']], dtype=torch.float) if pd.notna(row['fu']) else torch.tensor([float('nan')])
                graph.vd = torch.tensor([row['vd']], dtype=torch.float) if pd.notna(row['vd']) else torch.tensor([float('nan')])
                graph.cl = torch.tensor([row['clearance']], dtype=torch.float) if pd.notna(row['clearance']) else torch.tensor([float('nan')])
                
                graph.fu_mask = torch.tensor([pd.notna(row['fu'])], dtype=torch.bool)
                graph.vd_mask = torch.tensor([pd.notna(row['vd'])], dtype=torch.bool)
                graph.cl_mask = torch.tensor([pd.notna(row['clearance'])], dtype=torch.bool)
                
                graphs.append(graph)
            else:
                failed += 1
        
        logger.info(f"  Generated {len(graphs)} graphs")
        if failed > 0:
            logger.warning(f"  Failed: {failed} molecules")
        
        return graphs
    
    def save_dataset(
        self,
        train_df: pd.DataFrame,
        val_df: pd.DataFrame,
        test_df: pd.DataFrame,
        train_graphs: List[Data],
        val_graphs: List[Data],
        test_graphs: List[Data]
    ):
        """
        Save processed dataset to pickle file.
        
        Args:
            train_df, val_df, test_df: DataFrames for each split
            train_graphs, val_graphs, test_graphs: PyG graphs for each split
        """
        logger.info("Saving processed dataset...")
        
        dataset = {
            'train': {
                'dataframe': train_df.reset_index(drop=True),
                'graphs': train_graphs
            },
            'val': {
                'dataframe': val_df.reset_index(drop=True),
                'graphs': val_graphs
            },
            'test': {
                'dataframe': test_df.reset_index(drop=True),
                'graphs': test_graphs
            },
            'metadata': {
                'n_train': len(train_df),
                'n_val': len(val_df),
                'n_test': len(test_df),
                'random_seed': self.random_seed
            }
        }
        
        output_path = self.output_dir / "kec_dataset_split.pkl"
        with open(output_path, 'wb') as f:
            pickle.dump(dataset, f, protocol=pickle.HIGHEST_PROTOCOL)
        
        logger.info(f"  Saved to: {output_path}")
        logger.info(f"  File size: {output_path.stat().st_size / 1024 / 1024:.2f} MB")
    
    def run(self):
        """Execute full preprocessing pipeline."""
        logger.info("="*80)
        logger.info("KEC-PINN Data Preprocessing Pipeline")
        logger.info("="*80)
        
        # Step 1: Load data
        pk_data = self.load_pk_data()
        
        # Step 2: Canonicalize SMILES
        pk_data = self.canonicalize_smiles(pk_data)
        
        # Step 3: Stratified split
        train_df, val_df, test_df = self.stratified_split(pk_data)
        
        # Step 4: Generate molecular graphs
        train_graphs = self.generate_molecular_graphs(train_df, "train")
        val_graphs = self.generate_molecular_graphs(val_df, "val")
        test_graphs = self.generate_molecular_graphs(test_df, "test")
        
        # Step 5: Save dataset
        self.save_dataset(
            train_df, val_df, test_df,
            train_graphs, val_graphs, test_graphs
        )
        
        logger.info("="*80)
        logger.info("Preprocessing complete!")
        logger.info("="*80)


def main():
    """Main entry point."""
    preprocessor = MolecularDataPreprocessor(
        data_dir="data/processed",
        output_dir="data/processed",
        random_seed=42
    )
    
    preprocessor.run()


if __name__ == "__main__":
    main()

