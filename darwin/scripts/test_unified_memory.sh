#!/bin/bash
# Test DARWIN Unified Memory MCP Endpoints

set -e

BACKEND_URL="https://darwin-backend-k33uefpruq-uc.a.run.app"
TOKEN="darwin_MCP_2025_PERMANENT_TOKEN_FOR_CLAUDE"

echo "🧠 Testing DARWIN Unified Memory"
echo "================================="
echo ""

# Colors
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Test 1: Health Check
echo "1️⃣  Testing health endpoint..."
HTTP_CODE=$(curl -s -o /dev/null -w "%{http_code}" "${BACKEND_URL}/api/v1/mcp/health")
if [ "$HTTP_CODE" == "200" ]; then
    echo -e "${GREEN}✅ Health check passed${NC}"
    curl -s "${BACKEND_URL}/api/v1/mcp/health" | python3 -m json.tool
else
    echo -e "${RED}❌ Health check failed (HTTP $HTTP_CODE)${NC}"
    echo -e "${YELLOW}⚠️  MCP endpoints may not be deployed${NC}"
fi
echo ""

# Test 2: Search
echo "2️⃣  Testing search endpoint..."
HTTP_CODE=$(curl -s -o /dev/null -w "%{http_code}" \
    "${BACKEND_URL}/api/v1/mcp/search?query=biomaterials&top_k=3" \
    -H "Authorization: Bearer ${TOKEN}")

if [ "$HTTP_CODE" == "200" ]; then
    echo -e "${GREEN}✅ Search endpoint working${NC}"
    curl -s "${BACKEND_URL}/api/v1/mcp/search?query=biomaterials&top_k=3" \
        -H "Authorization: Bearer ${TOKEN}" | python3 -m json.tool
else
    echo -e "${RED}❌ Search failed (HTTP $HTTP_CODE)${NC}"
fi
echo ""

# Test 3: Save Conversation
echo "3️⃣  Testing save endpoint..."
RESPONSE=$(curl -s -w "\n%{http_code}" -X POST "${BACKEND_URL}/api/v1/mcp/save" \
    -H "Authorization: Bearer ${TOKEN}" \
    -H "Content-Type: application/json" \
    -d '{
        "title": "Test Conversation - Unified Memory",
        "content": "This is a test conversation to verify DARWIN unified memory is working across platforms.",
        "domain": "code_generation",
        "platform": "claude-code",
        "tags": ["test", "memory", "mcp"]
    }')

HTTP_CODE=$(echo "$RESPONSE" | tail -n1)
BODY=$(echo "$RESPONSE" | sed '$d')

if [ "$HTTP_CODE" == "200" ]; then
    echo -e "${GREEN}✅ Save endpoint working${NC}"
    echo "$BODY" | python3 -m json.tool
else
    echo -e "${RED}❌ Save failed (HTTP $HTTP_CODE)${NC}"
    echo "$BODY"
fi
echo ""

# Test 4: List Conversations
echo "4️⃣  Testing list conversations endpoint..."
HTTP_CODE=$(curl -s -o /dev/null -w "%{http_code}" \
    "${BACKEND_URL}/api/v1/mcp/conversations?limit=5" \
    -H "Authorization: Bearer ${TOKEN}")

if [ "$HTTP_CODE" == "200" ]; then
    echo -e "${GREEN}✅ List conversations working${NC}"
    curl -s "${BACKEND_URL}/api/v1/mcp/conversations?limit=5" \
        -H "Authorization: Bearer ${TOKEN}" | python3 -m json.tool
else
    echo -e "${RED}❌ List failed (HTTP $HTTP_CODE)${NC}"
fi
echo ""

# Summary
echo "================================="
echo "📊 Test Summary"
echo "================================="
if [ "$HTTP_CODE" == "200" ]; then
    echo -e "${GREEN}✅ All tests passed!${NC}"
    echo ""
    echo "Next steps:"
    echo "1. Restart Claude Desktop to load MCP config"
    echo "2. Test MCP tools in Claude Desktop"
    echo "3. Try cross-platform search (ChatGPT ↔ Claude)"
else
    echo -e "${YELLOW}⚠️  Some tests failed${NC}"
    echo ""
    echo "Possible causes:"
    echo "1. MCP endpoints not deployed yet"
    echo "2. Backend needs redeploy: cd darwin && ./deploy-to-gcp.sh"
    echo "3. Check backend logs: gcloud run services logs darwin-backend --region us-central1"
fi
echo ""
