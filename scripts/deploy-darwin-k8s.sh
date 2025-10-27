#!/bin/bash
# Darwin K8s Redeploy - Deploy Script
#
# Deploy completo do Darwin Core no Kubernetes

set -e

GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
RED='\033[0;31m'
NC='\033[0m'

echo -e "${BLUE}🚀 Darwin K8s Deploy${NC}"
echo ""

# Configurações
NAMESPACE="darwin"
CONTEXT=$(kubectl config current-context)

echo "Context: ${CONTEXT}"
echo "Namespace: ${NAMESPACE}"
echo ""

# Verificar cluster
echo "📡 Verificando cluster..."
if ! kubectl cluster-info &>/dev/null; then
    echo -e "${RED}❌ Cluster não acessível${NC}"
    exit 1
fi
echo -e "${GREEN}✓${NC} Cluster OK"

# Verificar namespace
echo ""
echo "📦 Verificando namespace..."
kubectl get namespace ${NAMESPACE} &>/dev/null || kubectl create namespace ${NAMESPACE}
echo -e "${GREEN}✓${NC} Namespace ${NAMESPACE} OK"

# Deploy dependências (Qdrant, Redis, Ollama)
echo ""
read -p "Deploy dependências (Qdrant, Redis, Ollama)? (y/N) " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    echo "📦 Deploying dependencies..."
    kubectl apply -f k8s/dependencies/rag-stack-complete.yaml
    echo -e "${GREEN}✓${NC} Dependencies deployed"
    
    echo "⏳ Aguardando pods iniciarem (60s)..."
    sleep 60
else
    echo "Pulando deploy de dependências"
fi

# Deploy Darwin Core
echo ""
echo "🚀 Deploying Darwin Core..."

# Opção 1: Usar kustomize (recomendado)
if command -v kustomize &>/dev/null; then
    echo "Usando kustomize..."
    kustomize build k8s/darwin-core | kubectl apply -f -
else
    # Opção 2: kubectl apply direto
    echo "Usando kubectl apply..."
    kubectl apply -f k8s/darwin-core/namespace.yaml
    kubectl apply -f k8s/darwin-core/configmap.yaml
    kubectl apply -f k8s/darwin-core/secrets.yaml
    kubectl apply -f k8s/darwin-core/deployment.yaml
    kubectl apply -f k8s/darwin-core/service.yaml
fi

echo -e "${GREEN}✅ Darwin Core deployed!${NC}"

# Aguardar rollout
echo ""
echo "⏳ Aguardando rollout..."
kubectl rollout status deployment/darwin-core -n ${NAMESPACE} --timeout=5m

# Verificar pods
echo ""
echo "📊 Status dos pods:"
kubectl get pods -n ${NAMESPACE} -l app=darwin-core

# Verificar services
echo ""
echo "🌐 Services:"
kubectl get svc -n ${NAMESPACE}

# Logs (tail)
echo ""
read -p "Ver logs em tempo real? (y/N) " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    echo "📜 Logs (Ctrl+C para sair):"
    kubectl logs -n ${NAMESPACE} -l app=darwin-core --all-containers=true -f --tail=50
else
    echo "Pulando logs"
fi

# Port-forward para teste local
echo ""
read -p "Criar port-forward para teste local (localhost:8000)? (y/N) " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    echo -e "${BLUE}🔗 Port-forward ativo:${NC}"
    echo "  http://localhost:8000/docs   - Swagger UI"
    echo "  http://localhost:8000/health - Health check"
    echo ""
    echo "Press Ctrl+C to stop"
    kubectl port-forward -n ${NAMESPACE} svc/darwin-core 8000:8000
fi

echo ""
echo -e "${GREEN}✅ Deploy completo!${NC}"
echo ""
echo "Próximos passos:"
echo "  1. Configurar Cloudflare Tunnel: ./scripts/setup-cloudflare-tunnel.sh"
echo "  2. Ver logs: kubectl logs -n ${NAMESPACE} -l app=darwin-core -f"
echo "  3. Testar API: curl http://localhost:8000/health (com port-forward)"

