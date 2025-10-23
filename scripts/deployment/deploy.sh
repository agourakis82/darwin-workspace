#!/bin/bash
# DARWIN 2.0 - Deploy Script
# Deploys complete DARWIN 2.0 stack to Kubernetes

set -e

echo "╔═══════════════════════════════════════════════════════════════╗"
echo "║           🚀 DARWIN 2.0 - DEPLOY INICIANDO 🚀                ║"
echo "╚═══════════════════════════════════════════════════════════════╝"
echo ""

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Check prerequisites
echo "🔍 Checking prerequisites..."

if ! command -v kubectl &> /dev/null; then
    echo -e "${RED}❌ kubectl not found. Install it first.${NC}"
    exit 1
fi

if ! command -v helm &> /dev/null; then
    echo -e "${YELLOW}⚠️  helm not found. Some features may not work.${NC}"
fi

echo -e "${GREEN}✅ Prerequisites OK${NC}"
echo ""

# Create namespace
echo "📦 Creating darwin namespace..."
kubectl create namespace darwin --dry-run=client -o yaml | kubectl apply -f -
echo -e "${GREEN}✅ Namespace ready${NC}"
echo ""

# Install NVIDIA Device Plugin (GPU support)
echo "🎮 Installing NVIDIA Device Plugin..."
if kubectl get daemonset -n kube-system nvidia-device-plugin-daemonset &> /dev/null; then
    echo -e "${YELLOW}⚠️  NVIDIA plugin already installed${NC}"
else
    kubectl create -f https://raw.githubusercontent.com/NVIDIA/k8s-device-plugin/v0.14.0/nvidia-device-plugin.yml || true
    echo -e "${GREEN}✅ NVIDIA plugin installed${NC}"
fi
echo ""

# Deploy ChromaDB
echo "💾 Deploying ChromaDB..."
if [ -f k8s/chromadb/deployment.yaml ]; then
    kubectl apply -f k8s/chromadb/
    echo -e "${GREEN}✅ ChromaDB deployed${NC}"
else
    echo -e "${YELLOW}⚠️  ChromaDB yamls not found, skipping${NC}"
fi
echo ""

# Deploy Apache Pulsar
echo "📨 Deploying Apache Pulsar..."
if [ -f k8s/pulsar/deployment.yaml ]; then
    kubectl apply -f k8s/pulsar/
    echo -e "${GREEN}✅ Pulsar deployed${NC}"
else
    echo -e "${YELLOW}⚠️  Pulsar yamls not found, skipping${NC}"
fi
echo ""

# Deploy Monitoring (Prometheus + Grafana)
echo "📊 Deploying Monitoring..."
if [ -f k8s/monitoring/prometheus-deployment.yaml ]; then
    kubectl apply -f k8s/monitoring/
    echo -e "${GREEN}✅ Monitoring deployed${NC}"
else
    echo -e "${YELLOW}⚠️  Monitoring yamls not found, skipping${NC}"
fi
echo ""

# Wait for infrastructure to be ready
echo "⏳ Waiting for infrastructure pods..."
kubectl wait --for=condition=ready pod -l app=chromadb -n darwin --timeout=120s || echo "ChromaDB still starting..."
kubectl wait --for=condition=ready pod -l app=pulsar-broker -n darwin --timeout=120s || echo "Pulsar still starting..."
echo ""

# Deploy DARWIN Core
echo "🧠 Deploying DARWIN Core..."
if [ -d darwin-core/k8s ]; then
    kubectl apply -f darwin-core/k8s/
    echo -e "${GREEN}✅ DARWIN Core deployed${NC}"
else
    echo -e "${RED}❌ darwin-core/k8s not found${NC}"
    exit 1
fi
echo ""

# Deploy Biomaterials Plugin
echo "🔬 Deploying Biomaterials Plugin..."
if [ -d darwin-plugin-biomaterials/k8s ]; then
    kubectl apply -f darwin-plugin-biomaterials/k8s/
    echo -e "${GREEN}✅ Biomaterials Plugin deployed${NC}"
else
    echo -e "${YELLOW}⚠️  Biomaterials plugin k8s not found, skipping${NC}"
fi
echo ""

# Deploy Frontend Plugin (optional)
echo "🖥️  Deploying Frontend Plugin (optional)..."
if [ -d darwin-plugin-frontend/k8s ]; then
    read -p "Deploy Frontend UI? (y/n) " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        kubectl apply -f darwin-plugin-frontend/k8s/
        echo -e "${GREEN}✅ Frontend Plugin deployed${NC}"
    else
        echo -e "${YELLOW}⏭️  Frontend skipped${NC}"
    fi
else
    echo -e "${YELLOW}⚠️  Frontend plugin not found, skipping${NC}"
fi
echo ""

# Wait for DARWIN Core
echo "⏳ Waiting for DARWIN Core to be ready..."
kubectl wait --for=condition=ready pod -l app=darwin-core -n darwin --timeout=300s || echo "Core still starting..."
echo ""

# Display status
echo "╔═══════════════════════════════════════════════════════════════╗"
echo "║                    📊 DEPLOYMENT STATUS                       ║"
echo "╚═══════════════════════════════════════════════════════════════╝"
echo ""

kubectl get pods -n darwin
echo ""

# Get service endpoints
echo "🌐 Service Endpoints:"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

CORE_PORT=$(kubectl get svc darwin-core -n darwin -o jsonpath='{.spec.ports[0].nodePort}' 2>/dev/null || echo "N/A")
if [ "$CORE_PORT" != "N/A" ]; then
    echo "DARWIN Core: http://localhost:$CORE_PORT"
else
    echo "DARWIN Core: kubectl port-forward -n darwin svc/darwin-core 8090:8090"
fi

GRAFANA_PORT=$(kubectl get svc grafana -n darwin -o jsonpath='{.spec.ports[0].nodePort}' 2>/dev/null || echo "N/A")
if [ "$GRAFANA_PORT" != "N/A" ]; then
    echo "Grafana: http://localhost:$GRAFANA_PORT"
else
    echo "Grafana: kubectl port-forward -n darwin svc/grafana 3000:3000"
fi

echo ""

# Next steps
echo "╔═══════════════════════════════════════════════════════════════╗"
echo "║                    ✅ DEPLOY COMPLETO!                        ║"
echo "╚═══════════════════════════════════════════════════════════════╝"
echo ""
echo "📋 Próximos Passos:"
echo ""
echo "1. Verificar saúde:"
echo "   kubectl get pods -n darwin"
echo "   kubectl logs -n darwin deployment/darwin-core"
echo ""
echo "2. Instalar KEDA (autoscaling):"
echo "   ./k8s/keda/install-keda.sh"
echo ""
echo "3. Aplicar SLOs:"
echo "   kubectl apply -f k8s/monitoring/slos.yaml"
echo ""
echo "4. Executar testes KEC:"
echo "   pytest tests/validation/test_kec_reproducibility.py -v -s"
echo ""
echo "5. Configurar mTLS:"
echo "   ./k8s/security/linkerd-install.sh"
echo "   ./k8s/security/inject-mtls.sh"
echo ""
echo "6. Aplicar backup ChromaDB:"
echo "   kubectl apply -f k8s/chromadb/backup-cronjob.yaml"
echo ""
echo "7. Configurar Cloudflare Access:"
echo "   Seguir: docs/CLOUDFLARE_ACCESS_SECURITY.md"
echo ""
echo "📚 Documentação completa: VALIDACAO_EXECUTADA.md"
echo ""
echo "🎉 DARWIN 2.0 está rodando!"

