# ML Models Storage Configuration - F: Drive

**All ML models, LLMs, and training artifacts are stored on F: drive for better organization and disk space management.**

## Directory Structure

```
F:/ml-models/
├── huggingface/              # HuggingFace models and artifacts
│   ├── models/              # Downloaded HF models (Llama, Mixtral, etc.)
│   ├── embeddings/          # Embedding models (SciBERT, BiomedBERT, Mental-BERT)
│   ├── fine-tuned/          # Fine-tuned models output (LoRA/QLoRA)
│   └── cache/               # HuggingFace cache (transformers, tokenizers)
│
├── ollama/                  # Ollama models
│   ├── blobs/              # Model blobs
│   └── manifests/          # Model manifests
│
├── vllm/                   # vLLM specific cache
│
└── comfyui/                # ComfyUI models (if needed)

F:/datasets/                 # Training datasets
F:/experiments/              # Experiment outputs and logs
```

## Environment Variables

### HuggingFace
```bash
export HF_HOME=/mnt/f/ml-models/huggingface/cache
export TRANSFORMERS_CACHE=/mnt/f/ml-models/huggingface/cache
export HF_DATASETS_CACHE=/mnt/f/datasets
```

### Ollama
```bash
export OLLAMA_MODELS=/mnt/f/ml-models/ollama
```

### vLLM
```bash
export VLLM_CACHE_DIR=/mnt/f/ml-models/vllm
```

## Current Storage Status

### HuggingFace Plugin
- ✅ **Configured** - All services point to F: drive
- 📁 Models: `/mnt/f/ml-models/huggingface/models`
- 📁 Embeddings: `/mnt/f/ml-models/huggingface/embeddings`
- 📁 Fine-tuned: `/mnt/f/ml-models/huggingface/fine-tuned`
- 📁 Cache: `/mnt/f/ml-models/huggingface/cache`

### Ollama Models
- 📦 **Current location**: `~/.ollama/models` (35GB)
- 🎯 **Target location**: `/mnt/f/ml-models/ollama`
- 🔄 **Migration script**: `scripts/move-ollama-to-f-drive.sh`

**To migrate Ollama models:**
```bash
cd /home/agourakis82/workspace/kec-biomaterials-scaffolds/darwin
./scripts/move-ollama-to-f-drive.sh
```

## Integration with DARWIN

### Plugin Configuration

All plugins automatically use F: drive storage through centralized config:

```python
# HuggingFace Plugin
from app.plugins.huggingface.config import (
    HF_MODELS_DIR,      # /mnt/f/ml-models/huggingface/models
    HF_CACHE_DIR,       # /mnt/f/ml-models/huggingface/cache
    get_storage_info    # Get F: drive usage stats
)
```

### Backend Services

When starting backend, storage info is logged:
```
💾 F: Drive - 450.2GB free of 1000.0GB (45.0% used)
📁 Models: /mnt/f/ml-models/huggingface/models
📁 Embeddings: /mnt/f/ml-models/huggingface/embeddings
📁 Fine-tuned: /mnt/f/ml-models/huggingface/fine-tuned
📁 Cache: /mnt/f/ml-models/huggingface/cache
```

## Model Downloads

### HuggingFace Models
All downloads via HuggingFace plugin go directly to F: drive:
```bash
curl -X POST http://localhost:8091/api/v1/plugins/huggingface/models/download \
  -H "Content-Type: application/json" \
  -d '{
    "model_id": "meta-llama/Llama-3-8B",
    "quantization": "4bit"
  }'
# Downloads to: /mnt/f/ml-models/huggingface/models/meta-llama/Llama-3-8B
```

### Ollama Models
After migration, all Ollama pulls go to F: drive:
```bash
OLLAMA_MODELS=/mnt/f/ml-models/ollama ollama pull llama3.1:8b
```

## Benefits

1. **Centralized Storage**: All ML models in one place
2. **Disk Space**: F: drive has more space than system drive
3. **Organization**: Clear separation by framework/tool
4. **Backup**: Easier to backup single directory
5. **Performance**: Can be on faster/separate disk

## Monitoring Storage

### Check F: Drive Usage
```bash
df -h /mnt/f
```

### Check HuggingFace Models Size
```bash
du -sh /mnt/f/ml-models/huggingface/*
```

### Check Ollama Models Size
```bash
du -sh /mnt/f/ml-models/ollama
```

### Get Storage Info via API
```bash
curl http://localhost:8091/api/v1/plugins/huggingface/models/health
# Returns storage stats in response
```

## Future Plugins

All future scientific domain plugins will use F: drive:

- **Psychiatry Plugin**: `/mnt/f/ml-models/psychiatry/`
- **Heliobiology Plugin**: `/mnt/f/ml-models/heliobiology/`
- **Biomaterials Plugin**: `/mnt/f/ml-models/biomaterials/`
- etc.

## Troubleshooting

### If F: drive not mounted
```bash
# Check mount
ls -la /mnt/f

# If not mounted, mount it (WSL)
sudo mkdir -p /mnt/f
sudo mount -t drvfs F: /mnt/f
```

### If Ollama can't find models after migration
```bash
# Verify symlink
ls -lah ~/.ollama/models

# Verify environment
echo $OLLAMA_MODELS

# Restart Ollama with explicit path
OLLAMA_MODELS=/mnt/f/ml-models/ollama ollama serve
```

### Clear HuggingFace cache
```bash
# Safe to delete, will re-download if needed
rm -rf /mnt/f/ml-models/huggingface/cache/*
```

## Backup Strategy

Recommended backup for ML models:
```bash
# Backup script
rsync -av --progress /mnt/f/ml-models/ /backup/ml-models/

# Or selective backup (just fine-tuned models)
rsync -av --progress /mnt/f/ml-models/huggingface/fine-tuned/ /backup/fine-tuned/
```

---

**Alexandre Gourakis - DARWIN Meta-Research Brain**
**Storage optimization for AI/ML workflows**
