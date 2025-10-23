#!/bin/bash

# Script para parar o sistema DARWIN (ChromaDB + Backend API + MCP Server)

echo "🛑 Parando Sistema DARWIN"
echo "========================="

# Cores para output
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Definir diretório base
BASE_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$BASE_DIR"

# Parar backend
echo -e "${YELLOW}Parando processos uvicorn...${NC}"
pkill -9 -f uvicorn
echo -e "${GREEN}✅ Processos uvicorn parados${NC}"

# Perguntar se deve parar o ChromaDB
echo -e "${YELLOW}Deseja parar o ChromaDB também? (s/n)${NC}"
read -p "Opção: " stop_chroma

if [ "$stop_chroma" == "s" ] || [ "$stop_chroma" == "S" ]; then
    echo -e "${YELLOW}Parando ChromaDB...${NC}"
    cd "$BASE_DIR/../infra/docker-compose"
    docker-compose -f docker-compose.local.yml stop chroma
    echo -e "${GREEN}✅ ChromaDB parado${NC}"
else
    echo -e "${YELLOW}ChromaDB continua rodando${NC}"
fi

echo -e "\n${GREEN}Sistema DARWIN parado!${NC}"



