#!/bin/bash
# Darwin Backend - Autostart Script
# Este script inicia o Darwin automaticamente

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

LOG_DIR="/tmp"
LOG_FILE="$LOG_DIR/darwin_autostart_$(date +%Y%m%d_%H%M%S).log"

echo "==================================" | tee -a "$LOG_FILE"
echo "Darwin Autostart - $(date)" | tee -a "$LOG_FILE"
echo "==================================" | tee -a "$LOG_FILE"

# Verificar se já está rodando
if pgrep -f "uvicorn.*app.main:app.*8091" > /dev/null; then
    echo "✅ Darwin já está rodando na porta 8091" | tee -a "$LOG_FILE"
    exit 0
fi

# Aguardar um pouco para o sistema estabilizar
sleep 5

# Iniciar Darwin
echo "🚀 Iniciando Darwin backend..." | tee -a "$LOG_FILE"

nohup venv/bin/uvicorn app.main:app --host 0.0.0.0 --port 8091 \
    >> "$LOG_FILE" 2>&1 &

DARWIN_PID=$!
echo "✅ Darwin iniciado com PID: $DARWIN_PID" | tee -a "$LOG_FILE"

# Aguardar inicialização
sleep 10

# Verificar se está respondendo
if curl -s http://localhost:8091/health > /dev/null 2>&1; then
    echo "✅ Darwin está respondendo corretamente!" | tee -a "$LOG_FILE"
    echo "📊 Health check: OK" | tee -a "$LOG_FILE"
else
    echo "⚠️  Darwin iniciou mas ainda não está respondendo" | tee -a "$LOG_FILE"
    echo "   Aguarde alguns segundos para inicialização completa" | tee -a "$LOG_FILE"
fi

echo "==================================" | tee -a "$LOG_FILE"
echo "Log completo em: $LOG_FILE" | tee -a "$LOG_FILE"
echo "==================================" | tee -a "$LOG_FILE"
