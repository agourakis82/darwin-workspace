# 📚 DARWIN Documentation Index

**Last Updated:** 2025-09-30
**System Version:** 1.0.0
**Status:** ✅ Production Ready

---

## 🎯 Quick Navigation

| If you want to... | Read this file |
|-------------------|----------------|
| **Start from scratch** | [START_HERE.md](./START_HERE.md) |
| **Quick commands reference** | [QUICK_REFERENCE.md](./QUICK_REFERENCE.md) |
| **Understand the system** | [README.md](./README.md) |
| **Configure MCP for Claude Code** | [docs/integrations/CONFIGURAR_MCP_VSCODE.md](./docs/integrations/CONFIGURAR_MCP_VSCODE.md) |
| **Setup Custom GPT** | [docs/integrations/CUSTOM_GPT_SETUP.md](./docs/integrations/CUSTOM_GPT_SETUP.md) |
| **Manage API tokens** | [docs/features/API_TOKENS.md](./docs/features/API_TOKENS.md) |
| **Import AI conversations** | [docs/features/IMPORT_ALL_AI_CONVERSATIONS.md](./docs/features/IMPORT_ALL_AI_CONVERSATIONS.md) |
| **Run discoveries** | [docs/features/DISCOVERY_README.md](./docs/features/DISCOVERY_README.md) |
| **Setup auto-start** | [docs/setup/SETUP_AUTOSTART_WSL.md](./docs/setup/SETUP_AUTOSTART_WSL.md) (Windows) or [docs/setup/SETUP_AUTOSTART.md](./docs/setup/SETUP_AUTOSTART.md) (Linux) |
| **Access public domains** | [docs/deployment/GUIA_DOMINIOS_E_ACESSO.md](./docs/deployment/GUIA_DOMINIOS_E_ACESSO.md) |

---

## 📋 Documentation Structure

### **1. Core Documentation** 🎯

| File | Purpose | Status | Last Updated |
|------|---------|--------|--------------|
| [README.md](./README.md) | Main project overview and features | ⚠️ Needs port update (8091→8091) | 2025-01-30 |
| [START_HERE.md](./START_HERE.md) | Complete production setup guide | ⚠️ Needs port update | 2025-01-30 |
| [QUICK_REFERENCE.md](./QUICK_REFERENCE.md) | Command cheatsheet and quick reference | ⚠️ Needs port update | 2025-09-30 |

**Action Required:** Update backend port from 8091 to 8091 in all three files.

---

### **2. MCP Integration** 🔌

| File | Purpose | Status | Audience |
|------|---------|--------|----------|
| [GUIA_CLAUDE_CODE_MCP.md](./GUIA_CLAUDE_CODE_MCP.md) | Complete MCP usage guide (Portuguese) | ✅ Current | End users |
| [CONFIGURAR_MCP_VSCODE.md](./CONFIGURAR_MCP_VSCODE.md) | MCP configuration for VS Code/Claude Desktop | ✅ Current | End users |
| [CLAUDE_CODE_MCP_INTEGRATION.md](./CLAUDE_CODE_MCP_INTEGRATION.md) | Conceptual MCP integration explanation | 🔄 Redundant with GUIA_CLAUDE_CODE_MCP | Developers |

**Recommendation:** Consolidate into single `MCP_COMPLETE_GUIDE.md` merging GUIA + CONFIGURAR, archive CLAUDE_CODE_MCP_INTEGRATION.

---

### **3. Custom GPT Integration** 🤖

| File | Purpose | Status | Audience |
|------|---------|--------|----------|
| [CUSTOM_GPT_SETUP.md](./CUSTOM_GPT_SETUP.md) | Setup ChatGPT Actions API | ✅ Valid | End users |
| [CUSTOM_GPT_INTEGRATION.md](./CUSTOM_GPT_INTEGRATION.md) | Router code and implementation | ✅ Valid | Developers |
| [TEST_CUSTOM_GPT.md](./TEST_CUSTOM_GPT.md) | Testing guide for Custom GPT | ✅ Valid | QA/Users |
| [INTEGRACAO_CLAUDE_CHATGPT.md](./INTEGRACAO_CLAUDE_CHATGPT.md) | Complete integration guide (Portuguese) | ✅ Valid | End users |

**Status:** All files valid, serve different purposes. Add cross-references.

---

### **4. Discovery Engine** 🔬

| File | Purpose | Status | Audience |
|------|---------|--------|----------|
| [DISCOVERY_README.md](./DISCOVERY_README.md) | Discovery Engine usage and examples | ✅ Valid | Researchers |
| [INSTALL_DISCOVERY.md](./INSTALL_DISCOVERY.md) | Installation and setup guide | ✅ Valid | System admins |

**Status:** Both valid and complementary.

---

### **5. Knowledge Base & RAG++** 📚

| File | Purpose | Status | Audience |
|------|---------|--------|----------|
| [KNOWLEDGE_BASE_GUIDE.md](./KNOWLEDGE_BASE_GUIDE.md) | RAG++ and knowledge ingestion | ✅ Valid | End users |
| [IMPORT_ALL_AI_CONVERSATIONS.md](./IMPORT_ALL_AI_CONVERSATIONS.md) | Import conversations from all AI platforms | ✅ Valid | End users |
| [STORAGE_ARCHITECTURE.md](./STORAGE_ARCHITECTURE.md) | How data is stored (ChromaDB) | ✅ Valid | Developers |
| [CONVERSAS_NO_DARWIN.md](./CONVERSAS_NO_DARWIN.md) | Conversation storage system | ✅ Current (Sep 30) | End users |
| [AUTOSAVE_CONVERSATIONS.md](./AUTOSAVE_CONVERSATIONS.md) | Auto-save script documentation | ✅ Current (Sep 30) | End users |

**Status:** All valid, well-organized.

---

### **6. Authentication & Security** 🔐

| File | Purpose | Status | Audience |
|------|---------|--------|----------|
| [API_TOKENS.md](./API_TOKENS.md) | API token management and security | ✅ Current (Sep 30) | Developers/Admins |

**Status:** Recently created, fully up to date.

---

### **7. Setup & Installation** ⚙️

| File | Purpose | Status | Audience |
|------|---------|--------|----------|
| [INICIO_RAPIDO.md](./INICIO_RAPIDO.md) | Quick start without terminal (Portuguese) | 🔄 Redundant | End users |
| [SETUP_COMPLETO_SEM_TERMINAL.md](./SETUP_COMPLETO_SEM_TERMINAL.md) | Complete setup without terminal | 🔄 Redundant | End users |
| [SETUP_AUTOSTART.md](./SETUP_AUTOSTART.md) | Auto-start with systemd (Linux) | ✅ Valid | Linux users |
| [SETUP_AUTOSTART_WSL.md](./SETUP_AUTOSTART_WSL.md) | Auto-start for WSL (Windows) | ✅ Valid | Windows users |

**Recommendation:** Merge INICIO_RAPIDO + SETUP_COMPLETO_SEM_TERMINAL → Single `SETUP_SEM_TERMINAL_COMPLETO.md`

---

### **8. Deployment & Installers** 📦

| File | Purpose | Status | Audience |
|------|---------|--------|----------|
| [CRIAR_INSTALADORES.md](./CRIAR_INSTALADORES.md) | Create desktop app installers | ✅ Valid | Developers |
| [GUIA_INSTALADORES_RAPIDO.md](./GUIA_INSTALADORES_RAPIDO.md) | Quick installer guide | 🔄 Redundant | Developers |
| [GUIA_DOMINIOS_E_ACESSO.md](./GUIA_DOMINIOS_E_ACESSO.md) | Domain and public access setup | ✅ Current (Sep 30) | System admins |
| [PRODUCTION_DEPLOYMENT_PLAN.md](./PRODUCTION_DEPLOYMENT_PLAN.md) | Deployment planning | ⚠️ Obsolete (already deployed) | Archive |

**Recommendation:**
- Merge GUIA_INSTALADORES_RAPIDO into CRIAR_INSTALADORES (add "Quick Start" section)
- Archive PRODUCTION_DEPLOYMENT_PLAN (historical, deployment completed Sep 30)

---

### **9. Status Reports & Completion** 📊

| File | Purpose | Status | Date | Audience |
|------|---------|--------|------|----------|
| [PRODUCTION_READY_REPORT.md](./PRODUCTION_READY_REPORT.md) | Production readiness report | ✅ Current | 2025-09-30 | Stakeholders |
| [DARWIN_100_COMPLETE.md](./DARWIN_100_COMPLETE.md) | 100% completion milestone | ✅ Current | 2025-09-30 | Stakeholders |
| [CORRECOES_FINAIS.md](./CORRECOES_FINAIS.md) | Final corrections log | ✅ Current | 2025-09-30 | Developers |
| [TESTE_E2E_RELATORIO.md](./TESTE_E2E_RELATORIO.md) | End-to-end test report | ✅ Current | 2025-09-30 | QA/Developers |
| [HISTORICO_COMPLETO_SESSAO.md](./HISTORICO_COMPLETO_SESSAO.md) | Complete session history | ✅ Current | 2025-09-30 | Developers |

**Status:** All current, provide snapshot of system as of Sep 30, 2025.

---

### **10. Legacy/Outdated** 🗂️

| File | Purpose | Why Obsolete | Action |
|------|---------|--------------|--------|
| [SETUP_SUMMARY.md](./SETUP_SUMMARY.md) | Implementation summary | Dated (Jan 2025), superseded by Sep 30 reports | Archive |

---

## 📁 Recommended Structure

### **Current State** (32 files in root)
```
darwin/
├── README.md
├── START_HERE.md
├── QUICK_REFERENCE.md
├── API_TOKENS.md
├── CONFIGURAR_MCP_VSCODE.md
├── ... (29 other .md files)
```

### **Proposed Structure** (Organized)
```
darwin/
├── README.md ✅ (main entry)
├── START_HERE.md ✅ (comprehensive setup)
├── QUICK_REFERENCE.md ✅ (cheatsheet)
├── DOCUMENTATION_INDEX.md 🆕 (this file)
│
└── docs/
    ├── integrations/
    │   ├── MCP_COMPLETE_GUIDE.md 🆕 (merge GUIA_CLAUDE_CODE + CONFIGURAR_MCP)
    │   ├── CUSTOM_GPT_SETUP.md
    │   ├── CUSTOM_GPT_INTEGRATION.md
    │   ├── TEST_CUSTOM_GPT.md
    │   └── INTEGRACAO_CLAUDE_CHATGPT.md
    │
    ├── features/
    │   ├── DISCOVERY_README.md
    │   ├── KNOWLEDGE_BASE_GUIDE.md
    │   ├── IMPORT_ALL_AI_CONVERSATIONS.md
    │   ├── STORAGE_ARCHITECTURE.md
    │   ├── CONVERSAS_NO_DARWIN.md
    │   ├── AUTOSAVE_CONVERSATIONS.md
    │   └── API_TOKENS.md
    │
    ├── setup/
    │   ├── SETUP_SEM_TERMINAL_COMPLETO.md 🆕 (merge INICIO_RAPIDO + SETUP_COMPLETO)
    │   ├── SETUP_AUTOSTART_LINUX.md (rename from SETUP_AUTOSTART.md)
    │   └── SETUP_AUTOSTART_WSL.md
    │
    ├── deployment/
    │   ├── CRIAR_INSTALADORES.md (add quick start section)
    │   └── GUIA_DOMINIOS_E_ACESSO.md
    │
    ├── reports/ (current status, Sep 30, 2025)
    │   ├── PRODUCTION_READY_REPORT.md
    │   ├── DARWIN_100_COMPLETE.md
    │   ├── CORRECOES_FINAIS.md
    │   ├── TESTE_E2E_RELATORIO.md
    │   └── HISTORICO_COMPLETO_SESSAO.md
    │
    └── archive/ (historical/obsolete)
        ├── SETUP_SUMMARY_JAN2025.md
        ├── PRODUCTION_DEPLOYMENT_PLAN.md
        ├── GUIA_INSTALADORES_RAPIDO.md (absorbed into CRIAR_INSTALADORES)
        └── CLAUDE_CODE_MCP_INTEGRATION.md (absorbed into MCP_COMPLETE_GUIDE)
```

---

## 🔧 Maintenance Actions Required

### **Priority 1: Critical Updates** 🔴

1. **Update Backend Port (8091 → 8091)** in:
   - [ ] README.md
   - [ ] START_HERE.md
   - [ ] QUICK_REFERENCE.md
   - [ ] Any other files with `localhost:8091` or `api.agourakis.med.br:8091`

### **Priority 2: Consolidation** 🟡

2. **Merge Duplicate MCP Guides:**
   - [ ] Create `docs/integrations/MCP_COMPLETE_GUIDE.md`
   - [ ] Merge content from GUIA_CLAUDE_CODE_MCP.md
   - [ ] Merge content from CONFIGURAR_MCP_VSCODE.md
   - [ ] Move CLAUDE_CODE_MCP_INTEGRATION.md to archive/

3. **Merge Duplicate Setup Guides:**
   - [ ] Create `docs/setup/SETUP_SEM_TERMINAL_COMPLETO.md`
   - [ ] Merge INICIO_RAPIDO.md
   - [ ] Merge SETUP_COMPLETO_SEM_TERMINAL.md
   - [ ] Delete originals

4. **Merge Installer Guides:**
   - [ ] Add "Quick Start" section to CRIAR_INSTALADORES.md
   - [ ] Move GUIA_INSTALADORES_RAPIDO.md to archive/

### **Priority 3: Organization** 🟢

5. **Create Directory Structure:**
   - [ ] Create `docs/integrations/`
   - [ ] Create `docs/features/`
   - [ ] Create `docs/setup/`
   - [ ] Create `docs/deployment/`
   - [ ] Create `docs/reports/`
   - [ ] Create `docs/archive/`

6. **Move Files to Appropriate Directories:**
   - [ ] Move all integration docs → `docs/integrations/`
   - [ ] Move all feature docs → `docs/features/`
   - [ ] Move all setup docs → `docs/setup/`
   - [ ] Move all deployment docs → `docs/deployment/`
   - [ ] Move all reports → `docs/reports/`
   - [ ] Move obsolete files → `docs/archive/`

7. **Add Cross-References:**
   - [ ] Add "See also" sections to related files
   - [ ] Add navigation links at top of each file

8. **Add Metadata to All Files:**
   - [ ] Add "Last Updated: YYYY-MM-DD" footer
   - [ ] Add "Status: ✅ Current | ⚠️ Needs Update | 🗂️ Archived"
   - [ ] Add "Audience: End Users | Developers | System Admins"

---

## 📊 Documentation Statistics

| Metric | Count |
|--------|-------|
| **Total Files** | 32 |
| **Valid & Current** | 21 (66%) |
| **Need Updates** | 3 (9%) |
| **Redundant** | 6 (19%) |
| **Obsolete/Archive** | 2 (6%) |
| **Created Sep 30, 2025** | 11 (34%) |
| **Average File Size** | ~850 lines |

---

## 🎯 System Information

**Current Configuration (Sep 30, 2025):**
- **Backend:** FastAPI on port **8091** (not 8091!)
- **Frontend:** Next.js 14 on port **3002**
- **Cloudflare Tunnel:** Active
  - https://darwin.agourakis.med.br (Frontend)
  - https://api.agourakis.med.br (Backend)
  - https://mcp.agourakis.med.br (MCP Server)
- **Auth:** JWT + API Tokens (implemented Sep 30)
- **MCP:** Server created Sep 30 (`mcp-server.js`)
- **Custom GPT:** Active via ChatGPT Actions
- **RAG++:** ChromaDB + Ollama embeddings
- **Discovery:** 6-agent ensemble (GPT-4, Claude, Gemini, Ollama llama3/mistral, o3)

---

## 📞 Support & Contribution

- **Issues:** Report at repository issue tracker
- **Email:** contato@agourakis.med.br
- **API Docs:** https://api.agourakis.med.br/docs
- **Frontend:** https://darwin.agourakis.med.br

---

**Last Updated:** 2025-09-30
**Maintained by:** Dr. Demetrios Chiuratto Agourakis
