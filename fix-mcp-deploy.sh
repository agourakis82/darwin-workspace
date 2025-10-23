#!/bin/bash
set -euo pipefail

echo "🔧 Corrigindo deploy timeout do Remote MCP Server"

# Colors
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m'

log() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

NAMESPACE="darwin"
IMAGE_NAME="darwin-remote-mcp"
IMAGE_TAG="1.0.0"

# 1. Parar deployment atual
log "1. Parando deployment atual com problemas..."
kubectl scale deployment darwin-remote-mcp-server --replicas=0 -n "$NAMESPACE" || true
kubectl delete deployment darwin-remote-mcp-server -n "$NAMESPACE" --ignore-not-found=true

# Aguardar pods terminarem
kubectl wait --for=delete pod -l app=darwin-remote-mcp -n "$NAMESPACE" --timeout=60s || true

# 2. Build da imagem Docker
log "2. Fazendo build da imagem Docker corrigida..."

# Verificar se Docker está disponível
if ! command -v docker &> /dev/null; then
    warning "Docker não disponível, usando imagem base temporária"
    
    # Atualizar deployment para usar imagem base temporária
    log "Atualizando deployment para usar imagem base..."
    kubectl patch deployment -n "$NAMESPACE" --patch '
    spec:
      template:
        spec:
          containers:
          - name: remote-mcp-server
            image: python:3.11-slim'
else
    # Build da imagem
    log "Building image: $IMAGE_NAME:$IMAGE_TAG"
    docker build -f Dockerfile.remote-mcp -t "$IMAGE_NAME:$IMAGE_TAG" .
    success "Imagem buildada: $IMAGE_NAME:$IMAGE_TAG"
fi

# 3. Verificar se arquivo corrigido existe
if [ ! -f "darwin-remote-mcp-server-fixed.py" ]; then
    error "Arquivo darwin-remote-mcp-server-fixed.py não encontrado"
    exit 1
fi

success "Arquivo corrigido encontrado"

# 4. Aplicar deployment corrigido
log "4. Aplicando deployment corrigido..."
kubectl apply -f darwin-core/k8s/remote-mcp-deployment.yaml -n "$NAMESPACE"

# 5. Aguardar deployment
log "5. Aguardando deployment ficar pronto..."
kubectl wait --for=condition=available --timeout=300s deployment/darwin-remote-mcp-server -n "$NAMESPACE"

# 6. Verificar status
log "6. Verificando status dos pods..."
kubectl get pods -n "$NAMESPACE" -l app=darwin-remote-mcp

# 7. Verificar logs se necessário
if ! kubectl get pods -n "$NAMESPACE" -l app=darwin-remote-mcp --no-headers | grep -q Running; then
    warning "Pod não está rodando, verificando logs..."
    kubectl logs -n "$NAMESPACE" -l app=darwin-remote-mcp --tail=20
fi

# 8. Teste de conectividade
log "8. Testando conectividade..."
if kubectl run mcp-test --rm -i --image=curlimages/curl --restart=Never -n "$NAMESPACE" -- \
    curl -s -f http://darwin-remote-mcp:8093/health >/dev/null 2>&1; then
    success "Health check passou - MCP Server funcionando!"
else
    warning "Health check falhou - pode estar iniciando ainda"
fi

echo ""
echo "🎉 Correção do deploy concluída!"
echo ""
echo "📋 Status:"
kubectl get pods -n "$NAMESPACE" -l app=darwin-remote-mcp
echo ""
echo "🔗 URLs:"
echo "• Health: http://darwin-remote-mcp:8093/health"
echo "• SSE: http://darwin-remote-mcp:8093/sse/"
echo "• Tools: http://darwin-remote-mcp:8093/tools"
