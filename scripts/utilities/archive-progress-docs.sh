#!/bin/bash
# archive-progress-docs.sh
# Move automaticamente documentos de progresso para docs/archive/

set -e

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
cd "$REPO_ROOT"

echo "📦 Arquivando documentos de progresso..."
echo ""

# Criar estrutura se não existir
mkdir -p docs/archive/progress
mkdir -p docs/archive/status
mkdir -p docs/archive/sessions
mkdir -p docs/archive/checkpoints
mkdir -p docs/archive/reports

MOVED_COUNT=0

# Arquivar documentos *_COMPLETE*.md, *_STATUS*.md, *_PROGRESS*.md
echo "1️⃣  Movendo documentos de progresso (*_COMPLETE*.md, *_STATUS*.md, *_PROGRESS*.md)..."
for file in *_COMPLETE*.md *_STATUS*.md *_PROGRESS*.md; do
    if [ -f "$file" ]; then
        echo "   📄 $file → docs/archive/progress/"
        git mv "$file" docs/archive/progress/ 2>/dev/null || mv "$file" docs/archive/progress/
        MOVED_COUNT=$((MOVED_COUNT + 1))
    fi
done

# Arquivar documentos de sessão
echo ""
echo "2️⃣  Movendo documentos de sessão (SESSION_*, SESSAO_*, WORK_SESSION_*, PHASE_*)..."
for file in SESSION*.md SESSAO*.md WORK_SESSION*.md PHASE*.md; do
    if [ -f "$file" ]; then
        echo "   📄 $file → docs/archive/sessions/"
        git mv "$file" docs/archive/sessions/ 2>/dev/null || mv "$file" docs/archive/sessions/
        MOVED_COUNT=$((MOVED_COUNT + 1))
    fi
done

# Arquivar documentos CHECKPOINT_*
echo ""
echo "3️⃣  Movendo checkpoints (CHECKPOINT_*)..."
for file in CHECKPOINT*.md; do
    if [ -f "$file" ] && [ "$file" != "CHECKPOINT_*.md" ]; then
        echo "   📄 $file → docs/archive/checkpoints/"
        git mv "$file" docs/archive/checkpoints/ 2>/dev/null || mv "$file" docs/archive/checkpoints/
        MOVED_COUNT=$((MOVED_COUNT + 1))
    fi
done

# Arquivar documentos FINAL_*, RESULTADO_*, VALIDACAO_*, RELATORIO_*
echo ""
echo "4️⃣  Movendo relatórios finais (FINAL_*, RESULTADO_*, VALIDACAO_*, RELATORIO_*)..."
for file in FINAL_*.md RESULTADO_*.md VALIDACAO_*.md RELATORIO_*.md; do
    if [ -f "$file" ]; then
        echo "   📄 $file → docs/archive/reports/"
        git mv "$file" docs/archive/reports/ 2>/dev/null || mv "$file" docs/archive/reports/
        MOVED_COUNT=$((MOVED_COUNT + 1))
    fi
done

# Arquivar documentos de progresso específicos de plugins
echo ""
echo "5️⃣  Movendo documentos de progresso de plugins (HELIOBIOLOGY_*, HUGGINGFACE_*, etc.)..."
for file in HELIOBIOLOGY_*.{md,txt} HUGGINGFACE_*.{md,txt} COMPLEX_SYSTEMS_*.{md,txt} PBPK_*.{md,txt} BIOMATERIALS_*.{md,txt}; do
    if [ -f "$file" ]; then
        echo "   📄 $file → docs/archive/progress/"
        git mv "$file" docs/archive/progress/ 2>/dev/null || mv "$file" docs/archive/progress/
        MOVED_COUNT=$((MOVED_COUNT + 1))
    fi
done

echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
if [ "$MOVED_COUNT" -eq 0 ]; then
    echo "✅ Nenhum arquivo para arquivar. Repositório já está organizado!"
else
    echo "✅ Arquivados $MOVED_COUNT arquivos com sucesso!"
    echo ""
    echo "📝 Próximos passos:"
    echo "  1. Revise os arquivos movidos:"
    echo "     ls -la docs/archive/progress/"
    echo "     ls -la docs/archive/status/"
    echo "     ls -la docs/archive/sessions/"
    echo ""
    echo "  2. Commit as mudanças:"
    echo "     git add ."
    echo "     git commit -m 'docs: archive progress and status documents'"
    echo ""
fi

exit 0

