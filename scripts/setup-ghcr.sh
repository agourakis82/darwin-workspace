#!/bin/bash
# Darwin K8s Redeploy - GHCR Setup Script
#
# Este script configura GitHub Container Registry
# REQUER: Personal Access Token (PAT) do GitHub

set -e

GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m'

echo "🐙 Darwin GHCR Setup"
echo ""

# Verificar se token foi fornecido
if [ -z "$GHCR_TOKEN" ]; then
    echo -e "${RED}❌ ERRO: Token não encontrado!${NC}"
    echo ""
    echo "Por favor, crie um Personal Access Token (PAT) no GitHub:"
    echo "  1. Acesse: https://github.com/settings/tokens"
    echo "  2. Click 'Generate new token (classic)'"
    echo "  3. Marque: write:packages, read:packages"
    echo "  4. Copie o token"
    echo ""
    echo "Depois, rode:"
    echo "  export GHCR_TOKEN='seu_token_aqui'"
    echo "  ./scripts/setup-ghcr.sh"
    echo ""
    exit 1
fi

GITHUB_USER="agourakis82"

# Passo 1: Docker login
echo "🔐 Step 1: Docker login no GHCR..."
echo $GHCR_TOKEN | docker login ghcr.io -u $GITHUB_USER --password-stdin

if [ $? -eq 0 ]; then
    echo -e "${GREEN}✓${NC} Docker login OK"
else
    echo -e "${RED}✗${NC} Docker login falhou"
    exit 1
fi

# Passo 2: Criar ImagePullSecret no K8s
echo ""
echo "🔑 Step 2: Criando ImagePullSecret no K8s..."

# Criar no namespace darwin
kubectl create secret docker-registry ghcr-secret \
  --docker-server=ghcr.io \
  --docker-username=$GITHUB_USER \
  --docker-password=$GHCR_TOKEN \
  --docker-email=${GITHUB_USER}@github.com \
  -n darwin \
  --dry-run=client -o yaml | kubectl apply -f -

echo -e "${GREEN}✓${NC} Secret criado: darwin/ghcr-secret"

# Criar também no namespace darwin-rag (se precisar)
kubectl create secret docker-registry ghcr-secret \
  --docker-server=ghcr.io \
  --docker-username=$GITHUB_USER \
  --docker-password=$GHCR_TOKEN \
  --docker-email=${GITHUB_USER}@github.com \
  -n darwin-rag \
  --dry-run=client -o yaml | kubectl apply -f -

echo -e "${GREEN}✓${NC} Secret criado: darwin-rag/ghcr-secret"

# Passo 3: Testar pull de imagem
echo ""
echo "🧪 Step 3: Testando pull de imagem pública..."

docker pull ghcr.io/linuxserver/hello:latest > /dev/null 2>&1
if [ $? -eq 0 ]; then
    echo -e "${GREEN}✓${NC} Pull de imagem funcionando"
else
    echo -e "${YELLOW}⚠${NC} Pull falhou (normal se imagem não existe)"
fi

# Passo 4: Verificar secrets
echo ""
echo "✅ Verificando secrets criados:"
kubectl get secret ghcr-secret -n darwin
kubectl get secret ghcr-secret -n darwin-rag

echo ""
echo -e "${GREEN}✅ GHCR configurado com sucesso!${NC}"
echo ""
echo "Próximos passos:"
echo "  1. Build: docker build -t ghcr.io/$GITHUB_USER/darwin-core:latest ."
echo "  2. Push:  docker push ghcr.io/$GITHUB_USER/darwin-core:latest"
echo "  3. Deploy com imagePullSecrets configurado"
echo ""
echo "Documentação: docs/GHCR_SETUP.md"

