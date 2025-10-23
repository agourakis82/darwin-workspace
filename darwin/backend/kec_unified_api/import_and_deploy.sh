#!/bin/bash
# DARWIN RAG++ Deploy Script - Layers 1 & 2 Fixes
# Import new image and restart deployment

set -e

BLUE='\033[0;34m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo -e "${BLUE}==========================================${NC}"
echo -e "${BLUE}DARWIN RAG++ Deploy - Layers 1 & 2 Fixes${NC}"
echo -e "${BLUE}==========================================${NC}"
echo ""

echo -e "${YELLOW}1. Importing Darwin RAG image to K3s...${NC}"
if [ ! -f "/tmp/darwin-rag-latest.tar" ]; then
    echo -e "${RED}ERROR: /tmp/darwin-rag-latest.tar not found!${NC}"
    exit 1
fi

sudo k3s ctr images import /tmp/darwin-rag-latest.tar
echo -e "${GREEN}✅ Image imported${NC}"
echo ""

echo -e "${YELLOW}2. Restarting Darwin RAG API deployment...${NC}"
kubectl rollout restart deployment/darwin-rag-api -n darwin-rag
echo -e "${GREEN}✅ Deployment restarted${NC}"
echo ""

echo -e "${YELLOW}3. Waiting for pods to be ready (60s timeout)...${NC}"
kubectl wait --for=condition=ready pod -l app=darwin-rag-api -n darwin-rag --timeout=60s
echo -e "${GREEN}✅ Pods ready${NC}"
echo ""

echo -e "${YELLOW}4. Testing Layer 1 - Qdrant vectors_count...${NC}"
sleep 5  # Wait for API to be fully responsive
VECTORS=$(curl -s https://gpt.agourakis.med.br/rag-local/status | python3 -c "import sys, json; d = json.load(sys.stdin); print(d['health']['components']['qdrant']['vectors_count'])" 2>&1)

if [ "$VECTORS" == "10" ]; then
    echo -e "${GREEN}✅ Layer 1 SUCCESS: vectors_count = 10${NC}"
else
    echo -e "${YELLOW}⚠️  Layer 1: vectors_count = $VECTORS (expected 10)${NC}"
fi
echo ""

echo -e "${YELLOW}5. Testing Layer 2 - Query endpoint...${NC}"
QUERY_TEST=$(curl -s -X POST https://gpt.agourakis.med.br/rag-local/query \
  -H "Content-Type: application/json" \
  -d '{"query": "What are biomaterials?", "top_k": 3}' | python3 -c "import sys, json; d = json.load(sys.stdin); print('answer' in d and len(d.get('answer', '')) > 0)" 2>&1)

if [ "$QUERY_TEST" == "True" ]; then
    echo -e "${GREEN}✅ Layer 2 SUCCESS: Query endpoint working${NC}"
else
    echo -e "${YELLOW}⚠️  Layer 2: Query returned: $QUERY_TEST${NC}"
fi
echo ""

echo -e "${GREEN}==========================================${NC}"
echo -e "${GREEN}Deploy complete!${NC}"
echo -e "${GREEN}==========================================${NC}"
echo ""
echo "Next steps:"
echo "  • Update Custom GPT schema if needed"
echo "  • Test Custom GPT queries"
echo "  • Monitor Cloudflared stability"


