#!/bin/bash
#
# 💾 Salvar Conversa do Claude Code no DARWIN
# Uso: ./save_conversation.sh "Título" "Conteúdo" [tags...]
#

BACKEND="https://darwin-backend-862291807500.us-central1.run.app"
TOKEN="darwin_MCP_2025_PERMANENT_TOKEN_FOR_CLAUDE"

# Colors
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
NC='\033[0m'

if [ $# -lt 2 ]; then
    echo -e "${RED}Uso: $0 \"Título\" \"Conteúdo\" [tag1] [tag2] ...${NC}"
    echo ""
    echo "Exemplo:"
    echo "  $0 \"Implementação da Memória\" \"Implementamos a memória unificada...\" memoria darwin codigo"
    exit 1
fi

TITLE="$1"
CONTENT="$2"
shift 2

# Parse tags
TAGS=""
for tag in "$@"; do
    if [ -z "$TAGS" ]; then
        TAGS="\"$tag\""
    else
        TAGS="$TAGS, \"$tag\""
    fi
done

if [ -z "$TAGS" ]; then
    TAGS="\"claude-code\", \"auto-saved\""
else
    TAGS="$TAGS, \"claude-code\", \"auto-saved\""
fi

# Create JSON payload
JSON_PAYLOAD=$(cat <<EOF
{
    "title": "$TITLE",
    "content": "$CONTENT",
    "domain": "code_generation",
    "platform": "claude-code",
    "tags": [$TAGS]
}
EOF
)

echo -e "${YELLOW}💾 Salvando conversa no DARWIN...${NC}"
echo ""

RESPONSE=$(curl -s -X POST "${BACKEND}/api/v1/mcp/save-gcs" \
  -H "Authorization: Bearer ${TOKEN}" \
  -H "Content-Type: application/json" \
  -d "$JSON_PAYLOAD")

# Check if successful
if echo "$RESPONSE" | grep -q "success"; then
    CONV_ID=$(echo "$RESPONSE" | python3 -c "import sys, json; print(json.load(sys.stdin)['conversation_id'])")
    echo -e "${GREEN}✅ Conversa salva com sucesso!${NC}"
    echo ""
    echo -e "ID: ${YELLOW}${CONV_ID}${NC}"
    echo ""
    echo -e "${GREEN}Agora você pode buscar esta conversa em:${NC}"
    echo "  • Claude Code (este terminal)"
    echo "  • Claude Desktop (após configurar MCP)"
    echo "  • ChatGPT (após configurar Actions)"
else
    echo -e "${RED}❌ Erro ao salvar conversa${NC}"
    echo "$RESPONSE" | python3 -m json.tool
    exit 1
fi
