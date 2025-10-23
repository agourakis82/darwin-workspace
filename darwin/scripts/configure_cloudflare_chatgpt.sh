#!/bin/bash

# Cloudflare ChatGPT MCP Configuration Script
# This script creates a WAF rule to allow ChatGPT access

set -e

echo "🔧 Cloudflare ChatGPT MCP Configuration"
echo "========================================"
echo ""

# Configuration
CF_API_TOKEN="${CF_API_TOKEN:-}"
CF_ZONE_NAME="agourakis.med.br"
CF_HOSTNAME="gpt.agourakis.med.br"

# Check if token is provided
if [ -z "$CF_API_TOKEN" ]; then
    echo "❌ Error: CF_API_TOKEN not set"
    echo ""
    echo "Usage:"
    echo "  export CF_API_TOKEN='your-cloudflare-api-token'"
    echo "  ./configure_cloudflare_chatgpt.sh"
    echo ""
    echo "To get an API token:"
    echo "  1. Go to https://dash.cloudflare.com/profile/api-tokens"
    echo "  2. Click 'Create Token'"
    echo "  3. Use 'Edit zone firewall' template"
    echo "  4. Select zone: agourakis.med.br"
    echo "  5. Copy the token"
    exit 1
fi

echo "1️⃣ Getting Zone ID for $CF_ZONE_NAME..."
ZONE_RESPONSE=$(curl -s -X GET "https://api.cloudflare.com/client/v4/zones?name=$CF_ZONE_NAME" \
    -H "Authorization: Bearer $CF_API_TOKEN" \
    -H "Content-Type: application/json")

ZONE_ID=$(echo "$ZONE_RESPONSE" | grep -o '"id":"[^"]*"' | head -1 | cut -d'"' -f4)

if [ -z "$ZONE_ID" ]; then
    echo "❌ Failed to get Zone ID"
    echo "Response: $ZONE_RESPONSE"
    exit 1
fi

echo "   ✅ Zone ID: $ZONE_ID"
echo ""

echo "2️⃣ Creating WAF rule to allow ChatGPT..."

# Rule expression to allow ChatGPT for gpt.agourakis.med.br
RULE_EXPRESSION="(http.host eq \"$CF_HOSTNAME\" and (http.user_agent contains \"ChatGPT\" or http.user_agent contains \"GPT\" or http.user_agent contains \"OpenAI\" or http.request.uri.path contains \"/api/v1/plugins\"))"

# Create the rule
RULE_RESPONSE=$(curl -s -X POST "https://api.cloudflare.com/client/v4/zones/$ZONE_ID/firewall/rules" \
    -H "Authorization: Bearer $CF_API_TOKEN" \
    -H "Content-Type: application/json" \
    --data "{
        \"action\": \"allow\",
        \"priority\": 1,
        \"paused\": false,
        \"description\": \"Allow ChatGPT MCP Connector\",
        \"filter\": {
            \"expression\": \"$RULE_EXPRESSION\",
            \"paused\": false
        }
    }")

# Check if rule was created
if echo "$RULE_RESPONSE" | grep -q '"success":true'; then
    RULE_ID=$(echo "$RULE_RESPONSE" | grep -o '"id":"[^"]*"' | head -1 | cut -d'"' -f4)
    echo "   ✅ WAF Rule created successfully!"
    echo "   Rule ID: $RULE_ID"
else
    echo "   ⚠️  Rule creation response:"
    echo "$RULE_RESPONSE" | python3 -m json.tool 2>/dev/null || echo "$RULE_RESPONSE"
fi
echo ""

echo "3️⃣ Testing configuration..."
sleep 3

# Test without User-Agent
echo "   Testing normal access..."
HTTP_CODE=$(curl -s -w "%{http_code}" -o /dev/null "https://$CF_HOSTNAME/api/v1/plugins")
if [ "$HTTP_CODE" = "200" ]; then
    echo "   ✅ Normal access: 200 OK"
else
    echo "   ⚠️  Normal access: $HTTP_CODE"
fi

# Test with ChatGPT User-Agent
echo "   Testing with ChatGPT User-Agent..."
HTTP_CODE=$(curl -s -w "%{http_code}" -o /dev/null -H "User-Agent: ChatGPT-User/1.0" "https://$CF_HOSTNAME/api/v1/plugins")
if [ "$HTTP_CODE" = "200" ]; then
    echo "   ✅ ChatGPT User-Agent: 200 OK"
else
    echo "   ⚠️  ChatGPT User-Agent: $HTTP_CODE (may take a few minutes to propagate)"
fi
echo ""

echo "======================================"
echo "✅ Configuration Complete!"
echo ""
echo "Next steps:"
echo "  1. Wait 2-3 minutes for rules to propagate"
echo "  2. Test again:"
echo "     curl -H 'User-Agent: ChatGPT-User/1.0' https://$CF_HOSTNAME/api/v1/plugins"
echo "  3. Configure in ChatGPT:"
echo "     URL: https://$CF_HOSTNAME/api/v1/plugins"
echo "     Auth: None"
echo "======================================"
