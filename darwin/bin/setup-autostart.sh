#!/bin/bash

# Script para configurar DARWIN para iniciar automaticamente no boot

set -e

echo "╔══════════════════════════════════════════════════════════════════╗"
echo "║  DARWIN - Configuração de Auto-Start                            ║"
echo "╚══════════════════════════════════════════════════════════════════╝"
echo ""

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SERVICE_FILE="$SCRIPT_DIR/darwin.service"
SYSTEMD_DIR="/etc/systemd/system"

# 1. Verificar se o arquivo de serviço existe
if [ ! -f "$SERVICE_FILE" ]; then
    echo "❌ Erro: darwin.service não encontrado em $SCRIPT_DIR"
    exit 1
fi

echo "📋 Passo 1: Copiando arquivo de serviço para $SYSTEMD_DIR..."
sudo cp "$SERVICE_FILE" "$SYSTEMD_DIR/darwin.service"
echo "✓ Arquivo copiado"

echo ""
echo "📋 Passo 2: Configurando permissões..."
sudo chmod 644 "$SYSTEMD_DIR/darwin.service"
echo "✓ Permissões configuradas"

echo ""
echo "📋 Passo 3: Recarregando systemd..."
sudo systemctl daemon-reload
echo "✓ Systemd recarregado"

echo ""
echo "📋 Passo 4: Habilitando serviço para iniciar no boot..."
sudo systemctl enable darwin.service
echo "✓ Serviço habilitado"

echo ""
echo "╔══════════════════════════════════════════════════════════════════╗"
echo "║  ✅ Auto-Start Configurado com Sucesso!                          ║"
echo "╚══════════════════════════════════════════════════════════════════╝"
echo ""
echo "Comandos úteis:"
echo "  • Iniciar DARWIN:    sudo systemctl start darwin"
echo "  • Parar DARWIN:      sudo systemctl stop darwin"
echo "  • Status:            sudo systemctl status darwin"
echo "  • Ver logs:          sudo journalctl -u darwin -f"
echo "  • Desabilitar boot:  sudo systemctl disable darwin"
echo ""
echo "DARWIN agora irá iniciar automaticamente quando o computador reiniciar."
echo ""
