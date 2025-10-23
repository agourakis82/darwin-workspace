#!/bin/bash
# ==============================================================================
# DARWIN K8s - Master Deployment Orchestrator
# ==============================================================================
# Deploy complete DARWIN stack to Kubernetes
# Author: Dr. Demetrios Chiuratto Agourakis
# ==============================================================================

set -e

GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m'

K8S_DIR="../k8s"

echo "================================================================================"
echo "🚀 DARWIN K8s - Complete Deployment"
echo "================================================================================"
echo

# Check kubectl
if ! command -v kubectl &> /dev/null; then
    echo -e "${RED}❌ kubectl not found${NC}"
    exit 1
fi

# Step 1: Namespaces
echo "1️⃣  Creating namespaces..."
kubectl apply -f $K8S_DIR/namespaces.yaml
sleep 2

# Step 2: Secrets
echo "2️⃣  Creating secrets..."
read -s -p "Enter PostgreSQL password: " POSTGRES_PASSWORD
echo
POSTGRES_PASSWORD_B64=$(echo -n "$POSTGRES_PASSWORD" | base64)
cat <<EOF | kubectl apply -f -
apiVersion: v1
kind: Secret
metadata:
  name: postgres-secret
  namespace: darwin-db
type: Opaque
data:
  password: $POSTGRES_PASSWORD_B64
EOF

# Step 3: Databases
echo "3️⃣  Deploying databases..."
kubectl apply -f $K8S_DIR/databases/

echo "⏳ Waiting for databases..."
kubectl wait --namespace darwin-db \
    --for=condition=ready pod \
    --selector=app=postgres \
    --timeout=180s

kubectl wait --namespace darwin-db \
    --for=condition=ready pod \
    --selector=app=qdrant \
    --timeout=180s

# Step 4: Core API
echo "4️⃣  Deploying DARWIN Core..."
kubectl apply -f $K8S_DIR/core/

echo "⏳ Waiting for Core API..."
kubectl wait --namespace darwin \
    --for=condition=ready pod \
    --selector=app=darwin-core \
    --timeout=180s

# Step 5: PBPK Plugin
echo "5️⃣  Deploying PBPK Plugin..."
kubectl apply -f $K8S_DIR/plugins/pbpk/

echo "⏳ Waiting for PBPK Plugin..."
kubectl wait --namespace darwin \
    --for=condition=ready pod \
    --selector=app=darwin-pbpk \
    --timeout=180s

# Step 6: Network Policies (optional)
echo "6️⃣  Applying network policies..."
kubectl apply -f $K8S_DIR/network/ || echo "⚠️  Network policies skipped"

echo
echo "================================================================================"
echo -e "${GREEN}✅ DARWIN Deployment Complete!${NC}"
echo "================================================================================"
echo
kubectl get pods -n darwin
echo
kubectl get svc -n darwin
echo
echo "📡 Access URLs:"
kubectl get ingress -n darwin -o wide
echo
echo -e "${YELLOW}Run GPU validation:${NC} kubectl apply -f $K8S_DIR/gpu/nvidia-smi-job.yaml"



