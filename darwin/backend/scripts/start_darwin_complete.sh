#!/bin/bash

# Script para iniciar o sistema DARWIN completo (ChromaDB + Backend API + MCP Server)

echo "🚀 Iniciando Sistema DARWIN Completo"
echo "===================================="

# Definir diretório base
BASE_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$BASE_DIR"

# Cores para output
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Função para verificar se um serviço está rodando
check_service() {
    local url=$1
    local name=$2
    
    echo -n "Verificando $name... "
    if curl -s "$url" > /dev/null; then
        echo -e "${GREEN}✅ Rodando${NC}"
        return 0
    else
        echo -e "${RED}❌ Não encontrado${NC}"
        return 1
    fi
}

# Função para iniciar ChromaDB
start_chromadb() {
    echo -e "${YELLOW}Iniciando ChromaDB...${NC}"
    cd "$BASE_DIR/../infra/docker-compose"
    docker-compose -f docker-compose.local.yml up -d chroma
    
    # Aguardar ChromaDB iniciar
    echo "Aguardando ChromaDB iniciar..."
    for i in {1..30}; do
        if curl -s http://localhost:8001/api/v1/heartbeat > /dev/null; then
            echo -e "${GREEN}✅ ChromaDB iniciado com sucesso${NC}"
            return 0
        fi
        echo -n "."
        sleep 1
    done
    
    echo -e "${RED}❌ Falha ao iniciar ChromaDB${NC}"
    return 1
}

# Função para iniciar o backend
start_backend() {
    echo -e "${YELLOW}Iniciando Backend...${NC}"
    
    # Limpar cache Python
    echo "Limpando cache Python..."
    find "$BASE_DIR" -name "*.pyc" -delete
    find "$BASE_DIR" -name "__pycache__" -type d -exec rm -rf {} + 2>/dev/null || true
    
    # Matar processos uvicorn existentes
    echo "Verificando processos uvicorn existentes..."
    pkill -9 -f uvicorn || true
    
    # Iniciar backend
    echo "Iniciando servidor backend..."
    cd "$BASE_DIR/kec_unified_api"
    export CHROMA_HOST=localhost
    export CHROMA_PORT=8001
    
    if [ "$1" == "minimal" ]; then
        echo "Usando backend minimalista..."
        nohup uvicorn app.minimal_main:app --host 0.0.0.0 --port 8090 --log-level info > "$BASE_DIR/backend.log" 2>&1 &
    else
        echo "Usando backend completo..."
        nohup uvicorn app.fixed_main:app --host 0.0.0.0 --port 8090 --log-level info > "$BASE_DIR/backend.log" 2>&1 &
    fi
    
    # Aguardar backend iniciar
    echo "Aguardando backend iniciar..."
    for i in {1..30}; do
        if curl -s http://localhost:8090/health > /dev/null; then
            echo -e "${GREEN}✅ Backend iniciado com sucesso${NC}"
            return 0
        fi
        echo -n "."
        sleep 1
    done
    
    echo -e "${RED}❌ Falha ao iniciar backend${NC}"
    return 1
}

# Verificar se ChromaDB está rodando
if check_service "http://localhost:8001/api/v1/heartbeat" "ChromaDB"; then
    echo "ChromaDB já está rodando"
else
    start_chromadb
fi

# Verificar se o backend está rodando
if check_service "http://localhost:8090/health" "Backend"; then
    echo "Backend já está rodando"
else
    # Perguntar qual backend iniciar
    echo -e "${YELLOW}Qual backend você deseja iniciar?${NC}"
    echo "1) Backend completo (com KEC 2.0 e validação científica)"
    echo "2) Backend minimalista (apenas MCP)"
    read -p "Opção (1/2): " backend_option
    
    if [ "$backend_option" == "2" ]; then
        start_backend "minimal"
    else
        start_backend "complete"
    fi
fi

# Verificar status final
echo -e "\n${YELLOW}Status do Sistema DARWIN:${NC}"
check_service "http://localhost:8001/api/v1/heartbeat" "ChromaDB"
check_service "http://localhost:8090/health" "Backend"

# Testar endpoint MCP
echo -e "\n${YELLOW}Testando endpoint MCP:${NC}"
echo "curl -X POST http://localhost:8090/api/v1/mcp/save -H \"Content-Type: application/json\" -H \"Authorization: Bearer darwin_MCP_2025_PERMANENT_TOKEN_FOR_CLAUDE\" -d '{\"title\":\"Teste MCP\",\"content\":\"Teste de salvamento de memória via MCP\",\"domain\":\"test\",\"tags\":[\"test\",\"mcp\"],\"platform\":\"curl\"}'"

# Instruções finais
echo -e "\n${GREEN}Sistema DARWIN iniciado!${NC}"
echo -e "Logs do backend: ${YELLOW}tail -f $BASE_DIR/backend.log${NC}"
echo -e "Documentação da API: ${YELLOW}http://localhost:8090/docs${NC}"
echo -e "Para parar o sistema: ${YELLOW}$BASE_DIR/scripts/stop_darwin.sh${NC}"



