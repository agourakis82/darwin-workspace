#!/bin/bash
# Setup script for maria@192.168.3.50
# NO SUDO REQUIRED - uses Miniconda

set -e

echo "==========================================="
echo "SETUP MARIA SERVER (No Sudo, CPU-only)"
echo "==========================================="

# Create workspace
echo -e "\n📁 Creating workspace..."
mkdir -p ~/kec-cluster
cd ~/kec-cluster
mkdir -p data/pubchem/downloads
mkdir -p data/pubchem/embeddings
mkdir -p logs

# Check if conda exists
if [ ! -d "$HOME/miniconda3" ]; then
    echo -e "\n📦 Installing Miniconda..."
    wget -q https://repo.anaconda.com/miniconda/Miniconda3-latest-Linux-x86_64.sh -O ~/miniconda_installer.sh
    bash ~/miniconda_installer.sh -b -p $HOME/miniconda3
    rm ~/miniconda_installer.sh
    echo "✅ Miniconda installed"
else
    echo -e "\n✅ Miniconda already installed"
fi

# Initialize conda
source $HOME/miniconda3/bin/activate

# Create environment
echo -e "\n🔧 Creating conda environment..."
if conda env list | grep -q "kec-cluster"; then
    echo "Environment exists, activating..."
    conda activate kec-cluster
else
    conda create -y -n kec-cluster python=3.11
    conda activate kec-cluster
fi

# Install dependencies
echo -e "\n📚 Installing dependencies..."
pip install --upgrade pip

echo "Installing core packages..."
pip install numpy pandas tqdm requests urllib3

echo "Installing RDKit (CPU)..."
pip install rdkit

echo "Installing transformers + torch (CPU)..."
pip install transformers
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cpu

echo "Installing scikit-learn..."
pip install scikit-learn joblib

echo -e "\n✅ SETUP COMPLETE!"
echo "===================="
echo "Workspace: ~/kec-cluster"
echo "Conda env: kec-cluster"
echo ""
echo "To activate:"
echo "  source ~/miniconda3/bin/activate"
echo "  conda activate kec-cluster"
echo ""
echo "Next: Run download script"
echo "  cd ~/kec-cluster"
echo "  python download_pubchem_cpu.py"

