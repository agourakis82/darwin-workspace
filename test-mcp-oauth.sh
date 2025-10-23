#!/bin/bash
# Test MCP Server OAuth Endpoints

echo "🧪 Testing DARWIN MCP Server OAuth Endpoints"
echo "=============================================="
echo ""

echo "1. Testing OAuth Discovery Endpoint..."
curl -s https://mcp.agourakis.med.br/.well-known/oauth-authorization-server | python3 -m json.tool 2>&1 | head -10
echo ""

echo "2. Testing OpenID Configuration..."
curl -s https://mcp.agourakis.med.br/.well-known/openid-configuration | python3 -m json.tool 2>&1 | head -10
echo ""

echo "3. Testing Health Endpoint..."
curl -s https://mcp.agourakis.med.br/health | python3 -m json.tool
echo ""

echo "4. Testing Token Endpoint (client_credentials)..."
curl -s -X POST https://mcp.agourakis.med.br/oauth/token \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "grant_type=client_credentials&client_id=mcp-chatgpt-client&client_secret=darwin-mcp-secret-2024" \
  | python3 -m json.tool 2>&1 | head -10
echo ""

echo "5. Testing Direct LoadBalancer IP (should work)..."
curl -s http://192.168.3.207:8093/.well-known/oauth-authorization-server | python3 -m json.tool | head -10
echo ""

echo "✅ Test Complete!"
echo ""
echo "If #1-4 fail but #5 works, it's a Cloudflare cache issue."
echo "Wait 5-10 minutes or purge Cloudflare cache."

