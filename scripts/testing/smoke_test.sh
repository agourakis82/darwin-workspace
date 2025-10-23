#!/bin/bash
# DARWIN 2.0 - Smoke Test (Save + Search Memory)

set -e

echo "╔═══════════════════════════════════════════════════════════════╗"
echo "║         🧪 DARWIN 2.0 - SMOKE TEST                           ║"
echo "╚═══════════════════════════════════════════════════════════════╝"
echo ""

# Port-forward
echo "🔌 Port-forwarding DARWIN Core..."
kubectl port-forward -n darwin svc/darwin-core 8090:8090 &> /tmp/pf-smoke.log &
PF_PID=$!
sleep 5

# Test 1: Health
echo "1️⃣ Testing Health..."
HEALTH=$(curl -s http://localhost:8090/api/v1/health)
echo "$HEALTH" | python3 -m json.tool | head -10
echo ""

# Test 2: Save Memory
echo "2️⃣ Testing Memory Save..."
SAVE_RESPONSE=$(curl -s -X POST http://localhost:8090/api/v1/memory/save \
  -H "Content-Type: application/json" \
  -d '{
    "content":"DARWIN 2.0 deployado com sucesso em Kubernetes! Core e Biomaterials operacionais. ChromaDB v2 conectado com tenant darwin e database memory. KEDA, Linkerd mTLS, Prometheus ativos. Sessão 14 Out 2025 finalizada com 75% do sistema funcional.",
    "title":"Deploy Final Success - 14 Out 2025",
    "domain":"general",
    "tags":["deploy","success","k8s","final","biomaterials"]
  }')

if echo "$SAVE_RESPONSE" | grep -q "conversation_id"; then
    echo "✅ Memory saved successfully!"
    echo "$SAVE_RESPONSE" | python3 -m json.tool
else
    echo "❌ Failed to save memory:"
    echo "$SAVE_RESPONSE" | python3 -m json.tool
fi
echo ""

# Test 3: Search Memory
echo "3️⃣ Testing Memory Search..."
SEARCH_RESPONSE=$(curl -s -X POST http://localhost:8090/api/v1/memory/search \
  -H "Content-Type: application/json" \
  -d '{
    "query":"deploy kubernetes success",
    "top_k":3,
    "domain":"general"
  }')

if echo "$SEARCH_RESPONSE" | grep -q "total_results"; then
    echo "✅ Memory search successful!"
    echo "$SEARCH_RESPONSE" | python3 -m json.tool | head -20
else
    echo "❌ Failed to search memory:"
    echo "$SEARCH_RESPONSE" | python3 -m json.tool
fi
echo ""

# Cleanup
kill $PF_PID 2>/dev/null

echo "╔═══════════════════════════════════════════════════════════════╗"
echo "║              ✅ SMOKE TEST COMPLETO                          ║"
echo "╚═══════════════════════════════════════════════════════════════╝"
echo ""
echo "📋 Próximos passos:"
echo "  1. Se save/search funcionaram → Integrar Claude Desktop"
echo "  2. Se falharam → Ver logs: kubectl logs -n darwin deployment/darwin-core"

