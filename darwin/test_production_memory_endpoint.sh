#!/bin/bash
# Test script for production memory endpoint
# Tests the full chain from MCP server to backend

set -e

echo "========================================="
echo "DARWIN Production Memory Endpoint Test"
echo "========================================="
echo ""

# Colors
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
CYAN='\033[0;36m'
NC='\033[0m' # No Color

# Configuration
MCP_PUBLIC="https://mcp-public.agourakis.med.br"
BACKEND_API="https://api.agourakis.med.br"

echo -e "${CYAN}Test Configuration:${NC}"
echo "  MCP Public: $MCP_PUBLIC"
echo "  Backend API: $BACKEND_API"
echo ""

# Test 1: MCP Server Health
echo -e "${CYAN}Test 1: MCP Server Health${NC}"
HTTP_CODE=$(curl -k -s -o /dev/null -w "%{http_code}" "$MCP_PUBLIC/health")
if [ "$HTTP_CODE" == "200" ]; then
    echo -e "${GREEN}✅ PASS${NC} - MCP server is healthy (HTTP $HTTP_CODE)"
else
    echo -e "${RED}❌ FAIL${NC} - MCP server returned HTTP $HTTP_CODE"
fi
echo ""

# Test 2: Backend API Health
echo -e "${CYAN}Test 2: Backend API Health${NC}"
HTTP_CODE=$(curl -k -s -o /dev/null -w "%{http_code}" "$BACKEND_API/health" -m 10)
if [ "$HTTP_CODE" == "200" ] || [ "$HTTP_CODE" == "401" ]; then
    echo -e "${GREEN}✅ PASS${NC} - Backend API is responding (HTTP $HTTP_CODE)"
elif [ "$HTTP_CODE" == "504" ] || [ "$HTTP_CODE" == "000" ]; then
    echo -e "${RED}❌ FAIL${NC} - Backend API timeout or unreachable (HTTP $HTTP_CODE)"
    echo -e "${YELLOW}⚠️  Backend Python service may not be running${NC}"
else
    echo -e "${YELLOW}⚠️  WARNING${NC} - Backend returned HTTP $HTTP_CODE"
fi
echo ""

# Test 3: Backend Memory Save Endpoint Direct
echo -e "${CYAN}Test 3: Backend /api/v1/memory/save (Direct)${NC}"
RESPONSE=$(curl -k -s -X POST "$BACKEND_API/api/v1/memory/save" \
    -H "Content-Type: application/json" \
    -d '{"content":"test","title":"test","platform":"test","domain":"general","tags":["test"]}' \
    -w "\nHTTP_CODE:%{http_code}" \
    -m 10)

HTTP_CODE=$(echo "$RESPONSE" | grep "HTTP_CODE:" | cut -d':' -f2)
BODY=$(echo "$RESPONSE" | grep -v "HTTP_CODE:")

if [ "$HTTP_CODE" == "200" ]; then
    echo -e "${GREEN}✅ PASS${NC} - Memory save endpoint works! (HTTP $HTTP_CODE)"
    echo "Response: $BODY"
elif [ "$HTTP_CODE" == "404" ]; then
    echo -e "${RED}❌ FAIL${NC} - Endpoint not found (HTTP 404)"
    echo -e "${YELLOW}⚠️  Route /api/v1/memory/save is not registered in backend${NC}"
elif [ "$HTTP_CODE" == "504" ] || [ "$HTTP_CODE" == "000" ]; then
    echo -e "${RED}❌ FAIL${NC} - Backend timeout (HTTP $HTTP_CODE)"
    echo -e "${YELLOW}⚠️  Backend Python service is not responding${NC}"
else
    echo -e "${YELLOW}⚠️  WARNING${NC} - HTTP $HTTP_CODE"
    echo "Response: $BODY"
fi
echo ""

# Test 4: MCP Execute Endpoint
echo -e "${CYAN}Test 4: MCP /execute/darwin_save_memory${NC}"
RESPONSE=$(curl -k -s -X POST "$MCP_PUBLIC/execute/darwin_save_memory" \
    -H "Content-Type: application/json" \
    -d '{"content":"test via MCP","title":"MCP test","platform":"test","domain":"general","tags":["mcp","test"]}' \
    -w "\nHTTP_CODE:%{http_code}" \
    -m 15)

HTTP_CODE=$(echo "$RESPONSE" | grep "HTTP_CODE:" | cut -d':' -f2)
BODY=$(echo "$RESPONSE" | grep -v "HTTP_CODE:")

if [ "$HTTP_CODE" == "200" ]; then
    echo -e "${GREEN}✅ PASS${NC} - MCP execute endpoint works! (HTTP $HTTP_CODE)"
    echo "Response: ${BODY:0:200}"
elif [ "$HTTP_CODE" == "404" ]; then
    echo -e "${RED}❌ FAIL${NC} - MCP endpoint not found (HTTP 404)"
    echo -e "${YELLOW}⚠️  TypeScript server may not have this route registered${NC}"
else
    echo -e "${YELLOW}⚠️  WARNING${NC} - HTTP $HTTP_CODE"
    echo "Response: ${BODY:0:200}"
fi
echo ""

# Test 5: Check OpenAPI Spec
echo -e "${CYAN}Test 5: Backend OpenAPI Spec Check${NC}"
if curl -k -s "$BACKEND_API/openapi.json" -m 10 | grep -q "\"$memory\""; then
    echo -e "${GREEN}✅ PASS${NC} - Memory endpoints found in OpenAPI spec"
else
    echo -e "${YELLOW}⚠️  INFO${NC} - Could not verify OpenAPI spec (may timeout or be inaccessible)"
fi
echo ""

# Summary
echo "========================================="
echo -e "${CYAN}Summary${NC}"
echo "========================================="
echo ""
echo -e "${YELLOW}Next Steps:${NC}"
echo "1. If backend is timing out (504), restart the Python backend service"
echo "2. If endpoint is 404, verify memory router is loaded in the active main.py"
echo "3. Check backend logs for router initialization messages"
echo "4. Ensure ChromaDB service is running"
echo ""
echo "To check which main.py is active, look at:"
echo "  - ENVIRONMENT variable (production = main_cloud.py, else = main.py)"
echo "  - Backend startup logs"
echo ""



