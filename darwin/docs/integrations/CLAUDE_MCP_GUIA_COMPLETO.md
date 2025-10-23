# 🤖 Guia Completo: DARWIN MCP para Claude Desktop & Claude Code

## ✅ Status da Configuração

- **Claude Desktop Config**: ✅ Configurado em `~/.config/Claude/claude_desktop_config.json`
- **MCP Server**: ✅ Localizado em `darwin/mcp-config/darwin-mcp-server.py`
- **Backend API**: ✅ Rodando em `http://localhost:8091`
- **Token de Autenticação**: ✅ `darwin_MCP_2025_PERMANENT_TOKEN_FOR_CLAUDE`

---

## 📦 Ferramentas Disponíveis (8 Tools)

### 1. 🔍 **darwin_search_papers**
Busca papers científicos no Discovery Engine

**Parâmetros:**
- `query` (string, obrigatório): Consulta de busca
- `domain` (string, opcional): Domínio científico (biomaterials, neuroscience, etc.)

**Exemplo de uso:**
```
Use darwin_search_papers para buscar:
"biomaterial scaffolds for bone tissue engineering"
```

---

### 2. 📊 **darwin_analyze_scaffold**
Analisa propriedades de scaffolds usando métricas KEC

**Parâmetros:**
- `scaffold_data` (object, obrigatório): Estrutura do grafo do scaffold
- `metric_type` (string, obrigatório): Tipo de métrica (H_spectral, k_forman, sigma, swp, all)

**Exemplo de uso:**
```
Use darwin_analyze_scaffold para analisar um scaffold com:
- scaffold_data: { "nodes": [...], "edges": [...] }
- metric_type: "all"
```

---

### 3. 🕸️ **darwin_knowledge_graph_query**
Consulta o Knowledge Graph para relacionamentos de conceitos

**Parâmetros:**
- `concept` (string, obrigatório): Conceito a buscar (ex: "scaffold", "porosity")
- `depth` (integer, opcional): Profundidade da busca (padrão: 2)

**Exemplo de uso:**
```
Use darwin_knowledge_graph_query para explorar:
- concept: "collagen scaffold"
- depth: 2
```

---

### 4. 💬 **darwin_multi_ai_chat**
Pergunta para o Multi-AI Hub (GPT-4, Claude, Gemini, Ollama)

**Parâmetros:**
- `message` (string, obrigatório): Pergunta ou prompt
- `provider` (string, opcional): Provedor (openai, anthropic, google, ollama, auto)
- `domain` (string, opcional): Domínio científico para contexto

**Exemplo de uso:**
```
Use darwin_multi_ai_chat para perguntar:
"Quais são as melhores práticas para design de scaffolds porosos?"
com provider: "ollama"
```

---

### 5. 🌳 **darwin_tree_search**
Tree search de otimização para biomateriais

**Parâmetros:**
- `query` (string, obrigatório): Objetivo da busca (ex: "optimize porosity")
- `domain` (string, opcional): Domínio (padrão: biomaterials)
- `max_depth` (integer, opcional): Profundidade máxima (padrão: 3)

**Exemplo de uso:**
```
Use darwin_tree_search para:
"encontrar scaffold ideal para regeneração óssea"
```

---

### 6. 🔎 **darwin_memory_search**
Busca memória semântica de conversas passadas

**Parâmetros:**
- `query` (string, obrigatório): Consulta de busca
- `top_k` (integer, opcional): Número de resultados (padrão: 10)
- `domain` (string, opcional): Filtro por domínio

**Exemplo de uso:**
```
Use darwin_memory_search para encontrar:
"conversas sobre scaffolds de colágeno"
com top_k: 5
```

---

### 7. 💾 **darwin_memory_save**
Salva conversa atual na memória semântica

**Parâmetros:**
- `title` (string, obrigatório): Título da conversa
- `content` (string, obrigatório): Conteúdo completo
- `domain` (string, opcional): Domínio (biomaterials, neuroscience, quantum, etc.)
- `tags` (array, opcional): Tags para categorização

**Exemplo de uso:**
```
Use darwin_memory_save para salvar esta conversa:
- title: "Discussão sobre scaffolds porosos"
- content: [resumo da conversa]
- domain: "biomaterials"
- tags: ["scaffolds", "porosity", "bone"]
```

---

### 8. 📋 **darwin_memory_list**
Lista conversas recentes da memória

**Parâmetros:**
- `limit` (integer, opcional): Número de conversas (padrão: 20)
- `domain` (string, opcional): Filtro por domínio

**Exemplo de uso:**
```
Use darwin_memory_list para ver:
- limit: 10
- domain: "biomaterials"
```

---

## 🚀 Como Usar no Claude Desktop

### 1. Reinicie o Claude Desktop
Feche completamente e abra novamente o Claude Desktop para carregar a configuração MCP.

### 2. Verifique se as ferramentas estão disponíveis
As ferramentas aparecem automaticamente quando relevantes, ou você pode pedir:
```
"Use as ferramentas DARWIN para buscar papers sobre scaffolds"
```

### 3. Exemplos de Prompts

**Buscar papers:**
```
Use DARWIN para buscar papers recentes sobre "tissue engineering scaffolds"
```

**Salvar conversa:**
```
Salve esta conversa na memória DARWIN com o título "Planejamento de experimentos com scaffolds"
```

**Buscar memória:**
```
Busque nas conversas anteriores do DARWIN sobre "porosity optimization"
```

**Multi-AI:**
```
Pergunte ao Ollama via DARWIN: "Como otimizar a porosidade de um scaffold?"
```

---

## 🛠️ Como Usar no Claude Code (Esta Sessão)

Você pode usar as ferramentas MCP diretamente executando comandos que chamarão o backend DARWIN:

### Exemplo 1: Buscar Papers
```bash
curl -X POST http://localhost:8091/api/v1/discovery/search \
  -H "Authorization: Bearer darwin_MCP_2025_PERMANENT_TOKEN_FOR_CLAUDE" \
  -H "Content-Type: application/json" \
  -d '{"query": "biomaterial scaffolds", "domain": "biomaterials"}'
```

### Exemplo 2: Salvar Conversa
```bash
curl -X POST http://localhost:8091/api/v1/mcp/save \
  -H "Authorization: Bearer darwin_MCP_2025_PERMANENT_TOKEN_FOR_CLAUDE" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Test conversation",
    "content": "This is a test",
    "domain": "biomaterials",
    "tags": ["test"],
    "platform": "claude-code"
  }'
```

### Exemplo 3: Buscar Memória
```bash
curl "http://localhost:8091/api/v1/mcp/search?query=scaffolds&top_k=5" \
  -H "Authorization: Bearer darwin_MCP_2025_PERMANENT_TOKEN_FOR_CLAUDE"
```

---

## 🔧 Troubleshooting

### Problema: "Ferramentas não aparecem no Claude Desktop"
**Solução:**
1. Verifique se o backend está rodando: `curl http://localhost:8091/health`
2. Reinicie o Claude Desktop completamente
3. Verifique os logs do MCP em: `~/.config/Claude/logs/`

### Problema: "Erro de autenticação"
**Solução:**
Verifique se o token está correto:
```bash
echo $DARWIN_API_TOKEN  # deve ser: darwin_MCP_2025_PERMANENT_TOKEN_FOR_CLAUDE
```

### Problema: "Timeout nas requisições"
**Solução:**
1. Verifique se o backend está respondendo:
```bash
curl http://localhost:8091/api/v1/multi-ai/health
```
2. Aumente o timeout no código MCP se necessário

---

## 📊 Endpoints do Backend Disponíveis

| Endpoint | Método | Descrição |
|----------|--------|-----------|
| `/api/v1/discovery/search` | POST | Buscar papers |
| `/api/v1/kec-metrics/analyze` | POST | Analisar scaffold |
| `/api/v1/knowledge-graph/concepts/{concept}` | GET | Query grafo |
| `/api/v1/multi-ai/chat` | POST | Chat multi-AI |
| `/api/v1/tree-search/quick-search` | POST | Tree search |
| `/api/v1/mcp/search` | GET | Buscar memória |
| `/api/v1/mcp/save` | POST | Salvar conversa |
| `/api/v1/mcp/conversations` | GET | Listar conversas |

---

## 🎯 Casos de Uso Recomendados

### 1. Pesquisa Científica
```
"Use DARWIN para encontrar os papers mais citados sobre bone tissue engineering nos últimos 2 anos"
```

### 2. Análise de Dados
```
"Analise este scaffold usando métricas KEC e compare com os dados da literatura"
```

### 3. Memória Contínua
```
"Busque nas conversas anteriores tudo relacionado a 'scaffold porosity'"
"Salve esta discussão sobre métodos de fabricação"
```

### 4. Multi-AI Comparison
```
"Compare as respostas de GPT-4 e Ollama sobre a melhor técnica de electrospinning"
```

---

## ✅ Configuração Atual

**Arquivo**: `~/.config/Claude/claude_desktop_config.json`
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
        "DARWIN_API_TOKEN": "darwin_MCP_2025_PERMANENT_TOKEN_FOR_CLAUDE"
      }
    }
  }
}
```

**Status**: ✅ **PRONTO PARA USO!**

Basta reiniciar o Claude Desktop e começar a usar as ferramentas DARWIN! 🚀
