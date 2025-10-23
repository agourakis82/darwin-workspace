#!/bin/bash
# Fix K3s CNI Issue

echo "🔧 Corrigindo K3s CNI..."
echo ""

# Uninstall K3s
echo "1. Desinstalando K3s anterior..."
echo "Urso1982" | sudo -S /usr/local/bin/k3s-uninstall.sh 2>&1 | tail -5

sleep 5

# Clean up
echo ""
echo "2. Limpando configurações antigas..."
echo "Urso1982" | sudo -S rm -rf /etc/rancher/k3s
echo "Urso1982" | sudo -S rm -rf /var/lib/rancher/k3s
echo "Urso1982" | sudo -S rm -rf ~/.kube

sleep 2

# Reinstall K3s with proper CNI
echo ""
echo "3. Reinstalando K3s com Flannel CNI..."
curl -sfL https://get.k3s.io | echo "Urso1982" | sudo -S sh -s - \
  --write-kubeconfig-mode 644 \
  --flannel-backend=vxlan \
  --disable traefik \
  2>&1 | tail -10

sleep 10

# Configure kubectl
echo ""
echo "4. Configurando kubectl..."
mkdir -p ~/.kube
echo "Urso1982" | sudo -S cp /etc/rancher/k3s/k3s.yaml ~/.kube/config
echo "Urso1982" | sudo -S chown $USER:$USER ~/.kube/config

sleep 5

# Verify
echo ""
echo "5. Verificando node..."
kubectl get nodes

echo ""
echo "6. Verificando pods do sistema..."
kubectl get pods -n kube-system

echo ""
echo "✅ Se node está Ready, K3s foi corrigido!"
echo ""
echo "Próximo passo: ./deploy.sh"

