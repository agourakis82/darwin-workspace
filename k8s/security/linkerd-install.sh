#!/bin/bash
# Install Linkerd Service Mesh for mTLS

set -e

echo "🔒 Installing Linkerd Service Mesh..."

# Check prerequisites
if ! command -v kubectl &> /dev/null; then
    echo "❌ kubectl not found"
    exit 1
fi

# Install Linkerd CLI
echo "📦 Installing Linkerd CLI..."
curl --proto '=https' --tlsv1.2 -sSfL https://run.linkerd.io/install | sh
export PATH=$PATH:$HOME/.linkerd2/bin

# Verify CLI
linkerd version

# Pre-check cluster
echo "🔍 Checking cluster..."
linkerd check --pre

# Install Linkerd CRDs
echo "📝 Installing Linkerd CRDs..."
linkerd install --crds | kubectl apply -f -

# Install Linkerd control plane
echo "🚀 Installing Linkerd control plane..."
linkerd install | kubectl apply -f -

# Wait for Linkerd to be ready
echo "⏳ Waiting for Linkerd to be ready..."
kubectl wait --for=condition=ready pod -l linkerd.io/control-plane-ns=linkerd -n linkerd --timeout=300s

# Verify installation
echo "✅ Verifying installation..."
linkerd check

echo ""
echo "✅ Linkerd installed successfully!"
echo ""
echo "Next steps:"
echo "1. Inject DARWIN namespace:"
echo "   kubectl get deploy -n darwin -o yaml | linkerd inject - | kubectl apply -f -"
echo ""
echo "2. Verify mTLS:"
echo "   linkerd -n darwin stat deploy"
echo ""
echo "3. Check dashboard:"
echo "   linkerd dashboard &"

