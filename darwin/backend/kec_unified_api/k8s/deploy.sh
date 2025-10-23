#!/bin/bash
# Deploy Darwin RAG++ 2025 to Kubernetes

set -e

echo "════════════════════════════════════════════════════════════════"
echo "🚀 Deploying Darwin RAG++ 2025 to Kubernetes"
echo "════════════════════════════════════════════════════════════════"
echo

# Colors
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Check if kubectl is available
if ! command -v kubectl &> /dev/null; then
    echo "❌ kubectl not found. Please install kubectl first."
    exit 1
fi

echo -e "${BLUE}1. Building Docker image...${NC}"
cd /home/agourakis82/workspace/kec-biomaterials-scaffolds/darwin/backend/kec_unified_api
docker build -f Dockerfile.rag -t darwin-rag:latest .
echo -e "${GREEN}✅ Docker image built${NC}"
echo

echo -e "${BLUE}2. Creating namespace...${NC}"
kubectl create namespace darwin-rag --dry-run=client -o yaml | kubectl apply -f -
echo -e "${GREEN}✅ Namespace created${NC}"
echo

echo -e "${BLUE}3. Deploying all resources...${NC}"
kubectl apply -f k8s/rag-deployment.yaml
echo "Waiting for pods to be ready..."
echo "Qdrant..."
kubectl wait --for=condition=ready pod -l app=qdrant -n darwin-rag --timeout=300s || true
echo "Ollama..."
kubectl wait --for=condition=ready pod -l app=ollama -n darwin-rag --timeout=300s || true
echo "Darwin RAG API..."
kubectl wait --for=condition=ready pod -l app=darwin-rag-api -n darwin-rag --timeout=300s || true
echo -e "${GREEN}✅ All resources deployed${NC}"
echo

echo -e "${BLUE}5. Pulling Ollama models...${NC}"
OLLAMA_POD=$(kubectl get pods -n darwin-rag -l app=ollama -o jsonpath='{.items[0].metadata.name}')
echo "Pulling qwen2.5-coder:7b..."
kubectl exec -n darwin-rag $OLLAMA_POD -- ollama pull qwen2.5-coder:7b
echo "Pulling nomic-embed-text..."
kubectl exec -n darwin-rag $OLLAMA_POD -- ollama pull nomic-embed-text
echo -e "${GREEN}✅ Ollama models pulled${NC}"
echo

echo -e "${BLUE}6. Deploying Darwin RAG API...${NC}"
kubectl apply -f k8s/rag-deployment.yaml --selector=app=darwin-rag-api
echo "Waiting for API to be ready..."
kubectl wait --for=condition=ready pod -l app=darwin-rag-api -n darwin-rag --timeout=300s
echo -e "${GREEN}✅ Darwin RAG API deployed${NC}"
echo

echo -e "${BLUE}7. Deploying services and ingress...${NC}"
kubectl apply -f k8s/rag-deployment.yaml
echo -e "${GREEN}✅ Services deployed${NC}"
echo

echo "════════════════════════════════════════════════════════════════"
echo -e "${GREEN}🎉 Darwin RAG++ 2025 deployed successfully!${NC}"
echo "════════════════════════════════════════════════════════════════"
echo

echo "📊 Deployment status:"
kubectl get pods -n darwin-rag
echo

echo "🌐 Services:"
kubectl get svc -n darwin-rag
echo

echo "📝 To access the API:"
echo "   Port-forward: kubectl port-forward -n darwin-rag svc/darwin-rag-service 8091:8091"
echo "   Or get LoadBalancer IP: kubectl get svc darwin-rag-service -n darwin-rag"
echo

echo "📈 To monitor:"
echo "   Logs: kubectl logs -f -n darwin-rag -l app=darwin-rag-api"
echo "   Pods: kubectl get pods -n darwin-rag -w"
echo

echo "🧪 To test:"
echo "   kubectl port-forward -n darwin-rag svc/darwin-rag-service 8091:8091 &"
echo "   curl http://localhost:8091/health"
echo

echo -e "${GREEN}✅ All done!${NC}"

