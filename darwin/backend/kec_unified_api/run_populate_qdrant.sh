#!/bin/bash

echo "🚀 DARWIN RAG++ - Populate Qdrant Script"
echo "=========================================="
echo ""

# Cores
RED='\033[0;31m'
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Verificar se Qdrant pod está rodando
echo -e "${BLUE}1. Verificando Qdrant pod...${NC}"
QDRANT_POD=$(kubectl get pods -n darwin-rag -l app=qdrant -o jsonpath='{.items[0].metadata.name}' 2>/dev/null)

if [ -z "$QDRANT_POD" ]; then
    echo -e "${RED}❌ Qdrant pod não encontrado!${NC}"
    exit 1
fi

echo -e "${GREEN}✅ Qdrant pod: $QDRANT_POD${NC}"

# Verificar se port-forward já está ativo
echo -e "\n${BLUE}2. Verificando port-forward...${NC}"
if lsof -Pi :6333 -sTCP:LISTEN -t >/dev/null 2>&1 ; then
    echo -e "${YELLOW}⚠️  Port 6333 já está em uso. Matando processo...${NC}"
    pkill -f "port-forward.*qdrant" || true
    sleep 2
fi

# Iniciar port-forward em background
echo -e "${BLUE}3. Iniciando port-forward...${NC}"
kubectl port-forward -n darwin-rag svc/qdrant-service 6333:6333 > /tmp/qdrant-port-forward.log 2>&1 &
PORT_FORWARD_PID=$!

# Aguardar port-forward estar pronto
echo -e "${YELLOW}Aguardando port-forward (5s)...${NC}"
sleep 5

# Verificar se port-forward está funcionando
if ! lsof -Pi :6333 -sTCP:LISTEN -t >/dev/null 2>&1 ; then
    echo -e "${RED}❌ Port-forward falhou!${NC}"
    echo "Logs:"
    cat /tmp/qdrant-port-forward.log
    exit 1
fi

echo -e "${GREEN}✅ Port-forward ativo (PID: $PORT_FORWARD_PID)${NC}"

# Executar script Python
echo -e "\n${BLUE}4. Executando script de população...${NC}"
echo ""

cd "$(dirname "$0")"
export QDRANT_HOST="localhost"
export QDRANT_PORT="6333"

python3 populate_qdrant.py

SCRIPT_EXIT_CODE=$?

# Cleanup: matar port-forward
echo -e "\n${BLUE}5. Limpeza...${NC}"
kill $PORT_FORWARD_PID 2>/dev/null || true
echo -e "${GREEN}✅ Port-forward encerrado${NC}"

# Verificar resultado via API pública
if [ $SCRIPT_EXIT_CODE -eq 0 ]; then
    echo -e "\n${BLUE}6. Verificando via API pública...${NC}"
    echo ""
    curl -s https://gpt.agourakis.med.br/rag-local/status | python3 -c "
import sys, json
try:
    d = json.load(sys.stdin)
    vectors = d['health']['components']['qdrant']['vectors_count']
    print(f'✅ Qdrant agora tem {vectors} vetores!')
    print(f'✅ API pública confirmada!')
except:
    print('⚠️  Não foi possível verificar via API pública')
" 2>/dev/null
fi

echo ""
echo "=========================================="
if [ $SCRIPT_EXIT_CODE -eq 0 ]; then
    echo -e "${GREEN}✅ SUCESSO! Qdrant populado.${NC}"
else
    echo -e "${RED}❌ ERRO! Verifique os logs acima.${NC}"
fi
echo "=========================================="

exit $SCRIPT_EXIT_CODE


