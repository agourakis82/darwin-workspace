#!/bin/bash
set -euo pipefail

echo "🚀 Deploying DARWIN Remote MCP Server to Kubernetes"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Configuration
NAMESPACE="darwin"
MCP_SERVER_IMAGE="darwin-remote-mcp:1.0.0"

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

# Check if kubectl is available
if ! command -v kubectl &> /dev/null; then
    error "kubectl is not installed or not in PATH"
    exit 1
fi

# Check if we can connect to cluster
if ! kubectl cluster-info &> /dev/null; then
    error "Cannot connect to Kubernetes cluster"
    exit 1
fi

log "Checking namespace '$NAMESPACE'..."
if ! kubectl get namespace "$NAMESPACE" &> /dev/null; then
    warning "Namespace '$NAMESPACE' does not exist. Creating..."
    kubectl create namespace "$NAMESPACE"
fi

log "Applying MCP secrets..."
kubectl apply -f darwin-core/k8s/mcp-secrets.yaml -n "$NAMESPACE"
success "MCP secrets deployed"

log "Deploying Remote MCP Server..."
kubectl apply -f darwin-core/k8s/remote-mcp-deployment.yaml -n "$NAMESPACE"
success "Remote MCP Server manifests deployed"

log "Waiting for deployment to be ready..."
kubectl wait --for=condition=available --timeout=300s deployment/darwin-remote-mcp-server -n "$NAMESPACE"
success "Deployment is ready"

log "Checking service status..."
kubectl get svc -n "$NAMESPACE" -l app=darwin-remote-mcp

log "Checking pod status..."
kubectl get pods -n "$NAMESPACE" -l app=darwin-remote-mcp

# Health check
log "Performing health check..."
if kubectl run health-check --rm -i --image=curlimages/curl --restart=Never -n "$NAMESPACE" -- \
    curl -s -f http://darwin-remote-mcp:8093/health >/dev/null 2>&1; then
    success "Health check passed - MCP Server is responding"
else
    warning "Health check failed - server may still be starting"
fi

echo ""
echo "🎉 DARWIN Remote MCP Server deployment completed!"
echo ""
echo "📋 Next Steps:"
echo "1. Configure Cloudflared tunnel (if needed):"
echo "   cp cloudflare-tunnel-mcp.yaml ~/.cloudflared/config.yml"
echo ""
echo "2. Test the server:"
echo "   kubectl port-forward -n $NAMESPACE svc/darwin-remote-mcp 8093:8093"
echo "   curl http://localhost:8093/health"
echo ""
echo "3. Configure ChatGPT Connector:"
echo "   Server URL: https://mcp.agourakis.med.br/sse/"
echo "   Tools: search, fetch"
echo ""
echo "🔍 Useful Commands:"
echo "   kubectl logs -n $NAMESPACE -l app=darwin-remote-mcp -f"
echo "   kubectl get all -n $NAMESPACE -l app=darwin-remote-mcp"
