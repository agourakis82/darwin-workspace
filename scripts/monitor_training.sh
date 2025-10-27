#!/bin/bash
# Monitor PINN Training Progress - Week 3 Optimized

echo "════════════════════════════════════════════════════════════"
echo "📊 MONITORAMENTO DO TREINAMENTO PINN"
echo "════════════════════════════════════════════════════════════"
echo ""

# Check if training is running
if [ -f week3_training.pid ]; then
    PID=$(cat week3_training.pid)
    if ps -p $PID > /dev/null 2>&1; then
        echo "✅ Treinamento RODANDO (PID: $PID)"
    else
        echo "❌ Treinamento NÃO está rodando"
        echo "   (Pode ter terminado ou falhado)"
    fi
else
    echo "⚠️  Arquivo PID não encontrado"
fi

echo ""
echo "────────────────────────────────────────────────────────────"
echo "📋 ÚLTIMAS 30 LINHAS DO LOG:"
echo "────────────────────────────────────────────────────────────"
tail -30 week3_optimized_training.log

echo ""
echo "────────────────────────────────────────────────────────────"
echo "💾 MODELOS SALVOS:"
echo "────────────────────────────────────────────────────────────"
if [ -d results/week3_optimized ]; then
    find results/week3_optimized -name "best_model.pt" -o -name "results.json" 2>/dev/null
else
    echo "   (Nenhum modelo salvo ainda)"
fi

echo ""
echo "────────────────────────────────────────────────────────────"
echo "🔄 COMANDOS ÚTEIS:"
echo "────────────────────────────────────────────────────────────"
echo ""
echo "  # Ver log completo"
echo "  tail -f week3_optimized_training.log"
echo ""
echo "  # Verificar GPU"
echo "  nvidia-smi"
echo ""
echo "  # Parar treinamento (se necessário)"
echo "  kill $(cat week3_training.pid)"
echo ""
echo "════════════════════════════════════════════════════════════"

