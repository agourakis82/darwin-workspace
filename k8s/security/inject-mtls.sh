#!/bin/bash
# Inject Linkerd sidecar into DARWIN deployments for mTLS

set -e

echo "💉 Injecting Linkerd sidecars into DARWIN namespace..."

# Check if Linkerd is installed
if ! linkerd check &> /dev/null; then
    echo "❌ Linkerd not installed. Run linkerd-install.sh first."
    exit 1
fi

# Get all deployments in darwin namespace
DEPLOYMENTS=$(kubectl get deploy -n darwin -o name)

if [ -z "$DEPLOYMENTS" ]; then
    echo "❌ No deployments found in darwin namespace"
    exit 1
fi

echo "Found deployments:"
echo "$DEPLOYMENTS"
echo ""

# Inject each deployment
for deploy in $DEPLOYMENTS; do
    echo "Injecting $deploy..."
    kubectl get "$deploy" -n darwin -o yaml | \
        linkerd inject - | \
        kubectl apply -f -
done

echo ""
echo "⏳ Waiting for pods to restart with Linkerd sidecars..."
kubectl rollout status -n darwin --timeout=300s $(echo "$DEPLOYMENTS" | tr '\n' ' ')

echo ""
echo "✅ mTLS injection complete!"
echo ""
echo "Verify with:"
echo "  linkerd -n darwin stat deploy"
echo "  linkerd -n darwin tap deploy/darwin-core"
echo ""
echo "Check dashboard:"
echo "  linkerd dashboard &"

