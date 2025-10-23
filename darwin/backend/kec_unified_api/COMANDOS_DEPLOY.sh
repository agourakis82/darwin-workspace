#!/bin/bash
# ═══════════════════════════════════════════════════════════════════
# 🚀 Darwin RAG++ 2025 - Comandos de Deploy e Teste
# ═══════════════════════════════════════════════════════════════════

echo "════════════════════════════════════════════════════════════════"
echo "🚀 Darwin RAG++ 2025 - Comandos de Deploy Kubernetes"
echo "════════════════════════════════════════════════════════════════"
echo ""

# ═══════════════════════════════════════════════════════════════════
# 1. VERIFICAR BUILD (se ainda não terminou)
# ═══════════════════════════════════════════════════════════════════
echo "📊 1. Verificar status do build:"
echo "   tail -f /tmp/deploy.log"
echo ""
echo "   Aguardar mensagens:"
echo "   ✅ 'Successfully built darwin-rag:latest'"
echo "   ✅ '🚢 Deploying to Kubernetes...'"
echo ""

# ═══════════════════════════════════════════════════════════════════
# 2. VERIFICAR PODS CRIADOS
# ═══════════════════════════════════════════════════════════════════
echo "🔍 2. Verificar pods no Kubernetes:"
echo "   kubectl get pods -n darwin-rag -w"
echo ""
echo "   Aguardar todos com status Running:"
echo "   ✅ qdrant-0                    1/1     Running"
echo "   ✅ ollama-0                    1/1     Running"
echo "   ✅ darwin-rag-api-xxxxx        1/1     Running"
echo ""

# ═══════════════════════════════════════════════════════════════════
# 3. PORT-FORWARD (para teste local)
# ═══════════════════════════════════════════════════════════════════
echo "🌐 3. Expor API localmente:"
echo "   kubectl port-forward -n darwin-rag svc/darwin-rag-service 8091:8091"
echo ""
echo "   (deixar rodando em terminal separado)"
echo ""

# ═══════════════════════════════════════════════════════════════════
# 4. TESTAR HEALTH CHECKS
# ═══════════════════════════════════════════════════════════════════
echo "🏥 4. Testar health checks:"
echo "   # Darwin API"
echo "   curl http://localhost:8091/health"
echo ""
echo "   # RAG Local status"
echo "   curl http://localhost:8091/rag-local/status | jq"
echo ""

# ═══════════════════════════════════════════════════════════════════
# 5. TESTAR RAG++ QUERIES
# ═══════════════════════════════════════════════════════════════════
echo "🤖 5. Testar RAG++ queries:"
echo ""

echo "   a) Hybrid Search (básico):"
echo '   curl -X POST http://localhost:8091/rag-local/query \'
echo '     -H "Content-Type: application/json" \'
echo '     -d '"'"'{"query": "What is PBPK modeling?", "strategy": "hybrid_search"}'"'"' | jq'
echo ""

echo "   b) Agentic RAG (multi-hop):"
echo '   curl -X POST http://localhost:8091/rag-local/query \'
echo '     -H "Content-Type: application/json" \'
echo '     -d '"'"'{"query": "Explain midazolam DDI mechanism", "strategy": "agentic_rag"}'"'"' | jq'
echo ""

echo "   c) GraphRAG Global (síntese):"
echo '   curl -X POST http://localhost:8091/rag-local/query \'
echo '     -H "Content-Type: application/json" \'
echo '     -d '"'"'{"query": "Summarize all PBPK methods", "strategy": "graph_rag", "graph_mode": "global"}'"'"' | jq'
echo ""

echo "   d) HippoRAG (memória associativa):"
echo '   curl -X POST http://localhost:8091/rag-local/query \'
echo '     -H "Content-Type: application/json" \'
echo '     -d '"'"'{"query": "Papers about PCL scaffolds", "strategy": "hippo_rag"}'"'"' | jq'
echo ""

# ═══════════════════════════════════════════════════════════════════
# 6. INDEXAR DOCUMENTOS
# ═══════════════════════════════════════════════════════════════════
echo "📚 6. Indexar documentos (exemplo):"
echo '   curl -X POST http://localhost:8091/rag-local/index \'
echo '     -H "Content-Type: application/json" \'
echo '     -d '"'"'{
  "text": "PBPK modeling is a mechanistic approach...",
  "metadata": {"source": "paper.pdf", "type": "article"}
}'"'"' | jq'
echo ""

# ═══════════════════════════════════════════════════════════════════
# 7. LOGS E DEBUGGING
# ═══════════════════════════════════════════════════════════════════
echo "📋 7. Ver logs (troubleshooting):"
echo "   # Darwin API"
echo "   kubectl logs -f -l app=darwin-rag-api -n darwin-rag"
echo ""
echo "   # Qdrant"
echo "   kubectl logs qdrant-0 -n darwin-rag"
echo ""
echo "   # Ollama"
echo "   kubectl logs ollama-0 -n darwin-rag"
echo ""

# ═══════════════════════════════════════════════════════════════════
# 8. STATUS GERAL
# ═══════════════════════════════════════════════════════════════════
echo "📊 8. Verificar status geral:"
echo "   kubectl get all -n darwin-rag"
echo ""
echo "   kubectl get pvc -n darwin-rag  # Storage"
echo ""
echo "   kubectl get hpa -n darwin-rag  # Auto-scaling"
echo ""

# ═══════════════════════════════════════════════════════════════════
# 9. CLEANUP (se necessário)
# ═══════════════════════════════════════════════════════════════════
echo "🧹 9. Remover deployment (se necessário):"
echo "   kubectl delete namespace darwin-rag"
echo ""
echo "   # Recriar:"
echo "   cd /home/agourakis82/workspace/kec-biomaterials-scaffolds/darwin/backend/kec_unified_api"
echo "   ./k8s/deploy.sh"
echo ""

# ═══════════════════════════════════════════════════════════════════
# 10. MONITORAMENTO
# ═══════════════════════════════════════════════════════════════════
echo "📈 10. Monitoramento (opcional):"
echo "   # Métricas de pod"
echo "   kubectl top pods -n darwin-rag"
echo ""
echo "   # Eventos"
echo "   kubectl get events -n darwin-rag --sort-by='.lastTimestamp'"
echo ""

echo "════════════════════════════════════════════════════════════════"
echo "✅ Guia completo! Execute os comandos acima em ordem."
echo "════════════════════════════════════════════════════════════════"
echo ""
echo "📚 Docs completos: DEPLOY_FINAL_SUMMARY.md"
echo "🚀 Quick start: k8s/README.md"
echo ""



