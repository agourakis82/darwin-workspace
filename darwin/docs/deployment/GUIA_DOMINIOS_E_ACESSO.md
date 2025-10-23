# 🌐 DARWIN - Guia de Domínios e Acesso

**Data:** 2025-09-30
**Status:** ✅ Backend Configurado | ⚠️ Tunnel em Configuração

---

## 📋 **Status Atual**

### ✅ **Backend API**
- **Local:** http://localhost:8091 ✅ **FUNCIONANDO**
- **Público:** https://api.agourakis.med.br ⚠️ **Aguardando sincronização do tunnel**
- **Status:** RAG++ Full Mode ativo, GPU operacional
- **Componentes:** 15/15 operacionais

### ⏳ **Frontend Web**
- **Local:** http://localhost:3000 (não iniciado ainda)
- **Público:** https://darwin.agourakis.med.br ⏳ **Aguardando frontend start**

### ✅ **Cloudflare Tunnel**
- **Tunnel ID:** e22d8b77-730f-48c3-9c61-f3c4b1fc7327
- **Status:** ✅ Rodando (PID 21332)
- **Config:** `/home/agourakis82/.cloudflared/config.yml`

---

## 🚀 **Como Acessar**

### **Opção 1: Acesso Local (Funciona Agora)**

```bash
# Backend API
curl http://localhost:8091/health

# RAG++ Query
curl -X POST http://localhost:8091/api/v1/rag-plus/query \
  -H "Content-Type: application/json" \
  -d '{
    "query": "What is scaffold porosity?",
    "domain": "biomaterials"
  }'

# Multi-AI Hub
curl -X POST http://localhost:8091/api/v1/multi-ai/chat \
  -H "Content-Type: application/json" \
  -d '{
    "message": "Explain tissue engineering",
    "provider": "auto"
  }'
```

### **Opção 2: Acesso via Domínios Públicos**

**Backend API:**
```bash
# Quando tunnel estiver sincronizado:
https://api.agourakis.med.br/health
https://api.agourakis.med.br/docs  # OpenAPI Swagger
```

**Frontend:**
```bash
# Quando frontend estiver rodando:
https://darwin.agourakis.med.br
```

---

## 🔧 **Configurações**

### **1. Cloudflare Tunnel Config**

Arquivo: `/home/agourakis82/.cloudflared/config.yml`

```yaml
tunnel: e22d8b77-730f-48c3-9c61-f3c4b1fc7327
credentials-file: /home/agourakis82/.cloudflared/e22d8b77-730f-48c3-9c61-f3c4b1fc7327.json

ingress:
  # API Backend (porta 8091)
  - hostname: api.agourakis.med.br
    service: http://localhost:8091
    originRequest:
      noTLSVerify: true
      connectTimeout: 300s
      http2Origin: false

  # Frontend (porta 3000)
  - hostname: darwin.agourakis.med.br
    service: http://localhost:3000
    originRequest:
      noTLSVerify: true
      connectTimeout: 120s
      http2Origin: false

  # Catch-all
  - service: http_status:404
```

### **2. DNS no Cloudflare**

Os seguintes registros DNS estão configurados automaticamente:

- **api.agourakis.med.br** → Tunnel CNAME
- **darwin.agourakis.med.br** → Tunnel CNAME

---

## 🤖 **Integrações com AI**

### **1. Custom GPT (ChatGPT Actions)**

**URL da API:**
```
https://api.agourakis.med.br
```

**OpenAPI Schema:**
```
https://api.agourakis.med.br/openapi.json
```

**Endpoints principais:**
- `/api/v1/rag-plus/query` - RAG++ queries
- `/api/v1/multi-ai/chat` - Multi-AI chat
- `/api/v1/discovery/search` - Scientific paper search
- `/api/v1/kec/analyze` - KEC metrics analysis

### **2. Claude MCP (Model Context Protocol)**

**Arquivo de config:** `/home/agourakis82/workspace/kec-biomaterials-scaffolds/darwin/mcp-config/darwin-mcp-server.py`

**Configuração do Claude Desktop:**

Edite `~/.config/Claude/claude_desktop_config.json`:

```json
{
  "mcpServers": {
    "darwin": {
      "command": "python",
      "args": [
        "/home/agourakis82/workspace/kec-biomaterials-scaffolds/darwin/mcp-config/darwin-mcp-server.py"
      ],
      "env": {
        "DARWIN_API_URL": "https://api.agourakis.med.br"
      }
    }
  }
}
```

**Ferramentas MCP disponíveis:**
1. `darwin_search_papers` - Busca papers científicos
2. `darwin_analyze_scaffold` - Análise KEC de scaffolds
3. `darwin_knowledge_graph_query` - Query no grafo de conhecimento
4. `darwin_multi_ai_chat` - Chat com múltiplas AIs
5. `darwin_tree_search` - Busca em árvore otimizada

---

## 📱 **Iniciar Serviços**

### **Backend (já está rodando)**

```bash
cd /home/agourakis82/workspace/kec-biomaterials-scaffolds/darwin
./start-production.sh
```

**Verificar:**
```bash
curl http://localhost:8091/health
```

### **Cloudflare Tunnel (já está rodando)**

```bash
# Ver status
ps aux | grep cloudflared

# Reiniciar se necessário
pkill cloudflared
cloudflared tunnel run darwin &
```

### **Frontend (próximo passo)**

```bash
cd /home/agourakis82/workspace/kec-biomaterials-scaffolds/darwin/frontend/ui
npm install
npm run dev
```

**Acesso:** http://localhost:3000

---

## 🐛 **Troubleshooting**

### **Erro 523 no domínio público**

```bash
# 1. Verificar backend local
curl http://localhost:8091/health

# 2. Verificar tunnel
ps aux | grep cloudflared

# 3. Reiniciar tunnel
pkill cloudflared
cloudflared tunnel run darwin >/dev/null 2>&1 &

# 4. Aguardar 30-60 segundos e testar
curl https://api.agourakis.med.br/health
```

### **Backend não inicia**

```bash
# Ver logs
tail -f /home/agourakis82/darwin-production/logs/backend.log

# Verificar portas
lsof -i :8091

# Reiniciar
./stop-production.sh
./start-production.sh
```

### **Frontend não carrega**

```bash
# Verificar porta 3000
lsof -i :3000

# Verificar .env.local
cat frontend/ui/.env.local
# Deve ter: NEXT_PUBLIC_DARWIN_URL=https://api.agourakis.med.br
```

---

## 📊 **Status dos Componentes**

| Componente | Status | URL |
|------------|--------|-----|
| **Backend API** | ✅ Operacional | http://localhost:8091 |
| **RAG++ Full** | ✅ Ativo | Vertex AI configurado |
| **GPU** | ✅ RTX 4000 20GB | 2GB usados, 30°C |
| **Multi-AI Hub** | ✅ Operacional | GPT-4, Claude, Gemini, Ollama |
| **Cloudflare Tunnel** | ✅ Rodando | Túnel ativo |
| **DNS api.agourakis.med.br** | ✅ Configurado | Aguardando sync |
| **DNS darwin.agourakis.med.br** | ✅ Configurado | Aguardando frontend |
| **Frontend** | ⏳ Pendente | Precisa iniciar |

---

## 🎯 **Próximos Passos**

1. **Aguardar sincronização do Cloudflare Tunnel** (5-10 minutos)
   - Testar: `curl https://api.agourakis.med.br/health`

2. **Iniciar Frontend**
   ```bash
   cd frontend/ui
   npm run dev
   ```

3. **Testar Frontend público**
   - Acesso: https://darwin.agourakis.med.br

4. **Configurar Custom GPT**
   - URL: https://api.agourakis.med.br
   - Schema: https://api.agourakis.med.br/openapi.json

5. **Configurar Claude MCP**
   - Editar `claude_desktop_config.json`
   - Reiniciar Claude Desktop

---

## 📚 **Documentação Relacionada**

- `INTEGRACAO_CLAUDE_CHATGPT.md` - Guia completo de integrações
- `CRIAR_INSTALADORES.md` - Como criar instaladores desktop
- `GUIA_INSTALADORES_RAPIDO.md` - Guia rápido de instaladores
- `scripts/activate_rag_full.sh` - Script de ativação RAG++ Full

---

## ✅ **Verificação Rápida**

```bash
# Backend local
curl http://localhost:8091/health | jq '.status'

# Componentes
curl http://localhost:8091/health | jq '.components.rag_plus'

# GPU
nvidia-smi --query-gpu=name,memory.used,memory.total --format=csv,noheader

# Tunnel
ps aux | grep cloudflared | grep -v grep
```

---

**Criado por:** Claude Code
**Data:** 2025-09-30
**Status:** Backend Operacional | Túnel Configurado | Frontend Pendente
