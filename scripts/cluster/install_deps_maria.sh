#!/bin/bash
# Install dependencies on Maria server
set -e

echo "=========================================="
echo "INSTALLING DEPENDENCIES - MARIA SERVER"
echo "=========================================="

# Initialize conda
source ~/miniconda3/bin/activate

# Accept terms (if needed)
echo "📋 Accepting Conda ToS..."
conda tos accept --all 2>/dev/null || true

# Create environment
echo "🔧 Creating environment..."
if conda env list | grep -q "^kec "; then
    echo "Environment 'kec' already exists"
    conda activate kec
else
    echo "Creating new environment 'kec'..."
    conda create -y -n kec python=3.11
    conda activate kec
fi

# Install packages
echo "📦 Installing packages..."
pip install --upgrade pip --quiet

echo "  - Installing core: numpy, pandas, tqdm..."
pip install numpy pandas tqdm requests urllib3 --quiet

echo "  - Installing RDKit..."
pip install rdkit --quiet

echo "  - Installing transformers..."
pip install transformers --quiet

echo "  - Installing PyTorch (CPU)..."
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cpu --quiet

echo "  - Installing sklearn..."
pip install scikit-learn joblib --quiet

echo ""
echo "✅ INSTALLATION COMPLETE!"
echo "=========================================="
echo "Environment: kec"
echo "Workspace: /mnt/darwin/kec-cluster"
echo ""
echo "To activate:"
echo "  source ~/miniconda3/bin/activate"
echo "  conda activate kec"

