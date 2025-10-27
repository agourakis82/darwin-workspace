#!/bin/bash
# Darwin K8s Redeploy - K3s Setup Script
# 
# Este script configura K3s para Darwin Core 2025
# - Instala K3s sem Traefik
# - Configura kubectl
# - Cria namespaces

set -e

echo "🚀 Darwin K8s Setup - Instalando K3s..."

# Cores para output
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Verificar se K3s já está instalado
if command -v k3s &> /dev/null; then
    echo -e "${GREEN}✓${NC} K3s já instalado: $(k3s --version | head -1)"
    
    # Verificar se está rodando
    if ! systemctl is-active --quiet k3s; then
        echo -e "${YELLOW}⚠${NC} K3s não está rodando. Iniciando..."
        sudo systemctl start k3s
        sleep 5
    fi
else
    echo "📦 Instalando K3s (sem Traefik)..."
    curl -sfL https://get.k3s.io | sh -s - --disable traefik
    
    echo "⏳ Aguardando K3s iniciar..."
    sleep 10
fi

# Configurar kubectl
echo "🔧 Configurando kubectl..."
mkdir -p ~/.kube
sudo k3s kubectl config view --raw > ~/.kube/config
chmod 600 ~/.kube/config

# Validar cluster
echo "✅ Validando cluster..."
kubectl get nodes

# Criar namespaces
echo "📦 Criando namespaces Darwin..."
kubectl create namespace darwin --dry-run=client -o yaml | kubectl apply -f -
kubectl create namespace darwin-rag --dry-run=client -o yaml | kubectl apply -f -
kubectl create namespace darwin-monitoring --dry-run=client -o yaml | kubectl apply -f -

echo ""
echo -e "${GREEN}✅ K3s configurado com sucesso!${NC}"
echo ""
echo "Namespaces criados:"
kubectl get namespaces | grep darwin

echo ""
echo "Próximos passos:"
echo "  1. kubectl get nodes       # Ver nodes"
echo "  2. kubectl get namespaces  # Ver namespaces"
echo "  3. kubectl get pods -A     # Ver todos pods"

