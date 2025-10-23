#!/bin/bash
# ==============================================================================
# DARWIN K8s - NVIDIA Device Plugin Setup
# ==============================================================================
# Install NVIDIA device plugin for GPU support
# Author: Dr. Demetrios Chiuratto Agourakis
# ==============================================================================

set -e

GREEN='\033[0;32m'
RED='\033[0;31m'
NC='\033[0m'

echo "================================================================================"
echo "🎮 DARWIN K8s - NVIDIA GPU Plugin Setup"
echo "================================================================================"
echo

# Check for NVIDIA GPU
if ! command -v nvidia-smi &> /dev/null; then
    echo -e "${RED}❌ nvidia-smi not found. Install NVIDIA drivers first.${NC}"
    exit 1
fi

echo "✓ NVIDIA GPU detected:"
nvidia-smi --query-gpu=name,driver_version --format=csv,noheader
echo

# Install NVIDIA device plugin
kubectl create -f https://raw.githubusercontent.com/NVIDIA/k8s-device-plugin/v0.16.2/deployments/static/nvidia-device-plugin.yml

echo "⏳ Waiting for plugin..."
sleep 10

# Label GPU nodes
echo "🏷️  Labeling GPU nodes..."
for node in $(kubectl get nodes -o name); do
    if kubectl describe $node | grep -q "nvidia.com/gpu"; then
        kubectl label $node gpu=true --overwrite
        echo "  Labeled: $node"
    fi
done

echo
echo -e "${GREEN}✅ NVIDIA plugin installed!${NC}"
kubectl get nodes -L gpu



