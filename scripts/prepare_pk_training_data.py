#!/usr/bin/env python3
"""
Prepare PK Training Data for PINN - Week 3
==========================================

Consolidates and preprocesses PK datasets for PINN training:
1. Load TDC PBPK dataset (fu, Vd, CL)
2. Load curated fu dataset
3. Merge and deduplicate
4. Filter valid SMILES
5. Split train/val/test
6. Save processed dataset

Target: ~2000-3000 molecules with high-quality PK data
"""

import sys
from pathlib import Path
workspace_root = Path(__file__).parent.parent
sys.path.insert(0, str(workspace_root / "src"))

import pandas as pd
import numpy as np
from rdkit import Chem
from rdkit.Chem import Descriptors
import logging
from typing import Dict, List, Tuple, Optional
import json

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class PKDataPreparator:
    """Prepare and curate PK training datasets"""
    
    def __init__(self, data_dir: Path = None):
        self.data_dir = data_dir or Path("data")
        self.tdc_path = self.data_dir / "tdc_pbpk_dataset.csv"
        self.fu_path = self.data_dir / "fu_curated.csv"
        
        logger.info(f"PKDataPreparator initialized")
        logger.info(f"  TDC dataset: {self.tdc_path}")
        logger.info(f"  fu dataset: {self.fu_path}")
    
    def load_tdc_dataset(self) -> pd.DataFrame:
        """Load TDC PBPK dataset"""
        logger.info("\n" + "=" * 80)
        logger.info("LOADING TDC PBPK DATASET")
        logger.info("=" * 80)
        
        df = pd.read_csv(self.tdc_path)
        logger.info(f"Loaded {len(df)} molecules from TDC")
        
        # Extract relevant columns
        columns_of_interest = ['smiles', 'vd', 'clearance', 'fu', 'half_life_h', 'bioavail']
        available_cols = [c for c in columns_of_interest if c in df.columns]
        df = df[available_cols]
        
        # Count non-null values
        logger.info("\nData availability:")
        for col in ['vd', 'clearance', 'fu']:
            if col in df.columns:
                n_valid = df[col].notna().sum()
                logger.info(f"  {col}: {n_valid}/{len(df)} ({100*n_valid/len(df):.1f}%)")
        
        return df
    
    def load_fu_curated(self) -> pd.DataFrame:
        """Load curated fu dataset"""
        logger.info("\n" + "=" * 80)
        logger.info("LOADING CURATED FU DATASET")
        logger.info("=" * 80)
        
        df = pd.read_csv(self.fu_path)
        logger.info(f"Loaded {len(df)} molecules from fu_curated")
        
        # Rename columns to match
        if 'SMILES' in df.columns:
            df = df.rename(columns={'SMILES': 'smiles'})
        if 'fu_plasma' in df.columns:
            df = df.rename(columns={'fu_plasma': 'fu'})
        
        # Select relevant columns
        columns = ['smiles', 'fu']
        if 'drug_name' in df.columns:
            columns.append('drug_name')
        df = df[columns]
        
        logger.info(f"  fu values: {df['fu'].notna().sum()}/{len(df)}")
        
        return df
    
    def merge_datasets(self, tdc_df: pd.DataFrame, fu_df: pd.DataFrame) -> pd.DataFrame:
        """Merge TDC and fu datasets"""
        logger.info("\n" + "=" * 80)
        logger.info("MERGING DATASETS")
        logger.info("=" * 80)
        
        # Merge on SMILES (outer join to keep all data)
        merged = pd.merge(tdc_df, fu_df, on='smiles', how='outer', suffixes=('_tdc', '_curated'))
        
        # Combine fu values (prefer curated, fallback to TDC)
        if 'fu_curated' in merged.columns:
            merged['fu'] = merged['fu_curated'].fillna(merged.get('fu_tdc', np.nan))
            merged = merged.drop(columns=['fu_tdc', 'fu_curated'], errors='ignore')
        
        logger.info(f"Merged dataset: {len(merged)} molecules")
        
        return merged
    
    def validate_and_clean(self, df: pd.DataFrame) -> pd.DataFrame:
        """Validate SMILES and clean data"""
        logger.info("\n" + "=" * 80)
        logger.info("VALIDATING AND CLEANING")
        logger.info("=" * 80)
        
        initial_count = len(df)
        
        # Validate SMILES
        valid_mask = []
        for idx, smiles in enumerate(df['smiles']):
            if pd.isna(smiles):
                valid_mask.append(False)
                continue
            
            mol = Chem.MolFromSmiles(str(smiles))
            valid_mask.append(mol is not None)
        
        df = df[valid_mask].copy()
        logger.info(f"  Valid SMILES: {len(df)}/{initial_count} ({100*len(df)/initial_count:.1f}%)")
        
        # Remove duplicates
        df = df.drop_duplicates(subset=['smiles'], keep='first')
        logger.info(f"  After deduplication: {len(df)}")
        
        # Filter for molecules with at least one PK parameter
        has_pk = (df['fu'].notna()) | (df['vd'].notna()) | (df['clearance'].notna())
        df = df[has_pk].copy()
        logger.info(f"  With PK data: {len(df)}")
        
        # Physiological ranges
        if 'fu' in df.columns:
            df.loc[df['fu'] < 0, 'fu'] = np.nan
            df.loc[df['fu'] > 1, 'fu'] = np.nan
        
        if 'vd' in df.columns:
            df.loc[df['vd'] < 0, 'vd'] = np.nan
            df.loc[df['vd'] > 10000, 'vd'] = np.nan  # Extreme outlier
        
        if 'clearance' in df.columns:
            df.loc[df['clearance'] < 0, 'clearance'] = np.nan
            df.loc[df['clearance'] > 1000, 'clearance'] = np.nan  # Extreme outlier
        
        return df
    
    def split_dataset(self, df: pd.DataFrame, 
                      train_frac: float = 0.7,
                      val_frac: float = 0.15,
                      test_frac: float = 0.15,
                      seed: int = 42) -> Dict[str, pd.DataFrame]:
        """Split dataset into train/val/test"""
        logger.info("\n" + "=" * 80)
        logger.info("SPLITTING DATASET")
        logger.info("=" * 80)
        
        np.random.seed(seed)
        
        # Shuffle
        df = df.sample(frac=1.0, random_state=seed).reset_index(drop=True)
        
        n = len(df)
        n_train = int(n * train_frac)
        n_val = int(n * val_frac)
        
        train_df = df.iloc[:n_train].copy()
        val_df = df.iloc[n_train:n_train + n_val].copy()
        test_df = df.iloc[n_train + n_val:].copy()
        
        logger.info(f"  Train: {len(train_df)} ({100*len(train_df)/n:.1f}%)")
        logger.info(f"  Val:   {len(val_df)} ({100*len(val_df)/n:.1f}%)")
        logger.info(f"  Test:  {len(test_df)} ({100*len(test_df)/n:.1f}%)")
        
        return {'train': train_df, 'val': val_df, 'test': test_df}
    
    def get_statistics(self, df: pd.DataFrame, name: str = "Dataset"):
        """Print dataset statistics"""
        logger.info(f"\n{name} Statistics:")
        logger.info("-" * 80)
        
        for param in ['fu', 'vd', 'clearance']:
            if param in df.columns:
                values = df[param].dropna()
                if len(values) > 0:
                    logger.info(f"{param}:")
                    logger.info(f"  Count:  {len(values)}")
                    logger.info(f"  Mean:   {values.mean():.3f}")
                    logger.info(f"  Median: {values.median():.3f}")
                    logger.info(f"  Std:    {values.std():.3f}")
                    logger.info(f"  Min:    {values.min():.3f}")
                    logger.info(f"  Max:    {values.max():.3f}")
    
    def save_processed_data(self, splits: Dict[str, pd.DataFrame], output_dir: Path):
        """Save processed datasets"""
        output_dir.mkdir(parents=True, exist_ok=True)
        
        logger.info("\n" + "=" * 80)
        logger.info("SAVING PROCESSED DATA")
        logger.info("=" * 80)
        
        for split_name, df in splits.items():
            output_path = output_dir / f"pk_{split_name}.csv"
            df.to_csv(output_path, index=False)
            logger.info(f"  {split_name}: {output_path} ({len(df)} molecules)")
        
        # Save metadata
        metadata = {
            'train_size': int(len(splits['train'])),
            'val_size': int(len(splits['val'])),
            'test_size': int(len(splits['test'])),
            'total_size': int(sum(len(df) for df in splits.values())),
            'features': list(splits['train'].columns),
            'pk_params_count': {
                'fu': int(sum(splits[s]['fu'].notna().sum() if 'fu' in splits[s].columns else 0 for s in ['train', 'val', 'test'])),
                'vd': int(sum(splits[s]['vd'].notna().sum() if 'vd' in splits[s].columns else 0 for s in ['train', 'val', 'test'])),
                'clearance': int(sum(splits[s]['clearance'].notna().sum() if 'clearance' in splits[s].columns else 0 for s in ['train', 'val', 'test'])),
            }
        }
        
        metadata_path = output_dir / "dataset_metadata.json"
        with open(metadata_path, 'w') as f:
            json.dump(metadata, f, indent=2)
        logger.info(f"  metadata: {metadata_path}")
        logger.info("\n✅ Data preparation complete!")
    
    def run(self, output_dir: Path = None):
        """Run complete data preparation pipeline"""
        output_dir = output_dir or Path("data/processed")
        
        logger.info("\n" + "=" * 80)
        logger.info("🚀 WEEK 3 - PK DATA PREPARATION")
        logger.info("=" * 80)
        
        # 1. Load datasets
        tdc_df = self.load_tdc_dataset()
        fu_df = self.load_fu_curated()
        
        # 2. Merge
        merged_df = self.merge_datasets(tdc_df, fu_df)
        
        # 3. Clean
        clean_df = self.validate_and_clean(merged_df)
        
        # 4. Statistics
        self.get_statistics(clean_df, "Cleaned Dataset")
        
        # 5. Split
        splits = self.split_dataset(clean_df)
        
        # 6. Save
        self.save_processed_data(splits, output_dir)
        
        return splits


def main():
    logger.info("=" * 80)
    logger.info("PK TRAINING DATA PREPARATION")
    logger.info("Week 3 - PINN Training Pipeline")
    logger.info("=" * 80)
    
    preparator = PKDataPreparator()
    splits = preparator.run()
    
    logger.info("\n" + "=" * 80)
    logger.info("🎯 DATA READY FOR PINN TRAINING!")
    logger.info("=" * 80)
    logger.info(f"\nProcessed datasets saved to: data/processed/")
    logger.info(f"  Train:  {len(splits['train'])} molecules")
    logger.info(f"  Val:    {len(splits['val'])} molecules")
    logger.info(f"  Test:   {len(splits['test'])} molecules")
    logger.info(f"\nNext steps:")
    logger.info(f"  1. python scripts/encode_molecules.py")
    logger.info(f"  2. python scripts/train_pinn_fu.py")
    logger.info(f"  3. python scripts/train_pinn_vd.py")
    logger.info(f"  4. python scripts/train_pinn_cl.py")


if __name__ == "__main__":
    main()

