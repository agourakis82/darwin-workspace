# Darwin MCP Server - Múltiplas Instâncias

## Configuração de Instâncias Paralelas

Este sistema está configurado para rodar **duas instâncias independentes** do MCP Darwin Server, permitindo que múltiplas sessões do Claude Code trabalhem simultaneamente sem conflitos.

---

## 📋 Instâncias Configuradas

### Instância Principal (Porta 3334)
- **Porta**: 3334
- **URL**: http://localhost:3334
- **Uso**: Sessão Claude Code desenvolvendo Chiuratto AI
- **Serviço**: `mcp-web.service` (atualmente desabilitado - gerenciado por outro processo)
- **Log**: `/home/agourakis82/workspace/kec-biomaterials-scaffolds/mcp-darwin-server/mcp-web.log`
- **PID**: `/home/agourakis82/workspace/kec-biomaterials-scaffolds/mcp-darwin-server/run/web-server.pid`

**Scripts**:
```bash
./scripts/start_web.sh
./scripts/stop_web.sh
```

---

### Instância Alternativa (Porta 3335)
- **Porta**: 3335
- **URL**: http://localhost:3335
- **Uso**: Esta sessão (debug e desenvolvimento geral)
- **Serviço**: `mcp-web-alt.service` (habilitado e ativo)
- **Log**: `/home/agourakis82/workspace/kec-biomaterials-scaffolds/mcp-darwin-server/mcp-web-alt.log`
- **PID**: `/home/agourakis82/workspace/kec-biomaterials-scaffolds/mcp-darwin-server/run/web-server-alt.pid`

**Scripts**:
```bash
./scripts/start_web_alt.sh
./scripts/stop_web_alt.sh
```

**Controle via Systemd**:
```bash
# Status
systemctl --user status mcp-web-alt.service

# Iniciar
systemctl --user start mcp-web-alt.service

# Parar
systemctl --user stop mcp-web-alt.service

# Restart
systemctl --user restart mcp-web-alt.service

# Desabilitar autostart
systemctl --user disable mcp-web-alt.service

# Ver logs
journalctl --user -u mcp-web-alt.service -f
```

---

## 🔧 Tools Disponíveis (Ambas Instâncias)

1. **darwin_health_check** - Verificar saúde do sistema Darwin
2. **darwin_query_ai** - Consultar modelos AI via Ollama
3. **darwin_research_biomaterials** - Pesquisa especializada em biomateriais
4. **darwin_research_literature** - Análise de literatura científica
5. **darwin_save_memory** - Salvar memória semântica no ChromaDB
6. **darwin_search_memory** - Buscar memórias armazenadas

---

## 🧪 Testes Rápidos

### Health Check (Porta 3335)
```bash
curl http://localhost:3335/health | jq
```

### Listar Tools
```bash
curl http://localhost:3335/tools | jq
```

### Testar Darwin Health Check
```bash
curl -X POST http://localhost:3335/execute/darwin_health_check | jq
```

### Testar Query AI
```bash
curl -X POST http://localhost:3335/execute/darwin_query_ai \
  -H "Content-Type: application/json" \
  -d '{"prompt": "What is tissue engineering?", "model": "llama3.2:3b"}' | jq
```

### Buscar Memória
```bash
curl -X POST http://localhost:3335/execute/darwin_search_memory \
  -H "Content-Type: application/json" \
  -d '{"query": "biomaterials", "top_k": 3}' | jq
```

---

## 🔍 Monitoramento

### Ver processos ativos
```bash
lsof -i :3334 -i :3335
```

### Logs em tempo real (instância alt)
```bash
tail -f /home/agourakis82/workspace/kec-biomaterials-scaffolds/mcp-darwin-server/mcp-web-alt.log
```

### Status de todos os serviços Darwin
```bash
systemctl --user status darwin-backend mcp-web-alt cloudflared-darwin
```

---

## 🎯 Backend Darwin Compartilhado

Ambas as instâncias MCP se conectam ao **mesmo backend Darwin**:
- **URL**: http://localhost:8091
- **Ollama**: http://localhost:11434
- **Modelos**: 11 modelos disponíveis
- **Status**: `systemctl --user status darwin-backend`

---

## 🚀 Próximos Passos

Para adicionar mais instâncias, basta:

1. Escolher uma nova porta (ex: 3336)
2. Copiar `scripts/start_web_alt.sh` → `start_web_alt2.sh` e ajustar PORT
3. Criar novo serviço systemd com a porta correspondente
4. Habilitar e iniciar

---

## 📝 Notas

- Cada instância é totalmente independente
- Compartilham o mesmo backend Darwin (8091)
- Logs separados facilitam debugging
- Autostart configurado via systemd
- Sem conflitos entre sessões do Claude Code

**Data de criação**: 2025-10-10
**Criado por**: Claude Code debug session
