#!/bin/bash
# ==============================================================================
# DARWIN K8s - MetalLB LoadBalancer Setup
# ==============================================================================
# Install MetalLB for bare-metal LoadBalancer services
# Author: Dr. Demetrios Chiuratto Agourakis
# ==============================================================================

set -e

GREEN='\033[0;32m'
NC='\033[0m'

echo "================================================================================"
echo "⚖️  DARWIN K8s - MetalLB Setup"
echo "================================================================================"
echo

read -p "Enter MetalLB IP range (e.g., 192.168.1.240-192.168.1.250): " IP_RANGE

if [ -z "$IP_RANGE" ]; then
    echo "❌ IP range is required"
    exit 1
fi

# Install MetalLB
kubectl apply -f https://raw.githubusercontent.com/metallb/metallb/v0.14.8/config/manifests/metallb-native.yaml

echo "⏳ Waiting for MetalLB pods..."
kubectl wait --namespace metallb-system \
    --for=condition=ready pod \
    --selector=app=metallb \
    --timeout=90s

# Create IPAddressPool
cat <<EOF | kubectl apply -f -
apiVersion: metallb.io/v1beta1
kind:IPAddressPool
metadata:
  name: darwin-pool
  namespace: metallb-system
spec:
  addresses:
  - $IP_RANGE
---
apiVersion: metallb.io/v1beta1
kind: L2Advertisement
metadata:
  name: darwin-l2
  namespace: metallb-system
spec:
  ipAddressPools:
  - darwin-pool
EOF

echo
echo -e "${GREEN}✅ MetalLB installed!${NC}"
echo "IP Range: $IP_RANGE"



