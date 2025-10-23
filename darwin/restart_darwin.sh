#!/bin/bash

# Script para Reiniciar DARWIN com Modelos Locais Integrados
# Execute com: sudo bash restart_darwin.sh

echo "╔═══════════════════════════════════════════════════════╗"
echo "║   🚀 DARWIN Local Models Integration - Final Step   ║"
echo "╚═══════════════════════════════════════════════════════╝"
echo ""

# Verificar se é root/sudo
if [ "$EUID" -ne 0 ]; then
    echo "❌ Este script precisa ser executado com sudo"
    echo "   Execute: sudo bash restart_darwin.sh"
    exit 1
fi

echo "📋 Verificando status atual..."
systemctl status darwin-backend.service --no-pager -l | head -5
echo ""

echo "🔄 Reiniciando serviço Darwin Backend..."
systemctl restart darwin-backend.service
sleep 3

echo "✅ Verificando status após reinício..."
systemctl status darwin-backend.service --no-pager -l | head -10
echo ""

echo "🧪 Testando endpoints novos..."
sleep 2

# Testar health
echo -n "   Health: "
curl -s http://localhost:8091/health | grep -o '"status":"[^"]*"' || echo "❌ Erro"

# Testar AI models
echo -n "   AI Models: "
curl -s http://localhost:8091/api/v1/ai/models | grep -o '"models"' && echo "✅ OK" || echo "❌ Erro"

# Testar chat interface
echo -n "   Web Chat: "
curl -s http://localhost:8091/chat | grep -o '<title>' && echo "✅ OK" || echo "❌ Erro"

echo ""
echo "╔═══════════════════════════════════════════════════════╗"
echo "║            ✨ Integração Completa! ✨                ║"
echo "╚═══════════════════════════════════════════════════════╝"
echo ""
echo "🌐 Acesse agora:"
echo "   • Web Chat: http://localhost:8091/chat"
echo "   • API Docs: http://localhost:8091/docs"
echo "   • Endpoints novos:"
echo "     - POST /api/v1/ai/biomaterials"
echo "     - POST /api/v1/ai/medical"
echo "     - POST /api/v1/ai/pharmacology"
echo "     - POST /api/v1/ai/quantum"
echo "     - POST /api/v1/ai/philosophy"
echo "     - POST /api/v1/ai/mathematics"
echo "     - POST /api/v1/ai/code"
echo "     - POST /api/v1/ai/auto (roteamento inteligente)"
echo ""
echo "📊 Logs em tempo real:"
echo "   sudo journalctl -u darwin-backend.service -f"
echo ""
