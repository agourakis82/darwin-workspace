#!/bin/bash
# ==================================================================
# Darwin Core: Importar Imagem Docker para K3s Containerd
# ==================================================================

set -e

IMAGE_TAG="${1:-2025.1.0}"
IMAGE_NAME="darwin-core:${IMAGE_TAG}"
TAR_FILE="/tmp/darwin-core-${IMAGE_TAG}.tar"

echo "🔄 Exportando imagem Docker: ${IMAGE_NAME}..."
docker save "${IMAGE_NAME}" -o "${TAR_FILE}"
echo "✅ Imagem exportada para ${TAR_FILE}"

echo "🔄 Importando imagem no K3s containerd..."
sudo k3s ctr images import "${TAR_FILE}"
echo "✅ Imagem importada no K3s"

echo "🔍 Verificando imagem no containerd..."
sudo k3s ctr images list | grep darwin-core

echo "🧹 Limpando arquivo temporário..."
rm -f "${TAR_FILE}"

echo ""
echo "✅ Imagem ${IMAGE_NAME} pronta para uso no K3s!"
echo ""
echo "Para atualizar o deployment, execute:"
echo "  kubectl set image deployment/darwin-core darwin-core=${IMAGE_NAME} -n darwin"
echo "  kubectl delete pods -n darwin -l app=darwin-core"

