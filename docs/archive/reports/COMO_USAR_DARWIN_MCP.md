# Como Usar o DARWIN MCP

## 🎯 Resumo Executivo

O DARWIN agora está 100% configurado e funcionando com:
- ✅ Backend rodando na porta 8090
- ✅ ChromaDB conectado na porta 8001
- ✅ Endpoints MCP para Custom GPT (PÚBLICOS)
- ✅ Configuração MCP para Cursor
- ✅ 12 memórias salvas no sistema

---

## Para o seu Custom GPT

### URL Base
```
http://localhost:8090
```

### Endpoint 1: Salvar Memória

**URL**: `http://localhost:8090/api/v1/mcp/darwinSaveMemory`  
**Método**: POST  
**Autenticação**: Não necessária  

**Corpo da requisição**:
```json
{
  "title": "Título da Memória",
  "content": "Conteúdo detalhado aqui",
  "domain": "biomaterials",
  "tags": ["kec", "scaffolds", "research"],
  "platform": "custom_gpt"
}
```

**Resposta de sucesso**:
```json
{
  "success": true,
  "id": "mem_20251013_211706_4146",
  "title": "Título da Memória",
  "domain": "biomaterials",
  "created_at": "2025-10-13T21:17:07.241087",
  "status": "saved"
}
```

### Endpoint 2: Buscar Memórias

**URL**: `http://localhost:8090/api/v1/mcp/darwinSearchMemory`  
**Método**: POST  
**Autenticação**: Não necessária  

**Corpo da requisição**:
```json
{
  "query": "KEC scaffolds biomaterials",
  "domain": "biomaterials",
  "limit": 5
}
```

**Resposta de sucesso**:
```json
{
  "success": true,
  "query": "KEC scaffolds biomaterials",
  "memories": [
    {
      "id": "mem_...",
      "title": "Integração KEC 2.0 - Análise de Scaffolds Biomédicos",
      "content": "Conteúdo completo da memória...",
      "domain": "biomaterials",
      "created_at": "2025-10-13T21:00:25.472890",
      "tags": ["kec", "scaffolds", "microct"],
      "distance": 1.13
    }
  ],
  "total": 3
}
```

**Nota**: `distance` indica a similaridade semântica (menor = mais similar)

---

## Para Cursor (MCP)

### Configuração

1. O arquivo `.cursor/mcp.json` já está configurado
2. Reinicie o Cursor para carregar a configuração
3. O servidor MCP será iniciado automaticamente

### Como Verificar

1. Abra as configurações do Cursor
2. Procure por "MCP" ou "Model Context Protocol"
3. Verifique se o servidor "darwin" está listado e ativo

### Uso Automático

O Cursor salvará automaticamente contextos importantes no DARWIN durante o desenvolvimento.

---

## Verificação Rápida

Execute este comando para testar tudo:
```bash
cd /home/agourakis82/workspace/kec-biomaterials-scaffolds
./darwin/mcp/test_mcp_server.sh
```

Ou manualmente:
```bash
# 1. Verificar backend
curl http://localhost:8090/health

# 2. Salvar memória de teste
curl -X POST http://localhost:8090/api/v1/mcp/darwinSaveMemory \
  -H "Content-Type: application/json" \
  -d '{"title":"Teste","content":"Teste de memória","domain":"test","tags":["test"],"platform":"manual"}'

# 3. Buscar memórias
curl -X POST http://localhost:8090/api/v1/mcp/darwinSearchMemory \
  -H "Content-Type: application/json" \
  -d '{"query":"teste","limit":5}'
```

---

## Domínios Disponíveis

Use estes valores para o campo `domain`:
- `biomaterials` - Scaffolds, KEC, engenharia de tecidos
- `backend` - Desenvolvimento de backend, APIs
- `statistics` - Validação científica, estatística
- `documentation` - Documentação, guias
- `planning` - Planejamento, roadmap
- `checkpoint` - Checkpoints importantes
- `test` - Testes e experimentos
- `general` - Geral

---

## Tags Sugeridas

- `kec`, `scaffolds`, `microct` - Para biomateriais
- `mcp`, `chromadb`, `integration` - Para integrações
- `validation`, `scientific`, `statistics` - Para validação
- `checkpoint`, `milestone` - Para marcos importantes
- `fix`, `bug`, `issue` - Para correções
- `feature`, `implementation` - Para novas funcionalidades

---

## Manutenção

### Iniciar o Backend
```bash
cd /home/agourakis82/workspace/kec-biomaterials-scaffolds/darwin/backend
./start_minimal_backend.sh
```

### Parar o Backend
```bash
pkill -9 -f uvicorn
```

### Ver Logs
```bash
tail -f /tmp/darwin_minimal.log
```

### Listar Memórias
```bash
curl -X POST http://localhost:8090/api/v1/mcp/darwinSearchMemory \
  -H "Content-Type: application/json" \
  -d '{"query":"*","limit":100}'
```

---

## 📞 Suporte

Se encontrar problemas:
1. Consulte `darwin/backend/TROUBLESHOOTING.md`
2. Verifique logs em `/tmp/darwin_minimal.log`
3. Execute `./darwin/mcp/test_mcp_server.sh`

---

**Status**: ✅ Totalmente funcional  
**Última atualização**: 2025-10-13  
**Desenvolvedor**: Agourakis



