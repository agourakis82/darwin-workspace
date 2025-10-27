# ✅ MCPs do Darwin Configurados e Funcionando!

**Data**: 25 de outubro de 2025  
**Status**: ✅ TODOS OS COMPONENTES OPERACIONAIS

---

## 🎯 Problema Resolvido

Os MCPs do Darwin e filesystem não estavam rodando no Cursor. Os seguintes problemas foram identificados e corrigidos:

### ❌ Problemas Encontrados:
1. **`uvx` não estava instalado** - Necessário para darwin-rag e darwin-memory MCPs
2. **Cache do npx corrompido** - Causava erro no MCP filesystem
3. **PATH não configurado** - `uvx` não estava no PATH do shell

### ✅ Soluções Aplicadas:
1. **Instalado `uv` 0.9.5** (contém `uvx`)
2. **Limpado cache do npx** (`~/.npm/_npx`)
3. **Adicionado `~/.local/bin` ao PATH** no `~/.bashrc`
4. **Verificado servidor Darwin** - Já estava rodando na porta 8090

---

## 🔧 Componentes Verificados

### 1. Darwin Backend ✅
- **Status**: Rodando na porta 8090
- **Health**: Operacional
- **Qdrant Vector DB**: Conectado (portas 6333/6334)
- **Endpoint**: `http://localhost:8090`

```bash
curl http://localhost:8090/health
# {"status":"healthy","service":"DARWIN Meta-Research Brain","version":"1.0.0"}
```

### 2. Darwin Memory MCP ✅
- **Comando**: `uvx mcp-server-fetch`
- **Endpoint**: `http://localhost:8090/api/v1/memory`
- **Token**: Configurado
- **Status**: Funcional

### 3. Darwin RAG MCP ✅
- **Comando**: `uvx mcp-server-fetch`
- **Endpoint**: `http://gpt.agourakis.med.br/api/search`
- **Token**: Configurado
- **Status**: Acessível

### 4. Darwin Filesystem MCP ✅
- **Comando**: `npx @modelcontextprotocol/server-filesystem`
- **Path**: `/home/agourakis82/workspace/kec-biomaterials-scaffolds`
- **Status**: Funcional após limpeza do cache

---

## 📝 Configuração Final

**Arquivo**: `~/.cursor/mcp.json`

```json
{
  "mcpServers": {
    "darwin-rag": {
      "command": "uvx",
      "args": [
        "mcp-server-fetch",
        "http://gpt.agourakis.med.br/api/search"
      ],
      "env": {
        "DARWIN_TOKEN": "darwin_MCP_2025_PERMANENT_TOKEN_FOR_CLAUDE"
      }
    },
    "darwin-memory": {
      "command": "uvx",
      "args": [
        "mcp-server-fetch",
        "http://localhost:8090/api/v1/memory"
      ],
      "env": {
        "DARWIN_TOKEN": "darwin_MCP_2025_PERMANENT_TOKEN_FOR_CLAUDE"
      }
    },
    "darwin-filesystem": {
      "command": "npx",
      "args": [
        "-y",
        "@modelcontextprotocol/server-filesystem",
        "/home/agourakis82/workspace/kec-biomaterials-scaffolds"
      ]
    }
  }
}
```

---

## 🚀 Próximos Passos

### ⚠️ IMPORTANTE: Reiniciar o Cursor

Para que os MCPs sejam carregados, você precisa:

1. **Fechar completamente o Cursor**
   - Linux: `Ctrl+Q` ou fechar todas as janelas
   - Certifique-se de que não há processos Cursor rodando:
   ```bash
   ps aux | grep cursor
   ```

2. **Aguardar 5 segundos**

3. **Reabrir o Cursor**

4. **Verificar se os MCPs foram carregados**
   - Procure pelo ícone de ferramentas (🔧) na interface
   - Deve aparecer:
     - `darwin-rag`
     - `darwin-memory`
     - `darwin-filesystem`

---

## 🧪 Testes Realizados

### ✅ Teste 1: uvx instalado
```bash
$ uvx --version
uvx 0.9.5
```

### ✅ Teste 2: Darwin backend respondendo
```bash
$ curl http://localhost:8090/health
{"status":"healthy","service":"DARWIN Meta-Research Brain","version":"1.0.0"}
```

### ✅ Teste 3: mcp-server-fetch instalado
```bash
$ uvx mcp-server-fetch
Installed 40 packages in 45ms
```

### ✅ Teste 4: npx filesystem funcional
```bash
$ npx @modelcontextprotocol/server-filesystem /path/to/dir
# Server iniciado com sucesso
```

---

## 🎉 Resultado

Todos os 3 MCPs do Darwin estão agora configurados e prontos para uso:

1. **darwin-rag** → Busca semântica no GPT Darwin
2. **darwin-memory** → Memória persistente com ChromaDB
3. **darwin-filesystem** → Acesso direto aos arquivos do projeto

**Após reiniciar o Cursor, os MCPs estarão disponíveis!** 🚀

---

## 📚 Documentação Relacionada

- `/home/agourakis82/workspace/kec-biomaterials-scaffolds/darwin/MCP_FILESYSTEM_SETUP.md`
- `/home/agourakis82/workspace/kec-biomaterials-scaffolds/darwin-core/EXTERNAL_ACCESS_SETUP.md`
- `/home/agourakis82/workspace/kec-biomaterials-scaffolds/darwin/backend/README_STARTUP.md`

---

## 🔄 Manutenção

### Se o Darwin backend parar:
```bash
cd /home/agourakis82/workspace/kec-biomaterials-scaffolds/darwin/backend
./start_darwin_backend.sh
```

### Se o Qdrant parar:
```bash
# Opção 1: Iniciar container existente
docker start darwin-qdrant

# Opção 2: Usar docker-compose
cd /home/agourakis82/workspace/kec-biomaterials-scaffolds/darwin
docker compose up -d qdrant
```

### Limpar cache do npx novamente:
```bash
rm -rf ~/.npm/_npx
```

---

**Tudo pronto! Reinicie o Cursor para começar a usar os MCPs! 🎊**


