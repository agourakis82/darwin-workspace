# 🚀 Claude Desktop + DARWIN - Quick Setup

**Objetivo:** Acessar sua memória semântica do Darwin no Claude Desktop

---

## ✅ Pré-requisitos (Você já tem!)

- ✅ DARWIN rodando: `http://localhost:8091` (WSL)
- ✅ Cloudflare Tunnel: `https://api.agourakis.med.br`
- ✅ Token: `darwin_1OVPfWvs-ZYn9x1L5HIyaRKcA7-v9uPhwnnr6Sj2VU4`

---

## 📝 Setup em 3 Passos

### Passo 1: Localizar Config do Claude Desktop

**No Windows, o arquivo de config fica em:**

```
%APPDATA%\Claude\claude_desktop_config.json
```

**Caminho completo típico:**
```
C:\Users\SeuUsuario\AppData\Roaming\Claude\claude_desktop_config.json
```

**Como acessar:**
1. Pressione `Win + R`
2. Digite: `%APPDATA%\Claude`
3. Abra o arquivo `claude_desktop_config.json`

---

### Passo 2: Editar Configuração

**Se o arquivo NÃO existir**, crie-o com este conteúdo:

```json
{
  "mcpServers": {
    "darwin-memory": {
      "command": "python",
      "args": [
        "C:\\Users\\SeuUsuario\\darwin-mcp-server.py"
      ],
      "env": {
        "DARWIN_API_URL": "https://api.agourakis.med.br",
        "DARWIN_API_TOKEN": "darwin_1OVPfWvs-ZYn9x1L5HIyaRKcA7-v9uPhwnnr6Sj2VU4"
      }
    }
  }
}
```

**Se o arquivo JÁ existir**, adicione apenas a seção `darwin-memory` dentro de `mcpServers`:

```json
{
  "mcpServers": {
    "existing-server": { ... },
    "darwin-memory": {
      "command": "python",
      "args": [
        "C:\\Users\\SeuUsuario\\darwin-mcp-server.py"
      ],
      "env": {
        "DARWIN_API_URL": "https://api.agourakis.med.br",
        "DARWIN_API_TOKEN": "darwin_1OVPfWvs-ZYn9x1L5HIyaRKcA7-v9uPhwnnr6Sj2VU4"
      }
    }
  }
}
```

**⚠️ Importante:** Ajuste o caminho do Python e do script para seu sistema.

---

### Passo 3: Criar MCP Server no Windows

**Copiar o script do WSL para o Windows:**

**Opção A: Via Windows Explorer**
1. No WSL, o caminho é: `\\\\wsl$\\Ubuntu\\home\\agourakis82\\workspace\\kec-biomaterials-scaffolds\\darwin\\mcp-config\\darwin-mcp-server.py`
2. Copie para: `C:\\Users\\SeuUsuario\\darwin-mcp-server.py`

**Opção B: Via comando WSL**
```bash
# No WSL, execute:
cp /home/agourakis82/workspace/kec-biomaterials-scaffolds/darwin/mcp-config/darwin-mcp-server.py /mnt/c/Users/SeuUsuario/darwin-mcp-server.py
```

**Opção C: Criar diretamente no Windows**

Salve o script abaixo como `C:\\Users\\SeuUsuario\\darwin-mcp-server.py`:

```python
#!/usr/bin/env python3
"""DARWIN MCP Server for Claude Desktop - Semantic Memory Access"""

import json
import sys
import os
import httpx

DARWIN_API_URL = os.getenv("DARWIN_API_URL", "https://api.agourakis.med.br")
DARWIN_API_TOKEN = os.getenv("DARWIN_API_TOKEN", "")

def search_memory(query: str, top_k: int = 10, domain: str = None):
    """Search semantic memory."""
    url = f"{DARWIN_API_URL}/api/v1/mcp/search"
    params = {"query": query, "top_k": top_k}
    if domain:
        params["domain"] = domain

    headers = {"Authorization": f"Bearer {DARWIN_API_TOKEN}"}

    try:
        response = httpx.get(url, params=params, headers=headers, timeout=30.0)
        response.raise_for_status()
        return response.json()
    except Exception as e:
        return {"error": str(e)}

def save_memory(title: str, content: str, domain: str = "general", tags: list = None, platform: str = "claude-desktop"):
    """Save conversation to semantic memory."""
    url = f"{DARWIN_API_URL}/api/v1/mcp/save"
    headers = {
        "Authorization": f"Bearer {DARWIN_API_TOKEN}",
        "Content-Type": "application/json"
    }

    data = {
        "title": title,
        "content": content,
        "domain": domain,
        "tags": tags or [],
        "platform": platform
    }

    try:
        response = httpx.post(url, json=data, headers=headers, timeout=30.0)
        response.raise_for_status()
        return response.json()
    except Exception as e:
        return {"error": str(e)}

def list_conversations(limit: int = 20, domain: str = None):
    """List recent conversations."""
    url = f"{DARWIN_API_URL}/api/v1/mcp/conversations"
    params = {"limit": limit}
    if domain:
        params["domain"] = domain

    headers = {"Authorization": f"Bearer {DARWIN_API_TOKEN}"}

    try:
        response = httpx.get(url, params=params, headers=headers, timeout=30.0)
        response.raise_for_status()
        return response.json()
    except Exception as e:
        return {"error": str(e)}

# MCP Protocol Implementation
def handle_mcp_request(request):
    """Handle MCP protocol requests."""
    method = request.get("method")
    params = request.get("params", {})

    if method == "tools/list":
        return {
            "tools": [
                {
                    "name": "search_darwin_memory",
                    "description": "Search your semantic memory across all AI conversations (Claude, ChatGPT, Gemini, etc.)",
                    "inputSchema": {
                        "type": "object",
                        "properties": {
                            "query": {"type": "string", "description": "Search query"},
                            "top_k": {"type": "integer", "default": 10, "description": "Number of results"},
                            "domain": {"type": "string", "description": "Filter by domain (biomaterials, neuroscience, etc.)"}
                        },
                        "required": ["query"]
                    }
                },
                {
                    "name": "save_to_darwin_memory",
                    "description": "Save this conversation to your semantic memory for future retrieval",
                    "inputSchema": {
                        "type": "object",
                        "properties": {
                            "title": {"type": "string", "description": "Conversation title"},
                            "content": {"type": "string", "description": "Conversation content/summary"},
                            "domain": {"type": "string", "default": "general", "description": "Scientific domain"},
                            "tags": {"type": "array", "items": {"type": "string"}, "description": "Tags for categorization"}
                        },
                        "required": ["title", "content"]
                    }
                },
                {
                    "name": "list_darwin_conversations",
                    "description": "List recent conversations from your semantic memory",
                    "inputSchema": {
                        "type": "object",
                        "properties": {
                            "limit": {"type": "integer", "default": 20, "description": "Number of conversations"},
                            "domain": {"type": "string", "description": "Filter by domain"}
                        }
                    }
                }
            ]
        }

    elif method == "tools/call":
        tool_name = params.get("name")
        tool_args = params.get("arguments", {})

        if tool_name == "search_darwin_memory":
            result = search_memory(**tool_args)
        elif tool_name == "save_to_darwin_memory":
            result = save_memory(**tool_args)
        elif tool_name == "list_darwin_conversations":
            result = list_conversations(**tool_args)
        else:
            result = {"error": f"Unknown tool: {tool_name}"}

        return {"content": [{"type": "text", "text": json.dumps(result, indent=2)}]}

    return {"error": "Unknown method"}

def main():
    """Main MCP server loop."""
    for line in sys.stdin:
        try:
            request = json.loads(line)
            response = handle_mcp_request(request)
            print(json.dumps(response), flush=True)
        except Exception as e:
            error_response = {"error": str(e)}
            print(json.dumps(error_response), flush=True)

if __name__ == "__main__":
    main()
```

---

## 🧪 Teste

### 1. Verificar Python no Windows

Abra `cmd.exe` ou PowerShell e teste:

```cmd
python --version
```

Se não funcionar, tente:
```cmd
python3 --version
```

ou

```cmd
py --version
```

**Ajuste o config com o comando correto** (`python`, `python3`, ou `py`).

### 2. Reiniciar Claude Desktop

1. Feche completamente o Claude Desktop
2. Abra novamente
3. Inicie uma nova conversa

### 3. Testar Tools

Na conversa, digite:

```
Search my DARWIN memory for "biomaterials"
```

ou

```
List my recent conversations from DARWIN
```

Se funcionar, você verá o Claude usando as ferramentas `search_darwin_memory` e `list_darwin_conversations`!

### 4. Salvar Conversa

```
Save this conversation to DARWIN with title "Testing Claude Desktop Integration" and tags "test", "claude-desktop"
```

---

## 🎯 Tools Disponíveis

Após configurar, você terá 3 ferramentas no Claude Desktop:

1. **`search_darwin_memory`**
   - Busca em todas as suas conversas
   - Funciona em Claude, ChatGPT, Gemini, etc.
   - Exemplo: "Search for discussions about neural scaffolds"

2. **`save_to_darwin_memory`**
   - Salva a conversa atual
   - Adiciona à sua memória semântica
   - Exemplo: "Save this breakthrough to memory"

3. **`list_darwin_conversations`**
   - Lista conversas recentes
   - Filtra por domínio
   - Exemplo: "Show my last 10 biomaterials conversations"

---

## 🔧 Troubleshooting

### Erro: "Python not found"

**Solução:**
1. Instale Python no Windows: https://www.python.org/downloads/
2. Durante instalação, marque "Add Python to PATH"
3. Reinicie o terminal
4. Teste: `python --version`

### Erro: "Module httpx not found"

**Solução (Windows):**
```cmd
pip install httpx
```

### Claude Desktop não mostra ferramentas

**Checklist:**
- [ ] Config está em `%APPDATA%\Claude\claude_desktop_config.json`
- [ ] JSON está válido (sem vírgulas extras)
- [ ] Caminho do script está correto (barras duplas: `\\`)
- [ ] Python funciona: `python --version`
- [ ] Darwin está rodando: `curl https://api.agourakis.med.br/health`
- [ ] Claude Desktop foi reiniciado

### Teste manual do MCP server

**No PowerShell/cmd:**
```cmd
set DARWIN_API_URL=https://api.agourakis.med.br
set DARWIN_API_TOKEN=darwin_1OVPfWvs-ZYn9x1L5HIyaRKcA7-v9uPhwnnr6Sj2VU4
python C:\Users\SeuUsuario\darwin-mcp-server.py
```

Digite (e pressione Enter):
```json
{"method":"tools/list","params":{}}
```

Deve retornar lista de ferramentas.

---

## 📋 Checklist Final

- [ ] Python instalado no Windows
- [ ] httpx instalado: `pip install httpx`
- [ ] Script MCP copiado para Windows
- [ ] Config do Claude Desktop criado/atualizado
- [ ] Darwin backend rodando
- [ ] Claude Desktop reiniciado
- [ ] Testado: "List my DARWIN conversations"

---

## 🎉 Pronto!

Agora você tem acesso à sua **memória semântica infinita** direto no Claude Desktop!

Toda conversa importante pode ser salva automaticamente e recuperada quando precisar.

**Use cases:**
- 💡 "What did we discuss about scaffold porosity last month?"
- 📚 "Save this research breakthrough to memory"
- 🔍 "Find all conversations about neural tissue engineering"
- 📊 "Show me biomaterials discussions from the last week"

---

**Documentação completa:** `darwin/docs/CLAUDE_MCP_SETUP_GUIDE.md`
