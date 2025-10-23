# HuggingFace Plugin - Jupyter Notebooks

Interactive tutorials and analysis notebooks for the HuggingFace plugin.

## Notebooks

### 1. HuggingFace_Tutorial.ipynb
Complete tutorial covering all plugin features:
- Model search and discovery
- Text generation with GPT models
- Classification and sentiment analysis
- Named Entity Recognition
- Question Answering
- Embedding generation
- Ensemble inference

**Difficulty:** Beginner to Intermediate  
**Duration:** 30-45 minutes

### 2. Model_Comparison.ipynb (Planned)
Compare different models for the same task:
- Performance benchmarking
- Quality comparison
- Memory usage analysis
- Speed vs accuracy tradeoffs

### 3. Embedding_Analysis.ipynb (Planned)
Deep dive into embeddings:
- Different embedding models
- Semantic similarity
- Clustering and visualization
- Use cases and applications

### 4. Performance_Analysis.ipynb (Planned)
Performance profiling and optimization:
- Latency measurements
- Throughput analysis
- GPU utilization
- Optimization strategies

## Running the Notebooks

### Prerequisites

```bash
pip install jupyter ipykernel
pip install transformers torch sentence-transformers
```

### Start Jupyter

```bash
cd notebooks/huggingface
jupyter notebook
```

### Running in JupyterLab

```bash
jupyter lab
```

## Notes

- Some cells may take time to execute (model downloading)
- GPU recommended for faster inference
- First run will download models (~500MB-2GB depending on model)

