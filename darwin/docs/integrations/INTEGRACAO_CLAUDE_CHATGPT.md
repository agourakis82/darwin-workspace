# 🤖 DARWIN - Integração Claude & ChatGPT

**Data:** 2025-09-30
**Status:** ✅ Pronto para uso

---

## 📋 Índice

1. [MCP - Model Context Protocol (Claude Desktop)](#1-mcp---model-context-protocol-claude-desktop)
2. [Custom GPT Actions (ChatGPT)](#2-custom-gpt-actions-chatgpt)
3. [RAG++ Completo](#3-rag-completo)
4. [Exemplos de Uso](#4-exemplos-de-uso)

---

## 1. MCP - Model Context Protocol (Claude Desktop)

### O que é MCP?

MCP (Model Context Protocol) permite que o Claude Desktop acesse ferramentas externas em tempo real. Com isso, Claude pode consultar o DARWIN para:
- 🔬 Buscar papers científicos
- 📊 Analisar scaffolds com métricas KEC
- 🌐 Consultar Knowledge Graph
- 🤖 Usar Multi-AI Hub
- 🌳 Realizar tree search

### Configuração no Windows

#### Passo 1: Localizar arquivo de configuração

O Claude Desktop no Windows armazena configuração em:
```
%APPDATA%\Claude\claude_desktop_config.json
```

Ou manualmente:
```
C:\Users\<SEU_USUARIO>\AppData\Roaming\Claude\claude_desktop_config.json
```

#### Passo 2: Copiar arquivo de configuração

**Do WSL, copie o arquivo:**

```bash
# No WSL
cd /home/agourakis82/workspace/kec-biomaterials-scaffolds/darwin/mcp-config

# Método 1: Copiar para Windows Explorer
explorer.exe .
# (Abra no Explorer e copie claude_desktop_config.json)

# Método 2: Copiar via PowerShell (do Windows)
# powershell.exe -Command "Copy-Item '\\wsl$\Ubuntu\home\agourakis82\workspace\kec-biomaterials-scaffolds\darwin\mcp-config\claude_desktop_config.json' '$env:APPDATA\Claude\claude_desktop_config.json'"
```

#### Passo 3: Configurar MCP Server

Edite o arquivo copiado e ajuste o caminho:

```json
{
  "mcpServers": {
    "darwin-research": {
      "command": "python",
      "args": [
        "C:\\Users\\<SEU_USUARIO>\\AppData\\Local\\Packages\\CanonicalGroupLimited.Ubuntu_79rhkp1fndgsc\\LocalState\\rootfs\\home\\agourakis82\\workspace\\kec-biomaterials-scaffolds\\darwin\\mcp-config\\darwin-mcp-server.py"
      ],
      "env": {
        "DARWIN_API_URL": "http://localhost:8091"
      }
    }
  }
}
```

**Ou use WSL diretamente:**

```json
{
  "mcpServers": {
    "darwin-research": {
      "command": "wsl",
      "args": [
        "-d",
        "Ubuntu",
        "-u",
        "agourakis82",
        "python3",
        "/home/agourakis82/workspace/kec-biomaterials-scaffolds/darwin/mcp-config/darwin-mcp-server.py"
      ],
      "env": {
        "DARWIN_API_URL": "http://localhost:8091"
      }
    }
  }
}
```

#### Passo 4: Reiniciar Claude Desktop

1. Feche completamente o Claude Desktop
2. Abra novamente
3. Verifique no menu se "darwin-research" aparece nas ferramentas

### Ferramentas Disponíveis no Claude

Quando Claude Desktop estiver configurado, você poderá dizer:

**Exemplo 1: Buscar Papers**
```
"Use o DARWIN para buscar papers sobre scaffolds porosos para regeneração óssea"
```

**Exemplo 2: Analisar Scaffold**
```
"Use o DARWIN para analisar este scaffold: [dados do grafo]"
```

**Exemplo 3: Consultar Knowledge Graph**
```
"Consulte o Knowledge Graph do DARWIN sobre o conceito 'porosity' e suas relações"
```

**Exemplo 4: Multi-AI Hub**
```
"Pergunte ao GPT-4 via DARWIN: qual a melhor composição para scaffolds de cartilagem?"
```

---

## 2. Custom GPT Actions (ChatGPT)

### O que é Custom GPT Actions?

Permite criar GPTs personalizados no ChatGPT que chamam APIs externas (DARWIN).

### Configuração

#### Passo 1: Criar novo GPT

1. Acesse: https://chat.openai.com/gpts/editor
2. Clique em "Create a GPT"
3. Nome: "DARWIN Research Assistant"
4. Descrição: "AI assistant for biomaterials research powered by DARWIN Meta-Research Brain"

#### Passo 2: Configurar Actions

Na aba "Configure" → "Actions", adicione:

```yaml
openapi: 3.0.0
info:
  title: DARWIN Meta-Research Brain API
  version: 1.0.0
  description: Scientific discovery platform for biomaterials research
servers:
  - url: http://localhost:8091
    description: Local DARWIN instance
paths:
  /api/v1/multi-ai/chat:
    post:
      operationId: multiAiChat
      summary: Chat with Multi-AI Hub
      requestBody:
        required: true
        content:
          application/json:
            schema:
              type: object
              properties:
                message:
                  type: string
                  description: Question or prompt
                provider:
                  type: string
                  enum: [openai, anthropic, google, ollama, auto]
                  description: AI provider
                domain:
                  type: string
                  description: Scientific domain
              required:
                - message
      responses:
        '200':
          description: AI response
          content:
            application/json:
              schema:
                type: object
                properties:
                  message:
                    type: string
                  ai_provider:
                    type: string
                  model:
                    type: string

  /api/v1/kec-metrics/analyze:
    post:
      operationId: analyzeScaffold
      summary: Analyze scaffold with KEC metrics
      requestBody:
        required: true
        content:
          application/json:
            schema:
              type: object
              properties:
                scaffold_data:
                  type: object
                metric_type:
                  type: string
                  enum: [H_spectral, k_forman, sigma, swp, all]
              required:
                - scaffold_data
                - metric_type
      responses:
        '200':
          description: Analysis results

  /api/v1/tree-search/quick-search:
    post:
      operationId: treeSearch
      summary: Quick tree search optimization
      requestBody:
        required: true
        content:
          application/json:
            schema:
              type: object
              properties:
                query:
                  type: string
                domain:
                  type: string
                max_depth:
                  type: integer
              required:
                - query
      responses:
        '200':
          description: Search results

  /api/v1/knowledge-graph/concepts/{concept}:
    get:
      operationId: queryKnowledgeGraph
      summary: Query Knowledge Graph
      parameters:
        - name: concept
          in: path
          required: true
          schema:
            type: string
        - name: depth
          in: query
          schema:
            type: integer
            default: 2
      responses:
        '200':
          description: Concept relationships
```

#### Passo 3: Configurar Instructions

No campo "Instructions", adicione:

```
You are DARWIN Research Assistant, an AI specialized in biomaterials research powered by the DARWIN Meta-Research Brain platform.

Your capabilities:
1. Multi-AI Hub: Query multiple AI models (GPT-4, Claude, Gemini, Ollama)
2. KEC Metrics: Analyze scaffold structures with 7 types of metrics
3. Tree Search: Optimize biomaterial properties
4. Knowledge Graph: Explore concept relationships
5. Scientific Discovery: Find novel research directions

When users ask about:
- Scaffolds, biomaterials, tissue engineering → Use your knowledge + DARWIN tools
- Porosity, biocompatibility, mechanical properties → Query Knowledge Graph
- Analyze specific data → Use KEC metrics tools
- Find optimal values → Use tree search
- Cross-domain insights → Use Multi-AI Hub

Always:
- Be scientific and precise
- Cite metrics and data
- Explain complex concepts clearly
- Suggest experiments when appropriate
- Use DARWIN tools to enhance responses
```

#### Passo 4: Configurar Authentication (Opcional)

Se você configurou autenticação no DARWIN:
- Type: API Key
- Auth Type: Bearer
- Header: Authorization
- Value: seu_token_aqui

**Para uso local sem auth:**
- Deixe "None"

#### Passo 5: Publicar

1. Clique em "Save"
2. Escolha "Only me" ou "Anyone with link"
3. Compartilhe o link

### ⚠️ Importante para Localhost

**Custom GPT Actions não funciona com localhost** porque OpenAI precisa acessar a URL publicamente.

**Soluções:**

**Opção 1: Usar ngrok (Recomendado para testes)**

```bash
# Instalar ngrok
curl -s https://ngrok-agent.s3.amazonaws.com/ngrok.asc | sudo tee /etc/apt/trusted.gpg.d/ngrok.asc >/dev/null
echo "deb https://ngrok-agent.s3.amazonaws.com buster main" | sudo tee /etc/apt/sources.list.d/ngrok.list
sudo apt update && sudo apt install ngrok

# Autenticar (crie conta em ngrok.com)
ngrok authtoken SEU_TOKEN_AQUI

# Expor DARWIN
ngrok http 8091
```

Copie a URL fornecida (ex: `https://abc123.ngrok.io`) e use no Custom GPT.

**Opção 2: Cloudflare Tunnel**

```bash
# Já configurado no sistema
cloudflared tunnel --url http://localhost:8091
```

**Opção 3: Deploy em servidor**

Deploy DARWIN em VPS/Cloud e use URL pública.

---

## 3. RAG++ Completo

### Status Atual

DARWIN está rodando **RAG+ Basic**. Vamos ativar o modo completo.

### Ativar RAG++ Completo

#### Verificar arquivos

```bash
ls -la backend/kec_unified_api/app/routers/ | grep rag
```

Você deve ter:
- `rag_plus_basic.py` (modo atual)
- `rag_plus.py` (modo completo - se existir)

#### Se `rag_plus.py` não existir

O sistema está funcionando corretamente em modo basic. RAG+ Basic inclui:
- ✅ ChromaDB vector store
- ✅ Semantic search
- ✅ Document retrieval
- ✅ Context augmentation

**RAG+ Completo adicionaria:**
- ⚡ Advanced chunking strategies
- 🔄 Multi-document synthesis
- 🎯 Query rewriting
- 📊 Relevance reranking
- 🧠 Hybrid search (dense + sparse)

#### Para ativar RAG++ Completo (se disponível)

Edite `backend/kec_unified_api/app/main.py`:

```python
# Trocar de:
from app.routers.rag_plus_basic import router as rag_plus_router

# Para:
from app.routers.rag_plus import router as rag_plus_router
```

Reinicie:
```bash
cd darwin
pkill -f uvicorn
./start-production.sh
```

### Testar RAG+

```bash
# Adicionar documento
curl -X POST http://localhost:8091/api/v1/rag-plus/ingest \
  -H "Content-Type: application/json" \
  -d '{
    "text": "Scaffolds with 70% porosity show optimal cell infiltration and vascularization for bone regeneration.",
    "metadata": {"source": "research_paper", "domain": "biomaterials"}
  }'

# Consultar
curl -X POST http://localhost:8091/api/v1/rag-plus/query \
  -H "Content-Type: application/json" \
  -d '{
    "query": "What is the optimal porosity for bone scaffolds?",
    "top_k": 3
  }'
```

---

## 4. Exemplos de Uso

### Exemplo 1: Pergunta Simples ao Multi-AI Hub

```bash
curl -X POST http://localhost:8091/api/v1/multi-ai/chat \
  -H "Content-Type: application/json" \
  -d '{
    "message": "Explique a diferença entre scaffolds biodegradáveis e não-biodegradáveis",
    "session_id": "exemplo1"
  }'
```

### Exemplo 2: Análise de Scaffold

```bash
curl -X POST http://localhost:8091/api/v1/kec-metrics/analyze \
  -H "Content-Type: application/json" \
  -d '{
    "scaffold_data": {
      "nodes": [
        {"id": 0, "position": [0, 0, 0]},
        {"id": 1, "position": [1, 0, 0]},
        {"id": 2, "position": [0, 1, 0]},
        {"id": 3, "position": [1, 1, 0]}
      ],
      "edges": [
        {"source": 0, "target": 1, "weight": 0.8},
        {"source": 1, "target": 2, "weight": 0.7},
        {"source": 2, "target": 3, "weight": 0.9},
        {"source": 3, "target": 0, "weight": 0.6}
      ]
    },
    "metric_type": "H_spectral"
  }'
```

### Exemplo 3: Tree Search

```bash
curl -X POST http://localhost:8091/api/v1/tree-search/quick-search \
  -H "Content-Type: application/json" \
  -d '{
    "query": "Find optimal porosity for cartilage regeneration",
    "domain": "biomaterials",
    "max_depth": 3
  }'
```

### Exemplo 4: Knowledge Graph Query

```bash
curl http://localhost:8091/api/v1/knowledge-graph/concepts/scaffold?depth=2
```

### Exemplo 5: Usar Ollama Local (Sem consumir API externa)

```bash
curl -X POST http://localhost:8091/api/v1/multi-ai/chat \
  -H "Content-Type: application/json" \
  -d '{
    "message": "Descreva os principais tipos de polímeros usados em scaffolds",
    "provider": "ollama",
    "model": "llama3.1:8b",
    "session_id": "local_test"
  }'
```

---

## 📊 Comparação das Integrações

| Recurso | MCP (Claude Desktop) | Custom GPT Actions | API Direct |
|---------|---------------------|-------------------|-----------|
| **Acesso** | Desktop app | Web browser | Programático |
| **Latência** | Baixa | Média | Baixa |
| **Localhost** | ✅ Sim | ❌ Precisa túnel | ✅ Sim |
| **Ferramentas** | 5 tools | Ilimitado | Todas APIs |
| **Contexto** | Sessão local | Sessão web | Stateless |
| **Custo** | Grátis (local) | Grátis | Grátis |
| **Melhor Para** | Desenvolvimento | Compartilhar | Automação |

---

## 🔍 Troubleshooting

### MCP não funciona no Claude Desktop

1. **Verificar arquivo de configuração:**
   ```powershell
   notepad %APPDATA%\Claude\claude_desktop_config.json
   ```

2. **Verificar DARWIN está rodando:**
   ```bash
   curl http://localhost:8091/health
   ```

3. **Verificar logs do Claude:**
   ```
   %APPDATA%\Claude\logs\
   ```

4. **Reiniciar Claude Desktop completamente**

### Custom GPT não consegue acessar localhost

- Use ngrok ou Cloudflare Tunnel
- Ou faça deploy do DARWIN em servidor público

### RAG+ retorna poucos resultados

- Verifique se documentos foram ingeridos
- Aumente `top_k` no query
- Verifique ChromaDB está rodando:
  ```bash
  docker ps | grep chroma
  ```

---

## ✅ Checklist de Configuração

- [ ] DARWIN rodando em http://localhost:8091
- [ ] API keys configuradas (.env)
- [ ] Docker containers ativos (Redis, ChromaDB, Ollama)
- [ ] Claude Desktop configurado com MCP (opcional)
- [ ] Custom GPT criado com Actions (opcional)
- [ ] Túnel configurado se precisar expor (ngrok/cloudflare)
- [ ] RAG+ testado com ingest e query
- [ ] Multi-AI Hub testado (GPT-4, Claude, Ollama)

---

## 📚 Próximos Passos

1. **Populir Knowledge Graph:**
   ```bash
   python3 scripts/populate_knowledge_graph.py
   ```

2. **Ingerir papers no RAG+:**
   ```bash
   python3 scripts/ingest_knowledge.py
   ```

3. **Testar AI Agents Research Team:**
   ```bash
   curl -X POST http://localhost:8091/api/v1/ai-agents/research \
     -H "Content-Type: application/json" \
     -d '{"research_question":"How to optimize scaffold vascularization?"}'
   ```

4. **Explorar Swagger UI:**
   ```
   http://localhost:8091/docs
   ```

---

**Criado por:** Claude Code
**Data:** 2025-09-30
**Status:** ✅ Pronto para produção
**Suporte:** https://github.com/anthropics/claude-code/issues
