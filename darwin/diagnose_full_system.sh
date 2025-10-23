#!/bin/bash
# DARWIN - Full System Diagnostic
# Tests all layers and generates comprehensive report

set -e

# Colors
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
CYAN='\033[0;36m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Configuration
REPORT_FILE="darwin/DIAGNOSTIC_REPORT_$(date +%Y%m%d_%H%M%S).md"

# Initialize report
cat > "$REPORT_FILE" << 'EOF'
# DARWIN - Sistema Diagnostic Report

**Data**: $(date '+%Y-%m-%d %H:%M:%S')  
**Objetivo**: Diagnosticar estado completo do sistema DARWIN

---

## Resumo Executivo

EOF

echo -e "${CYAN}╔════════════════════════════════════════════════════════════════╗${NC}"
echo -e "${CYAN}║       DARWIN FULL SYSTEM DIAGNOSTIC                            ║${NC}"
echo -e "${CYAN}╚════════════════════════════════════════════════════════════════╝${NC}"
echo ""

# Track results
declare -A RESULTS
TOTAL_TESTS=0
PASSED_TESTS=0

# Helper function to test and record
test_endpoint() {
    local name="$1"
    local url="$2"
    local method="${3:-GET}"
    local data="${4:-}"
    local timeout="${5:-10}"
    
    TOTAL_TESTS=$((TOTAL_TESTS + 1))
    echo -e "${BLUE}Testing:${NC} $name"
    echo -e "  URL: $url"
    
    if [ "$method" = "POST" ]; then
        HTTP_CODE=$(curl -k -s -o /dev/null -w "%{http_code}" -X POST "$url" \
            -H "Content-Type: application/json" \
            -d "$data" \
            -m "$timeout" 2>/dev/null || echo "000")
    else
        HTTP_CODE=$(curl -k -s -o /dev/null -w "%{http_code}" "$url" -m "$timeout" 2>/dev/null || echo "000")
    fi
    
    if [ "$HTTP_CODE" = "200" ] || [ "$HTTP_CODE" = "401" ]; then
        echo -e "  ${GREEN}✅ PASS${NC} - HTTP $HTTP_CODE"
        RESULTS["$name"]="PASS:$HTTP_CODE"
        PASSED_TESTS=$((PASSED_TESTS + 1))
        return 0
    elif [ "$HTTP_CODE" = "404" ]; then
        echo -e "  ${RED}❌ FAIL${NC} - HTTP 404 (Not Found)"
        RESULTS["$name"]="FAIL:404"
        return 1
    elif [ "$HTTP_CODE" = "504" ] || [ "$HTTP_CODE" = "000" ]; then
        echo -e "  ${RED}❌ FAIL${NC} - Timeout/Unreachable (HTTP $HTTP_CODE)"
        RESULTS["$name"]="FAIL:TIMEOUT"
        return 1
    else
        echo -e "  ${YELLOW}⚠️  WARNING${NC} - HTTP $HTTP_CODE"
        RESULTS["$name"]="WARN:$HTTP_CODE"
        return 2
    fi
    echo ""
}

# ============================================================================
# LAYER 1: ChromaDB
# ============================================================================
echo ""
echo -e "${CYAN}═══════════════════════════════════════════════════════════════${NC}"
echo -e "${CYAN}LAYER 1: ChromaDB${NC}"
echo -e "${CYAN}═══════════════════════════════════════════════════════════════${NC}"

test_endpoint "ChromaDB Heartbeat" "http://localhost:8001/api/v1/heartbeat"

# ============================================================================
# LAYER 2: Backend Python (Local)
# ============================================================================
echo ""
echo -e "${CYAN}═══════════════════════════════════════════════════════════════${NC}"
echo -e "${CYAN}LAYER 2: Backend Python (Local)${NC}"
echo -e "${CYAN}═══════════════════════════════════════════════════════════════${NC}"

# Test both possible ports
test_endpoint "Backend Health (8090)" "http://localhost:8090/health"
test_endpoint "Backend Health (8091)" "http://localhost:8091/health"

# Test memory endpoints (if backend is up)
if [ "${RESULTS["Backend Health (8090)"]}" = "PASS:200" ] || [ "${RESULTS["Backend Health (8090)"]}" = "WARN:401" ]; then
    PORT=8090
elif [ "${RESULTS["Backend Health (8091)"]}" = "PASS:200" ] || [ "${RESULTS["Backend Health (8091)"]}" = "WARN:401" ]; then
    PORT=8091
else
    PORT=""
fi

if [ -n "$PORT" ]; then
    echo -e "${GREEN}Backend found on port $PORT${NC}"
    
    # Test memory save endpoint
    test_endpoint "Backend Memory Save (:$PORT)" \
        "http://localhost:$PORT/api/v1/memory/save" \
        "POST" \
        '{"content":"test","title":"diagnostic","platform":"test","domain":"general","tags":["test"]}'
    
    # Test OpenAPI docs
    test_endpoint "Backend OpenAPI (:$PORT)" "http://localhost:$PORT/openapi.json"
else
    echo -e "${RED}❌ Backend not responding on any port${NC}"
fi

# ============================================================================
# LAYER 3: TypeScript MCP Server (Local)
# ============================================================================
echo ""
echo -e "${CYAN}═══════════════════════════════════════════════════════════════${NC}"
echo -e "${CYAN}LAYER 3: TypeScript MCP Server (Local)${NC}"
echo -e "${CYAN}═══════════════════════════════════════════════════════════════${NC}"

test_endpoint "MCP Server Health (3333)" "http://localhost:3333/health"

# Test execute endpoint if MCP is up
if [ "${RESULTS["MCP Server Health (3333)"]}" = "PASS:200" ]; then
    test_endpoint "MCP Execute darwin_save_memory (:3333)" \
        "http://localhost:3333/execute/darwin_save_memory" \
        "POST" \
        '{"content":"test via MCP","title":"MCP diagnostic","platform":"test","domain":"general","tags":["mcp"]}'
fi

# ============================================================================
# LAYER 4: Nginx/Proxy (Production Backend)
# ============================================================================
echo ""
echo -e "${CYAN}═══════════════════════════════════════════════════════════════${NC}"
echo -e "${CYAN}LAYER 4: Production Backend API (via Nginx)${NC}"
echo -e "${CYAN}═══════════════════════════════════════════════════════════════${NC}"

test_endpoint "Production Backend Health" "https://api.agourakis.med.br/health" "GET" "" "15"
test_endpoint "Production Backend Memory Save" \
    "https://api.agourakis.med.br/api/v1/memory/save" \
    "POST" \
    '{"content":"prod test","title":"prod diagnostic","platform":"test","domain":"general","tags":["prod"]}' \
    "15"

# ============================================================================
# LAYER 5: MCP Public Server
# ============================================================================
echo ""
echo -e "${CYAN}═══════════════════════════════════════════════════════════════${NC}"
echo -e "${CYAN}LAYER 5: MCP Public Server${NC}"
echo -e "${CYAN}═══════════════════════════════════════════════════════════════${NC}"

test_endpoint "MCP Public Health" "https://mcp-public.agourakis.med.br/health"
test_endpoint "MCP Public Execute" \
    "https://mcp-public.agourakis.med.br/execute/darwin_save_memory" \
    "POST" \
    '{"content":"public test","title":"public diagnostic","platform":"test","domain":"general","tags":["public"]}' \
    "15"

# ============================================================================
# SUMMARY
# ============================================================================
echo ""
echo -e "${CYAN}═══════════════════════════════════════════════════════════════${NC}"
echo -e "${CYAN}SUMMARY${NC}"
echo -e "${CYAN}═══════════════════════════════════════════════════════════════${NC}"
echo ""
echo -e "Total Tests: ${TOTAL_TESTS}"
echo -e "${GREEN}Passed: ${PASSED_TESTS}${NC}"
echo -e "${RED}Failed: $((TOTAL_TESTS - PASSED_TESTS))${NC}"
echo ""

# Generate detailed report
{
    echo ""
    echo "| Component | Status | HTTP Code |"
    echo "|-----------|--------|-----------|"
    
    for key in "${!RESULTS[@]}"; do
        result="${RESULTS[$key]}"
        status="${result%%:*}"
        code="${result##*:}"
        
        case "$status" in
            PASS) echo "| $key | ✅ PASS | $code |" ;;
            FAIL) echo "| $key | ❌ FAIL | $code |" ;;
            WARN) echo "| $key | ⚠️  WARN | $code |" ;;
        esac
    done
    
    echo ""
    echo "---"
    echo ""
    echo "## Análise"
    echo ""
    
    # Analyze failures
    if [ "$PASSED_TESTS" -lt "$TOTAL_TESTS" ]; then
        echo "### Problemas Identificados"
        echo ""
        
        if [ "${RESULTS["ChromaDB Heartbeat"]}" != "PASS:200" ]; then
            echo "- ❌ **ChromaDB não acessível**: Vector database offline"
            echo "  - Comando: \`docker-compose up -d chroma\` ou iniciar ChromaDB"
            echo ""
        fi
        
        if [ -z "$PORT" ]; then
            echo "- ❌ **Backend Python não respondendo**: FastAPI offline"
            echo "  - Verificar: \`ps aux | grep uvicorn\`"
            echo "  - Iniciar: \`cd darwin/backend && ./start_darwin_backend.sh\`"
            echo ""
        elif [ "${RESULTS["Backend Memory Save (:$PORT)"]}" = "FAIL:404" ]; then
            echo "- ❌ **Rota /api/v1/memory/save não registrada**: Memory router não carregado"
            echo "  - Verificar qual main.py está rodando"
            echo "  - Verificar logs: 'Memory router loaded'"
            echo "  - Reiniciar backend após correções"
            echo ""
        fi
        
        if [ "${RESULTS["Production Backend Health"]}" = "FAIL:TIMEOUT" ]; then
            echo "- ❌ **Backend produção inacessível**: 504 Gateway Timeout"
            echo "  - Backend Python não está rodando OU"
            echo "  - Nginx não consegue conectar ao backend"
            echo "  - Verificar configuração nginx e porta do backend"
            echo ""
        fi
        
        if [ "${RESULTS["MCP Public Execute"]}" = "FAIL:404" ]; then
            echo "- ❌ **MCP Public endpoint 404**: TypeScript MCP não tem rota"
            echo "  - Verificar se endpoint snake_case está registrado"
            echo "  - Verificar DARWIN_API_BASE no TypeScript server"
            echo ""
        fi
    else
        echo "### ✅ Sistema Completamente Funcional"
        echo ""
        echo "Todas as camadas estão operacionais!"
    fi
    
    echo ""
    echo "---"
    echo ""
    echo "## Próximos Passos"
    echo ""
    
    if [ "$PASSED_TESTS" -lt "$TOTAL_TESTS" ]; then
        echo "1. Resolver problemas identificados acima"
        echo "2. Reiniciar serviços afetados"
        echo "3. Re-executar este diagnostic"
        echo "4. Testar end-to-end via Custom GPT"
    else
        echo "1. ✅ Sistema pronto para uso"
        echo "2. Testar via Custom GPT"
        echo "3. Monitorar logs para confirmar funcionamento"
    fi
    
} >> "$REPORT_FILE"

echo ""
echo -e "${GREEN}Report saved to: $REPORT_FILE${NC}"
echo ""

# Display quick status
if [ "$PASSED_TESTS" -eq "$TOTAL_TESTS" ]; then
    echo -e "${GREEN}╔════════════════════════════════════════════╗${NC}"
    echo -e "${GREEN}║  ✅ ALL TESTS PASSED - SYSTEM HEALTHY  ║${NC}"
    echo -e "${GREEN}╚════════════════════════════════════════════╝${NC}"
    exit 0
else
    echo -e "${RED}╔═══════════════════════════════════════════════╗${NC}"
    echo -e "${RED}║  ❌ SOME TESTS FAILED - ACTION REQUIRED  ║${NC}"
    echo -e "${RED}╚═══════════════════════════════════════════════╝${NC}"
    exit 1
fi



