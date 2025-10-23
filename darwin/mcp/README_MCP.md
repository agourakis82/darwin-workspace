# DARWIN MCP Server - Configuração e Uso

Este documento explica como configurar e usar o servidor MCP (Model Context Protocol) do DARWIN no Cursor.

## O que é MCP?

O Model Context Protocol (MCP) é um protocolo de comunicação que permite que ferramentas como Cursor se integrem com servidores externos para armazenar e recuperar informações contextuais.

## Arquitetura

```
┌─────────────┐      ┌──────────────────┐      ┌─────────────────┐
│   Cursor    │─────▶│  MCP Server      │─────▶│ DARWIN Backend  │
│             │◀─────│  (Python)        │◀─────│ (FastAPI)       │
└─────────────┘      └──────────────────┘      └─────────────────┘
                              │                          │
                              │                          ▼
                              │                   ┌─────────────┐
                              │                   │  ChromaDB   │
                              │                   │  (Vector    │
                              │                   │   Database) │
                              │                   └─────────────┘
                              ▼
                       darwin_mcp_server.py
```

## Pré-requisitos

1. **DARWIN Backend rodando**:
   ```bash
   cd darwin/backend
   ./start_fixed_backend.sh
   ```

2. **ChromaDB rodando**:
   ```bash
   cd darwin/infra/docker-compose
   docker-compose -f docker-compose.local.yml up -d chroma
   ```

3. **Dependências Python**:
   ```bash
   pip install httpx
   ```

## Configuração no Cursor

A configuração MCP já está criada em `.cursor/mcp.json`:

```json
{
  "mcpServers": {
    "darwin": {
      "command": "python3",
      "args": [
        "/home/agourakis82/workspace/kec-biomaterials-scaffolds/darwin/mcp/darwin_mcp_server.py"
      ],
      "env": {
        "DARWIN_BACKEND_URL": "http://localhost:8090",
        "DARWIN_TOKEN": "darwin_MCP_2025_PERMANENT_TOKEN_FOR_CLAUDE"
      }
    }
  }
}
```

## Como Ativar

1. **Reinicie o Cursor** para carregar a nova configuração MCP.

2. **Verifique se o servidor MCP está ativo**:
   - No Cursor, abra o painel de configurações
   - Procure por "MCP" ou "Model Context Protocol"
   - Verifique se o servidor "darwin" está listado e ativo

3. **Teste a integração**:
   - O Cursor agora pode salvar automaticamente contextos importantes no DARWIN
   - As memórias serão armazenadas no ChromaDB e podem ser recuperadas posteriormente

## Funcionalidades Disponíveis

### 1. Salvar Memória

O servidor MCP permite salvar memórias no DARWIN:

```python
# Exemplo de uso via MCP
{
  "method": "save_memory",
  "params": {
    "title": "Implementação do Feature X",
    "content": "Detalhes da implementação...",
    "domain": "backend",
    "tags": ["feature", "implementation", "x"]
  }
}
```

### 2. Recuperar Memórias

O servidor MCP permite recuperar memórias do DARWIN:

```python
# Exemplo de uso via MCP
{
  "method": "get_memories",
  "params": {
    "limit": 10
  }
}
```

### 3. Verificar Saúde

O servidor MCP permite verificar a saúde do backend:

```python
# Exemplo de uso via MCP
{
  "method": "check_health",
  "params": {}
}
```

## Uso Manual (Testes)

Para testar o servidor MCP manualmente:

```bash
# Iniciar o servidor MCP
cd /home/agourakis82/workspace/kec-biomaterials-scaffolds
python3 darwin/mcp/darwin_mcp_server.py
```

Envie requisições JSON via stdin:

```json
{"jsonrpc": "2.0", "id": 1, "method": "check_health", "params": {}}
{"jsonrpc": "2.0", "id": 2, "method": "save_memory", "params": {"title": "Teste", "content": "Conteúdo de teste", "domain": "test", "tags": ["test"]}}
{"jsonrpc": "2.0", "id": 3, "method": "get_memories", "params": {"limit": 5}}
```

## Salvamento Automático

O DARWIN também possui um script para salvar memórias da sessão automaticamente:

```bash
python3 darwin/scripts/save_session_to_darwin.py
```

Este script salva checkpoints importantes, incluindo:
- Correções implementadas
- Integrações realizadas
- Status do sistema
- Próximos passos

## Verificação

Após configurar o MCP, você pode verificar se está funcionando:

1. **Backend funcionando**:
   ```bash
   curl http://localhost:8090/health
   ```

2. **Memórias salvas**:
   ```bash
   curl -H "Authorization: Bearer darwin_MCP_2025_PERMANENT_TOKEN_FOR_CLAUDE" \
        http://localhost:8090/api/v1/mcp/memories
   ```

## Solução de Problemas

### Problema: MCP Server não inicia

**Solução**: Verifique se o backend DARWIN está rodando:
```bash
curl http://localhost:8090/health
```

### Problema: Erro de conexão

**Solução**: Verifique se a URL e porta estão corretas no arquivo `.cursor/mcp.json`.

### Problema: Autenticação falha

**Solução**: Verifique se o token no arquivo `.cursor/mcp.json` está correto.

## Logs

Os logs do servidor MCP podem ser encontrados em:
- Stdout/stderr quando executado manualmente
- Logs do Cursor quando executado via Cursor

## Próximos Passos

1. Adicionar mais métodos ao servidor MCP (busca semântica, análise de código, etc)
2. Implementar cache de memórias para acesso offline
3. Adicionar suporte para embeddings e busca vetorial
4. Integrar com outros serviços do DARWIN (KEC, validação científica, etc)

## Recursos Adicionais

- [Model Context Protocol Specification](https://modelcontextprotocol.io)
- [Cursor Documentation](https://cursor.sh/docs)
- [DARWIN Backend Documentation](../backend/README_STARTUP.md)



