#!/bin/bash
# ════════════════════════════════════════════════════════════════
# 🔧 Update Cloudflared Token - Darwin K8s
# ════════════════════════════════════════════════════════════════

echo "════════════════════════════════════════════════════════════════"
echo "🔧 Atualizar Token Cloudflared"
echo "════════════════════════════════════════════════════════════════"
echo ""

# Tunnel Info
TUNNEL_ID="641d26a6-c464-4180-85e9-2f713b3a5535"
NAMESPACE="darwin"

echo "📋 Tunnel ID: $TUNNEL_ID"
echo ""

# Verificar se token foi passado
if [ -z "$1" ]; then
    echo "❌ ERRO: Token não fornecido!"
    echo ""
    echo "📚 Como usar:"
    echo "   ./UPDATE_CLOUDFLARED_TOKEN.sh 'SEU_TOKEN_AQUI'"
    echo ""
    echo "🔑 Como obter o token:"
    echo ""
    echo "1. Acesse: https://dash.cloudflare.com/"
    echo "2. Navegue: Zero Trust > Networks > Tunnels"
    echo "3. Encontre o tunnel ID: $TUNNEL_ID"
    echo "4. Clique em 'Configure'"
    echo "5. Copie o TOKEN completo (começa com eyJ...)"
    echo ""
    echo "OU use o comando:"
    echo "   cloudflared tunnel token $TUNNEL_ID"
    echo ""
    exit 1
fi

TOKEN="$1"

echo "🔄 Deletando secret antigo..."
kubectl delete secret cloudflared-secret -n $NAMESPACE 2>/dev/null || true

echo "✅ Criando novo secret com token..."
kubectl create secret generic cloudflared-secret \
  --from-literal=token="$TOKEN" \
  -n $NAMESPACE

if [ $? -eq 0 ]; then
    echo "✅ Secret criado com sucesso!"
    echo ""
    
    echo "🔄 Reiniciando pods cloudflared..."
    kubectl rollout restart deployment cloudflared -n $NAMESPACE
    
    echo ""
    echo "⏳ Aguardando pods iniciarem..."
    sleep 5
    
    echo ""
    echo "📊 Status dos pods:"
    kubectl get pods -n $NAMESPACE -l app=cloudflared
    
    echo ""
    echo "📋 Ver logs (Ctrl+C para sair):"
    echo "   kubectl logs -f -n $NAMESPACE -l app=cloudflared"
    echo ""
    echo "✅ Token atualizado! Verifique os logs para confirmar conexão."
    
else
    echo "❌ Erro ao criar secret!"
    exit 1
fi

echo ""
echo "════════════════════════════════════════════════════════════════"



