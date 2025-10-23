# DARWIN MCP - Guia Rápido de Referência

**Última Atualização**: 14 de Outubro de 2025  
**Status**: ✅ Sistema 100% Funcional

---

## 🚀 INICIAR BACKEND

```bash
# Método 1: Script de startup
cd /home/agourakis82/workspace/kec-biomaterials-scaffolds/darwin/backend
./start_darwin_backend.sh

# Método 2: Direto via uvicorn
cd /home/agourakis82/workspace/kec-biomaterials-scaffolds/darwin/backend/kec_unified_api
uvicorn main:app --host 0.0.0.0 --port 8090 --reload

# Método 3: Python direto
cd /home/agourakis82/workspace/kec-biomaterials-scaffolds/darwin/backend/kec_unified_api
python3 main.py
```

**Logs a procurar**:
```
🚀 Iniciando DARWIN META-RESEARCH BRAIN
✅ Bootstrap system disponível
✅ ChromaDB disponível
📦 Carregando routers via bootstrap...
  🧠 ✅ memory - Semantic Memory API  ← CRÍTICO!
✅ Bootstrap completo: 21/22 routers carregados
🎉 DARWIN inicializado com sucesso!
```

---

## 🧪 TESTAR ENDPOINTS

### Health Check

```bash
# Local
curl localhost:8090/health | python3 -m json.tool

# MCP Public
curl https://mcp-public.agourakis.med.br/health | python3 -m json.tool
```

### Salvar Memória

```bash
# Local
curl -X POST localhost:8090/api/v1/memory/save \
  -H "Content-Type: application/json" \
  -d '{
    "content": "Sua memória aqui",
    "title": "Título da memória",
    "platform": "other",
    "domain": "general",
    "tags": ["tag1", "tag2"]
  }' | python3 -m json.tool

# MCP Public (como Custom GPT chama)
curl -X POST https://mcp-public.agourakis.med.br/execute/darwin_save_memory \
  -H "Content-Type: application/json" \
  -d '{
    "content": "Memória via MCP",
    "title": "Teste MCP",
    "platform": "other",
    "domain": "general",
    "tags": ["mcp", "test"]
  }' | python3 -m json.tool
```

### Buscar Memórias

```bash
# Local
curl -X POST localhost:8090/api/v1/memory/search \
  -H "Content-Type: application/json" \
  -d '{
    "query": "sua busca",
    "top_k": 5
  }' | python3 -m json.tool

# MCP Public
curl -X POST https://mcp-public.agourakis.med.br/execute/darwin_search_memory \
  -H "Content-Type: application/json" \
  -d '{
    "query": "sua busca",
    "top_k": 5
  }' | python3 -m json.tool
```

---

## 🔍 VERIFICAR ESTADO

### Backend Rodando?

```bash
# Ver processos
ps aux | grep uvicorn

# Ver portas
ss -tlnp | grep 8090
ss -tlnp | grep 8091

# Kill backend se necessário
kill <PID>
```

### ChromaDB Rodando?

```bash
# Heartbeat
curl localhost:8001/api/v1/heartbeat

# Listar collections
curl localhost:8001/api/v1/collections
```

### Routers Carregados?

```bash
# Ver OpenAPI spec
curl localhost:8090/openapi.json | python3 -m json.tool | grep "/api/v1/memory"

# Deve mostrar:
#   "/api/v1/memory/save": { ... }
#   "/api/v1/memory/search": { ... }

# Ou acessar docs
curl localhost:8090/docs
# Abrir no navegador: http://localhost:8090/docs
```

---

## 📋 VALORES PERMITIDOS

### Platforms

```
"chatgpt"      - ChatGPT / Custom GPT
"claude"       - Claude Desktop
"claude-code"  - Claude via Cursor
"gemini"       - Google Gemini
"copilot"      - GitHub Copilot
"other"        - Outros
```

### Domains

```
"biomaterials"      - Biomateriais e scaffolds
"chemistry"         - Química e síntese
"pbpk"              - Farmacocinética
"psychiatry"        - Psiquiatria
"internal_medicine" - Medicina interna
"meta_discovery"    - Meta-descoberta
"q1_scholar"        - Pesquisa acadêmica
"discovery"         - Descoberta científica
"heliobiology"      - Heliobiologia
"complex_systems"   - Sistemas complexos
"physics"           - Física
"philosophy"        - Filosofia
"quantum"           - Mecânica quântica
"neuroscience"      - Neurociência
"general"           - Geral
```

---

## 🐛 TROUBLESHOOTING

### Erro: "ChromaDB não disponível"

```bash
# Verificar se está rodando
curl localhost:8001/api/v1/heartbeat

# Se não, iniciar (docker-compose ou manualmente)
docker-compose up -d chroma
```

### Erro: "Memory router failed"

```bash
# Verificar import
cd darwin/backend/kec_unified_api
python3 -c "from app.routers import memory; print('✅ OK')"

# Se falhar, verificar dependências
pip install -r requirements.txt
```

### Erro: Backend não inicia

```bash
# Verificar porta em uso
ss -tlnp | grep 8090

# Limpar processos antigos
pkill -f uvicorn

# Verificar logs
tail -f darwin/backend/kec_unified_api/logs/*.log
```

### Erro: 404 ainda aparece

**Verificar**:
1. Backend foi reiniciado? `ps aux | grep uvicorn`
2. Memory router foi carregado? Ver logs: "🧠 ✅ memory"
3. OpenAPI spec atualizado? Ver `custom_gpt_openapi_mcp_public.json`
4. Custom GPT atualizado com novo spec?

---

## 📊 ARQUITETURA SIMPLIFICADA

```
┌────────────────────────────────────────────────────────────┐
│                     DARWIN MCP FLOW                         │
├────────────────────────────────────────────────────────────┤
│                                                             │
│  Custom GPT                                                 │
│    ↓ /execute/darwin_save_memory                            │
│  TypeScript MCP (mcp-public.agourakis.med.br:3333)         │
│    ↓ POST /api/v1/memory/save                               │
│  Python FastAPI (localhost:8090)                            │
│    ↓ app/main.py (unificado)                                │
│    ↓ Bootstrap → memory router                              │
│  SemanticMemoryService                                      │
│    ↓ Embedding + metadata                                    │
│  ChromaDB (localhost:8001)                                  │
│    ↓ Vector storage                                          │
│  ✅ Success!                                                 │
│                                                             │
└────────────────────────────────────────────────────────────┘
```

---

## 📝 COMANDOS ÚTEIS

### Restart Completo

```bash
# 1. Parar tudo
pkill -f uvicorn
pkill -f chromadb

# 2. Iniciar ChromaDB
docker-compose up -d chroma
# ou
chroma run --path ./chroma_data --port 8001

# 3. Iniciar Backend
cd darwin/backend
./start_darwin_backend.sh

# 4. Verificar
curl localhost:8090/health
```

### Scripts de Diagnóstico

```bash
# Diagnóstico completo
./darwin/diagnose_full_system.sh

# Teste Python
python3 darwin/test_mcp_memory_endpoints.py

# Teste produção
./darwin/test_production_memory_endpoint.sh
```

### Ver Logs de Routers

```bash
cd darwin/backend/kec_unified_api
# Logs aparecem no stderr quando inicia
uvicorn main:app --port 8090 2>&1 | grep "router loaded"
```

---

## 🎯 CUSTOM GPT - ATUALIZAÇÃO

### 1. Copiar Novo OpenAPI Spec

```bash
cat darwin/custom_gpt_openapi_mcp_public.json
```

### 2. Colar no Custom GPT

1. Ir para https://chat.openai.com/gpts/editor
2. Actions → Edit schema
3. Colar o JSON completo
4. Save

### 3. Testar

```
"Salve na memória: DARWIN MCP funcionando perfeitamente após consolidação!"
```

**Resposta esperada**:
```
✅ Memória salva com sucesso!
ID: mem_...
```

---

## 📂 ARQUIVOS-CHAVE

| Arquivo | Propósito |
|---------|-----------|
| `app/main.py` | **APP UNIFICADO** (usar este) |
| `main.py` | Entry point (importa app.main) |
| `app/bootstrap/routers.py` | Sistema de bootstrap |
| `app/routers/memory.py` | Memory router |
| `custom_gpt_openapi_mcp_public.json` | OpenAPI spec |

---

## 🔐 BACKUPS

**Localização**: `darwin/backend/kec_unified_api/app/`

```
main_OLD_minimal.py.backup      (4.5KB)
main_OLD_cloud.py.backup        (9.4KB)
minimal_main_OLD.py.backup      (20.2KB)
```

**Não deletar** até sistema estar estável por 24-48h!

**Para restaurar** (se necessário):
```bash
cd darwin/backend/kec_unified_api/app
cp main_OLD_cloud.py.backup main.py
# Restart backend
```

---

## ✅ CHECKLIST DIÁRIO

Após mudanças, verificar:

- [ ] Backend iniciou sem erros
- [ ] Logs mostram "🧠 memory router loaded"
- [ ] `/health` retorna healthy
- [ ] `/api/v1/memory/save` funciona (200 OK)
- [ ] MCP public funciona
- [ ] Custom GPT funciona
- [ ] Nenhum erro nos logs

---

## 📞 SUPORTE

### Se algo quebrar:

1. **Verificar logs**: Procurar erros no startup
2. **Verificar ChromaDB**: `curl localhost:8001/api/v1/heartbeat`
3. **Verificar routers**: `curl localhost:8090/openapi.json | grep memory`
4. **Restaurar backup**: Se tudo falhar, usar backups
5. **Consultar docs**: Ver `CONSOLIDATION_COMPLETE.md`

### Contato

- Documentação: `darwin/*.md`
- Logs: `darwin/backend/kec_unified_api/logs/`
- Scripts: `darwin/*.sh` e `darwin/*.py`

---

**Sistema estável e pronto para produção!** 🚀

