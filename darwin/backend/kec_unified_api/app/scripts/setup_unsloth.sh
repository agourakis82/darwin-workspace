#!/bin/bash
# DARWIN Unsloth Setup - LoRA Fine-Tuning Environment

set -e

echo "🔥 DARWIN Unsloth Fine-Tuning Setup"
echo "===================================="

# Check if running in venv
if [ -z "$VIRTUAL_ENV" ]; then
    echo "⚠️  Warning: Not in virtual environment"
    echo "Creating venv..."
    python3 -m venv /opt/darwin/backend/venv
    source /opt/darwin/backend/venv/bin/activate
fi

echo "📦 Installing Unsloth and dependencies..."

# Install Unsloth (optimized for CUDA 12.8)
pip install "unsloth[cu121] @ git+https://github.com/unslothai/unsloth.git" --quiet

# Install additional dependencies
pip install --upgrade --quiet \
    transformers \
    datasets \
    peft \
    accelerate \
    bitsandbytes \
    trl \
    sentencepiece \
    protobuf

echo "✅ Unsloth installed successfully!"

# Verify installation
python3 -c "
import torch
from unsloth import FastLanguageModel
print(f'✅ PyTorch: {torch.__version__}')
print(f'✅ CUDA: {torch.cuda.is_available()}')
print(f'✅ GPU: {torch.cuda.get_device_name(0) if torch.cuda.is_available() else \"N/A\"}')
print(f'✅ Unsloth: Ready')
"

echo ""
echo "🎉 Setup complete! Ready for LoRA fine-tuning."
echo ""
echo "Next steps:"
echo "  1. Prepare training datasets"
echo "  2. Run: python scripts/lora_finetune_biomaterials.py"
echo "  3. Export to GGUF for Ollama"
