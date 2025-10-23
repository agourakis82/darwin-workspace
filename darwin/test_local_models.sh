#!/bin/bash

# Script para Testar Modelos Locais DARWIN
# Execute com: bash test_local_models.sh

echo "╔═══════════════════════════════════════════════════════╗"
echo "║      🧪 DARWIN Local Models - Quick Test Suite      ║"
echo "╚═══════════════════════════════════════════════════════╝"
echo ""

API_URL="http://localhost:8091"

# Cores
GREEN='\033[0;32m'
RED='\033[0;31m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

test_endpoint() {
    local name=$1
    local endpoint=$2
    local data=$3

    echo -n "Testing $name... "

    response=$(curl -s -w "\n%{http_code}" -X POST "$API_URL$endpoint" \
        -H "Content-Type: application/json" \
        -d "$data")

    http_code=$(echo "$response" | tail -1)
    body=$(echo "$response" | head -n -1)

    if [ "$http_code" = "200" ]; then
        echo -e "${GREEN}✅ OK${NC}"
        echo "   Response: $(echo $body | jq -r '.content' 2>/dev/null | head -c 80)..."
    else
        echo -e "${RED}❌ FAILED (HTTP $http_code)${NC}"
    fi
    echo ""
}

echo -e "${BLUE}1. Testing API Health${NC}"
curl -s "$API_URL/health" | jq -r '.status' 2>/dev/null || echo "❌ Health check failed"
echo ""

echo -e "${BLUE}2. Listing Available Models${NC}"
curl -s "$API_URL/api/v1/ai/models" | jq -r '.models[]' 2>/dev/null || echo "❌ Models list failed"
echo ""

echo -e "${BLUE}3. Testing Specialized Endpoints${NC}"
echo ""

test_endpoint "Biomaterials Expert" "/api/v1/ai/biomaterials" \
    '{"query": "What are optimal KEC metrics for bone scaffolds?", "max_tokens": 100}'

test_endpoint "Medical Expert" "/api/v1/ai/medical" \
    '{"query": "Differential diagnosis for chest pain", "max_tokens": 100}'

test_endpoint "Code Generator" "/api/v1/ai/code" \
    '{"task": "Calculate spectral entropy", "language": "python", "max_tokens": 100}'

test_endpoint "Auto Router" "/api/v1/ai/auto" \
    '{"query": "Explain quantum coherence", "max_tokens": 100}'

echo -e "${BLUE}4. Testing Web Chat Interface${NC}"
chat_test=$(curl -s "$API_URL/chat" | grep -o '<title>' | head -1)
if [ -n "$chat_test" ]; then
    echo -e "${GREEN}✅ Web Chat Available${NC}"
    echo "   Access at: http://localhost:8091/chat"
else
    echo -e "${RED}❌ Web Chat Not Available${NC}"
fi
echo ""

echo -e "${BLUE}5. Testing Ollama Connection${NC}"
ollama_test=$(curl -s http://localhost:11434/api/tags | jq -r '.models | length' 2>/dev/null)
if [ -n "$ollama_test" ]; then
    echo -e "${GREEN}✅ Ollama Running ($ollama_test models loaded)${NC}"
else
    echo -e "${RED}❌ Ollama Not Available${NC}"
fi
echo ""

echo "╔═══════════════════════════════════════════════════════╗"
echo "║                 Tests Complete! 🎉                   ║"
echo "╚═══════════════════════════════════════════════════════╝"
echo ""
echo "📖 Documentation:"
echo "   • Full Guide: darwin/docs/DARWIN_LOCAL_MODELS_SUITE.md"
echo "   • Web Chat: darwin/docs/WEB_CHAT_GUIDE.md"
echo "   • API Guide: darwin/docs/AI_MODELS_API_GUIDE.md"
echo "   • Testing: darwin/docs/TESTING_GUIDE.md"
echo ""
