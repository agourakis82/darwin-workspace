# MCP com Acesso Direto ao Filesystem

## ✅ Configurado!

O MCP agora tem **acesso direto** a todos os arquivos do projeto DARWIN.

---

## 🔧 Configuração Atual

**Arquivo**: `~/.cursor/mcp.json`

```json
{
  "mcpServers": {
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

## 🎯 Capacidades

### 1. Darwin Memory (Semantic)
- Salvar memórias importantes
- Buscar semanticamente no ChromaDB
- Contexto histórico

### 2. Darwin Filesystem (Direct Access)
- Ler qualquer arquivo do projeto
- Listar diretórios
- Navegar na estrutura
- Acesso direto sem upload

---

## 📖 Como Usar

### No Cursor/Claude

**Ler arquivo diretamente**:
```
"Leia o arquivo darwin/backend/kec_unified_api/app/main.py"
```

**Listar pasta**:
```
"Liste os arquivos em darwin/backend/kec_unified_api/app/plugins/"
```

**Explorar código**:
```
"Mostre-me todos os services do plugin biomaterials"
```

**Buscar padrões**:
```
"Encontre todos os routers que usam KEC"
```

---

## 🚀 Vantagens

### Antes (Upload Manual)
- ❌ Tinha que enviar arquivo por arquivo
- ❌ Limite de 8000 chars por chunk
- ❌ Demorado (72 chunks levaram tempo)
- ❌ Erros de validação de domain

### Agora (Filesystem Direct)
- ✅ Acesso instantâneo a qualquer arquivo
- ✅ Sem limite de tamanho
- ✅ Sem upload necessário
- ✅ Sempre atualizado
- ✅ Pode navegar livremente

---

## 🔄 Reiniciar Cursor

**IMPORTANTE**: Você precisa **reiniciar o Cursor** para ativar a configuração MCP:

1. Fechar Cursor completamente
2. Reabrir Cursor
3. MCP será carregado automaticamente

---

## ✅ Verificar se Funcionou

Após reiniciar, teste:

```
"MCP, liste os arquivos na pasta darwin/"
```

Deve retornar lista de arquivos.

```
"MCP, leia o arquivo STATUS_ATUAL_SISTEMA.md"
```

Deve retornar o conteúdo completo.

---

## 📊 Estrutura Completa Acessível

O MCP filesystem agora tem acesso a:

```
/home/agourakis82/workspace/kec-biomaterials-scaffolds/
├── darwin/
│   ├── backend/
│   │   └── kec_unified_api/
│   │       ├── app/
│   │       │   ├── plugins/ (15 plugins)
│   │       │   ├── routers/
│   │       │   ├── services/
│   │       │   └── models/
│   │       └── main.py
│   ├── *.md (toda documentação)
│   └── scripts/
├── docs/
├── tests/
├── src/ (frontend)
└── Todos os arquivos de configuração
```

**Total**: ~500+ arquivos acessíveis diretamente!

---

## 💡 Casos de Uso

### Debugging
```
"MCP, mostre o arquivo de log mais recente"
"MCP, encontre onde está definido KECCalculatorService"
```

### Code Review
```
"MCP, compare app/main.py com app/minimal_main.py"
"MCP, analise o router de memory"
```

### Documentation
```
"MCP, resuma todos os arquivos .md em darwin/"
"MCP, qual é o status atual do sistema?"
```

### Development
```
"MCP, mostre todos os testes que falharam"
"MCP, liste todos os plugins implementados"
```

---

## 🎉 Resultado

**Não precisa mais fazer upload manual!**

O MCP pode:
- 📖 Ler qualquer arquivo
- 📁 Navegar pastas
- 🔍 Buscar código
- 💾 Salvar memórias importantes
- 🧠 Combinar filesystem + semantic memory

---

**Reinicie o Cursor e o DARWIN estará totalmente acessível via MCP! 🚀**



