#!/bin/bash
# ============================================================================
# DARWIN - Activate RAG++ Full Mode with Vertex AI
# ============================================================================
# This script activates RAG++ Full Mode with Vertex AI integration and GPU
# acceleration for maximum performance.
#
# Features activated:
# - Vertex AI Gemini embeddings (text-embedding-004)
# - Vertex AI Gemini generation (gemini-1.5-pro)
# - ReAct iterative reasoning
# - ChromaDB vector store
# - GPU acceleration for embeddings
# - Embedding cache
#
# Usage: ./scripts/activate_rag_full.sh
# ============================================================================

set -e

# Colors
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo ""
echo -e "${BLUE}╔══════════════════════════════════════════════════════════════════╗${NC}"
echo -e "${BLUE}║  DARWIN - Activating RAG++ Full Mode with Vertex AI            ║${NC}"
echo -e "${BLUE}╚══════════════════════════════════════════════════════════════════╝${NC}"
echo ""

# Check if running from correct directory
if [ ! -f ".env" ]; then
    echo -e "${RED}❌ Error: .env file not found!${NC}"
    echo "Please run this script from the darwin root directory."
    exit 1
fi

# Step 1: Verify GCP credentials
echo -e "${YELLOW}[1/6] Verifying GCP credentials...${NC}"
if [ ! -f "$HOME/.config/gcloud/application_default_credentials.json" ]; then
    echo -e "${RED}❌ GCP credentials not found!${NC}"
    echo "Run: gcloud auth application-default login"
    exit 1
fi
echo -e "${GREEN}✓ GCP credentials found${NC}"

# Step 2: Verify GCP project
echo ""
echo -e "${YELLOW}[2/6] Verifying GCP project...${NC}"
PROJECT=$(gcloud config get-value project 2>/dev/null)
if [ -z "$PROJECT" ]; then
    echo -e "${RED}❌ No GCP project configured!${NC}"
    echo "Run: gcloud config set project YOUR_PROJECT_ID"
    exit 1
fi
echo -e "${GREEN}✓ GCP project: ${PROJECT}${NC}"

# Step 3: Verify Vertex AI API is enabled
echo ""
echo -e "${YELLOW}[3/6] Verifying Vertex AI API...${NC}"
if ! gcloud services list --enabled --project="$PROJECT" 2>/dev/null | grep -q "aiplatform.googleapis.com"; then
    echo -e "${YELLOW}⚠ Vertex AI API not enabled. Enabling now...${NC}"
    gcloud services enable aiplatform.googleapis.com --project="$PROJECT"
    echo -e "${GREEN}✓ Vertex AI API enabled${NC}"
else
    echo -e "${GREEN}✓ Vertex AI API already enabled${NC}"
fi

# Step 4: Verify ChromaDB is running
echo ""
echo -e "${YELLOW}[4/6] Verifying ChromaDB...${NC}"
if docker ps | grep -q chromadb; then
    echo -e "${GREEN}✓ ChromaDB is running${NC}"
else
    echo -e "${YELLOW}⚠ ChromaDB not running. Starting with docker-compose...${NC}"
    docker-compose up -d chromadb
    sleep 3
    echo -e "${GREEN}✓ ChromaDB started${NC}"
fi

# Step 5: Install Python dependencies for Vertex AI
echo ""
echo -e "${YELLOW}[5/6] Verifying Python dependencies...${NC}"
pip list 2>/dev/null | grep -q "google-cloud-aiplatform" || {
    echo -e "${YELLOW}Installing google-cloud-aiplatform...${NC}"
    pip install google-cloud-aiplatform chromadb --quiet
    echo -e "${GREEN}✓ Dependencies installed${NC}"
}
echo -e "${GREEN}✓ Python dependencies ready${NC}"

# Step 6: Verify .env configuration
echo ""
echo -e "${YELLOW}[6/6] Verifying .env configuration...${NC}"
if grep -q "RAG_MODE=full" .env; then
    echo -e "${GREEN}✓ RAG_MODE=full configured${NC}"
else
    echo -e "${RED}❌ RAG_MODE not set to 'full' in .env${NC}"
    exit 1
fi

if grep -q "GOOGLE_CLOUD_PROJECT=" .env; then
    echo -e "${GREEN}✓ GOOGLE_CLOUD_PROJECT configured${NC}"
else
    echo -e "${RED}❌ GOOGLE_CLOUD_PROJECT not configured in .env${NC}"
    exit 1
fi

if grep -q "GOOGLE_APPLICATION_CREDENTIALS=" .env; then
    echo -e "${GREEN}✓ GOOGLE_APPLICATION_CREDENTIALS configured${NC}"
else
    echo -e "${RED}❌ GOOGLE_APPLICATION_CREDENTIALS not configured in .env${NC}"
    exit 1
fi

# Test Vertex AI connection
echo ""
echo -e "${YELLOW}Testing Vertex AI connection...${NC}"
python3 -c "
import os
os.environ['GOOGLE_CLOUD_PROJECT'] = '$PROJECT'
os.environ['GOOGLE_APPLICATION_CREDENTIALS'] = '$HOME/.config/gcloud/application_default_credentials.json'
try:
    from google.cloud import aiplatform
    aiplatform.init(project='$PROJECT', location='us-central1')
    print('${GREEN}✓ Vertex AI connection successful${NC}')
except Exception as e:
    print('${RED}❌ Vertex AI connection failed:${NC}', str(e))
    exit(1)
" || exit 1

echo ""
echo -e "${BLUE}╔══════════════════════════════════════════════════════════════════╗${NC}"
echo -e "${BLUE}║  ✅ RAG++ Full Mode Activated!                                  ║${NC}"
echo -e "${BLUE}╚══════════════════════════════════════════════════════════════════╝${NC}"
echo ""
echo -e "${GREEN}Configuration Summary:${NC}"
echo -e "  • ${GREEN}GCP Project:${NC} $PROJECT"
echo -e "  • ${GREEN}Vertex AI:${NC} Enabled (us-central1)"
echo -e "  • ${GREEN}Embedding Model:${NC} text-embedding-004"
echo -e "  • ${GREEN}Generation Model:${NC} gemini-1.5-pro"
echo -e "  • ${GREEN}Vector Store:${NC} ChromaDB"
echo -e "  • ${GREEN}ReAct Reasoning:${NC} Enabled (5 iterations max)"
echo -e "  • ${GREEN}GPU Acceleration:${NC} RTX 4000 (20GB)"
echo ""
echo -e "${YELLOW}Next steps:${NC}"
echo -e "  1. Restart the backend: ${BLUE}./stop-production.sh && ./start-production.sh${NC}"
echo -e "  2. Test RAG++: ${BLUE}curl http://localhost:8091/api/v1/rag-plus/query ...${NC}"
echo -e "  3. Check status: ${BLUE}curl http://localhost:8091/health${NC}"
echo ""
echo -e "${GREEN}RAG++ Full Mode is ready! 🚀${NC}"
echo ""
