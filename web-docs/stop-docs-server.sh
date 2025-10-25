#!/bin/bash
# Script para parar o servidor de documentação
# Autor: Dr. Demetrios Chiuratto Agourakis

PID_FILE="/tmp/docs-server.pid"

if [ -f "$PID_FILE" ]; then
    PID=$(cat "$PID_FILE")
    if ps -p "$PID" > /dev/null 2>&1; then
        kill "$PID"
        rm "$PID_FILE"
        echo "✅ Servidor parado (PID: $PID)"
    else
        echo "⚠️  Processo não encontrado"
        rm "$PID_FILE"
    fi
else
    echo "⚠️  Servidor não está rodando"
fi

