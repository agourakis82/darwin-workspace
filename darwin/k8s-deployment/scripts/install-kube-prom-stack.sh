#!/bin/bash
# ==============================================================================
# DARWIN K8s - Prometheus + Grafana Stack
# ==============================================================================
# Install kube-prometheus-stack (reduced resources)
# Author: Dr. Demetrios Chiuratto Agourakis
# ==============================================================================

set -e

GREEN='\033[0;32m'
NC='\033[0m'

echo "================================================================================"
echo "📊 DARWIN K8s - Prometheus + Grafana Setup"
echo "================================================================================"
echo

# Install Helm if not present
if ! command -v helm &> /dev/null; then
    echo "📦 Installing Helm..."
    curl https://raw.githubusercontent.com/helm/helm/main/scripts/get-helm-3 | bash
fi

# Add repo
helm repo add prometheus-community https://prometheus-community.github.io/helm-charts
helm repo update

# Create namespace
kubectl create namespace darwin-monitoring --dry-run=client -o yaml | kubectl apply -f -

# Install with reduced resources
helm install kube-prometheus-stack prometheus-community/kube-prometheus-stack \
    --namespace darwin-monitoring \
    --set prometheus.prometheusSpec.resources.requests.memory=512Mi \
    --set prometheus.prometheusSpec.resources.limits.memory=2Gi \
    --set grafana.resources.requests.memory=128Mi \
    --set grafana.resources.limits.memory=512Mi

echo "⏳ Waiting for Grafana..."
kubectl wait --namespace darwin-monitoring \
    --for=condition=ready pod \
    --selector=app.kubernetes.io/name=grafana \
    --timeout=180s

# Get Grafana password
GRAFANA_PASSWORD=$(kubectl get secret --namespace darwin-monitoring kube-prometheus-stack-grafana -o jsonpath="{.data.admin-password}" | base64 --decode)

echo
echo -e "${GREEN}✅ Prometheus + Grafana installed!${NC}"
echo "================================================================================"
echo "Access Grafana:"
echo "  kubectl port-forward -n darwin-monitoring svc/kube-prometheus-stack-grafana 3000:80"
echo "  Then open: http://localhost:3000"
echo "  Username: admin"
echo "  Password: $GRAFANA_PASSWORD"
echo "================================================================================"



