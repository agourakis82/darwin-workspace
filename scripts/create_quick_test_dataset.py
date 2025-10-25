#!/usr/bin/env python3
"""
Create Quick Test Dataset
==========================

Cria um subset pequeno (100 moléculas) para teste rápido do encoding REAL.
"""

import pandas as pd
from pathlib import Path
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Load full dataset
data_path = Path("data/multitask/tdc_multitask_3plus.csv")
output_dir = Path("data/multitask")

logger.info(f"Loading dataset from {data_path}...")
df = pd.read_csv(data_path)

logger.info(f"Total molecules: {len(df)}")

# Sample 100 molecules
df_sample = df.sample(n=min(100, len(df)), random_state=42)

logger.info(f"Sampled: {len(df_sample)} molecules")

# Split: 70/15/15
n_train = int(0.70 * len(df_sample))
n_val = int(0.15 * len(df_sample))

df_train = df_sample.iloc[:n_train]
df_val = df_sample.iloc[n_train:n_train+n_val]
df_test = df_sample.iloc[n_train+n_val:]

# Save splits
df_train.to_csv(output_dir / "train.csv", index=False)
df_val.to_csv(output_dir / "val.csv", index=False)
df_test.to_csv(output_dir / "test.csv", index=False)

logger.info(f"\n✅ Quick test dataset created!")
logger.info(f"   Train: {len(df_train)}")
logger.info(f"   Val:   {len(df_val)}")
logger.info(f"   Test:  {len(df_test)}")
logger.info(f"   Output: {output_dir}")

