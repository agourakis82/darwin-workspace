#!/bin/bash
#
# 🚀 Deploy Rápido da Memória Unificada DARWIN
# Execute este script após: gcloud auth login
#

set -e

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo -e "${BLUE}🧠 DARWIN Memory - Deploy Rápido${NC}"
echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo ""

# Check authentication
echo -e "${YELLOW}Verificando autenticação GCP...${NC}"
if ! gcloud auth application-default print-access-token > /dev/null 2>&1; then
    echo -e "${RED}❌ Não autenticado no GCP${NC}"
    echo ""
    echo -e "${YELLOW}Execute primeiro:${NC}"
    echo "  gcloud auth login"
    echo "  gcloud auth application-default login"
    echo ""
    echo "Depois rode este script novamente."
    exit 1
fi

echo -e "${GREEN}✅ Autenticado${NC}"

# Configuration
PROJECT_ID="${GCP_PROJECT_ID:-pcs-helio}"
REGION="${GCP_REGION:-us-central1}"
BUCKET_NAME="darwin-conversations"

echo ""
echo -e "${BLUE}Configuração:${NC}"
echo -e "  Project: ${PROJECT_ID}"
echo -e "  Region:  ${REGION}"
echo -e "  Bucket:  ${BUCKET_NAME}"
echo ""

# Set project
gcloud config set project ${PROJECT_ID} --quiet

# 1. Create GCS bucket
echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo -e "${BLUE}1/3 Criando Bucket GCS${NC}"
echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo ""

if gsutil ls -b gs://${BUCKET_NAME} > /dev/null 2>&1; then
    echo -e "${GREEN}✅ Bucket já existe${NC}"
else
    echo -e "${YELLOW}Criando bucket...${NC}"
    gsutil mb -p ${PROJECT_ID} -l ${REGION} gs://${BUCKET_NAME}

    # Lifecycle policy
    cat > /tmp/lifecycle.json <<EOF
{
  "lifecycle": {
    "rule": [
      {
        "action": {"type": "Delete"},
        "condition": {"age": 365}
      }
    ]
  }
}
EOF
    gsutil lifecycle set /tmp/lifecycle.json gs://${BUCKET_NAME}
    rm /tmp/lifecycle.json

    echo -e "${GREEN}✅ Bucket criado${NC}"
fi

# 2. Deploy Backend
echo ""
echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo -e "${BLUE}2/3 Deploy do Backend${NC}"
echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo ""

cd backend

# Backup Dockerfile if exists
if [ -f "Dockerfile" ]; then
    mv Dockerfile Dockerfile.backup
fi

# Use cloud Dockerfile
cp Dockerfile.cloud Dockerfile

echo -e "${YELLOW}Fazendo deploy (pode demorar 5-10 min)...${NC}"

gcloud run deploy darwin-backend \
    --source . \
    --region ${REGION} \
    --platform managed \
    --allow-unauthenticated \
    --min-instances 0 \
    --max-instances 3 \
    --memory 1Gi \
    --cpu 1 \
    --port 8091 \
    --set-env-vars "ENVIRONMENT=production,LOG_LEVEL=INFO,API_TOKEN=darwin_MCP_2025_PERMANENT_TOKEN_FOR_CLAUDE,GCS_BUCKET_NAME=${BUCKET_NAME}" \
    --quiet

# Restore Dockerfile
rm -f Dockerfile
if [ -f "Dockerfile.backup" ]; then
    mv Dockerfile.backup Dockerfile
fi

BACKEND_URL=$(gcloud run services describe darwin-backend --region ${REGION} --format 'value(status.url)')

echo ""
echo -e "${GREEN}✅ Backend deployed!${NC}"
echo -e "${GREEN}   URL: ${BACKEND_URL}${NC}"

cd ..

# 3. Test endpoints
echo ""
echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo -e "${BLUE}3/3 Testando Endpoints MCP${NC}"
echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo ""

TOKEN="darwin_MCP_2025_PERMANENT_TOKEN_FOR_CLAUDE"

# Health check
echo -e "${YELLOW}1. Health check...${NC}"
HTTP_CODE=$(curl -s -o /dev/null -w "%{http_code}" "${BACKEND_URL}/api/v1/mcp/health")
if [ "$HTTP_CODE" == "200" ]; then
    echo -e "${GREEN}   ✅ Health OK${NC}"
else
    echo -e "${RED}   ❌ Health failed (HTTP $HTTP_CODE)${NC}"
fi

# Search GCS
echo -e "${YELLOW}2. Search GCS endpoint...${NC}"
HTTP_CODE=$(curl -s -o /dev/null -w "%{http_code}" \
    "${BACKEND_URL}/api/v1/mcp/search-gcs?query=test&top_k=3" \
    -H "Authorization: Bearer ${TOKEN}")
if [ "$HTTP_CODE" == "200" ]; then
    echo -e "${GREEN}   ✅ Search GCS OK${NC}"
else
    echo -e "${RED}   ❌ Search GCS failed (HTTP $HTTP_CODE)${NC}"
fi

# Save GCS
echo -e "${YELLOW}3. Save GCS endpoint...${NC}"
HTTP_CODE=$(curl -s -o /dev/null -w "%{http_code}" \
    -X POST "${BACKEND_URL}/api/v1/mcp/save-gcs" \
    -H "Authorization: Bearer ${TOKEN}" \
    -H "Content-Type: application/json" \
    -d '{
        "title": "Deploy Test Conversation",
        "content": "This conversation was saved during deployment to test the MCP memory system.",
        "domain": "code_generation",
        "platform": "claude-code",
        "tags": ["deploy", "test", "memory"]
    }')
if [ "$HTTP_CODE" == "200" ]; then
    echo -e "${GREEN}   ✅ Save GCS OK${NC}"
else
    echo -e "${RED}   ❌ Save GCS failed (HTTP $HTTP_CODE)${NC}"
fi

# List conversations
echo -e "${YELLOW}4. List conversations...${NC}"
HTTP_CODE=$(curl -s -o /dev/null -w "%{http_code}" \
    "${BACKEND_URL}/api/v1/mcp/conversations-gcs?limit=5" \
    -H "Authorization: Bearer ${TOKEN}")
if [ "$HTTP_CODE" == "200" ]; then
    echo -e "${GREEN}   ✅ List OK${NC}"
else
    echo -e "${RED}   ❌ List failed (HTTP $HTTP_CODE)${NC}"
fi

# Summary
echo ""
echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo -e "${GREEN}🎉 Deploy Completo!${NC}"
echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo ""
echo -e "${GREEN}📊 Endpoints MCP:${NC}"
echo -e "   Health:  ${BACKEND_URL}/api/v1/mcp/health"
echo -e "   Search:  ${BACKEND_URL}/api/v1/mcp/search-gcs"
echo -e "   Save:    ${BACKEND_URL}/api/v1/mcp/save-gcs"
echo -e "   List:    ${BACKEND_URL}/api/v1/mcp/conversations-gcs"
echo ""
echo -e "${GREEN}🔑 Token:${NC}"
echo -e "   ${TOKEN}"
echo ""
echo -e "${YELLOW}📋 Próximos passos:${NC}"
echo -e "   1. Configurar Claude Desktop (ver MEMORIA_UNIFICADA_IMPLEMENTACAO.md)"
echo -e "   2. Testar ChatGPT Actions"
echo -e "   3. Salvar conversa em uma plataforma, buscar em outra"
echo ""
echo -e "${GREEN}✅ Memória unificada ativada!${NC}"
echo ""
