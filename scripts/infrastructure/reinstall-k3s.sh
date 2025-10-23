#!/bin/bash
# Reinstall K3s with proper CNI

echo "🔧 Reinstalando K3s com CNI correto..."
echo ""

# Install K3s
curl -sfL https://get.k3s.io | sh -s - \
  --write-kubeconfig-mode 644 \
  --flannel-backend=vxlan \
  --disable traefik

# Wait for service
sleep 15

# Configure kubectl
mkdir -p ~/.kube
sudo cp /etc/rancher/k3s/k3s.yaml ~/.kube/config
sudo chown $USER:$USER ~/.kube/config

# Wait for node
sleep 10

# Verify
echo ""
echo "✅ Verificando node..."
kubectl get nodes

echo ""
echo "✅ Verificando pods do sistema..."
kubectl get pods -n kube-system

echo ""
echo "Se node está Ready, execute:"
echo "  ./deploy.sh"

