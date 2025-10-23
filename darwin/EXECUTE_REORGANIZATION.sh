#!/bin/bash
set -e

echo "=== REORGANIZAÇÃO DO REPOSITÓRIO DARWIN ==="
echo ""

# Criar estrutura de diretórios
echo "📁 Criando estrutura de diretórios..."
mkdir -p bin/windows
mkdir -p config/{docker,cloudflare,systemd,mcp}
mkdir -p docs/{integrations,features,setup,deployment,reports}
mkdir -p examples
mkdir -p archive/obsolete

echo "✅ Diretórios criados"
echo ""

# Fase 1: Mover scripts Windows
echo "=== FASE 1: Scripts Windows ===" 
if ls *.bat 2>/dev/null || ls *.vbs 2>/dev/null; then
    mv *.bat bin/windows/ 2>/dev/null || true
    mv *.vbs bin/windows/ 2>/dev/null || true
    echo "✅ Scripts Windows movidos para bin/windows/"
else
    echo "⚠️  Nenhum script Windows encontrado"
fi
echo ""

# Fase 2: Mover configurações
echo "=== FASE 2: Configurações ==="
mv docker-compose*.yml config/docker/ 2>/dev/null || echo "  Docker compose já movido ou não encontrado"
mv cloudflare-tunnel-config.yml config/cloudflare/ 2>/dev/null || echo "  Cloudflare config já movido ou não encontrado"
mv darwin.service config/systemd/ 2>/dev/null || echo "  Systemd service já movido ou não encontrado"
mv mcp-config.json config/mcp/ 2>/dev/null || echo "  MCP config já movido ou não encontrado"
mv mcp-server.js config/mcp/ 2>/dev/null || echo "  MCP server já movido ou não encontrado"
echo "✅ Configurações organizadas"
echo ""

# Fase 3: Mover exemplos
echo "=== FASE 3: Exemplos ==="
mv discovery_request_example.json examples/ 2>/dev/null || echo "  Exemplo já movido ou não encontrado"
echo "✅ Exemplos organizados"
echo ""

# Fase 4: Mover docs para subdiretorios
echo "=== FASE 4: Organizar Documentação ==="

# Integrations
mv GUIA_CLAUDE_CODE_MCP.md docs/integrations/ 2>/dev/null || true
mv CONFIGURAR_MCP_VSCODE.md docs/integrations/ 2>/dev/null || true
mv CUSTOM_GPT_SETUP.md docs/integrations/ 2>/dev/null || true
mv CUSTOM_GPT_INTEGRATION.md docs/integrations/ 2>/dev/null || true
mv TEST_CUSTOM_GPT.md docs/integrations/ 2>/dev/null || true
mv INTEGRACAO_CLAUDE_CHATGPT.md docs/integrations/ 2>/dev/null || true

# Features
mv DISCOVERY_README.md docs/features/ 2>/dev/null || true
mv INSTALL_DISCOVERY.md docs/features/ 2>/dev/null || true
mv KNOWLEDGE_BASE_GUIDE.md docs/features/ 2>/dev/null || true
mv IMPORT_ALL_AI_CONVERSATIONS.md docs/features/ 2>/dev/null || true
mv STORAGE_ARCHITECTURE.md docs/features/ 2>/dev/null || true
mv CONVERSAS_NO_DARWIN.md docs/features/ 2>/dev/null || true
mv AUTOSAVE_CONVERSATIONS.md docs/features/ 2>/dev/null || true
mv API_TOKENS.md docs/features/ 2>/dev/null || true

# Setup
mv SETUP_AUTOSTART.md docs/setup/ 2>/dev/null || true
mv SETUP_AUTOSTART_WSL.md docs/setup/ 2>/dev/null || true
mv INICIO_RAPIDO.md docs/setup/ 2>/dev/null || true
mv SETUP_COMPLETO_SEM_TERMINAL.md docs/setup/ 2>/dev/null || true

# Deployment
mv CRIAR_INSTALADORES.md docs/deployment/ 2>/dev/null || true
mv GUIA_INSTALADORES_RAPIDO.md docs/deployment/ 2>/dev/null || true
mv GUIA_DOMINIOS_E_ACESSO.md docs/deployment/ 2>/dev/null || true

# Reports
mv PRODUCTION_READY_REPORT.md docs/reports/ 2>/dev/null || true
mv DARWIN_100_COMPLETE.md docs/reports/ 2>/dev/null || true
mv TESTE_E2E_RELATORIO.md docs/reports/ 2>/dev/null || true
mv CORRECOES_FINAIS.md docs/reports/ 2>/dev/null || true
mv HISTORICO_COMPLETO_SESSAO.md docs/reports/ 2>/dev/null || true
mv RECOMENDACOES_DOCUMENTACAO.md docs/reports/ 2>/dev/null || true
mv RESUMO_ORGANIZACAO_DOCS.md docs/reports/ 2>/dev/null || true

# Archive
mv CLAUDE_CODE_MCP_INTEGRATION.md docs/archive/ 2>/dev/null || true

echo "✅ Documentação reorganizada"
echo ""

# Fase 5: Arquivar diretórios obsoletos
echo "=== FASE 5: Arquivar Obsoletos ==="
if [ -d "capacitor" ] && [ "$(ls -A capacitor 2>/dev/null)" ]; then
    mv capacitor/ archive/obsolete/ 2>/dev/null || echo "  Capacitor já arquivado"
fi
if [ -d "tauri" ] && [ "$(ls -A tauri 2>/dev/null)" ]; then
    mv tauri/ archive/obsolete/ 2>/dev/null || echo "  Tauri já arquivado"
fi
if [ -d "web-interface" ] && [ "$(ls -A web-interface 2>/dev/null)" ]; then
    mv web-interface/ archive/obsolete/ 2>/dev/null || echo "  Web-interface já arquivado"
fi
echo "✅ Diretórios obsoletos arquivados"
echo ""

echo "=== REORGANIZAÇÃO CONCLUÍDA ==="
echo ""
echo "📊 Estrutura final:"
ls -d */ | head -20

