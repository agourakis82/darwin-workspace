#!/bin/bash
# ════════════════════════════════════════════════════════════════
# 📦 Import Darwin RAG Image to K3s
# ════════════════════════════════════════════════════════════════

echo "════════════════════════════════════════════════════════════════"
echo "📦 Import Darwin RAG Image to K3s"
echo "════════════════════════════════════════════════════════════════"
echo ""

# Verificar se imagem tar existe
if [ ! -f /tmp/darwin-rag.tar ]; then
    echo "❌ Imagem tar não encontrada em /tmp/darwin-rag.tar"
    echo ""
    echo "Exportando imagem do Docker..."
    docker save darwin-rag:latest -o /tmp/darwin-rag.tar
    echo "✅ Imagem exportada: $(du -h /tmp/darwin-rag.tar | cut -f1)"
    echo ""
fi

echo "📥 Importando imagem no K3s..."
echo "   (isso pode demorar alguns minutos - 8GB)"
echo ""

sudo k3s ctr images import /tmp/darwin-rag.tar

if [ $? -eq 0 ]; then
    echo ""
    echo "✅ Imagem importada com sucesso!"
    echo ""
    
    echo "🔄 Verificando imagem no K3s..."
    sudo k3s ctr images ls | grep darwin-rag
    echo ""
    
    echo "🔄 Reiniciando deployment..."
    kubectl rollout restart deployment darwin-rag-api -n darwin-rag
    echo ""
    
    echo "⏳ Aguardando pods iniciarem (30s)..."
    sleep 30
    echo ""
    
    echo "📊 Status dos pods:"
    kubectl get pods -n darwin-rag -l app=darwin-rag-api
    echo ""
    
    echo "════════════════════════════════════════════════════════════════"
    echo "✅ CONCLUÍDO!"
    echo ""
    echo "Testar URLs:"
    echo "  curl https://gpt.agourakis.med.br/health"
    echo "  ./test_urls_cloudflare.sh"
    echo ""
    echo "Ver logs:"
    echo "  kubectl logs -f -n darwin-rag -l app=darwin-rag-api"
    echo "════════════════════════════════════════════════════════════════"
else
    echo ""
    echo "❌ Erro ao importar imagem!"
    echo ""
    echo "Tente manualmente:"
    echo "  sudo k3s ctr images import /tmp/darwin-rag.tar"
    echo ""
fi



