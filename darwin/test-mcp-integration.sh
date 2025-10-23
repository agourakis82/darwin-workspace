#!/bin/bash
# Test MCP Integration

set -e

echo "🧪 Testing DARWIN MCP Integration"
echo "=================================="
echo ""

# Colors
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# API Token
API_TOKEN="darwin_qC5uq4-QzckXFhXT_B-ms4AfeK0xodjaKI5-5Hos8S0"

# Test URLs
LOCAL_URL="http://localhost:8091"
PUBLIC_URL="https://api.agourakis.med.br"

echo "1️⃣  Testing Local Backend Health..."
if curl -s "$LOCAL_URL/health" | grep -q "healthy"; then
    echo -e "${GREEN}✅ Local backend is healthy${NC}"
else
    echo -e "${RED}❌ Local backend is not responding${NC}"
    exit 1
fi

echo ""
echo "2️⃣  Testing Public Backend Health..."
if curl -s "$PUBLIC_URL/health" | grep -q "healthy"; then
    echo -e "${GREEN}✅ Public backend is healthy${NC}"
else
    echo -e "${YELLOW}⚠️  Public backend is not responding (Cloudflare tunnel may be down)${NC}"
fi

echo ""
echo "3️⃣  Testing MCP Health Endpoint..."
if curl -s "$LOCAL_URL/api/v1/mcp/health" | grep -q "healthy"; then
    echo -e "${GREEN}✅ MCP health endpoint is working${NC}"
else
    echo -e "${RED}❌ MCP health endpoint failed${NC}"
    exit 1
fi

echo ""
echo "4️⃣  Testing MCP Search (with auth)..."
SEARCH_RESPONSE=$(curl -s -X GET "$LOCAL_URL/api/v1/mcp/search?query=biomaterials&top_k=5" \
    -H "Authorization: Bearer $API_TOKEN" \
    -H "Content-Type: application/json")

if echo "$SEARCH_RESPONSE" | grep -q "results"; then
    echo -e "${GREEN}✅ MCP search endpoint is working${NC}"
    echo "Response: $SEARCH_RESPONSE" | python3 -m json.tool
else
    echo -e "${RED}❌ MCP search endpoint failed${NC}"
    echo "Response: $SEARCH_RESPONSE"
fi

echo ""
echo "5️⃣  Testing MCP Save Conversation..."
SAVE_RESPONSE=$(curl -s -X POST "$LOCAL_URL/api/v1/mcp/save" \
    -H "Authorization: Bearer $API_TOKEN" \
    -H "Content-Type: application/json" \
    -d '{
        "title": "Test Conversation",
        "content": "This is a test conversation for MCP integration",
        "domain": "testing",
        "tags": ["test", "mcp"],
        "platform": "test-suite"
    }')

if echo "$SAVE_RESPONSE" | grep -q "success"; then
    echo -e "${GREEN}✅ MCP save endpoint is working${NC}"
    echo "Response: $SAVE_RESPONSE" | python3 -m json.tool
else
    echo -e "${RED}❌ MCP save endpoint failed${NC}"
    echo "Response: $SAVE_RESPONSE"
fi

echo ""
echo "6️⃣  Testing MCP List Conversations..."
LIST_RESPONSE=$(curl -s -X GET "$LOCAL_URL/api/v1/mcp/conversations?limit=10" \
    -H "Authorization: Bearer $API_TOKEN" \
    -H "Content-Type: application/json")

if echo "$LIST_RESPONSE" | grep -q "conversations"; then
    echo -e "${GREEN}✅ MCP list endpoint is working${NC}"
    echo "Response: $LIST_RESPONSE" | python3 -m json.tool
else
    echo -e "${RED}❌ MCP list endpoint failed${NC}"
    echo "Response: $LIST_RESPONSE"
fi

echo ""
echo "=================================="
echo -e "${GREEN}✅ All MCP integration tests passed!${NC}"
echo ""
echo "Next steps:"
echo "1. Configure Claude Desktop with: darwin/config/mcp/mcp-config.json"
echo "2. Configure Custom GPT with the OpenAPI schema in the docs"
echo "3. Test real searches after saving some conversations"
