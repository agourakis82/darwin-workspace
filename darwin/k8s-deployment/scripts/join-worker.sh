#!/bin/bash
# ==============================================================================
# DARWIN K8s - Join Worker Node Script
# ==============================================================================
# Interactive script to join worker node to k3s cluster
# Author: Dr. Demetrios Chiuratto Agourakis
# ==============================================================================

set -e

GREEN='\033[0;32m'
RED='\033[0;31m'
NC='\033[0m'

echo "================================================================================"
echo "🔗 DARWIN K8s - Join Worker Node"
echo "================================================================================"
echo

if [ "$EUID" -ne 0 ]; then 
    echo -e "${RED}❌ Please run as root (sudo)${NC}"
    exit 1
fi

read -p "Enter Master IP: " MASTER_IP
read -p "Enter Node Token (from master): " NODE_TOKEN

if [ -z "$MASTER_IP" ] || [ -z "$NODE_TOKEN" ]; then
    echo -e "${RED}❌ Master IP and Token are required${NC}"
    exit 1
fi

echo "📦 Installing k3s agent..."
curl -sfL https://get.k3s.io | K3S_URL=https://$MASTER_IP:6443 K3S_TOKEN=$NODE_TOKEN sh -

echo
echo -e "${GREEN}✅ Worker joined successfully!${NC}"
echo "Run 'kubectl get nodes' on master to verify."



