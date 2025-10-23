# HuggingFace Plugin - API Reference

Complete API documentation for all endpoints.

## Base URL

```
http://localhost:8091/api/v1/plugins/huggingface
```

## Authentication

All endpoints require Bearer token authentication:

```bash
curl -H "Authorization: Bearer YOUR_TOKEN" \
  http://localhost:8091/api/v1/plugins/huggingface/health
```

## Endpoints

### Health Check

#### `GET /health`

Check plugin status and capabilities.

**Response:**
```json
{
  "status": "healthy",
  "plugin": "HuggingFace",
  "version": "1.0.0",
  "services": {
    "model_search": "operational",
    "inference_engine": "operational",
    "memory_management": "operational"
  }
}
```

---

## Model Search Endpoints

### Search Models

#### `POST /models/search`

Search for models on HuggingFace Hub.

**Parameters:**
- `query` (string, required): Search query
- `task` (ModelTask, optional): Filter by task
- `framework` (ModelFramework, optional): Filter by framework
- `language` (string, optional): Filter by language
- `limit` (integer, 1-100, default=10): Maximum results
- `sort` (string, default="downloads"): Sort by downloads/likes/created_at/updated_at

**Example:**
```bash
curl -X POST "http://localhost:8091/api/v1/plugins/huggingface/models/search?query=gpt&limit=5"
```

**Response:**
```json
{
  "models": [
    {
      "model_id": "gpt2",
      "name": "GPT-2",
      "author": "openai",
      "downloads": 1000000,
      "likes": 500,
      "task": "text-generation",
      "tags": ["pytorch", "text-generation"]
    }
  ],
  "total_count": 1,
  "query": "gpt",
  "filters_applied": {}
}
```

### Get Model Info

#### `GET /models/info/{model_id}`

Get detailed information about a specific model.

**Parameters:**
- `model_id` (string, required): Model identifier (e.g., "gpt2")

**Example:**
```bash
curl "http://localhost:8091/api/v1/plugins/huggingface/models/info/gpt2"
```

**Response:**
```json
{
  "model": {
    "model_id": "gpt2",
    "name": "GPT-2",
    "description": "OpenAI's GPT-2 model",
    "downloads": 1000000,
    "likes": 500,
    "task": "text-generation"
  },
  "available_tasks": ["text-generation"],
  "model_files": [...],
  "config": {...},
  "tokenizer_config": {...}
}
```

### Get Popular Models

#### `GET /models/popular`

Get popular models by category.

**Parameters:**
- `category` (string, default="text_generation"): Model category

**Example:**
```bash
curl "http://localhost:8091/api/v1/plugins/huggingface/models/popular?category=text_generation"
```

### Get Trending Models

#### `GET /models/trending`

Get currently trending models (most downloads).

**Parameters:**
- `limit` (integer, default=10): Maximum results

**Example:**
```bash
curl "http://localhost:8091/api/v1/plugins/huggingface/models/trending?limit=10"
```

---

## Inference Endpoints

### Text Generation

#### `POST /inference/text-generation`

Generate text using a language model.

**Parameters:**
- `model_id` (string, required): Model identifier
- `prompt` (string, required): Input prompt
- `max_length` (integer, 1-2048, default=100): Maximum output length
- `temperature` (float, 0.0-2.0, default=1.0): Sampling temperature
- `top_p` (float, 0.0-1.0, default=0.9): Nucleus sampling parameter
- `top_k` (integer, 1-100, default=50): Top-k sampling parameter
- `do_sample` (boolean, default=true): Whether to use sampling
- `num_return_sequences` (integer, 1-5, default=1): Number of sequences

**Example:**
```bash
curl -X POST "http://localhost:8091/api/v1/plugins/huggingface/inference/text-generation" \
  -d "model_id=gpt2&prompt=Once upon a time&max_length=100&temperature=0.7"
```

**Response:**
```json
{
  "model_id": "gpt2",
  "generated_text": "there was a kingdom far away...",
  "prompt": "Once upon a time",
  "parameters": {
    "max_length": 100,
    "temperature": 0.7
  },
  "inference_time": 0.15
}
```

### Text Classification

#### `POST /inference/text-classification`

Classify text or perform sentiment analysis.

**Parameters:**
- `model_id` (string, required): Model identifier
- `text` (string, required): Text to classify
- `labels` (array of strings, optional): Custom labels for zero-shot

**Example:**
```bash
curl -X POST "http://localhost:8091/api/v1/plugins/huggingface/inference/text-classification" \
  -d "model_id=distilbert-base-uncased-finetuned-sst-2-english&text=This is great!"
```

**Response:**
```json
{
  "model_id": "distilbert-base-uncased-finetuned-sst-2-english",
  "text": "This is great!",
  "labels": ["POSITIVE", "NEGATIVE"],
  "scores": [0.95, 0.05],
  "predicted_label": "POSITIVE",
  "confidence": 0.95,
  "inference_time": 0.05
}
```

### Named Entity Recognition

#### `POST /inference/named-entity-recognition`

Extract named entities from text.

**Parameters:**
- `model_id` (string, required): Model identifier
- `text` (string, required): Text for NER

**Example:**
```bash
curl -X POST "http://localhost:8091/api/v1/plugins/huggingface/inference/named-entity-recognition" \
  -d "model_id=dslim/bert-base-NER&text=Apple Inc. is in California"
```

**Response:**
```json
{
  "model_id": "dslim/bert-base-NER",
  "text": "Apple Inc. is in California",
  "entities": [
    {
      "text": "Apple Inc.",
      "label": "ORG",
      "score": 0.99,
      "start": 0,
      "end": 10
    },
    {
      "text": "California",
      "label": "LOC",
      "score": 0.98,
      "start": 17,
      "end": 27
    }
  ],
  "inference_time": 0.08
}
```

### Question Answering

#### `POST /inference/question-answering`

Answer questions based on context.

**Parameters:**
- `model_id` (string, required): Model identifier
- `question` (string, required): Question to answer
- `context` (string, required): Context for answering

**Example:**
```bash
curl -X POST "http://localhost:8091/api/v1/plugins/huggingface/inference/question-answering" \
  -d "model_id=distilbert-base-cased-distilled-squad&question=What is the capital?&context=Paris is the capital of France"
```

**Response:**
```json
{
  "model_id": "distilbert-base-cased-distilled-squad",
  "question": "What is the capital?",
  "context": "Paris is the capital of France",
  "answer": "Paris",
  "confidence": 0.95,
  "start_position": 0,
  "end_position": 5,
  "inference_time": 0.06
}
```

### Generate Embeddings

#### `POST /inference/embeddings`

Generate semantic embeddings for texts.

**Request Body:**
```json
{
  "model_id": "sentence-transformers/all-MiniLM-L6-v2",
  "texts": ["First text", "Second text"],
  "normalize": true
}
```

**Response:**
```json
{
  "model_id": "sentence-transformers/all-MiniLM-L6-v2",
  "embeddings": [[0.1, 0.2, ...], [0.3, 0.4, ...]],
  "dimension": 384,
  "normalize": true,
  "inference_time": 0.03
}
```

---

## Model Management Endpoints

### Get Loaded Models

#### `GET /inference/loaded-models`

Get list of currently loaded models in memory.

**Response:**
```json
{
  "loaded_models": [
    "gpt2_text-generation",
    "distilbert_text-classification"
  ],
  "total_count": 2
}
```

### Get Model Status

#### `GET /inference/model-status/{model_id}`

Get status of a specific model.

**Response:**
```json
{
  "model_id": "gpt2",
  "loaded": true,
  "loaded_tasks": ["text-generation"],
  "device": "cuda",
  "gpu_memory": {
    "allocated": 500000000,
    "reserved": 1000000000
  }
}
```

### Unload Model

#### `POST /inference/unload-model/{model_id}`

Unload a model from memory.

**Response:**
```json
{
  "success": true,
  "model_id": "gpt2",
  "message": "Model unloaded successfully"
}
```

### Clear Cache

#### `POST /inference/clear-cache`

Clear all loaded models from memory.

**Response:**
```json
{
  "success": true,
  "message": "Cache cleared successfully"
}
```

---

## Data Models

### ModelTask Enum

```python
class ModelTask(str, Enum):
    TEXT_GENERATION = "text-generation"
    TEXT_CLASSIFICATION = "text-classification"
    NAMED_ENTITY_RECOGNITION = "token-classification"
    QUESTION_ANSWERING = "question-answering"
    SUMMARIZATION = "summarization"
    TRANSLATION = "translation"
    FILL_MASK = "fill-mask"
    SENTIMENT_ANALYSIS = "sentiment-analysis"
    ZERO_SHOT_CLASSIFICATION = "zero-shot-classification"
    FEATURE_EXTRACTION = "feature-extraction"
    IMAGE_CLASSIFICATION = "image-classification"
    OBJECT_DETECTION = "object-detection"
    IMAGE_SEGMENTATION = "image-segmentation"
```

### ModelFramework Enum

```python
class ModelFramework(str, Enum):
    PYTORCH = "pytorch"
    TENSORFLOW = "tensorflow"
    FLAX = "flax"
    ONNX = "onnx"
    SAFETENSORS = "safetensors"
```

## Error Responses

All endpoints return standard error responses:

```json
{
  "detail": "Error message describing what went wrong"
}
```

**Status Codes:**
- `200` - Success
- `404` - Model not found
- `422` - Validation error
- `500` - Server error

## Rate Limiting

No rate limiting currently implemented. Recommended:
- 100 requests/minute for search endpoints
- 20 requests/minute for inference endpoints
- 5 requests/minute for fine-tuning endpoints

## Best Practices

1. **Cache models** - Reuse model_id to benefit from caching
2. **Unload unused models** - Free memory with `/unload-model`
3. **Batch requests** - Process multiple texts together when possible
4. **Monitor memory** - Check `/model-status` for GPU usage
5. **Handle errors** - Implement retry logic for 500 errors

## Examples

See `examples/huggingface/` for complete usage examples.

## Support

- Documentation: `docs/plugins/huggingface/`
- Tests: `tests/unit/plugins/huggingface/`
- Issues: https://github.com/agourakis82/kec-biomaterials-scaffolds/issues







