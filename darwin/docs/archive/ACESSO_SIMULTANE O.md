# ✅ Darwin - Acesso Simultâneo Multi-Plataforma

**Status:** Backend rodando e acessível
**Porta:** 8091
**URL Local:** http://localhost:8091
**Uptime:** 22 minutos

---

## 🌐 BACKENDS DISPONÍVEIS AGORA

### 1. ✅ **Backend Principal (Rodando)**

```bash
Status:  ✅ ATIVO
PID:     2555162, 2555164, 2570217
Porta:   8091
URL:     http://localhost:8091
Health:  /health → "healthy"
```

**Acessível para:**
- ✅ Claude Code (este terminal)
- ✅ Claude Desktop (via MCP server)
- ✅ Custom GPT (via API direta)
- ✅ Frontend em desenvolvimento

---

## 🔌 COMO CADA PLATAFORMA ACESSA

### 1. **Claude Code** (Você está usando agora)

```bash
# Direto via localhost
curl http://localhost:8091/api/v1/plugins/meta-discovery/hypotheses/generate-batch \
  -H "Authorization: Bearer darwin_MCP_2025_PERMANENT_TOKEN_FOR_CLAUDE" \
  -H "Content-Type: application/json" \
  -d '{"num_hypotheses": 5, "mode": "serendipity"}'
```

**Status:** ✅ Funcionando

---

### 2. **Claude Desktop** (via MCP Server)

**Configuração:** `~/.config/Claude/claude_desktop_config.json`

```json
{
  "mcpServers": {
    "darwin-discovery": {
      "command": "node",
      "args": ["/path/to/darwin/config/mcp/mcp-server.js"],
      "env": {
        "DARWIN_API_URL": "http://localhost:8091",
        "DARWIN_API_TOKEN": "darwin_MCP_2025_PERMANENT_TOKEN_FOR_CLAUDE"
      }
    }
  }
}
```

**O MCP Server age como proxy:**
```
Claude Desktop → MCP Server (Node.js) → Darwin Backend (FastAPI)
                 Port: N/A              Port: 8091
```

**Status:** ✅ Deve funcionar (backend acessível)

---

### 3. **Custom GPT** (via API Externa)

Para Custom GPT acessar, você precisa expor o backend publicamente.

**Opções:**

#### Opção A: Cloudflare Tunnel (Recomendado - Grátis)

```bash
# Você já tem cloudflared instalado
# Criar tunnel para porta 8091
cloudflared tunnel --url http://localhost:8091

# Output será algo como:
# https://random-string.trycloudflare.com
```

Então no Custom GPT, configure:
```
Server URL: https://random-string.trycloudflare.com
Authentication: Bearer darwin_MCP_2025_PERMANENT_TOKEN_FOR_CLAUDE
```

#### Opção B: ngrok (Alternativa)

```bash
# Instalar ngrok
sudo snap install ngrok

# Expor porta 8091
ngrok http 8091

# Output será:
# https://xxxx-xx-xxx-xxx-xx.ngrok-free.app
```

**Status:** ⏳ Precisa configurar tunnel (se quiser acesso externo)

---

## 🚀 MANTER BACKEND RODANDO EM BACKGROUND

O backend já está rodando, mas se precisar reiniciar ou garantir que rode sempre:

### Método 1: Nohup (Atual)

```bash
# Verificar se está rodando
ps aux | grep start_server.py

# Se precisar reiniciar:
cd /home/agourakis82/workspace/kec-biomaterials-scaffolds/darwin/backend/kec_unified_api
nohup python3 start_server.py > /tmp/darwin_backend.log 2>&1 &

# Ver logs:
tail -f /tmp/darwin_backend.log
```

### Método 2: Screen/Tmux (Recomendado para Desenvolvimento)

```bash
# Criar sessão screen
screen -S darwin-backend

# Dentro do screen:
cd /home/agourakis82/workspace/kec-biomaterials-scaffolds/darwin/backend/kec_unified_api
python3 start_server.py

# Pressionar Ctrl+A, depois D para desanexar
# Reattach depois com: screen -r darwin-backend
```

### Método 3: Systemd Service (Produção)

```bash
# Criar service
sudo nano /etc/systemd/system/darwin.service
```

Conteúdo:
```ini
[Unit]
Description=Darwin Meta-Discovery Backend
After=network.target

[Service]
Type=simple
User=agourakis82
WorkingDirectory=/home/agourakis82/workspace/kec-biomaterials-scaffolds/darwin/backend/kec_unified_api
ExecStart=/usr/bin/python3 start_server.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

```bash
# Habilitar e iniciar
sudo systemctl enable darwin
sudo systemctl start darwin

# Status
sudo systemctl status darwin
```

---

## 🔄 DESENVOLVIMENTO FRONTEND ENQUANTO BACKEND RODA

**Situação Atual:**
- ✅ Backend: Porta 8091 (rodando)
- 🔨 Frontend: Porta 3000 (vamos iniciar)

**Não há conflito!** As portas são diferentes.

### Iniciar Frontend (Sem Afetar Backend)

```bash
# Terminal 1: Backend continua rodando (porta 8091)
# Você não precisa fazer nada aqui

# Terminal 2: Iniciar frontend (porta 3000)
cd /home/agourakis82/workspace/kec-biomaterials-scaffolds/darwin/frontend/ui
npm run dev
```

**Ambos rodam simultaneamente:**
```
Backend:  http://localhost:8091  (API para todos)
Frontend: http://localhost:3000  (UI visual)
```

---

## 🧪 TESTAR ACESSO SIMULTÂNEO

### Teste 1: Claude Code (Este Terminal)

```bash
# Gerar hipótese
curl -X POST http://localhost:8091/api/v1/plugins/meta-discovery/hypotheses/generate-batch \
  -H "Authorization: Bearer darwin_MCP_2025_PERMANENT_TOKEN_FOR_CLAUDE" \
  -H "Content-Type: application/json" \
  -d '{"num_hypotheses": 1, "mode": "serendipity"}'
```

### Teste 2: Frontend (Navegador)

```bash
# Iniciar frontend
cd /home/agourakis82/workspace/kec-biomaterials-scaffolds/darwin/frontend/ui
npm run dev

# Abrir http://localhost:3000/darwin-pro
# Clicar "Generate Hypotheses"
# Backend responde normalmente
```

### Teste 3: Claude Desktop (MCP)

```bash
# No Claude Desktop, usar comando:
# "Generate 3 scientific hypotheses using Darwin"

# MCP server chama:
# http://localhost:8091/api/v1/plugins/meta-discovery/hypotheses/generate-batch
```

### Teste 4: Custom GPT (Se configurar tunnel)

```bash
# 1. Criar tunnel:
cloudflared tunnel --url http://localhost:8091

# 2. Copiar URL (ex: https://abc123.trycloudflare.com)

# 3. No Custom GPT, testar:
POST https://abc123.trycloudflare.com/api/v1/plugins/meta-discovery/hypotheses/generate-batch
Headers:
  Authorization: Bearer darwin_MCP_2025_PERMANENT_TOKEN_FOR_CLAUDE
  Content-Type: application/json
Body:
  {"num_hypotheses": 3, "mode": "serendipity"}
```

---

## 📊 MONITORAMENTO

### Ver Requisições em Tempo Real

```bash
# Logs do backend
tail -f /tmp/darwin_backend.log

# Ou se rodando em screen/tmux:
screen -r darwin-backend  # Ver output direto
```

### Verificar Health de Todos os Componentes

```bash
# Backend health
curl -s http://localhost:8091/health | python3 -m json.tool

# Plugins ativos
curl -s http://localhost:8091/api/v1/plugins | python3 -m json.tool

# Frontend (depois de iniciar)
curl -s http://localhost:3000
```

---

## 🔐 SEGURANÇA COM MÚLTIPLOS ACESSOS

### Rate Limiting Já Implementado

O backend tem rate limiting por token:
```python
# 1000-10000 requisições/hora dependendo do tipo de token
# Seu token: darwin_MCP_2025_PERMANENT_TOKEN_FOR_CLAUDE
# Limite: 10000 req/hora (admin tier)
```

Isso significa que todos os acessos (Claude Code, Desktop, Custom GPT, Frontend) compartilham o mesmo limite de 10k req/hora.

**É suficiente para:**
- ✅ Desenvolvimento frontend
- ✅ Claude Desktop uso normal
- ✅ Custom GPT demonstrações
- ✅ Claude Code experimentação

**Excederia apenas se:**
- ❌ Loop infinito de requisições
- ❌ Múltiplos usuários simultâneos intensivos

---

## 🎯 CONFIGURAÇÃO RECOMENDADA

### Setup Ideal para Desenvolvimento

```
Terminal 1 (Screen "darwin-backend"):
  → Backend rodando (porta 8091)
  → Logs visíveis
  → Desanexado (Ctrl+A+D)

Terminal 2 (Este - Claude Code):
  → Desenvolvimento e testes
  → Acesso direto ao backend

Terminal 3:
  → Frontend dev server (porta 3000)
  → npm run dev
  → Recarga automática

Claude Desktop:
  → MCP configurado
  → Acesso via localhost:8091

Custom GPT (Opcional):
  → Cloudflare tunnel ativo
  → Acesso público seguro
```

---

## 🚀 INICIAR TUDO AGORA

### Script Completo

```bash
#!/bin/bash

echo "🚀 Iniciando Darwin - Acesso Multi-Plataforma"

# 1. Verificar backend
if pgrep -f "start_server.py" > /dev/null; then
    echo "✅ Backend já rodando"
else
    echo "🔄 Iniciando backend..."
    cd /home/agourakis82/workspace/kec-biomaterials-scaffolds/darwin/backend/kec_unified_api
    nohup python3 start_server.py > /tmp/darwin_backend.log 2>&1 &
    sleep 3
fi

# 2. Testar backend
if curl -s http://localhost:8091/health > /dev/null; then
    echo "✅ Backend acessível"
else
    echo "❌ Backend não responde"
    exit 1
fi

# 3. Iniciar frontend (opcional)
read -p "Iniciar frontend também? (y/n) " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    cd /home/agourakis82/workspace/kec-biomaterials-scaffolds/darwin/frontend/ui
    echo "🎨 Iniciando frontend em http://localhost:3000"
    npm run dev
fi
```

Salvar como `/home/agourakis82/workspace/kec-biomaterials-scaffolds/darwin/start-all.sh`

```bash
chmod +x /home/agourakis82/workspace/kec-biomaterials-scaffolds/darwin/start-all.sh
./start-all.sh
```

---

## 🎯 RESUMO

```
BACKEND DARWIN:
  Status:     ✅ RODANDO
  Porta:      8091
  URL Local:  http://localhost:8091
  Acessível:  Claude Code, Claude Desktop (MCP), Frontend

FRONTEND (ao iniciar):
  Porta:      3000
  URL:        http://localhost:3000
  Acessa:     Backend via localhost:8091

CLAUDE DESKTOP:
  Via:        MCP Server → localhost:8091
  Status:     ✅ Pronto (backend acessível)

CUSTOM GPT:
  Requer:     Cloudflare tunnel ou ngrok
  Status:     ⏳ Opcional (configurar se necessário)

DESENVOLVIMENTO:
  ✅ Pode desenvolver frontend sem afetar backend
  ✅ Todos podem acessar backend simultaneamente
  ✅ Rate limit: 10k req/hora (suficiente)
```

---

**Agora você pode:**
1. ✅ Usar Claude Code (este terminal)
2. ✅ Usar Claude Desktop (via MCP)
3. ✅ Desenvolver frontend (porta 3000)
4. ✅ (Opcional) Expor para Custom GPT

**Tudo ao mesmo tempo! 🚀**
