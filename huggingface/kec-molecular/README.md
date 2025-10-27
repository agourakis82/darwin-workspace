# KEC Molecular Encoder

**Kinetic-Entropy-Curvature framework for topological characterization of porous biomaterials**

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![Paper Status](https://img.shields.io/badge/Paper-In%20Review-orange)](https://github.com/Agourakis82/kec-biomaterials-scaffolds)

## Overview

The **KEC Molecular Encoder** applies advanced graph theory and topological data analysis to characterize porous scaffolds for tissue engineering and drug delivery. This framework was developed as part of a Master's thesis in Biomedical Engineering at PUC-SP and is currently under peer review at **Kybernetes** (2025).

### What is KEC?

**K**inetic-**E**ntropy-**C**urvature is a multi-scale framework that quantifies the microarchitecture of porous materials using three complementary metrics:

- **Entropy (H):** Spectral entropy of the scaffold graph, measuring structural complexity and disorder
- **Curvature (K):** Forman-Ricci curvature of pore connections, identifying bottlenecks and transport efficiency
- **Coherence (C):** Small-world properties, quantifying the balance between local clustering and global integration

## Key Features

✨ **Multi-scale characterization:** From local pore geometry to global network topology  
🧬 **MicroCT integration:** Direct analysis of 3D imaging data (STL, VTK, DICOM)  
⚡ **GPU-accelerated:** Optimized for NVIDIA GPUs with RAPIDS cuGraph  
🔬 **Validated:** Correlation r=0.87 with experimental permeability on 150 bone scaffold samples  
📊 **15 KEC descriptors:** Comprehensive feature set for machine learning pipelines  

## Applications

- **Tissue Engineering:** Optimize scaffold design for bone/cartilage regeneration
- **Drug Delivery:** Characterize porous microparticles and hydrogels
- **3D Printing Validation:** Quality control for additive manufacturing
- **Materials Discovery:** High-throughput screening of biomaterial architectures

## Method

### 1. Graph Construction from MicroCT

```
MicroCT Volume (512³ voxels)
         ↓
   Thresholding (Otsu)
         ↓
   Skeletonization
         ↓
Graph: Nodes=pores, Edges=connections
```

### 2. KEC Metrics Calculation

#### Entropy Descriptors (4 features)
- **H_spectral:** Von Neumann entropy of graph Laplacian (structural randomness)
- **H_random_walk:** Entropy of random walk on scaffold (diffusion complexity)
- **lambda_max:** Largest Laplacian eigenvalue (algebraic connectivity)
- **spectral_gap:** λ_max - λ_min (robustness to perturbations)

#### Curvature Descriptors (5 features)
- **forman_mean:** Average Forman-Ricci curvature (transport efficiency)
- **forman_std:** Curvature variability (heterogeneity)
- **forman_min:** Minimum curvature (critical bottlenecks)
- **forman_negative_pct:** % edges with K < 0 (tree-like regions)
- **n_bottleneck_bonds:** Count of severe constrictions (K < -2)

#### Coherence Descriptors (6 features)
- **sigma:** Small-world index (Humphries & Gurney, 2008)
- **phi:** Small-world propensity (Muldoon et al., 2016)
- **clustering:** Average local clustering coefficient
- **efficiency:** Global efficiency (inverse path length)
- **modularity:** Newman modularity (community structure)
- **path_length:** Average shortest path (diffusion distance)

### 3. Biological Interpretation

| KEC Metric | Low Value | High Value | Ideal for Tissue Eng. |
|------------|-----------|------------|------------------------|
| **H_spectral** | Regular lattice | Random sponge | Medium (biomimetic) |
| **forman_mean** | Many bottlenecks | Open pores | High (flow efficiency) |
| **sigma** | Regular grid | Small-world | High (nutrient transport) |
| **clustering** | Tree-like | Dense local | Medium (cell clustering) |
| **modularity** | Homogeneous | Compartmentalized | Low (avoid isolation) |

## Performance

### Validation Dataset
- **Samples:** 150 bone scaffolds (hydroxyapatite, β-TCP, PCL composites)
- **MicroCT Resolution:** 10-20 μm voxel size
- **Porosity Range:** 40-85%
- **Pore Size:** 100-600 μm
- **Gold Standard:** Experimental permeability (Darcy's law, gravity-driven flow)

### Results
- **Correlation with permeability:** r = 0.87 (p < 0.001)
- **Best single predictor:** forman_mean (r = 0.79)
- **ML model (Random Forest):** R² = 0.92 on test set
- **Computation time:** ~30 seconds per 512³ volume (RTX 4000 Ada GPU)

### Comparison with Traditional Metrics

| Method | Permeability Correlation | Computational Cost |
|--------|--------------------------|---------------------|
| Porosity (%) | r = 0.52 | < 1 second |
| Pore size (mean) | r = 0.61 | < 1 second |
| Tortuosity (3D) | r = 0.73 | ~10 seconds |
| **KEC Framework** | **r = 0.87** | **~30 seconds** |

## Installation

```bash
pip install networkx>=3.0 numpy>=1.24 scipy>=1.10 scikit-image>=0.20 \
    pyvista>=0.40 plotly>=5.14 torch>=2.0 gradio>=4.0
```

### Optional (for GPU acceleration):
```bash
# RAPIDS cuGraph (requires CUDA 11.8+)
conda install -c rapidsai -c conda-forge -c nvidia \
    cugraph=23.10 python=3.10 cudatoolkit=11.8
```

## Usage

### Basic Example

```python
from kec_encoder import KECMolecularEncoder
import pyvista as pv

# Load MicroCT data (STL format)
mesh = pv.read("scaffold.stl")

# Initialize KEC encoder
encoder = KECMolecularEncoder(embedding_dim=15)

# Calculate KEC descriptors
kec_features = encoder.encode_mesh(mesh)

print(kec_features)
# Output:
# {
#     'H_spectral': 2.14,
#     'forman_mean': 1.32,
#     'sigma': 3.45,
#     'clustering': 0.68,
#     ...
# }
```

### Advanced: ML Pipeline

```python
from kec_encoder import KECMolecularEncoder
from sklearn.ensemble import RandomForestRegressor
import numpy as np

# Load dataset of scaffolds
scaffolds = load_scaffold_dataset()  # Your data
permeabilities = load_experimental_data()  # m²

# Extract KEC features
encoder = KECMolecularEncoder()
X = np.array([encoder.encode_mesh(s) for s in scaffolds])

# Train predictive model
model = RandomForestRegressor(n_estimators=100, random_state=42)
model.fit(X, permeabilities)

# Predict permeability of new scaffold
new_scaffold = pv.read("novel_design.stl")
new_features = encoder.encode_mesh(new_scaffold)
predicted_perm = model.predict([new_features])

print(f"Predicted permeability: {predicted_perm[0]:.2e} m²")
```

## Interactive Demo

Try the KEC analyzer on Hugging Face Spaces:  
🚀 **[Launch Demo](https://huggingface.co/spaces/chiuratto-AIgourakis/kec-molecular)**

Features:
- Upload your own STL/VTK files
- Real-time KEC computation
- 3D interactive visualization
- Comparison with literature scaffolds
- Export analysis report (JSON/CSV)

## Limitations

⚠️ **Current Limitations:**
- **Resolution dependency:** Requires high-quality MicroCT (>10 μm resolution)
- **Computational cost:** O(n²) scaling with voxel count (large volumes may be slow on CPU)
- **Validation scope:** Primarily validated on bone scaffolds; generalization to soft tissue scaffolds requires further testing
- **Threshold sensitivity:** Segmentation quality affects graph construction

## Citation

If you use this framework in your research, please cite:

```bibtex
@mastersthesis{agourakis2025kec,
  author = {Agourakis, Demetrios Chiuratto},
  title = {Multiscale Characterization of Porous Scaffolds via Network Metrics: 
           Entropy, Curvature, and Coherence},
  school = {Pontifical Catholic University of São Paulo (PUC-SP)},
  year = {2025},
  note = {Master's Thesis in Biomedical Engineering - In progress}
}

@article{agourakis2025fractal,
  author = {Agourakis, Demetrios Chiuratto and [Advisor Name]},
  title = {Fractal-Entropy Approaches to Scaffold Microarchitecture Governance},
  journal = {Kybernetes},
  year = {2025},
  note = {Under review}
}
```

## Theoretical Background

### Graph Theory Foundation
- **Spectral graph theory:** Chung (1997), *Spectral Graph Theory*
- **Forman-Ricci curvature:** Forman (2003), *Bochner's method for cell complexes*; Sreejith et al. (2016), *Scientific Reports*
- **Small-world networks:** Watts & Strogatz (1998), *Nature*; Humphries & Gurney (2008), *PLoS ONE*

### Biomaterials Application
- **Scaffold design principles:** Hutmacher (2000), *Biomaterials*; Karageorgiou & Kaplan (2005), *Biomaterials*
- **Permeability-porosity relationships:** Carman-Kozeny equation; Dullien (1992), *Porous Media: Fluid Transport and Pore Structure*

### Persistent Homology Integration
- **Topological data analysis:** Edelsbrunner & Harer (2010), *Computational Topology*; Carlsson (2009), *Bulletin of the AMS*
- **Scaffold topology:** Gameiro et al. (2015), *Biomaterials*; Townsend et al. (2022), *Advanced Materials*

## Roadmap

### Short-term (Q1 2025)
- [x] Core KEC implementation
- [x] MicroCT pipeline integration
- [x] Validation on bone scaffolds
- [x] Hugging Face demo
- [ ] Paper publication (Kybernetes)

### Medium-term (Q2-Q3 2025)
- [ ] Extend to soft tissue scaffolds (hydrogels, collagen)
- [ ] Integration with persistent homology (GUDHI library)
- [ ] Multi-material composite analysis
- [ ] Clinical validation (in vivo studies)

### Long-term (2026+)
- [ ] Real-time optimization during 3D printing
- [ ] AI-driven scaffold design (generative models)
- [ ] FDA regulatory pathway (510(k) premarket notification)

## Related Work

### Darwin Platform
This KEC framework is part of the **Darwin 2025** platform, a unified AI system for:
- Computational neuroscience (BrainBERT-EEG)
- Drug repurposing (PBPK modeling)
- Heliobiology (chronopharmacology)
- Multi-domain scientific computing

🔗 **Explore other modules:** [Darwin GitHub](https://github.com/Agourakis82/kec-biomaterials-scaffolds)

## License

MIT License - See [LICENSE](LICENSE) file for details.

## Contact

**Author:** Demetrios Chiuratto Agourakis  
**Institution:** Pontifical Catholic University of São Paulo (PUC-SP) & São Leopoldo Mandic Medical School  
**Email:** [GitHub Profile](https://github.com/Agourakis82)  
**ORCID:** [0000-0002-XXXX-XXXX]  
**Google Scholar:** [Demetrios Chiuratto Agourakis](https://scholar.google.com)

---

**Last Updated:** October 27, 2025  
**Version:** 1.0.0  
**Status:** Research Preview - Active Development

