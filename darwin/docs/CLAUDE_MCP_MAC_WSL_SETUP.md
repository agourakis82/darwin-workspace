# 🍎 Claude Desktop MCP - Setup Mac + WSL

## Cenário
- **Claude Desktop**: Rodando no Mac
- **DARWIN Backend**: Rodando no WSL (Linux) do servidor
- **Solução**: Usar Cloudflare Tunnel para conectar

---

## ✅ O que você já tem funcionando

- ✅ DARWIN rodando no WSL (port 8091)
- ✅ Cloudflare Tunnel ativo: `https://api.agourakis.med.br`
- ✅ Custom GPT funcionando (confirmado)

---

## 🔧 Setup no Mac (3 passos)

### Passo 1: Criar MCP Server no Mac

No seu **Mac**, crie o arquivo:

```bash
# No Mac, criar arquivo:
mkdir -p ~/darwin-mcp
nano ~/darwin-mcp/darwin-mcp-server.py
```

Cole este conteúdo (já adaptado para usar HTTPS):

```python
#!/usr/bin/env python3
"""
DARWIN MCP Server - Model Context Protocol Server for Claude Desktop
Exposes DARWIN's capabilities as tools that Claude can use
"""

import json
import sys
import asyncio
import httpx
from typing import Any, Dict, List
import os

# Use environment variables with fallback to production URL
DARWIN_API_URL = os.getenv("DARWIN_API_URL", "https://api.agourakis.med.br")
DARWIN_API_TOKEN = os.getenv("DARWIN_API_TOKEN", "darwin_1OVPfWvs-ZYn9x1L5HIyaRKcA7-v9uPhwnnr6Sj2VU4")


class DarwinMCPServer:
    """MCP Server for DARWIN integration with Claude Desktop."""

    def __init__(self):
        self.tools = [
            {
                "name": "darwin_search_papers",
                "description": "Search scientific papers using DARWIN Discovery Engine",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "query": {
                            "type": "string",
                            "description": "Search query for scientific papers"
                        },
                        "domain": {
                            "type": "string",
                            "description": "Scientific domain (biomaterials, neuroscience, etc.)",
                            "default": "biomaterials"
                        }
                    },
                    "required": ["query"]
                }
            },
            {
                "name": "darwin_analyze_scaffold",
                "description": "Analyze biomaterial scaffold properties using KEC metrics",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "scaffold_data": {
                            "type": "object",
                            "description": "Scaffold graph structure with nodes and edges"
                        },
                        "metric_type": {
                            "type": "string",
                            "description": "Type of metric (H_spectral, k_forman, sigma, swp)",
                            "enum": ["H_spectral", "k_forman", "sigma", "swp", "all"]
                        }
                    },
                    "required": ["scaffold_data", "metric_type"]
                }
            },
            {
                "name": "darwin_knowledge_graph_query",
                "description": "Query DARWIN Knowledge Graph for concept relationships",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "concept": {
                            "type": "string",
                            "description": "Concept to search for (e.g., 'scaffold', 'porosity')"
                        },
                        "depth": {
                            "type": "integer",
                            "description": "Search depth for relationships",
                            "default": 2
                        }
                    },
                    "required": ["concept"]
                }
            },
            {
                "name": "darwin_multi_ai_chat",
                "description": "Ask question to DARWIN Multi-AI Hub (GPT-4, Claude, Gemini, Ollama)",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "message": {
                            "type": "string",
                            "description": "Question or prompt to send to AI"
                        },
                        "provider": {
                            "type": "string",
                            "description": "AI provider (openai, anthropic, google, ollama)",
                            "enum": ["openai", "anthropic", "google", "ollama", "auto"]
                        },
                        "domain": {
                            "type": "string",
                            "description": "Scientific domain for context"
                        }
                    },
                    "required": ["message"]
                }
            },
            {
                "name": "darwin_tree_search",
                "description": "Perform tree search optimization for biomaterials",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "query": {
                            "type": "string",
                            "description": "Search objective (e.g., 'optimize porosity')"
                        },
                        "domain": {
                            "type": "string",
                            "description": "Domain for search",
                            "default": "biomaterials"
                        },
                        "max_depth": {
                            "type": "integer",
                            "description": "Maximum search depth",
                            "default": 3
                        }
                    },
                    "required": ["query"]
                }
            },
            {
                "name": "darwin_memory_search",
                "description": "Search semantic memory for past conversations across all AI platforms",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "query": {
                            "type": "string",
                            "description": "Search query to find relevant conversations"
                        },
                        "top_k": {
                            "type": "integer",
                            "description": "Number of results to return",
                            "default": 10
                        },
                        "domain": {
                            "type": "string",
                            "description": "Filter by domain (biomaterials, neuroscience, etc.)"
                        }
                    },
                    "required": ["query"]
                }
            },
            {
                "name": "darwin_memory_save",
                "description": "Save current conversation to DARWIN semantic memory",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "title": {
                            "type": "string",
                            "description": "Title of the conversation"
                        },
                        "content": {
                            "type": "string",
                            "description": "Full content of the conversation"
                        },
                        "domain": {
                            "type": "string",
                            "description": "Scientific domain",
                            "enum": ["biomaterials", "neuroscience", "quantum", "psychiatry", "philosophy", "complex_systems", "medicine", "pharmacology", "psychopharmacology", "general"],
                            "default": "general"
                        },
                        "tags": {
                            "type": "array",
                            "items": {"type": "string"},
                            "description": "Tags for categorization"
                        }
                    },
                    "required": ["title", "content"]
                }
            },
            {
                "name": "darwin_memory_list",
                "description": "List recent conversations from semantic memory",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "limit": {
                            "type": "integer",
                            "description": "Number of conversations to retrieve",
                            "default": 20
                        },
                        "domain": {
                            "type": "string",
                            "description": "Filter by domain"
                        }
                    }
                }
            }
        ]

    async def search_papers(self, query: str, domain: str = "biomaterials") -> Dict[str, Any]:
        """Search papers using Discovery Engine."""
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{DARWIN_API_URL}/api/v1/discovery/search",
                json={"query": query, "domain": domain},
                timeout=30.0
            )
            return response.json()

    async def analyze_scaffold(self, scaffold_data: Dict, metric_type: str) -> Dict[str, Any]:
        """Analyze scaffold using KEC metrics."""
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{DARWIN_API_URL}/api/v1/kec-metrics/analyze",
                json={"scaffold_data": scaffold_data, "metric_type": metric_type},
                timeout=30.0
            )
            return response.json()

    async def query_knowledge_graph(self, concept: str, depth: int = 2) -> Dict[str, Any]:
        """Query Knowledge Graph."""
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{DARWIN_API_URL}/api/v1/knowledge-graph/concepts/{concept}",
                params={"depth": depth},
                timeout=30.0
            )
            return response.json()

    async def multi_ai_chat(self, message: str, provider: str = "auto", domain: str = None) -> Dict[str, Any]:
        """Chat with Multi-AI Hub."""
        async with httpx.AsyncClient() as client:
            payload = {"message": message}
            if provider != "auto":
                payload["provider"] = provider
            if domain:
                payload["domain"] = domain

            response = await client.post(
                f"{DARWIN_API_URL}/api/v1/multi-ai/chat",
                json=payload,
                timeout=60.0
            )
            return response.json()

    async def tree_search(self, query: str, domain: str = "biomaterials", max_depth: int = 3) -> Dict[str, Any]:
        """Perform tree search."""
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{DARWIN_API_URL}/api/v1/tree-search/quick-search",
                json={"query": query, "domain": domain, "max_depth": max_depth},
                timeout=30.0
            )
            return response.json()

    async def memory_search(self, query: str, top_k: int = 10, domain: str = None) -> Dict[str, Any]:
        """Search semantic memory for conversations."""
        async with httpx.AsyncClient() as client:
            params = {"query": query, "top_k": top_k}
            if domain:
                params["domain"] = domain

            response = await client.get(
                f"{DARWIN_API_URL}/api/v1/mcp/search",
                params=params,
                headers={"Authorization": f"Bearer {DARWIN_API_TOKEN}"},
                timeout=30.0
            )
            return response.json()

    async def memory_save(self, title: str, content: str, domain: str = "general", tags: List[str] = None) -> Dict[str, Any]:
        """Save conversation to semantic memory."""
        async with httpx.AsyncClient() as client:
            payload = {
                "title": title,
                "content": content,
                "domain": domain,
                "tags": tags or [],
                "platform": "claude-desktop"
            }

            response = await client.post(
                f"{DARWIN_API_URL}/api/v1/mcp/save",
                json=payload,
                headers={"Authorization": f"Bearer {DARWIN_API_TOKEN}"},
                timeout=30.0
            )
            return response.json()

    async def memory_list(self, limit: int = 20, domain: str = None) -> Dict[str, Any]:
        """List recent conversations from semantic memory."""
        async with httpx.AsyncClient() as client:
            params = {"limit": limit}
            if domain:
                params["domain"] = domain

            response = await client.get(
                f"{DARWIN_API_URL}/api/v1/mcp/conversations",
                params=params,
                headers={"Authorization": f"Bearer {DARWIN_API_TOKEN}"},
                timeout=30.0
            )
            return response.json()

    async def call_tool(self, tool_name: str, arguments: Dict[str, Any]) -> Dict[str, Any]:
        """Route tool call to appropriate handler."""
        try:
            if tool_name == "darwin_search_papers":
                return await self.search_papers(**arguments)
            elif tool_name == "darwin_analyze_scaffold":
                return await self.analyze_scaffold(**arguments)
            elif tool_name == "darwin_knowledge_graph_query":
                return await self.query_knowledge_graph(**arguments)
            elif tool_name == "darwin_multi_ai_chat":
                return await self.multi_ai_chat(**arguments)
            elif tool_name == "darwin_tree_search":
                return await self.tree_search(**arguments)
            elif tool_name == "darwin_memory_search":
                return await self.memory_search(**arguments)
            elif tool_name == "darwin_memory_save":
                return await self.memory_save(**arguments)
            elif tool_name == "darwin_memory_list":
                return await self.memory_list(**arguments)
            else:
                return {"error": f"Unknown tool: {tool_name}"}
        except Exception as e:
            return {"error": str(e)}

    def handle_list_tools(self):
        """Handle list_tools request."""
        return {
            "tools": self.tools
        }

    async def handle_call_tool(self, tool_name: str, arguments: Dict[str, Any]):
        """Handle call_tool request."""
        result = await self.call_tool(tool_name, arguments)
        return {
            "content": [
                {
                    "type": "text",
                    "text": json.dumps(result, indent=2)
                }
            ]
        }

    async def run(self):
        """Main server loop - reads JSON-RPC messages from stdin."""
        while True:
            try:
                line = sys.stdin.readline()
                if not line:
                    break

                request = json.loads(line)
                method = request.get("method")
                params = request.get("params", {})
                request_id = request.get("id")

                if method == "tools/list":
                    response = self.handle_list_tools()
                elif method == "tools/call":
                    tool_name = params.get("name")
                    arguments = params.get("arguments", {})
                    response = await self.handle_call_tool(tool_name, arguments)
                else:
                    response = {"error": f"Unknown method: {method}"}

                # Send JSON-RPC response
                output = {
                    "jsonrpc": "2.0",
                    "id": request_id,
                    "result": response
                }
                print(json.dumps(output), flush=True)

            except Exception as e:
                error_response = {
                    "jsonrpc": "2.0",
                    "id": request_id if 'request_id' in locals() else None,
                    "error": {
                        "code": -32603,
                        "message": str(e)
                    }
                }
                print(json.dumps(error_response), flush=True)


if __name__ == "__main__":
    server = DarwinMCPServer()
    asyncio.run(server.run())
```

Salve (Ctrl+O, Enter, Ctrl+X) e dê permissão:

```bash
chmod +x ~/darwin-mcp/darwin-mcp-server.py
```

### Passo 2: Instalar httpx no Mac

```bash
# No Mac
pip3 install httpx
```

### Passo 3: Configurar Claude Desktop no Mac

Edite o arquivo de configuração:

```bash
# No Mac, abrir:
nano ~/Library/Application\ Support/Claude/claude_desktop_config.json
```

Cole este conteúdo:

```json
{
  "mcpServers": {
    "darwin-research": {
      "command": "python3",
      "args": [
        "/Users/SEU_USUARIO_MAC/darwin-mcp/darwin-mcp-server.py"
      ],
      "env": {
        "DARWIN_API_URL": "https://api.agourakis.med.br",
        "DARWIN_API_TOKEN": "darwin_1OVPfWvs-ZYn9x1L5HIyaRKcA7-v9uPhwnnr6Sj2VU4"
      }
    }
  }
}
```

**IMPORTANTE**: Substitua `SEU_USUARIO_MAC` pelo seu username no Mac. Exemplo:
- Se seu home é `/Users/joao`, use `/Users/joao/darwin-mcp/darwin-mcp-server.py`

### Passo 4: Reiniciar Claude Desktop

```bash
# No Mac, fechar completamente o Claude Desktop:
# Cmd+Q (não apenas fechar a janela)

# Depois reabrir Claude Desktop
```

---

## 🧪 Testar

### Teste 1: Verificar DARWIN remoto

No Mac, teste se consegue acessar DARWIN via tunnel:

```bash
# No Mac
curl https://api.agourakis.med.br/health
```

Deve retornar:
```json
{"status":"healthy","service":"DARWIN Unified API","version":"1.0.0"}
```

### Teste 2: Verificar MCP no Claude Desktop

Abra Claude Desktop e pergunte:

```
Você tem acesso às ferramentas DARWIN?
```

Claude deve responder listando 8 ferramentas.

### Teste 3: Buscar memória

```
Busque conversas sobre DARWIN 2.0
```

Deve encontrar a conversa que salvamos hoje.

### Teste 4: Salvar conversa

```
Salve esta conversa como "Teste MCP Mac" com tag "test"
```

Deve salvar com sucesso.

---

## 🔍 Troubleshooting

### Problema: "darwin-research" não aparece

**Verificar config:**
```bash
cat ~/Library/Application\ Support/Claude/claude_desktop_config.json
```

**Verificar path do Python script:**
```bash
# No Mac
ls -la ~/darwin-mcp/darwin-mcp-server.py
```

**Testar manualmente:**
```bash
# No Mac
python3 ~/darwin-mcp/darwin-mcp-server.py
# Não deve dar erro de imports
```

### Problema: "Connection refused"

**Verificar Cloudflare Tunnel no WSL:**
```bash
# No WSL (servidor Linux)
ps aux | grep cloudflared

# Se não estiver rodando:
cloudflared tunnel --config ~/.cloudflared/config.yml run
```

### Problema: "httpx not found"

```bash
# No Mac
pip3 install httpx
```

---

## ✅ Checklist Final

- [ ] Python script criado em `~/darwin-mcp/darwin-mcp-server.py`
- [ ] httpx instalado no Mac
- [ ] Config em `~/Library/Application Support/Claude/claude_desktop_config.json`
- [ ] Path do script correto (substituir SEU_USUARIO_MAC)
- [ ] Cloudflare Tunnel rodando no WSL
- [ ] Health check funcionando: `curl https://api.agourakis.med.br/health`
- [ ] Claude Desktop reiniciado (Cmd+Q)
- [ ] Ferramentas aparecem no Claude Desktop
- [ ] Teste de busca funcionou
- [ ] Teste de save funcionou

---

## 📊 Arquitetura

```
┌─────────────────┐
│   Mac           │
│                 │
│  Claude Desktop │
│       ↓         │
│  darwin-mcp-    │
│  server.py      │
└────────┬────────┘
         │
         │ HTTPS
         ↓
┌─────────────────┐
│  Cloudflare     │
│  Tunnel         │
│  (agourakis.    │
│   med.br)       │
└────────┬────────┘
         │
         │ localhost:8091
         ↓
┌─────────────────┐
│   WSL (Linux)   │
│                 │
│  DARWIN Backend │
│  port 8091      │
└─────────────────┘
```

---

## 🎉 Pronto!

Agora você tem:
- ✅ Custom GPT funcionando (ChatGPT)
- ✅ Claude Desktop MCP funcionando (Mac)
- ✅ Ambos acessando DARWIN no WSL via tunnel

Tudo sincronizado via memória semântica! 🚀
