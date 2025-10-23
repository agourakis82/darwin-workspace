#!/bin/bash
# ════════════════════════════════════════════════════════════════
# 🧪 Testar URLs Públicas Darwin via Cloudflare
# ════════════════════════════════════════════════════════════════

echo "════════════════════════════════════════════════════════════════"
echo "🧪 Testando URLs Públicas Darwin via Cloudflare"
echo "════════════════════════════════════════════════════════════════"
echo ""
echo "📅 $(date)"
echo "🌐 Domínio: agourakis.med.br"
echo ""
echo "════════════════════════════════════════════════════════════════"

# Função para testar URL
test_url() {
    local name="$1"
    local url="$2"
    local endpoint="$3"
    
    echo ""
    echo "🔍 $name"
    echo "   URL: $url$endpoint"
    
    http_code=$(curl -s -o /dev/null -w "%{http_code}" -m 10 "$url$endpoint" 2>/dev/null)
    
    if [ "$http_code" = "200" ]; then
        echo "   ✅ Status: $http_code (OK)"
    elif [ "$http_code" = "000" ]; then
        echo "   ❌ Status: Timeout/Unreachable"
    else
        echo "   ⚠️  Status: $http_code"
    fi
}

# Testar cada serviço
test_url "🤖 Ollama LLM" "https://ollama.agourakis.med.br" "/api/tags"
test_url "🧠 ChromaDB Vector Store" "https://chroma.agourakis.med.br" "/api/v1/heartbeat"
test_url "🎯 Darwin RAG++ (GPT)" "https://gpt.agourakis.med.br" "/health"
test_url "🚀 Darwin API" "https://api.agourakis.med.br" "/health"
test_url "🌐 Darwin Web App" "https://app.agourakis.med.br" "/"
test_url "🔌 MCP Server" "https://mcp.agourakis.med.br" "/health"
test_url "🔌 MCP Local (RAG)" "https://mcp-local.agourakis.med.br" "/rag-local/status"
test_url "🔌 MCP Public" "https://mcp-public.agourakis.med.br" "/rag-local/status"

echo ""
echo "════════════════════════════════════════════════════════════════"
echo "✅ Testes concluídos!"
echo "════════════════════════════════════════════════════════════════"
echo ""
echo "📄 Para detalhes: cat URLS_PUBLICAS_CLOUDFLARE.md"
echo ""



