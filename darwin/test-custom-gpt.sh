#!/bin/bash
# Test Custom GPT Integration

set -e

echo "🤖 Testing DARWIN Custom GPT Integration"
echo "========================================="
echo ""

# Colors
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# API Token
API_TOKEN="darwin_qC5uq4-QzckXFhXT_B-ms4AfeK0xodjaKI5-5Hos8S0"

# Test URL (Custom GPT uses public URL)
PUBLIC_URL="https://api.agourakis.med.br"

echo "1️⃣  Testing Public API Accessibility..."
if curl -s "$PUBLIC_URL/health" | grep -q "healthy"; then
    echo -e "${GREEN}✅ Public API is accessible${NC}"
else
    echo -e "${RED}❌ Public API is not accessible${NC}"
    echo "Make sure Cloudflare tunnel is running!"
    exit 1
fi

echo ""
echo "2️⃣  Testing Custom GPT Search Endpoint..."
SEARCH_RESPONSE=$(curl -s -X POST "$PUBLIC_URL/api/v1/custom-gpt/search" \
    -H "Authorization: Bearer $API_TOKEN" \
    -H "Content-Type: application/json" \
    -d '{
        "query": "biomaterials scaffold",
        "top_k": 5
    }')

if echo "$SEARCH_RESPONSE" | grep -q "results"; then
    echo -e "${GREEN}✅ Custom GPT search endpoint is working${NC}"
    echo "Response: $SEARCH_RESPONSE" | python3 -m json.tool | head -30
else
    echo -e "${RED}❌ Custom GPT search endpoint failed${NC}"
    echo "Response: $SEARCH_RESPONSE"
fi

echo ""
echo "3️⃣  Testing with different query..."
SEARCH_RESPONSE_2=$(curl -s -X POST "$PUBLIC_URL/api/v1/custom-gpt/search" \
    -H "Authorization: Bearer $API_TOKEN" \
    -H "Content-Type: application/json" \
    -d '{
        "query": "machine learning AI research",
        "top_k": 3
    }')

if echo "$SEARCH_RESPONSE_2" | grep -q "results"; then
    echo -e "${GREEN}✅ Second search query successful${NC}"
    echo "Response: $SEARCH_RESPONSE_2" | python3 -m json.tool | head -30
else
    echo -e "${YELLOW}⚠️  Second search query returned unexpected format${NC}"
fi

echo ""
echo "4️⃣  Testing OpenAPI Spec Endpoint..."
if curl -s "$PUBLIC_URL/openapi.json" | grep -q "openapi"; then
    echo -e "${GREEN}✅ OpenAPI spec is accessible${NC}"
else
    echo -e "${RED}❌ OpenAPI spec is not accessible${NC}"
fi

echo ""
echo "========================================="
echo -e "${GREEN}✅ Custom GPT integration tests completed!${NC}"
echo ""
echo "Next steps:"
echo "1. Go to https://chat.openai.com/gpts/editor"
echo "2. Create new GPT and paste the schema from openapi.json"
echo "3. Configure authentication with Bearer token"
echo "4. Test with: 'Search for conversations about biomaterials'"
