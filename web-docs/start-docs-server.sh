#!/bin/bash
# Script para iniciar o servidor de documentação
# Autor: Dr. Demetrios Chiuratto Agourakis
# Data: Outubro 25, 2025

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PORT=8080
PID_FILE="/tmp/docs-server.pid"
LOG_FILE="/tmp/docs-server.log"

echo "🚀 Iniciando servidor de documentação KEC..."

# Verificar se já está rodando
if [ -f "$PID_FILE" ]; then
    OLD_PID=$(cat "$PID_FILE")
    if ps -p "$OLD_PID" > /dev/null 2>&1; then
        echo "⚠️  Servidor já está rodando (PID: $OLD_PID)"
        echo "   URL local: http://localhost:$PORT"
        echo "   URL pública: https://docs.agourakis.med.br"
        exit 0
    fi
fi

# Iniciar servidor HTTP
cd "$SCRIPT_DIR"
python3 -m http.server $PORT > "$LOG_FILE" 2>&1 &
SERVER_PID=$!
echo $SERVER_PID > "$PID_FILE"

sleep 2

# Verificar se iniciou
if ps -p "$SERVER_PID" > /dev/null 2>&1; then
    echo "✅ Servidor iniciado com sucesso!"
    echo ""
    echo "📍 Informações:"
    echo "   PID: $SERVER_PID"
    echo "   Porta: $PORT"
    echo "   Diretório: $SCRIPT_DIR"
    echo "   Log: $LOG_FILE"
    echo ""
    echo "🌐 URLs de acesso:"
    echo "   Local:   http://localhost:$PORT"
    echo "   Pública: https://docs.agourakis.med.br"
    echo ""
    echo "📚 Documentos disponíveis:"
    echo "   • Pipeline Completo (PDF - 211 KB)"
    echo "   • Referência Rápida (Markdown)"
    echo "   • Auditoria de Novelty"
    echo "   • Week 1 Integration Report"
    echo ""
    echo "🛑 Para parar: ./stop-docs-server.sh"
else
    echo "❌ Falha ao iniciar servidor"
    exit 1
fi

