#!/bin/bash
# Install KEDA (Kubernetes Event Driven Autoscaler)

set -e

echo "🔧 Installing KEDA..."

# Add Helm repo
helm repo add kedacore https://kedacore.github.io/charts
helm repo update

# Install KEDA
helm upgrade --install keda kedacore/keda \
  --namespace keda \
  --create-namespace \
  --set podIdentity.enabled=false \
  --set prometheus.enabled=true \
  --set prometheus.operator.enabled=true \
  --version 2.12.0

# Wait for KEDA to be ready
kubectl wait --for=condition=ready pod -l app.kubernetes.io/name=keda -n keda --timeout=120s

echo "✅ KEDA installed successfully"
echo ""
echo "Next: Apply ScaledObjects:"
echo "  kubectl apply -f k8s/keda/scaledobject-biomaterials.yaml"

