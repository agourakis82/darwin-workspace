#!/bin/bash
# Script para iniciar DARWIN automaticamente no WSL

set -e

DARWIN_DIR="/home/agourakis82/workspace/kec-biomaterials-scaffolds/darwin"
LOG_DIR="/home/agourakis82/darwin-production/logs"

echo "$(date): DARWIN WSL Auto-Start iniciando..." >> "$LOG_DIR/autostart.log"

# Aguardar Docker estar disponível (máximo 60 segundos)
echo "$(date): Aguardando Docker..." >> "$LOG_DIR/autostart.log"
for i in {1..30}; do
    if docker ps &>/dev/null; then
        echo "$(date): Docker disponível" >> "$LOG_DIR/autostart.log"
        break
    fi
    sleep 2
done

# Aguardar mais 5 segundos para containers iniciarem
sleep 5

# Iniciar DARWIN
echo "$(date): Iniciando DARWIN..." >> "$LOG_DIR/autostart.log"
cd "$DARWIN_DIR"
./start-production.sh >> "$LOG_DIR/autostart.log" 2>&1

echo "$(date): DARWIN iniciado com sucesso" >> "$LOG_DIR/autostart.log"
