#!/bin/bash
# ==============================================================================
# DARWIN K8s - K3s Master Setup Script
# ==============================================================================
# Interactive script to setup k3s master node
# Author: Dr. Demetrios Chiuratto Agourakis
# ==============================================================================

set -e

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo "================================================================================"
echo "🚀 DARWIN K8s - K3s Master Setup"
echo "================================================================================"
echo

# Check if running as root
if [ "$EUID" -ne 0 ]; then 
    echo -e "${RED}❌ Please run as root (sudo)${NC}"
    exit 1
fi

# Detect OS
if [ -f /etc/os-release ]; then
    . /etc/os-release
    OS=$ID
    VERSION=$VERSION_ID
else
    echo -e "${RED}❌ Cannot detect OS${NC}"
    exit 1
fi

echo -e "${GREEN}✓${NC} Detected OS: $OS $VERSION"
echo

# Get Master IP
echo "📡 Network Configuration"
echo "Available network interfaces:"
ip -4 addr show | grep -E "^\S|inet " | sed 's/^/  /'
echo
read -p "Enter Master IP address (e.g., 192.168.1.100): " MASTER_IP
if [ -z "$MASTER_IP" ]; then
    echo -e "${RED}❌ Master IP is required${NC}"
    exit 1
fi
echo -e "${GREEN}✓${NC} Master IP: $MASTER_IP"
echo

# Choose Flannel backend
echo "🌐 Flannel Backend Configuration"
echo "  1) host-gw (faster, requires L2 connectivity)"
echo "  2) vxlan (slower, works across L3)"
read -p "Choose backend [1/2] (default: 1): " FLANNEL_CHOICE
case $FLANNEL_CHOICE in
    2)
        FLANNEL_BACKEND="vxlan"
        ;;
    *)
        FLANNEL_BACKEND="host-gw"
        ;;
esac
echo -e "${GREEN}✓${NC} Flannel backend: $FLANNEL_BACKEND"
echo

# Install dependencies
echo "📦 Installing dependencies..."
if [ "$OS" = "ubuntu" ] || [ "$OS" = "debian" ]; then
    apt-get update -qq
    apt-get install -y -qq curl wget
elif [ "$OS" = "rhel" ] || [ "$OS" = "centos" ] || [ "$OS" = "fedora" ]; then
    yum install -y -q curl wget
fi
echo -e "${GREEN}✓${NC} Dependencies installed"
echo

# Disable firewall (or configure ports)
echo "🔥 Firewall Configuration"
read -p "Disable firewall? (recommended for testing) [y/N]: " DISABLE_FW
if [ "$DISABLE_FW" = "y" ] || [ "$DISABLE_FW" = "Y" ]; then
    if command -v ufw &> /dev/null; then
        ufw disable
    elif command -v firewalld &> /dev/null; then
        systemctl stop firewalld
        systemctl disable firewalld
    fi
    echo -e "${GREEN}✓${NC} Firewall disabled"
else
    echo -e "${YELLOW}⚠${NC}  Ensure ports 6443, 8472, 10250, 2379-2380 are open"
fi
echo

# Install k3s
echo "🎯 Installing k3s master..."
curl -sfL https://get.k3s.io | \
    INSTALL_K3S_EXEC="server \
    --node-ip=$MASTER_IP \
    --flannel-backend=$FLANNEL_BACKEND \
    --disable=traefik \
    --write-kubeconfig-mode=644" \
    sh -

# Wait for k3s to be ready
echo "⏳ Waiting for k3s to be ready..."
sleep 10
until kubectl get nodes &> /dev/null; do
    echo "  Waiting..."
    sleep 5
done
echo -e "${GREEN}✓${NC} k3s master is ready"
echo

# Get node token
NODE_TOKEN=$(cat /var/lib/rancher/k3s/server/node-token)

# Configure kubeconfig for regular user
if [ ! -z "$SUDO_USER" ]; then
    USER_HOME=$(eval echo ~$SUDO_USER)
    mkdir -p $USER_HOME/.kube
    cp /etc/rancher/k3s/k3s.yaml $USER_HOME/.kube/config
    chown -R $SUDO_USER:$SUDO_USER $USER_HOME/.kube
    echo -e "${GREEN}✓${NC} Kubeconfig copied to $USER_HOME/.kube/config"
fi

# Display cluster info
echo
echo "================================================================================"
echo "✅ K3s Master Setup Complete!"
echo "================================================================================"
echo
kubectl get nodes
echo
echo "📋 Join Command for Worker Nodes:"
echo "================================================================================"
echo -e "${GREEN}curl -sfL https://get.k3s.io | K3S_URL=https://$MASTER_IP:6443 K3S_TOKEN=$NODE_TOKEN sh -${NC}"
echo "================================================================================"
echo
echo "💾 Token saved to: /var/lib/rancher/k3s/server/node-token"
echo "🎯 Next steps:"
echo "  1. Run join command on worker nodes"
echo "  2. Install NFS: ./install-nfs-server.sh"
echo "  3. Install MetalLB: ./install-metallb.sh"
echo "  4. Install NVIDIA plugin: ./install-nvidia-plugin.sh"
echo



