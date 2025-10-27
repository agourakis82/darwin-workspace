#!/bin/bash
# ==================================================================
# Darwin Core: Deploy Monitoring Stack (Prometheus + Grafana + Loki)
# ==================================================================

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"
MONITORING_DIR="${PROJECT_ROOT}/k8s/monitoring"

echo "🔍 Darwin Core - Monitoring Stack Deployment"
echo "=============================================="
echo ""

# Check if kubectl is available
if ! command -v kubectl &> /dev/null; then
    echo "❌ kubectl not found. Please install kubectl first."
    exit 1
fi

# Deploy monitoring stack
echo "📦 Deploying monitoring namespace..."
kubectl apply -f "${MONITORING_DIR}/namespace.yaml"

echo ""
echo "📊 Deploying Prometheus..."
kubectl apply -f "${MONITORING_DIR}/prometheus.yaml"

echo ""
echo "📈 Deploying Grafana..."
kubectl apply -f "${MONITORING_DIR}/grafana.yaml"

echo ""
echo "📝 Deploying Loki..."
kubectl apply -f "${MONITORING_DIR}/loki.yaml"

echo ""
echo "⏳ Aguardando pods iniciarem..."
kubectl wait --for=condition=ready pod -l app=prometheus -n monitoring --timeout=180s || true
kubectl wait --for=condition=ready pod -l app=grafana -n monitoring --timeout=180s || true
kubectl wait --for=condition=ready pod -l app=loki -n monitoring --timeout=180s || true

echo ""
echo "✅ Monitoring stack deployed!"
echo ""
echo "📊 Status:"
kubectl get pods -n monitoring -o wide

echo ""
echo "🌐 Para acessar:"
echo ""
echo "  Prometheus:"
echo "    kubectl port-forward -n monitoring svc/prometheus 9090:9090"
echo "    http://localhost:9090"
echo ""
echo "  Grafana:"
echo "    kubectl port-forward -n monitoring svc/grafana 3000:3000"
echo "    http://localhost:3000"
echo "    User: admin"
echo "    Pass: darwin123"
echo ""
echo "  Loki:"
echo "    kubectl port-forward -n monitoring svc/loki 3100:3100"
echo "    http://localhost:3100/ready"
echo ""

# Add Loki to Grafana datasources
echo "🔧 Configurando Loki no Grafana..."
kubectl patch configmap grafana-datasources -n monitoring --type merge -p '
{
  "data": {
    "loki.yaml": "apiVersion: 1\ndatasources:\n  - name: Loki\n    type: loki\n    access: proxy\n    url: http://loki:3100\n    editable: false"
  }
}'

echo ""
echo "✅ Setup completo!"
echo ""
echo "📚 Próximos passos:"
echo "  1. Acesse Grafana (port-forward acima)"
echo "  2. Explore o dashboard 'Darwin Core - Metrics'"
echo "  3. Configure alertas (opcional)"
echo ""

