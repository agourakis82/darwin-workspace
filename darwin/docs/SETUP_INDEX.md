# 📚 DARWIN Setup & Configuration - Índice Geral

## 🎯 Guias Disponíveis

### **1. Claude Desktop MCP** 🔌
**Arquivo:** [CLAUDE_MCP_SETUP_GUIDE.md](./CLAUDE_MCP_SETUP_GUIDE.md)

**O que é:** Integração local do DARWIN com Claude Desktop
**Dificuldade:** ⭐ Fácil
**Tempo:** ~5 minutos

**Features:**
- ✅ 8 ferramentas disponíveis
- ✅ Acesso localhost (super rápido)
- ✅ 100% privado
- ✅ Memória semântica completa
- ✅ Scientific discovery tools

**Quando usar:** Sessões de trabalho longas, análises profundas, uso diário

---

### **2. Custom GPT (ChatGPT Actions)** 🤖
**Arquivo Principal:** [CUSTOM_GPT_SETUP_GUIDE.md](./CUSTOM_GPT_SETUP_GUIDE.md)
**Quick Start:** [CUSTOM_GPT_QUICK_START.md](./CUSTOM_GPT_QUICK_START.md)

**O que é:** Custom GPT com acesso ao DARWIN via API
**Dificuldade:** ⭐⭐ Médio
**Tempo:** ~15 minutos

**Features:**
- ✅ Acesso web + mobile
- ✅ Compartilhável (link)
- ✅ Seus domínios (api.agourakis.med.br)
- ✅ OpenAPI completo
- ✅ Memória semântica

**Quando usar:** Acesso móvel, compartilhar com equipe, uso rápido

---

### **3. DARWIN 2.0 Project** 🧠
**Arquivo:** Salvo na memória semântica
**ID:** `conv_claude-code_20251001_192236_f0893086dbcc`

**O que é:** Plano completo para DARWIN 2.0 Local-First
**Status:** Planejado, aguardando v1 completo

**Features Planejadas:**
- 🚀 Local models (RTX 4000 ADA 20GB)
- 🧠 Infinite memory
- 🌐 Real-time web search
- 📚 9 scientific domains
- 🔄 Auto-evolutionary system
- 💰 95% cost reduction

---

## 🗺️ Status Atual

### ✅ DARWIN v1 - 100% Funcional

| Componente | Status | URL/Localização |
|-----------|--------|-----------------|
| **Backend API** | ✅ Rodando | http://localhost:8091 |
| **Frontend UI** | ✅ Rodando | http://localhost:3000 |
| **MCP Server** | ✅ Configurado | `~/.config/Claude/claude_desktop_config.json` |
| **GPT Actions** | ✅ Schema pronto | `darwin/config/config/gpt_actions_openapi.yaml` |
| **Semantic Memory** | ✅ ChromaDB | Port 8000 |
| **Redis Cache** | ✅ Rodando | Port 6379 |
| **Domínios Públicos** | ✅ Ativos | api.agourakis.med.br |

### 🎯 Próximos Passos

1. [ ] Testar Claude MCP (5 min)
2. [ ] Configurar Custom GPT (15 min)
3. [ ] Usar ambos diariamente (1 semana)
4. [ ] Acumular memória semântica
5. [ ] Iniciar DARWIN 2.0

---

## 📋 Quick Reference

### Comandos Essenciais

```bash
# Verificar status geral
curl http://localhost:8091/health

# Iniciar backend (se não estiver rodando)
cd ~/workspace/kec-biomaterials-scaffolds/darwin/backend/kec_unified_api
python -m app.main

# Verificar conversas salvas
curl "http://localhost:8091/api/v1/mcp/conversations?limit=5" \
  -H "Authorization: Bearer darwin_1OVPfWvs-ZYn9x1L5HIyaRKcA7-v9uPhwnnr6Sj2VU4"

# Buscar na memória
curl "http://localhost:8091/api/v1/mcp/search?query=DARWIN&top_k=3" \
  -H "Authorization: Bearer darwin_1OVPfWvs-ZYn9x1L5HIyaRKcA7-v9uPhwnnr6Sj2VU4"
```

### URLs Importantes

- **Health Check:** http://localhost:8091/health
- **Web UI:** http://localhost:3000/conversations
- **API Docs:** http://localhost:8091/docs
- **Production API:** https://api.agourakis.med.br
- **Frontend:** https://darwin.agourakis.med.br

### Arquivos de Config

- **Claude MCP:** `~/.config/Claude/claude_desktop_config.json`
- **MCP Server:** `darwin/mcp-config/darwin-mcp-server.py`
- **GPT Actions:** `darwin/config/config/gpt_actions_openapi.yaml`
- **Frontend Env:** `darwin/frontend/ui/.env.local`
- **Backend Config:** `darwin/backend/kec_unified_api/config/production.yaml`

---

## 🔧 Troubleshooting Rápido

### Backend não responde
```bash
# Verificar processo
ps aux | grep uvicorn

# Se não estiver rodando, iniciar
cd ~/workspace/kec-biomaterials-scaffolds/darwin/backend/kec_unified_api
python -m app.main
```

### MCP não aparece no Claude
```bash
# Verificar config
cat ~/.config/Claude/claude_desktop_config.json

# Reiniciar Claude Desktop completamente (Cmd+Q / Alt+F4)
```

### Custom GPT não conecta
```bash
# Verificar se domínio está acessível
curl https://api.agourakis.med.br/health

# Se retornar erro, verificar Cloudflare Tunnel
ps aux | grep cloudflared
```

---

## 📊 Comparação: MCP vs Custom GPT

| Aspecto | Claude MCP | Custom GPT |
|---------|------------|------------|
| **Configuração** | 5 min | 15 min |
| **Acesso** | Desktop only | Web + Mobile |
| **Velocidade** | Muito rápida | Média |
| **Privacidade** | 100% local | Via OpenAI |
| **Compartilhar** | Não | Sim |
| **Custo** | Grátis | Plus ($20/mês) |
| **Recomendado para** | Trabalho diário | Acesso móvel |

**Melhor estratégia:** Use ambos! 🎯

---

## 🎓 Recursos Adicionais

### Documentação
- [DARWIN v1 Completion Report](../docs/) (na memória semântica)
- [DARWIN 2.0 Framework](../docs/) (na memória semântica)
- [Architecture Overview](./ARCHITECTURE.md)
- [API Reference](./API_REFERENCE.md)

### Comunidade & Suporte
- **Issues:** Logs do backend (`darwin/backend/kec_unified_api/logs/`)
- **Health Check:** http://localhost:8091/health
- **System Status:** 15+ componentes monitorados

---

## ✅ Checklist de Configuração Completa

### Inicial
- [ ] DARWIN backend rodando (port 8091)
- [ ] Frontend acessível (port 3000)
- [ ] Health check retorna "healthy"
- [ ] Pode salvar/buscar conversas via API

### Claude MCP
- [ ] Config em `~/.config/Claude/claude_desktop_config.json`
- [ ] Claude Desktop mostra "darwin-research" server
- [ ] Testado busca de memória
- [ ] Testado salvar conversa

### Custom GPT
- [ ] GPT criado no ChatGPT
- [ ] Schema OpenAPI importado (com api.agourakis.med.br)
- [ ] Auth configurada (Bearer token)
- [ ] Testado health check
- [ ] Testado 3 actions (search/save/list)

### Produção
- [ ] Domínios funcionando (api.agourakis.med.br)
- [ ] SSL/HTTPS ativo
- [ ] Cloudflare Tunnel estável
- [ ] Pode acessar de qualquer lugar

---

## 🚀 Você Está Pronto!

Com todos os guias seguidos, você tem:

✅ **Sistema completo** - DARWIN v1 100% funcional
✅ **2 integrações** - Claude Desktop + Custom GPT
✅ **Memória infinita** - ChromaDB + semantic search
✅ **Acesso múltiplo** - Local + Web + Mobile
✅ **Base sólida** - Pronto para DARWIN 2.0

**Próximo passo:** Use diariamente por 1 semana e acumule memória! 🧠💎

---

**Última atualização:** 2025-10-01
**Status:** Production Ready ✅
