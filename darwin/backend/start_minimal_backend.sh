#!/bin/bash

echo "Iniciando DARWIN MCP Backend Minimalista"
echo "---------------------------------------"

# Definir diretório base
BASE_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$BASE_DIR"

# Verificar ChromaDB
echo "[1/2] Verificando ChromaDB..."
if curl -s http://localhost:8001/api/v1/heartbeat > /dev/null; then
    echo "✅ ChromaDB rodando na porta 8001"
else
    echo "❌ ChromaDB não encontrado. Iniciando..."
    cd ../infra/docker-compose && docker-compose -f docker-compose.local.yml up -d chroma
    sleep 5
fi

# Limpar cache Python
echo "[2/3] Limpando cache Python..."
find "$BASE_DIR" -name "*.pyc" -delete
find "$BASE_DIR" -name "__pycache__" -type d -exec rm -rf {} + 2>/dev/null || true
echo "✅ Cache limpo"

# Iniciar backend
echo "[3/3] Iniciando backend na porta 8090..."
export CHROMA_HOST=localhost
export CHROMA_PORT=8001
cd "$BASE_DIR/kec_unified_api"

# Testar importação
if python -c "from app.minimal_main import app; print('✅ App importado com sucesso!')"; then
    echo "✅ Importação bem-sucedida"
    
    # Iniciar backend
    echo "🚀 Iniciando servidor..."
    uvicorn app.minimal_main:app --host 0.0.0.0 --port 8090 --log-level info
else
    echo "❌ Falha na importação do app"
    exit 1
fi



