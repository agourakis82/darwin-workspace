#!/bin/bash
# check-organization.sh
# Verifica se há arquivos fora de lugar no repositório

set -e

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
cd "$REPO_ROOT"

echo "🔍 Verificando organização do repositório..."
echo ""

ISSUES_FOUND=0

# Verificar documentos de progresso/status na raiz
echo "📋 Verificando documentos de progresso na raiz..."
PROGRESS_DOCS=$(ls -1 *_COMPLETE*.md *_STATUS*.md *_PROGRESS*.md 2>/dev/null | wc -l)
if [ "$PROGRESS_DOCS" -gt 0 ]; then
    echo "  ❌ Encontrados $PROGRESS_DOCS documentos de progresso na raiz:"
    ls -1 *_COMPLETE*.md *_STATUS*.md *_PROGRESS*.md 2>/dev/null | sed 's/^/     /'
    echo "  💡 Mova para docs/archive/progress/ ou docs/archive/status/"
    ISSUES_FOUND=$((ISSUES_FOUND + 1))
else
    echo "  ✅ Nenhum documento de progresso na raiz"
fi
echo ""

# Verificar documentos de sessão na raiz
echo "📋 Verificando documentos de sessão na raiz..."
SESSION_DOCS=$(ls -1 SESSION*.md SESSAO*.md WORK_SESSION*.md PHASE*.md 2>/dev/null | wc -l)
if [ "$SESSION_DOCS" -gt 0 ]; then
    echo "  ❌ Encontrados $SESSION_DOCS documentos de sessão na raiz:"
    ls -1 SESSION*.md SESSAO*.md WORK_SESSION*.md PHASE*.md 2>/dev/null | sed 's/^/     /'
    echo "  💡 Mova para docs/archive/sessions/"
    ISSUES_FOUND=$((ISSUES_FOUND + 1))
else
    echo "  ✅ Nenhum documento de sessão na raiz"
fi
echo ""

# Verificar scripts na raiz
echo "🔧 Verificando scripts na raiz..."
SCRIPTS=$(ls -1 *.sh 2>/dev/null | grep -v "^scripts/" | wc -l)
if [ "$SCRIPTS" -gt 5 ]; then  # Permitir alguns scripts essenciais
    echo "  ⚠️  Encontrados $SCRIPTS scripts na raiz (máximo recomendado: 5)"
    ls -1 *.sh 2>/dev/null | sed 's/^/     /'
    echo "  💡 Considere mover para scripts/deployment/, scripts/testing/, etc."
    ISSUES_FOUND=$((ISSUES_FOUND + 1))
else
    echo "  ✅ Número aceitável de scripts na raiz ($SCRIPTS)"
fi
echo ""

# Verificar arquivos de teste na raiz
echo "🧪 Verificando arquivos de teste na raiz..."
TEST_FILES=$(ls -1 test_*.py 2>/dev/null | wc -l)
if [ "$TEST_FILES" -gt 0 ]; then
    echo "  ❌ Encontrados $TEST_FILES arquivos de teste na raiz:"
    ls -1 test_*.py 2>/dev/null | sed 's/^/     /'
    echo "  💡 Mova para tests/integration/ ou tests/unit/"
    ISSUES_FOUND=$((ISSUES_FOUND + 1))
else
    echo "  ✅ Nenhum arquivo de teste na raiz"
fi
echo ""

# Verificar logs na raiz
echo "📝 Verificando arquivos de log na raiz..."
LOG_FILES=$(ls -1 *.log 2>/dev/null | wc -l)
if [ "$LOG_FILES" -gt 0 ]; then
    echo "  ❌ Encontrados $LOG_FILES arquivos de log na raiz:"
    ls -1 *.log 2>/dev/null | sed 's/^/     /'
    echo "  💡 Remova ou mova para logs/"
    ISSUES_FOUND=$((ISSUES_FOUND + 1))
else
    echo "  ✅ Nenhum arquivo de log na raiz"
fi
echo ""

# Verificar arquivos temporários
echo "🗑️  Verificando arquivos temporários..."
TEMP_FILES=$(ls -1 *.tmp *.temp 2>/dev/null | wc -l)
if [ "$TEMP_FILES" -gt 0 ]; then
    echo "  ❌ Encontrados $TEMP_FILES arquivos temporários:"
    ls -1 *.tmp *.temp 2>/dev/null | sed 's/^/     /'
    echo "  💡 Remova esses arquivos"
    ISSUES_FOUND=$((ISSUES_FOUND + 1))
else
    echo "  ✅ Nenhum arquivo temporário"
fi
echo ""

# Resumo
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
if [ "$ISSUES_FOUND" -eq 0 ]; then
    echo "✅ Repositório está organizado!"
    echo ""
    exit 0
else
    echo "⚠️  Encontrados $ISSUES_FOUND problemas de organização"
    echo ""
    echo "Para ajudar a organizar, execute:"
    echo "  ./scripts/utilities/archive-progress-docs.sh"
    echo ""
    exit 1
fi

