#!/bin/bash

echo "🧪 Testando DARWIN MCP Server"
echo "=============================="

# Cores
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
NC='\033[0m'

# Verificar backend
echo -e "${YELLOW}[1/4] Verificando DARWIN Backend...${NC}"
if curl -s http://localhost:8090/health > /dev/null; then
    echo -e "${GREEN}✅ Backend rodando${NC}"
else
    echo -e "${RED}❌ Backend não está rodando!${NC}"
    echo "Execute: cd darwin/backend && ./start_fixed_backend.sh"
    exit 1
fi

# Verificar ChromaDB
echo -e "${YELLOW}[2/4] Verificando ChromaDB...${NC}"
if curl -s http://localhost:8001/api/v1/heartbeat > /dev/null; then
    echo -e "${GREEN}✅ ChromaDB rodando${NC}"
else
    echo -e "${RED}❌ ChromaDB não está rodando!${NC}"
    echo "Execute: cd darwin/infra/docker-compose && docker-compose -f docker-compose.local.yml up -d chroma"
    exit 1
fi

# Testar endpoint MCP diretamente
echo -e "${YELLOW}[3/4] Testando endpoint MCP...${NC}"
response=$(curl -s -X POST http://localhost:8090/api/v1/mcp/save \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer darwin_MCP_2025_PERMANENT_TOKEN_FOR_CLAUDE" \
  -d '{"title":"Teste MCP Server","content":"Teste automatizado do servidor MCP","domain":"test","tags":["test","mcp","automated"],"platform":"test_script"}')

if echo "$response" | grep -q "saved"; then
    echo -e "${GREEN}✅ Endpoint MCP funcionando${NC}"
    echo "Resposta: $response"
else
    echo -e "${RED}❌ Erro no endpoint MCP${NC}"
    echo "Resposta: $response"
    exit 1
fi

# Testar listagem de memórias
echo -e "${YELLOW}[4/4] Testando listagem de memórias...${NC}"
response=$(curl -s http://localhost:8090/api/v1/mcp/memories \
  -H "Authorization: Bearer darwin_MCP_2025_PERMANENT_TOKEN_FOR_CLAUDE")

if echo "$response" | grep -q "memories"; then
    echo -e "${GREEN}✅ Listagem de memórias funcionando${NC}"
    total=$(echo "$response" | grep -o '"total":[0-9]*' | cut -d':' -f2)
    echo "Total de memórias: $total"
else
    echo -e "${RED}❌ Erro na listagem de memórias${NC}"
    echo "Resposta: $response"
    exit 1
fi

echo ""
echo -e "${GREEN}🎉 Todos os testes passaram!${NC}"
echo ""
echo "Próximos passos:"
echo "1. Reinicie o Cursor para carregar a configuração MCP"
echo "2. Verifique se o servidor 'darwin' está listado em MCP Settings"
echo "3. Use o Cursor normalmente - ele salvará contextos no DARWIN automaticamente"
echo ""
echo "Para salvar a sessão atual manualmente:"
echo "  python3 darwin/scripts/save_session_to_darwin.py"



