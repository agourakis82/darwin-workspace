#!/bin/bash
#
# Deploy Darwin to GCP Cloud Run (Hybrid Architecture)
#
# Local (WSL + GPU):  Ollama, ChromaDB
# GCP Cloud Run:      Backend API, Frontend
#

set -e

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Configuration
PROJECT_ID="${GCP_PROJECT_ID:-darwin-research-prod}"
REGION="${GCP_REGION:-us-central1}"
BACKEND_SERVICE="darwin-backend"
FRONTEND_SERVICE="darwin-frontend"

echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo -e "${BLUE}  DARWIN → GCP Cloud Run Deployment${NC}"
echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo ""

# Check if gcloud is installed
if ! command -v gcloud &> /dev/null; then
    echo -e "${RED}❌ gcloud CLI not found${NC}"
    echo "Install: https://cloud.google.com/sdk/docs/install"
    exit 1
fi

echo -e "${GREEN}✅ gcloud CLI found${NC}"

# Check if logged in
if ! gcloud auth list --filter=status:ACTIVE --format="value(account)" &> /dev/null; then
    echo -e "${YELLOW}⚠️  Not logged in to gcloud${NC}"
    echo "Running: gcloud auth login"
    gcloud auth login
fi

echo -e "${GREEN}✅ Authenticated to GCP${NC}"

# Set project
echo ""
echo -e "${BLUE}📦 Setting GCP Project: ${PROJECT_ID}${NC}"
gcloud config set project ${PROJECT_ID}

# Enable required APIs
echo ""
echo -e "${BLUE}🔧 Enabling required APIs...${NC}"
gcloud services enable \
    run.googleapis.com \
    cloudbuild.googleapis.com \
    containerregistry.googleapis.com \
    --quiet

echo -e "${GREEN}✅ APIs enabled${NC}"

# Create GCS bucket for conversation storage
echo ""
echo -e "${BLUE}🗄️  Setting up GCS bucket for conversations...${NC}"

BUCKET_NAME="darwin-conversations"

# Check if bucket exists
if gsutil ls -b gs://${BUCKET_NAME} &> /dev/null; then
    echo -e "${GREEN}✅ Bucket ${BUCKET_NAME} already exists${NC}"
else
    echo -e "${YELLOW}Creating bucket: ${BUCKET_NAME}${NC}"
    gsutil mb -p ${PROJECT_ID} -l ${REGION} gs://${BUCKET_NAME}

    # Set lifecycle policy to auto-delete old conversations (optional, 365 days)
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

    echo -e "${GREEN}✅ Bucket created with lifecycle policy${NC}"
fi

# Deploy Backend
echo ""
echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo -e "${BLUE}  Deploying Backend to Cloud Run${NC}"
echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo ""

cd backend

echo -e "${YELLOW}Building and deploying ${BACKEND_SERVICE}...${NC}"

# Temporarily use Dockerfile.cloud as Dockerfile
cp Dockerfile.cloud Dockerfile

gcloud run deploy ${BACKEND_SERVICE} \
    --source . \
    --region ${REGION} \
    --platform managed \
    --allow-unauthenticated \
    --min-instances 0 \
    --max-instances 3 \
    --memory 1Gi \
    --cpu 1 \
    --port 8091 \
    --set-env-vars "OLLAMA_URL=https://ollama.agourakis.med.br,CHROMA_URL=https://chroma.agourakis.med.br,ENVIRONMENT=production,LOG_LEVEL=INFO,API_TOKEN=darwin_MCP_2025_PERMANENT_TOKEN_FOR_CLAUDE" \
    --quiet

# Cleanup
rm -f Dockerfile

BACKEND_URL=$(gcloud run services describe ${BACKEND_SERVICE} --region ${REGION} --format 'value(status.url)')

echo ""
echo -e "${GREEN}✅ Backend deployed!${NC}"
echo -e "${GREEN}   URL: ${BACKEND_URL}${NC}"

cd ..

# Deploy Frontend
echo ""
echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo -e "${BLUE}  Deploying Frontend to Cloud Run${NC}"
echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo ""

cd frontend

echo -e "${YELLOW}Building and deploying ${FRONTEND_SERVICE}...${NC}"

# Set backend URL in frontend env
cat > .env.production <<EOF
NEXT_PUBLIC_API_URL=${BACKEND_URL}
NEXT_PUBLIC_OLLAMA_URL=https://ollama.agourakis.med.br
EOF

gcloud run deploy ${FRONTEND_SERVICE} \
    --source . \
    --region ${REGION} \
    --platform managed \
    --allow-unauthenticated \
    --min-instances 0 \
    --max-instances 2 \
    --memory 512Mi \
    --cpu 1 \
    --port 3000 \
    --quiet

FRONTEND_URL=$(gcloud run services describe ${FRONTEND_SERVICE} --region ${REGION} --format 'value(status.url)')

echo ""
echo -e "${GREEN}✅ Frontend deployed!${NC}"
echo -e "${GREEN}   URL: ${FRONTEND_URL}${NC}"

cd ..

# Summary
echo ""
echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo -e "${GREEN}  🎉 Deployment Complete!${NC}"
echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo ""
echo -e "${GREEN}📊 Services:${NC}"
echo -e "   Backend:  ${BACKEND_URL}"
echo -e "   Frontend: ${FRONTEND_URL}"
echo ""
echo -e "${GREEN}🏠 Local AI (via Cloudflare):${NC}"
echo -e "   Ollama:   https://ollama.agourakis.med.br"
echo -e "   ChromaDB: https://chroma.agourakis.med.br"
echo ""
echo -e "${YELLOW}⚠️  Next steps:${NC}"
echo -e "   1. Update CORS in backend to allow: ${FRONTEND_URL}"
echo -e "   2. Test frontend → backend → ollama chain"
echo -e "   3. Configure custom domain (optional)"
echo ""
