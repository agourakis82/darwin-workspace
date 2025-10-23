#!/bin/bash
# ==============================================================================
# DARWIN K8s - NFS Subdir External Provisioner
# ==============================================================================
# Install Helm chart for NFS dynamic provisioning
# Author: Dr. Demetrios Chiuratto Agourakis
# ==============================================================================

set -e

GREEN='\033[0;32m'
NC='\033[0m'

echo "================================================================================"
echo "🎯 DARWIN K8s - NFS Provisioner Setup"
echo "================================================================================"
echo

read -p "Enter NFS Server IP: " NFS_SERVER
read -p "Enter NFS Path [/mnt/darwin-data]: " NFS_PATH
NFS_PATH=${NFS_PATH:-/mnt/darwin-data}

# Install Helm if not present
if ! command -v helm &> /dev/null; then
    echo "📦 Installing Helm..."
    curl https://raw.githubusercontent.com/helm/helm/main/scripts/get-helm-3 | bash
fi

# Add repo
helm repo add nfs-subdir-external-provisioner https://kubernetes-sigs.github.io/nfs-subdir-external-provisioner/
helm repo update

# Install
helm install nfs-subdir-external-provisioner nfs-subdir-external-provisioner/nfs-subdir-external-provisioner \
    --namespace kube-system \
    --set nfs.server=$NFS_SERVER \
    --set nfs.path=$NFS_PATH \
    --set storageClass.defaultClass=true

echo
echo -e "${GREEN}✅ NFS Provisioner installed!${NC}"
kubectl get storageclass



