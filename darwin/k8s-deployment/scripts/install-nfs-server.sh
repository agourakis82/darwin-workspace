#!/bin/bash
# ==============================================================================
# DARWIN K8s - NFS Server Setup Script
# ==============================================================================
# Setup NFS server for shared storage
# Author: Dr. Demetrios Chiuratto Agourakis
# ==============================================================================

set -e

GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

echo "================================================================================"
echo "📂 DARWIN K8s - NFS Server Setup"
echo "================================================================================"
echo

if [ "$EUID" -ne 0 ]; then 
    echo "❌ Please run as root (sudo)"
    exit 1
fi

# Get NFS export path
read -p "Enter NFS export path [/mnt/darwin-data]: " NFS_PATH
NFS_PATH=${NFS_PATH:-/mnt/darwin-data}

echo "📁 Creating directories..."
mkdir -p $NFS_PATH/{datasets,ml-models,qdrant,postgres,cache}
chmod 777 $NFS_PATH/*

echo "📦 Installing NFS server..."
if command -v apt-get &> /dev/null; then
    apt-get update -qq
    apt-get install -y -qq nfs-kernel-server
elif command -v yum &> /dev/null; then
    yum install -y -q nfs-utils
fi

echo "⚙️  Configuring exports..."
NFS_SERVER_IP=$(hostname -I | awk '{print $1}')

# Add to /etc/exports
if ! grep -q "$NFS_PATH" /etc/exports; then
    echo "$NFS_PATH *(rw,sync,no_subtree_check,no_root_squash)" >> /etc/exports
fi

exportfs -ra
systemctl enable --now nfs-server

echo
echo -e "${GREEN}✅ NFS Server Setup Complete!${NC}"
echo "================================================================================"
echo "NFS Server IP: $NFS_SERVER_IP"
echo "Export Path: $NFS_PATH"
echo "================================================================================"
echo -e "${YELLOW}Next: ./install-nfs-subdir-provisioner.sh${NC}"



