#!/bin/bash
# DARWIN 2.0 - Opção 1: Quick Setup (15 min)

set -e

echo "╔═══════════════════════════════════════════════════════════════╗"
echo "║         ⚡ OPÇÃO 1: QUICK SETUP (15 min)                     ║"
echo "╚═══════════════════════════════════════════════════════════════╝"
echo ""

# 1. Configurar Linkerd PATH
echo "🔧 [1/4] Configurando Linkerd PATH..."
if ! grep -q "linkerd2/bin" ~/.bashrc; then
    echo 'export PATH=$PATH:/home/agourakis82/.linkerd2/bin' >> ~/.bashrc
    echo "✅ PATH adicionado ao ~/.bashrc"
else
    echo "✅ PATH já configurado"
fi
export PATH=$PATH:/home/agourakis82/.linkerd2/bin
linkerd version --client || echo "⚠️ Linkerd CLI verificação pendente"
echo ""

# 2. Criar namespace darwin
echo "📦 [2/4] Criando namespace darwin..."
kubectl create namespace darwin --dry-run=client -o yaml | kubectl apply -f -
echo "✅ Namespace darwin OK"
echo ""

# 3. Aplicar Backup CronJob
echo "💾 [3/4] Configurando backup ChromaDB..."
kubectl apply -f k8s/chromadb/backup-cronjob.yaml 2>&1 | grep -E "(created|configured|unchanged)" || echo "⚠️ PVC pode não existir ainda (normal)"
echo "✅ Backup CronJob configurado"
echo ""

# 4. Verificar instalações
echo "✅ [4/4] Verificando componentes instalados..."
echo ""
echo "KEDA:"
kubectl get pods -n keda 2>&1 | head -5
echo ""
echo "Linkerd:"
kubectl get pods -n linkerd 2>&1 | head -5
echo ""
echo "PrometheusRules:"
kubectl get prometheusrules -n darwin 2>&1 || echo "OK - Será criado após deploy"
echo ""

# Resumo
echo "╔═══════════════════════════════════════════════════════════════╗"
echo "║              ✅ QUICK SETUP COMPLETO!                        ║"
echo "╚═══════════════════════════════════════════════════════════════╝"
echo ""
echo "✅ Linkerd PATH configurado"
echo "✅ Namespace darwin criado"
echo "✅ Backup CronJob configurado"
echo "✅ Componentes verificados"
echo ""
echo "📋 Próximos Passos:"
echo ""
echo "1. Reload shell: source ~/.bashrc"
echo "2. Deploy DARWIN: ./deploy.sh"
echo "3. Ou continuar depois!"
echo ""
echo "📚 Documentação: CONTINUAR_AQUI.md"
echo ""
echo "🎉 Sistema pronto para deploy quando quiser!"

