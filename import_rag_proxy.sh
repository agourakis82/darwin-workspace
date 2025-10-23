#!/bin/bash
echo "📥 Importando nova imagem darwin-rag:latest para K3s..."
docker save darwin-rag:latest | sudo k3s ctr images import -

if [ $? -eq 0 ]; then
    echo ""
    echo "✅ Imagem importada com sucesso!"
    echo ""
    echo "🔄 Reiniciando deployment..."
    kubectl scale deployment darwin-rag-api --replicas=0 -n darwin-rag
    sleep 3
    kubectl scale deployment darwin-rag-api --replicas=1 -n darwin-rag
    
    echo ""
    echo "⏳ Aguardando pod ficar pronto (30s)..."
    sleep 30
    
    echo ""
    echo "📊 Status dos pods:"
    kubectl get pods -n darwin-rag -l app=darwin-rag-api
    
    echo ""
    echo "🧪 Testando endpoint /rag-local/status:"
    curl -s http://192.168.3.207:8091/rag-local/status | python3 -m json.tool 2>/dev/null || echo "❌ Endpoint não respondeu"
    
    echo ""
    echo "✅ Deploy completo! Teste também via Cloudflare:"
    echo "   https://gpt.agourakis.med.br/rag-local/status"
else
    echo "❌ Falha ao importar imagem"
    exit 1
fi



