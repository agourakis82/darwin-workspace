#!/usr/bin/env python3
# train_final_model_v3.py - WITH SEED FIXED

# ADD AT TOP:
import torch
torch.manual_seed(42)
torch.cuda.manual_seed_all(42)
import numpy as np
np.random.seed(42)

# CHANGE early_stopping_patience:
# FROM: 'early_stopping_patience': 15
# TO:   'early_stopping_patience': 10

# CHANGE scheduler patience:
# FROM: ReduceLROnPlateau(..., patience=10, ...)
# TO:   ReduceLROnPlateau(..., patience=10, ...)  # Already correct

# REST: Keep identical to V2
