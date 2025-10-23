# HuggingFace Plugin Documentation

## Overview

The HuggingFace plugin provides comprehensive integration with HuggingFace Hub, enabling access to 180,000+ pre-trained models for various NLP and ML tasks.

**Version:** 1.0.0  
**Status:** ✅ Production Ready  
**Test Coverage:** >80% (189 tests)

## Features

### Core Capabilities

- **Model Discovery** - Search and explore 180k+ models on HuggingFace Hub
- **Text Generation** - GPT-2, GPT-Neo, DialoGPT, and custom models
- **Text Classification** - Sentiment analysis, zero-shot classification
- **Named Entity Recognition** - Extract persons, organizations, locations
- **Question Answering** - SQuAD-trained models for Q&A tasks
- **Embeddings** - Generate semantic embeddings with sentence-transformers
- **Ensemble Inference** - Multi-model consensus and debate system
- **Fast Inference** - vLLM integration for high-throughput generation
- **Fine-Tuning** - LoRA/QLoRA adapter training
- **Model Management** - Download, cache, and manage local models

### Services

1. **ModelSearchService** - HuggingFace Hub API integration
2. **InferenceEngine** - Core inference with model loading/caching
3. **EmbeddingsManager** - Semantic embeddings with sentence-transformers
4. **EnsembleEngine** - Multi-model debate and consensus
5. **VLLMEngine** - Fast inference with vLLM (GPU-accelerated)
6. **FineTuner** - LoRA fine-tuning for custom domains
7. **UncertaintyQuantifier** - Uncertainty and confidence metrics
8. **ModelHub** - Model download and local cache management

## Quick Start

### Basic Usage

```python
import asyncio
from darwin.backend.kec_unified_api.app.plugins.huggingface.services.inference_engine import InferenceEngine
from darwin.backend.kec_unified_api.app.plugins.huggingface.models.huggingface_models import TextGenerationRequest

async def generate_text():
    engine = InferenceEngine()
    
    request = TextGenerationRequest(
        model_id="gpt2",
        prompt="Once upon a time",
        max_length=100,
        temperature=0.7
    )
    
    result = await engine.generate_text(request)
    print(result.generated_text)

asyncio.run(generate_text())
```

### REST API Usage

```bash
# Search for models
curl -X POST "http://localhost:8091/api/v1/plugins/huggingface/models/search?query=gpt2&limit=5"

# Generate text
curl -X POST "http://localhost:8091/api/v1/plugins/huggingface/inference/text-generation" \
  -d "model_id=gpt2&prompt=Hello world&max_length=50"

# Classify text
curl -X POST "http://localhost:8091/api/v1/plugins/huggingface/inference/text-classification" \
  -d "model_id=distilbert-base-uncased-finetuned-sst-2-english&text=Great movie!"
```

## Architecture

```
HuggingFace Plugin
├── Services
│   ├── ModelSearchService      # HuggingFace Hub API
│   ├── InferenceEngine         # Core inference
│   ├── EmbeddingsManager       # Semantic embeddings
│   ├── EnsembleEngine          # Multi-model consensus
│   ├── VLLMEngine              # Fast inference
│   ├── FineTuner               # Model training
│   ├── UncertaintyQuantifier   # Confidence metrics
│   └── ModelHub                # Model management
├── Routers
│   ├── models.py               # Model search endpoints
│   ├── inference.py            # Inference endpoints
│   ├── embeddings.py           # Embedding endpoints
│   ├── ensemble.py             # Ensemble endpoints
│   └── training.py             # Fine-tuning endpoints
└── Models
    └── huggingface_models.py   # Pydantic models
```

## API Endpoints

### Model Search (8 endpoints)

- `POST /models/search` - Search models with filters
- `GET /models/info/{model_id}` - Get model details
- `GET /models/popular` - Popular models by category
- `GET /models/trending` - Trending models
- `GET /models/by-task/{task}` - Filter by task
- `GET /models/by-author/{author}` - Filter by author
- `GET /models/tasks` - List all tasks
- `GET /models/frameworks` - List frameworks

### Inference (11 endpoints)

- `POST /inference/text-generation` - Generate text
- `POST /inference/text-classification` - Classify text
- `POST /inference/named-entity-recognition` - Extract entities
- `POST /inference/question-answering` - Answer questions
- `POST /inference/embeddings` - Generate embeddings
- `POST /inference/inference` - Generic inference
- `POST /inference/compare-models` - Compare models
- `GET /inference/loaded-models` - List loaded models
- `GET /inference/model-status/{model_id}` - Model status
- `POST /inference/unload-model/{model_id}` - Unload model
- `POST /inference/clear-cache` - Clear all cache

## Configuration

### Environment Variables

```bash
# Model storage
HUGGINGFACE_MODELS_DIR=/mnt/f/ml-models/huggingface/models
HUGGINGFACE_CACHE_DIR=/mnt/f/ml-models/huggingface/cache

# GPU settings
CUDA_VISIBLE_DEVICES=0  # GPU to use
HF_HOME=/mnt/f/ml-models/huggingface

# API settings
HUGGINGFACE_API_TOKEN=your_token_here  # Optional, for private models
```

### Dependencies

```bash
pip install transformers torch httpx sentence-transformers
pip install vllm  # Optional, for fast inference
pip install peft datasets  # Optional, for fine-tuning
```

## Performance

### Benchmarks (RTX 3060 12GB)

| Task | Model | Latency | Throughput |
|------|-------|---------|------------|
| Text Generation | gpt2 | ~150ms | 6 req/s |
| Classification | distilbert | ~50ms | 20 req/s |
| NER | bert-base-NER | ~80ms | 12 req/s |
| Embeddings | all-MiniLM-L6-v2 | ~30ms | 33 req/s |
| vLLM Generation | Llama-2-7b | ~80ms | 12 req/s |

### Memory Requirements

| Service | CPU | GPU | VRAM |
|---------|-----|-----|------|
| Model Search | Low | No | 0 GB |
| Text Generation (GPT-2) | Medium | Optional | 2 GB |
| Embeddings | Low | Optional | 1 GB |
| vLLM (7B model) | Low | Required | 8 GB |
| Fine-Tuning | High | Required | 12+ GB |

## Examples

See `examples/huggingface/` for complete examples:

1. **01_model_search.py** - Model discovery and search
2. **02_text_generation.py** - Text generation examples
3. **03_classification.py** - Sentiment analysis
4. **04_embeddings.py** - Embedding generation
5. **05_ensemble.py** - Multi-model consensus
6. **06_production_api.py** - Production API client

## Testing

### Run Tests

```bash
# Run all HuggingFace tests
pytest tests/unit/plugins/huggingface/ -v

# Run with coverage
pytest tests/unit/plugins/huggingface/ --cov=darwin.backend.kec_unified_api.app.plugins.huggingface

# Run integration tests
pytest tests/integration/huggingface/ -v -m integration
```

### Test Coverage

- **Unit Tests:** 175 tests
- **Integration Tests:** 14 tests
- **Total:** 189 tests
- **Coverage:** >80%

## Production Deployment

### Docker

```dockerfile
# GPU-enabled container
FROM nvidia/cuda:11.8.0-runtime-ubuntu22.04
RUN pip install transformers torch vllm sentence-transformers
COPY . /app
CMD ["python", "-m", "darwin.backend.kec_unified_api.app.main"]
```

### Kubernetes

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: darwin-huggingface
spec:
  replicas: 2
  template:
    spec:
      containers:
      - name: huggingface
        image: darwin:latest
        resources:
          limits:
            nvidia.com/gpu: 1
            memory: 16Gi
```

See `docs/plugins/huggingface/DEPLOYMENT.md` for complete guide.

## Troubleshooting

### Common Issues

**Issue:** "Model not found"
```python
# Solution: Check model ID is correct
model_info = await search_service.get_model_info("gpt2")
```

**Issue:** "CUDA out of memory"
```python
# Solution: Unload unused models
await engine.unload_model("large-model")
await engine.clear_cache()
```

**Issue:** "Slow inference"
```python
# Solution: Use vLLM for faster inference
from vllm_engine import VLLMEngine
engine = VLLMEngine()
```

## Links

- [HuggingFace Hub](https://huggingface.co/models)
- [Transformers Documentation](https://huggingface.co/docs/transformers)
- [vLLM Documentation](https://docs.vllm.ai/)
- [API Reference](./API_REFERENCE.md)
- [Examples](./EXAMPLES.md)

## Support

For issues or questions:
- GitHub Issues: https://github.com/agourakis82/kec-biomaterials-scaffolds/issues
- Documentation: `docs/plugins/huggingface/`
- Examples: `examples/huggingface/`







