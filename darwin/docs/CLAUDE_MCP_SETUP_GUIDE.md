# 🔧 Claude Desktop MCP - Guia de Configuração

## ✅ Status Atual
- ✅ Config instalado em `~/.config/Claude/claude_desktop_config.json`
- ✅ MCP Server criado em `darwin/mcp-config/darwin-mcp-server.py`
- ✅ 8 ferramentas disponíveis

---

## 📋 Passos para Ativar no Claude Desktop

### **Passo 1: Certifique-se que DARWIN está rodando**

```bash
# Terminal 1: Verificar backend
curl http://localhost:8091/health

# Deve retornar: {"status":"healthy", ...}
```

Se não estiver rodando:
```bash
cd ~/workspace/kec-biomaterials-scaffolds/darwin/backend/kec_unified_api
python -m app.main
```

### **Passo 2: Abrir Claude Desktop**

1. Abra o aplicativo **Claude Desktop**
2. Faça login (se necessário)

### **Passo 3: Verificar MCP Server no Menu**

1. No Claude Desktop, clique no ícone de **🔌 (plug)** no canto inferior esquerdo
2. Ou vá em: **Settings → Developer → MCP Servers**
3. Você deve ver: **"darwin-research"** listado

**Se não aparecer:**
- Feche completamente o Claude Desktop (Cmd+Q no Mac, Alt+F4 no Windows)
- Reabra o Claude Desktop
- O MCP server será carregado automaticamente

### **Passo 4: Verificar Ferramentas Disponíveis**

Em uma nova conversa no Claude Desktop, ele deve automaticamente detectar as ferramentas.

**Para testar**, digite:

```
"Busque conversas sobre biomaterials na memória semântica"
```

Claude deve usar a ferramenta `darwin_memory_search` automaticamente.

---

## 🛠️ Ferramentas Disponíveis (8 total)

### **1. Memória Semântica (3 ferramentas)**

#### `darwin_memory_search`
Busca conversas passadas semanticamente.

**Exemplo de uso no Claude:**
> "Busque discussões sobre neural scaffolds que tivemos"

#### `darwin_memory_save`
Salva conversa atual na memória.

**Exemplo:**
> "Salve esta conversa sobre quantum entanglement com tags 'quantum' e 'physics'"

#### `darwin_memory_list`
Lista conversas recentes.

**Exemplo:**
> "Mostre as últimas 10 conversas salvas"

---

### **2. Scientific Discovery (5 ferramentas)**

#### `darwin_search_papers`
Busca papers científicos.

**Exemplo:**
> "Busque papers recentes sobre biomaterials scaffolds"

#### `darwin_analyze_scaffold`
Analisa scaffold com métricas KEC.

**Exemplo:**
> "Analise este scaffold: {nodes: [...], edges: [...]}"

#### `darwin_knowledge_graph_query`
Consulta grafo de conhecimento.

**Exemplo:**
> "Busque relações do conceito 'porosity' no knowledge graph"

#### `darwin_multi_ai_chat`
Pergunta para Multi-AI Hub (GPT-4, Claude, Gemini, Ollama).

**Exemplo:**
> "Use o Multi-AI Hub para gerar ideias sobre tissue engineering"

#### `darwin_tree_search`
Executa busca em árvore PUCT.

**Exemplo:**
> "Otimize design de scaffold usando tree search"

---

## 🧪 Testes Rápidos

### **Teste 1: Verificar conexão**
```
No Claude Desktop, pergunte:
"Você tem acesso às ferramentas DARWIN?"
```

Claude deve responder listando as ferramentas disponíveis.

### **Teste 2: Buscar memória**
```
"Busque conversas sobre DARWIN 2.0"
```

Deve encontrar a conversa que salvamos hoje.

### **Teste 3: Salvar conversa**
```
"Salve esta conversa como 'Teste MCP Claude Desktop' com tag 'test'"
```

Deve salvar e retornar um conversation_id.

### **Teste 4: Listar conversas**
```
"Liste as últimas 5 conversas salvas"
```

Deve mostrar lista incluindo a que acabou de salvar.

---

## 🔍 Troubleshooting

### **Problema: "darwin-research" não aparece no menu MCP**

**Solução 1:** Reiniciar Claude Desktop
```bash
# Fechar completamente (não apenas minimizar)
# Depois reabrir
```

**Solução 2:** Verificar config file
```bash
cat ~/.config/Claude/claude_desktop_config.json
```

Deve ter este conteúdo exato:
```json
{
  "mcpServers": {
    "darwin-research": {
      "command": "python3",
      "args": [
        "/home/agourakis82/workspace/kec-biomaterials-scaffolds/darwin/mcp-config/darwin-mcp-server.py"
      ],
      "env": {
        "DARWIN_API_URL": "http://localhost:8091",
        "DARWIN_API_TOKEN": "darwin_1OVPfWvs-ZYn9x1L5HIyaRKcA7-v9uPhwnnr6Sj2VU4"
      }
    }
  }
}
```

**Solução 3:** Verificar Python e dependências
```bash
# Testar MCP server manualmente
python3 darwin/mcp-config/darwin-mcp-server.py

# Instalar dependências se necessário
pip install httpx
```

### **Problema: Ferramentas aparecem mas retornam erro**

**Verificar backend rodando:**
```bash
curl http://localhost:8091/health
```

Se não estiver rodando:
```bash
cd ~/workspace/kec-biomaterials-scaffolds/darwin/backend/kec_unified_api
python -m app.main
```

### **Problema: "Connection refused" nos tools**

Backend não está acessível. Verificar:
1. Backend rodando? `ps aux | grep uvicorn`
2. Porta correta? Deve ser `8091`
3. Firewall bloqueando? (improvável em localhost)

---

## 📊 Status das Integrações

### ✅ **O que está funcionando:**
- [x] MCP Server configurado
- [x] 8 ferramentas implementadas
- [x] Config instalado no Claude Desktop
- [x] Backend API rodando
- [x] Autenticação funcionando
- [x] Testes E2E passando

### 🎯 **Próximos passos após testar:**
1. Usar diariamente e acumular memória
2. Testar todas as 8 ferramentas
3. Verificar performance
4. Partir para Custom GPT

---

## 💡 Dicas de Uso

### **1. Contexto Automático**
Claude Desktop automaticamente verá quando usar as ferramentas. Não precisa pedir explicitamente:

❌ **Não precisa:**
> "Use a ferramenta darwin_memory_search para buscar..."

✅ **Basta:**
> "Busque conversas sobre biomaterials"

### **2. Memória Persistente**
Toda conversa importante, peça para salvar:

> "Salve esta discussão com tags 'biomaterials', 'scaffolds'"

### **3. Busca Inteligente**
Use linguagem natural:

> "Lembra quando discutimos design de scaffolds porosos?"

Claude vai automaticamente buscar na memória.

### **4. Multi-AI Consultation**
Para perguntas complexas:

> "Use o Multi-AI Hub com todos os modelos para analisar esta hipótese"

---

## ✅ Checklist Final

- [ ] Claude Desktop instalado
- [ ] Config em `~/.config/Claude/claude_desktop_config.json`
- [ ] Backend DARWIN rodando (port 8091)
- [ ] Testado busca de memória
- [ ] Testado salvar conversa
- [ ] Testado listar conversas
- [ ] Verificado ferramentas aparecem no Claude

**Tudo checado? Você está pronto! 🎉**

---

## 📚 Recursos

- **MCP Server Code:** `darwin/mcp-config/darwin-mcp-server.py`
- **Backend API:** http://localhost:8091
- **Web UI:** http://localhost:3000/conversations
- **Health Check:** http://localhost:8091/health
- **MCP Docs:** https://modelcontextprotocol.io

---

**Próximo:** [Configurar Custom GPT](./CUSTOM_GPT_SETUP_GUIDE.md)
