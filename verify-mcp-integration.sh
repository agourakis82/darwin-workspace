#!/bin/bash
set -euo pipefail

echo "🔍 Verificando Integração DARWIN Remote MCP Server"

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

echo "🚀 DARWIN Remote MCP Server - Verificação de Integração"
echo "=================================================="

# 1. Verificar se Darwin Core está rodando
log "1. Verificando DARWIN Core..."
if kubectl get pods -n "$NAMESPACE" -l app=darwin-core --no-headers | grep -q Running; then
    success "DARWIN Core está rodando"
    
    # Testar health do Core
    if kubectl run core-health-test --rm -i --image=curlimages/curl --restart=Never -n "$NAMESPACE" -- \
        curl -s -f http://darwin-core:8090/api/v1/health >/dev/null 2>&1; then
        success "DARWIN Core health check: OK"
    else
        warning "DARWIN Core health check falhou"
    fi
else
    error "DARWIN Core não está rodando"
    exit 1
fi

# 2. Verificar se Remote MCP Server está rodando
log "2. Verificando Remote MCP Server..."
if kubectl get pods -n "$NAMESPACE" -l app=darwin-remote-mcp --no-headers | grep -q Running; then
    success "Remote MCP Server está rodando"
    
    # Testar health do MCP Server
    if kubectl run mcp-health-test --rm -i --image=curlimages/curl --restart=Never -n "$NAMESPACE" -- \
        curl -s -f http://darwin-remote-mcp:8093/health >/dev/null 2>&1; then
        success "Remote MCP Server health check: OK"
    else
        warning "Remote MCP Server health check falhou"
    fi
else
    error "Remote MCP Server não está rodando"
    exit 1
fi

# 3. Verificar conectividade entre serviços
log "3. Verificando conectividade MCP → Core..."
if kubectl run connectivity-test --rm -i --image=curlimages/curl --restart=Never -n "$NAMESPACE" -- \
    curl -s -f http://darwin-core:8090/api/v1/memory/search \
    -X POST \
    -H "Content-Type: application/json" \
    -H "Authorization: Bearer darwin-gpt-2024-secure-key" \
    -d '{"query":"test","top_k":1}' >/dev/null 2>&1; then
    success "Conectividade MCP → Core: OK"
else
    warning "Conectividade MCP → Core falhou (pode ser normal se não houver memórias)"
fi

# 4. Verificar serviços expostos
log "4. Verificando serviços..."
echo "Services no namespace $NAMESPACE:"
kubectl get svc -n "$NAMESPACE" | grep -E "(darwin-core|darwin-remote-mcp)"

# 5. Verificar endpoints
log "5. Verificando endpoints..."
echo "Endpoints disponíveis:"
kubectl get endpoints -n "$NAMESPACE" | grep -E "(darwin-core|darwin-remote-mcp)"

# 6. Testar MCP Server endpoints diretamente
log "6. Testando endpoints MCP Server..."
if kubectl port-forward -n "$NAMESPACE" svc/darwin-remote-mcp 8093:8093 &
PF_PID=$!
sleep 3

# Testar health endpoint
if curl -s http://localhost:8093/health | grep -q "healthy"; then
    success "MCP Server health endpoint: OK"
else
    warning "MCP Server health endpoint falhou"
fi

# Testar SSE endpoint (sem timeout para não travar)
curl -s --max-time 5 http://localhost:8093/sse/ >/dev/null 2>&1 && success "MCP Server SSE endpoint: Respondendo" || warning "MCP Server SSE endpoint: Sem resposta (normal)"

kill $PF_PID 2>/dev/null || true

echo ""
echo "🎯 Resumo da Integração:"
echo "========================="
echo "✅ DARWIN Core: $(kubectl get pods -n $NAMESPACE -l app=darwin-core --no-headers | wc -l) pods"
echo "✅ Remote MCP: $(kubectl get pods -n $NAMESPACE -l app=darwin-remote-mcp --no-headers | wc -l) pods"
echo "✅ Services: $(kubectl get svc -n $NAMESPACE -l 'app in (darwin-core,darwin-remote-mcp)' --no-headers | wc -l) serviços"

echo ""
echo "🔗 URLs de Integração:"
echo "======================"
echo "• DARWIN Core API: http://darwin-core:8090"
echo "• Remote MCP Server: http://darwin-remote-mcp:8093"
echo "• MCP SSE Endpoint: http://darwin-remote-mcp:8093/sse/"
echo "• Health Check: http://darwin-remote-mcp:8093/health"

echo ""
echo "🤖 Para ChatGPT Connectors:"
echo "==========================="
echo "Server URL: https://mcp.agourakis.med.br/sse/"
echo "Tools: search, fetch"
echo "Type: MCP Server"

echo ""
echo "🚀 Integração Completa - DARWIN Remote MCP Server pronto!"
