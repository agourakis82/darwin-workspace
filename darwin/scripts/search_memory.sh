#!/bin/bash
#
# 🔍 Buscar na Memória DARWIN
# Uso: ./search_memory.sh "query" [top_k]
#

BACKEND="https://darwin-backend-862291807500.us-central1.run.app"
TOKEN="darwin_MCP_2025_PERMANENT_TOKEN_FOR_CLAUDE"

# Colors
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

if [ $# -lt 1 ]; then
    echo -e "${RED}Uso: $0 \"query\" [top_k]${NC}"
    echo ""
    echo "Exemplo:"
    echo "  $0 \"memoria unificada\""
    echo "  $0 \"darwin\" 10"
    exit 1
fi

QUERY="$1"
TOP_K="${2:-5}"

# URL encode query
QUERY_ENCODED=$(python3 -c "import urllib.parse; print(urllib.parse.quote('$QUERY'))")

echo -e "${BLUE}🔍 Buscando na memória DARWIN...${NC}"
echo -e "${YELLOW}Query:${NC} $QUERY"
echo -e "${YELLOW}Top K:${NC} $TOP_K"
echo ""

RESPONSE=$(curl -s "${BACKEND}/api/v1/mcp/search-gcs?query=${QUERY_ENCODED}&top_k=${TOP_K}" \
  -H "Authorization: Bearer ${TOKEN}")

# Parse and display results
TOTAL=$(echo "$RESPONSE" | python3 -c "import sys, json; print(json.load(sys.stdin).get('total_results', 0))")

if [ "$TOTAL" -eq 0 ]; then
    echo -e "${YELLOW}⚠️  Nenhuma conversa encontrada${NC}"
    exit 0
fi

echo -e "${GREEN}✅ Encontradas $TOTAL conversa(s):${NC}"
echo ""

# Display results nicely
echo "$RESPONSE" | python3 -c "
import sys, json
data = json.load(sys.stdin)
for i, result in enumerate(data.get('results', []), 1):
    print(f\"{'─' * 60}\")
    print(f\"📝 Conversa {i}: {result['title']}\")
    print(f\"ID: {result['id']}\")
    print(f\"Platform: {result['platform']} | Domain: {result['domain']}\")
    print(f\"Score: {result['score']:.2f}\")
    print(f\"Tags: {', '.join(result['tags'])}\")
    print(f\"\nConteúdo (preview):\")
    print(result['content'][:200] + '...' if len(result['content']) > 200 else result['content'])
    print()
print(f\"{'─' * 60}\")
"
