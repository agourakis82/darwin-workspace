#!/bin/bash
# Script para manter DARWIN acessível para Claude Desktop

echo "🚀 Iniciando DARWIN para Claude Desktop..."

# Mata port-forwards antigos
pkill -f "port-forward.*darwin-core" || true

# Inicia port-forward em background
kubectl port-forward -n darwin svc/darwin-core 8090:8090 &>/dev/null &
PF_PID=$!

sleep 3

# Testa conexão
if curl -s http://localhost:8090/api/v1/health &>/dev/null; then
    echo "✅ DARWIN Core acessível em http://localhost:8090"
    echo "✅ Port-forward ativo (PID: $PF_PID)"
    echo ""
    echo "📋 Claude Desktop está configurado!"
    echo "   Reinicie o Claude Desktop para carregar os tools:"
    echo "   - darwin_save_memory"
    echo "   - darwin_search_memory"
    echo "   - darwin_health"
    echo ""
    echo "💡 Para parar: kill $PF_PID"
else
    echo "❌ DARWIN Core não está respondendo"
    echo "   Verifique: kubectl get pods -n darwin"
    kill $PF_PID 2>/dev/null
    exit 1
fi

