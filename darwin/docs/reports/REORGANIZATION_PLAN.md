# 🗂️ Plano de Reorganização do Repositório DARWIN

**Data:** 2025-09-30
**Status:** Em execução

---

## 📊 Situação Atual

### **Problemas Identificados:**
1. **53 arquivos na raiz** (muito desorganizado)
2. **32 arquivos .md** misturados com scripts e configs
3. **Diretórios vazios ou sub-utilizados** (capacitor, tauri, web-interface)
4. **Scripts duplicados** (.sh, .bat, .vbs sem organização)
5. **Configs espalhados** (docker, systemd, cloudflare na raiz)

### **Diretórios Atuais:**
```
backend/      21M   ✅ (backend FastAPI - manter)
frontend/     1.1G  ✅ (frontend Next.js - manter)
infra/        1.1G  ⚠️ (verificar se usado)
ingest/       7.3G  ✅ (data ingestion - manter)
scripts/      892K  ✅ (scripts úteis - manter)
docs/         564K  ✅ (documentação - manter)
data/         540K  ✅ (dados - manter)
tests/        276K  ✅ (testes - manter)
config/       208K  ⚠️ (verificar conteúdo)
reports/      48K   ⚠️ (mover para docs/reports?)
results/      16K   ⚠️ (pode ser .gitignore)
capacitor/    16K   ❌ (mobile app não usado)
tauri/        28K   ❌ (desktop app não usado - temos installers)
web-interface/20K   ❌ (redundante com frontend)
mcp-config/   20K   ⚠️ (mover conteúdo para raiz)
pipeline/     12K   ⚠️ (verificar se usado)
archives/     12K   ✅ (manter)
notebooks/    8K    ⚠️ (Jupyter - verificar se usado)
static/       8K    ⚠️ (verificar conteúdo)
```

---

## 🎯 Estrutura Proposta

```
darwin/
├── README.md                    ✅ Entrada principal
├── START_HERE.md                ✅ Setup completo
├── QUICK_REFERENCE.md           ✅ Referência rápida
├── DOCUMENTATION_INDEX.md       ✅ Índice de docs
├── .env.example                 ✅ Template de configuração
│
├── bin/                         🆕 Scripts executáveis
│   ├── start-production.sh
│   ├── stop-production.sh
│   ├── start-darwin-wsl.sh
│   ├── setup-autostart.sh
│   ├── deploy.sh
│   └── setup.sh
│
├── bin/windows/                 🆕 Scripts Windows
│   ├── start-darwin-all.bat
│   ├── stop-darwin-all.bat
│   ├── start-darwin-windows.bat
│   └── *.vbs (hidden launchers)
│
├── config/                      📁 Configurações
│   ├── docker/
│   │   ├── docker-compose.yml
│   │   └── docker-compose.local.yml
│   ├── cloudflare/
│   │   └── cloudflare-tunnel-config.yml
│   ├── systemd/
│   │   └── darwin.service
│   └── mcp/
│       ├── mcp-config.json
│       └── mcp-server.js
│
├── docs/                        📁 Documentação
│   ├── integrations/
│   │   ├── MCP_GUIDE.md
│   │   ├── CUSTOM_GPT_SETUP.md
│   │   ├── CUSTOM_GPT_INTEGRATION.md
│   │   └── TEST_CUSTOM_GPT.md
│   ├── features/
│   │   ├── DISCOVERY_README.md
│   │   ├── KNOWLEDGE_BASE_GUIDE.md
│   │   ├── STORAGE_ARCHITECTURE.md
│   │   ├── CONVERSAS_NO_DARWIN.md
│   │   └── API_TOKENS.md
│   ├── setup/
│   │   ├── SETUP_AUTOSTART_LINUX.md
│   │   ├── SETUP_AUTOSTART_WSL.md
│   │   └── SETUP_SEM_TERMINAL.md
│   ├── deployment/
│   │   ├── CRIAR_INSTALADORES.md
│   │   └── GUIA_DOMINIOS_E_ACESSO.md
│   ├── reports/
│   │   ├── PRODUCTION_READY_REPORT.md
│   │   ├── DARWIN_100_COMPLETE.md
│   │   └── TESTE_E2E_RELATORIO.md
│   └── archive/
│       ├── PRODUCTION_DEPLOYMENT_PLAN.md
│       ├── SETUP_SUMMARY_JAN2025.md
│       └── README_ARCHIVE.md
│
├── examples/                    🆕 Exemplos de uso
│   └── discovery_request_example.json
│
├── backend/                     ✅ Backend FastAPI
├── frontend/                    ✅ Frontend Next.js
├── scripts/                     ✅ Scripts de setup e utils
├── ingest/                      ✅ Data ingestion
├── data/                        ✅ Dados locais
├── tests/                       ✅ Testes
├── infra/                       ✅ Infrastructure as Code
│
└── archive/                     🗂️ Obsoletos
    ├── capacitor/               (mobile app não usado)
    ├── tauri/                   (desktop app antigo)
    ├── web-interface/           (redundante)
    ├── notebooks/               (se não usado)
    └── old-scripts/             (scripts obsoletos)
```

---

## 🚀 Plano de Execução

### **Fase 1: Organizar Scripts** ✅
```bash
# Mover scripts shell para bin/
mv start-production.sh stop-production.sh bin/
mv start-darwin-wsl.sh setup-autostart.sh bin/
mv deploy.sh setup.sh bin/

# Mover scripts Windows para bin/windows/
mkdir -p bin/windows
mv *.bat *.vbs bin/windows/
```

### **Fase 2: Organizar Configurações** ✅
```bash
# Docker
mv docker-compose*.yml config/docker/

# Cloudflare
mv cloudflare-tunnel-config.yml config/cloudflare/

# Systemd
mv darwin.service config/systemd/

# MCP
mv mcp-config.json mcp-server.js config/mcp/
```

### **Fase 3: Organizar Documentação** ✅
```bash
# Já temos docs/archive/ criado

# Criar subdiretorios
mkdir -p docs/{integrations,features,setup,deployment,reports}

# Mover MCP docs
mv GUIA_CLAUDE_CODE_MCP.md CONFIGURAR_MCP_VSCODE.md docs/integrations/
mv CLAUDE_CODE_MCP_INTEGRATION.md docs/archive/

# Mover Custom GPT docs
mv CUSTOM_GPT_*.md TEST_CUSTOM_GPT.md docs/integrations/

# Mover features docs
mv DISCOVERY_README.md INSTALL_DISCOVERY.md docs/features/
mv KNOWLEDGE_BASE_GUIDE.md IMPORT_ALL_AI_CONVERSATIONS.md docs/features/
mv STORAGE_ARCHITECTURE.md CONVERSAS_NO_DARWIN.md docs/features/
mv AUTOSAVE_CONVERSATIONS.md API_TOKENS.md docs/features/

# Mover setup docs
mv SETUP_AUTOSTART*.md INICIO_RAPIDO.md docs/setup/
mv SETUP_COMPLETO_SEM_TERMINAL.md docs/setup/

# Mover deployment docs
mv CRIAR_INSTALADORES.md GUIA_INSTALADORES_RAPIDO.md docs/deployment/
mv GUIA_DOMINIOS_E_ACESSO.md INTEGRACAO_CLAUDE_CHATGPT.md docs/deployment/

# Mover reports
mv PRODUCTION_READY_REPORT.md DARWIN_100_COMPLETE.md docs/reports/
mv TESTE_E2E_RELATORIO.md CORRECOES_FINAIS.md docs/reports/
mv HISTORICO_COMPLETO_SESSAO.md RECOMENDACOES_DOCUMENTACAO.md docs/reports/
mv RESUMO_ORGANIZACAO_DOCS.md docs/reports/
```

### **Fase 4: Organizar Exemplos** ✅
```bash
mkdir -p examples
mv discovery_request_example.json examples/
```

### **Fase 5: Arquivar Diretórios Não Usados** ✅
```bash
# Verificar se estão vazios ou não usados
mv capacitor/ archive/ 2>/dev/null
mv tauri/ archive/ 2>/dev/null
mv web-interface/ archive/ 2>/dev/null

# Mesclar com archives/ existente se houver
```

### **Fase 6: Limpar Diretórios Desnecessários** ⚠️
```bash
# Mover conteúdo de mcp-config/ para config/mcp/
# Remover mcp-config/ vazio

# Verificar reports/ - mover para docs/reports/
# Verificar results/ - adicionar ao .gitignore se temporário
# Verificar pipeline/ - mover ou arquivar
# Verificar notebooks/ - mover ou arquivar
# Verificar static/ - mover ou arquivar
```

---

## 📋 Checklist de Execução

### **Prioridade Alta** 🔴
- [x] Criar diretórios bin/, bin/windows/, examples/
- [x] Mover scripts (.sh) para bin/
- [x] Mover scripts Windows (.bat, .vbs) para bin/windows/
- [x] Organizar configs em config/{docker,cloudflare,systemd,mcp}/
- [x] Mover exemplos para examples/
- [ ] Organizar docs em subdiretorios
- [ ] Arquivar diretórios não usados (capacitor, tauri, web-interface)

### **Prioridade Média** 🟡
- [ ] Atualizar paths nos scripts movidos
- [ ] Atualizar README.md com nova estrutura
- [ ] Atualizar DOCUMENTATION_INDEX.md com novos paths
- [ ] Criar .gitignore para results/ se temporário
- [ ] Verificar e organizar reports/
- [ ] Verificar e organizar notebooks/

### **Prioridade Baixa** 🟢
- [ ] Consolidar docs redundantes (MCP, setup)
- [ ] Adicionar README em cada subdiretório
- [ ] Criar aliases/symlinks se necessário
- [ ] Documentar nova estrutura

---

## ⚠️ Avisos Importantes

1. **Não deletar nada** - tudo vai para archive/ primeiro
2. **Testar scripts** após mover (paths podem quebrar)
3. **Atualizar documentação** com novos paths
4. **Fazer backup** antes de mudanças grandes
5. **Commit intermediário** após cada fase

---

## 🎯 Resultado Esperado

**Antes:**
- 53 arquivos na raiz (bagunçado)
- 19 diretórios (alguns vazios/não usados)

**Depois:**
- ~5 arquivos na raiz (README, START_HERE, QUICK_REFERENCE, DOCUMENTATION_INDEX, .env.example)
- Estrutura clara: bin/, config/, docs/, examples/, archive/
- Diretórios principais intocados: backend/, frontend/, scripts/, ingest/, data/, tests/, infra/
- Tudo organizado e fácil de navegar

---

**Status:** Pronto para executar
**Próximo Passo:** Executar Fase 1
