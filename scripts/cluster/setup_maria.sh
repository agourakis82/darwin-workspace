#!/bin/bash
# Setup script for maria@192.168.3.50
# Run this ON the maria server

set -e

echo "==========================================="
echo "SETUP MARIA SERVER (CPU-only)"
echo "==========================================="

# Update system
echo -e "\n📦 Updating system..."
sudo apt update && sudo apt upgrade -y

# Install Python 3.10+
echo -e "\n🐍 Installing Python..."
sudo apt install -y python3 python3-pip python3-venv

# Create workspace
echo -e "\n📁 Creating workspace..."
mkdir -p ~/kec-cluster
cd ~/kec-cluster

# Create virtual environment
echo -e "\n🔧 Creating virtual environment..."
python3 -m venv venv
source venv/bin/activate

# Install dependencies
echo -e "\n📚 Installing dependencies..."
pip install --upgrade pip
pip install numpy pandas tqdm requests urllib3
pip install rdkit-pypi  # CPU-only RDKit
pip install transformers torch --extra-index-url https://download.pytorch.org/whl/cpu
pip install scikit-learn joblib

# Create directories
echo -e "\n📂 Creating directories..."
mkdir -p data/pubchem/downloads
mkdir -p data/pubchem/embeddings
mkdir -p logs

echo -e "\n✅ SETUP COMPLETE!"
echo "Workspace: ~/kec-cluster"
echo "Python venv: ~/kec-cluster/venv"
echo ""
echo "Next: Transfer scripts from main server"
echo "  rsync -avz agourakis82@<IP>:/home/agourakis82/workspace/kec-biomaterials-scaffolds/scripts/cluster/*.py ~/kec-cluster/"

