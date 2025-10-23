# HuggingFace Plugin - Examples

This directory contains practical examples demonstrating all capabilities of the HuggingFace plugin.

## Examples Overview

| # | File | Description | Difficulty |
|---|------|-------------|------------|
| 1 | `01_model_search.py` | Search and discover models on HuggingFace Hub | Beginner |
| 2 | `02_text_generation.py` | Generate text with GPT models | Beginner |
| 3 | `03_classification.py` | Sentiment analysis and classification | Beginner |
| 4 | `04_embeddings.py` | Generate embeddings and compute similarity | Intermediate |
| 5 | `05_ensemble.py` | Multi-model debate and consensus | Advanced |
| 6 | `06_production_api.py` | Production API client usage | Intermediate |
| 7 | `07_ner.py` | Named Entity Recognition | Intermediate |
| 8 | `08_question_answering.py` | Extractive Q&A system | Intermediate |
| 9 | `09_fine_tuning.py` | Fine-tune models with LoRA | Advanced |
| 10 | `10_vllm_inference.py` | Fast inference with vLLM | Advanced |

## Quick Start

### Prerequisites

```bash
# Install required dependencies
pip install transformers torch httpx

# Optional dependencies
pip install sentence-transformers  # For embeddings
pip install vllm  # For fast inference (requires GPU)
pip install peft datasets  # For fine-tuning
```

### Running Examples

```bash
cd examples/huggingface

# Run any example
python 01_model_search.py
python 02_text_generation.py
python 04_embeddings.py
```

## Example Details

### 1. Model Search (`01_model_search.py`)

Learn how to:
- Search for models by query
- Filter by task, framework, and language
- Get detailed model information
- Explore popular and trending models
- Search by author

**No GPU required** ✅

### 2. Text Generation (`02_text_generation.py`)

Learn how to:
- Generate text with GPT models
- Control generation parameters (temperature, top_p, top_k)
- Use different generation strategies
- Generate multiple sequences
- Manage loaded models

**GPU recommended** ⚠️

### 3. Classification (`03_classification.py`)

Learn how to:
- Perform sentiment analysis
- Use zero-shot classification
- Work with multi-label classification
- Interpret confidence scores

**GPU optional** 

### 4. Embeddings (`04_embeddings.py`)

Learn how to:
- Generate semantic embeddings
- Compute text similarity
- Perform semantic search
- Cluster similar texts
- Compare different embedding models

**GPU recommended** ⚠️

### 5. Ensemble (`05_ensemble.py`)

Learn how to:
- Run multi-model debates
- Synthesize consensus from multiple models
- Detect disagreements
- Quantify uncertainty
- Use ensemble for higher confidence

**GPU required** 🔴

### 6. Production API (`06_production_api.py`)

Learn how to:
- Use HuggingFace plugin via REST API
- Handle errors gracefully
- Make async requests
- Production deployment patterns
- Monitor model status

**No GPU required** ✅

### 7. Named Entity Recognition (`07_ner.py`)

Learn how to:
- Extract persons, organizations, locations
- Process scientific text
- Batch NER processing
- Interpret confidence scores
- Group entities by type

**GPU optional**

### 8. Question Answering (`08_question_answering.py`)

Learn how to:
- Build extractive Q&A systems
- Answer questions from context
- Handle multiple questions
- Work with scientific text
- Detect when answer not in context

**GPU optional**

### 9. Fine-Tuning (`09_fine_tuning.py`)

Learn how to:
- Set up LoRA fine-tuning jobs
- Configure hyperparameters
- Monitor training progress
- Manage training jobs
- Use trained models

**GPU required** 🔴  
**VRAM required:** 12+ GB

### 10. vLLM Inference (`10_vllm_inference.py`)

Learn how to:
- Use vLLM for 2-10x faster inference
- Batch processing
- Chat completion
- Compare performance vs standard inference
- Optimize throughput

**GPU required** 🔴  
**VRAM required:** 8+ GB

## Tips and Best Practices

### Model Selection

- **Small models** (distilgpt2, distilbert): Fast, low memory, good for testing
- **Medium models** (gpt2, bert-base): Balanced performance and quality
- **Large models** (gpt2-large, bert-large): Better quality, slower, more memory
- **vLLM models**: Best for production high-throughput scenarios

### Memory Management

```python
# Check loaded models
loaded = await engine.get_loaded_models()

# Unload specific model
await engine.unload_model("gpt2")

# Clear all cache
await engine.clear_cache()
```

### Error Handling

```python
try:
    result = await engine.generate_text(request)
except HTTPException as e:
    print(f"API error: {e.detail}")
except Exception as e:
    print(f"Error: {e}")
```

### GPU vs CPU

```python
# Check device
engine = InferenceEngine()
print(f"Using device: {engine.device}")

# Force CPU (set environment variable)
import os
os.environ['CUDA_VISIBLE_DEVICES'] = ''
```

## Common Issues

### "Model not found"
Make sure model ID is correct. Search first:
```python
results = await service.search_models(ModelSearchRequest(query="your-model"))
```

### "CUDA out of memory"
```python
# Unload models or use smaller models
await engine.clear_cache()
# Use distilgpt2 instead of gpt2-large
```

### "Connection timeout"
```python
# Increase timeout for large models
service = ModelSearchService()
service.timeout = 60.0  # 60 seconds
```

## Next Steps

After running these examples:

1. Read the [API Reference](../../docs/plugins/huggingface/API_REFERENCE.md)
2. Check the [Performance Guide](../../docs/plugins/huggingface/PERFORMANCE.md)
3. Review [Deployment Guide](../../docs/plugins/huggingface/DEPLOYMENT.md)
4. Explore [Jupyter Notebooks](../../notebooks/huggingface/)

## Support

- Documentation: `docs/plugins/huggingface/`
- Tests: `tests/unit/plugins/huggingface/`
- Issues: https://github.com/agourakis82/kec-biomaterials-scaffolds/issues







