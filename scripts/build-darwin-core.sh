#!/bin/bash
# Darwin K8s Redeploy - Build Darwin Core Docker Image
#
# Build otimizado multi-stage para Darwin Core 2025
# Com RAG++, KEC 3.0, Agentic Workflows

set -e

GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

# Configurações
REGISTRY="ghcr.io"
USERNAME="agourakis82"
IMAGE_NAME="darwin-core"
VERSION=${1:-"latest"}  # Aceita versão como argumento, default: latest

FULL_IMAGE="${REGISTRY}/${USERNAME}/${IMAGE_NAME}:${VERSION}"

echo -e "${BLUE}🐳 Darwin Core - Docker Build${NC}"
echo "Image: ${FULL_IMAGE}"
echo ""

# Navegar para diretório darwin-core
cd "$(dirname "$0")/../darwin-core" || exit 1

# Verificar arquivos necessários
echo "📋 Verificando arquivos..."
if [ ! -f "Dockerfile" ]; then
    echo -e "${YELLOW}⚠ Dockerfile não encontrado${NC}"
    exit 1
fi

if [ ! -f "requirements-prod.txt" ]; then
    echo -e "${YELLOW}⚠ requirements-prod.txt não encontrado${NC}"
    exit 1
fi

echo -e "${GREEN}✓${NC} Arquivos OK"

# Build
echo ""
echo "🔨 Building Docker image..."
echo "  - Multi-stage build"
echo "  - Python 3.11-slim"
echo "  - RAG++ (Qdrant, embeddings SOTA)"
echo "  - KEC 3.0 (topologia)"
echo "  - Agentic Workflows (LangGraph)"
echo ""

docker build \
  --tag ${FULL_IMAGE} \
  --tag ${REGISTRY}/${USERNAME}/${IMAGE_NAME}:latest \
  --build-arg BUILDKIT_INLINE_CACHE=1 \
  --progress=plain \
  .

if [ $? -ne 0 ]; then
    echo -e "${YELLOW}✗${NC} Build falhou"
    exit 1
fi

echo ""
echo -e "${GREEN}✅ Build completo!${NC}"

# Info da imagem
echo ""
echo "📊 Informações da imagem:"
docker images ${REGISTRY}/${USERNAME}/${IMAGE_NAME} --format "table {{.Repository}}\t{{.Tag}}\t{{.Size}}"

# Push?
echo ""
read -p "Push para ${REGISTRY}? (y/N) " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    echo "🚀 Pushing..."
    docker push ${FULL_IMAGE}
    
    if [ "${VERSION}" != "latest" ]; then
        echo "🚀 Pushing latest tag..."
        docker push ${REGISTRY}/${USERNAME}/${IMAGE_NAME}:latest
    fi
    
    echo -e "${GREEN}✅ Push completo!${NC}"
    echo ""
    echo "Imagem disponível em:"
    echo "  ${FULL_IMAGE}"
else
    echo "Pulando push."
fi

echo ""
echo "✅ Done!"
echo ""
echo "Para testar localmente:"
echo "  docker run --rm -p 8000:8000 ${FULL_IMAGE}"
echo ""
echo "Para deploy no K8s:"
echo "  kubectl set image deployment/darwin-core darwin-core=${FULL_IMAGE} -n darwin"

