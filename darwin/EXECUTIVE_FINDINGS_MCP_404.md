# DARWIN MCP 404 - Achados Executivos e Recomendações

**Data**: 14 de Outubro de 2025  
**Investigador**: Deep Architecture Analysis  
**Status**: 🔍 Análise Completa - Recomendações Prontas

---

## 🎯 SUMÁRIO EXECUTIVO

Após investigação profunda da arquitetura DARWIN, identificamos **3 problemas fundamentais** que causam o erro 404 no endpoint de memória:

1. ✅ **OpenAPI Spec**: Nomes incorretos (CORRIGIDO)
2. ✅ **Memory Router Registration**: Não estava registrado (CORRIGIDO no código)
3. ❌ **Backend em Produção**: Não reiniciado OU offline (PENDENTE)

---

## 📊 ARQUITETURA DESCOBERTA

### Sistema DARWIN - Visão Completa

```
┌─────────────────────────────────────────────────────────────────┐
│                      DARWIN ARCHITECTURE                         │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  Frontend (Next.js 15)          Backend (FastAPI)               │
│  Port: 3000                     Port: 8090/8091                 │
│                                                                  │
│  ├─ 15 Plugin Dashboards        ├─ 15 Scientific Plugins        │
│  ├─ KEC Analysis UI             ├─ 20+ Routers                  │
│  └─ Real-time Visualizations    ├─ Bootstrap System             │
│                                  ├─ Services Layer               │
│                                  └─ Multiple main.py (PROBLEMA!) │
│                                                                  │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  MCP Server (TypeScript)        ChromaDB (Vector DB)            │
│  Port: 3333                     Port: 8001                      │
│  Location: mcp-darwin-server/   Purpose: Semantic Memory        │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘
```

###  Fluxo MCP (Esperado vs Real)

**ESPERADO**:
```
Custom GPT
  ↓ POST /execute/darwin_save_memory
TypeScript MCP (mcp-public.agourakis.med.br:3333)
  ↓ POST https://api.agourakis.med.br/api/v1/memory/save
Python FastAPI (porta 8090/8091)
  ↓ Memory Router (/api/v1/memory)
  ↓ SemanticMemoryService  
ChromaDB (localhost:8001)
  ↓ Vector Storage
✅ SUCCESS
```

**REAL (ATUAL)**:
```
Custom GPT
  ↓ POST /execute/darwin_save_memory (✅ nome corrigido)
TypeScript MCP
  ↓ POST https://api.agourakis.med.br/api/v1/memory/save
Python FastAPI ???
  ↓ 504 Gateway Timeout ❌
  OU
  ↓ 404 Not Found ❌
```

---

## 🔴 PROBLEMA CRÍTICO: Múltiplos main.py

### Arquivos Encontrados

| Arquivo | Tamanho | Status | Usa Bootstrap? | Tem Memory Router? |
|---------|---------|--------|----------------|-------------------|
| `app/main.py` | 4.5KB | Minimal | ❌ Não | ✅ Adicionado agora |
| `app/main_cloud.py` | 9.4KB | Cloud | ❌ Não | ✅ Adicionado agora |
| `app/fixed_main.py` | 9.0KB | Fixed | ✅ Sim | ✅ Via bootstrap |
| `app/minimal_main.py` | 20.2KB | Minimal+ | ❌ Não | ❓ Não verificado |
| `main.py` (root) | Loader | Escolhe qual usar | - | - |

### Loader Logic (`kec_unified_api/main.py`)

```python
if os.getenv("ENVIRONMENT") == "production":
    from app.main_cloud import app  # ← Provável em produção
else:
    from app.main import app
```

**Implicação**: Se `ENVIRONMENT=production`, está usando `main_cloud.py`

---

## ✅ CORREÇÕES JÁ APLICADAS

### 1. OpenAPI Specification
Arquivo: `darwin/custom_gpt_openapi_mcp_public.json`

**Antes**:
```json
"/execute/darwinSaveMemory"  ❌
"/execute/darwinSearchMemory" ❌
```

**Depois**:
```json
"/execute/darwin_save_memory"  ✅
"/execute/darwin_search_memory" ✅
```

### 2. Bootstrap System
Arquivo: `darwin/backend/kec_unified_api/app/bootstrap/routers.py`

**Adicionado**:
```python
RouterSpec(
    name="memory",
    module="app.routers.memory",
    description="Semantic Memory API",
    emoji="🧠",
    include_kwargs={"tags": ["Memory"]},
),
```

### 3. main_cloud.py
Arquivo: `darwin/backend/kec_unified_api/app/main_cloud.py`

**Adicionado** (linhas 253-259):
```python
# Try to load Memory router (semantic memory API)
try:
    from app.routers.memory import router as memory_router
    app.include_router(memory_router, tags=["memory"])
    logger.info("✅ Memory router loaded")
except Exception as e:
    logger.warning(f"⚠️  Memory router failed: {e}")
```

### 4. main.py
Arquivo: `darwin/backend/kec_unified_api/app/main.py`

**Adicionado** (linhas 142-148):
```python
# Load memory router (provides /api/v1/memory/save and /api/v1/memory/search)
try:
    from app.routers.memory import router as memory_router
    app.include_router(memory_router, tags=["memory"])
    logger.info("✅ Memory router loaded")
except Exception as e:
    logger.warning(f"⚠️  Memory router failed: {e}")
```

---

## ❌ PROBLEMA PENDENTE

### Backend Não Reiniciado / Offline

**Evidência**:
- Teste direto: `curl https://api.agourakis.med.br/api/v1/memory/save` → **504 Gateway Timeout**
- Isso indica que:
  - Backend Python não está respondendo OU
  - Nginx não consegue conectar ao backend OU
  - Backend está em porta diferente da esperada

**Correções no código NÃO terão efeito** até que:
1. Backend seja reiniciado
2. OU backend seja iniciado (se offline)

---

## 🎯 RECOMENDAÇÕES

### Opção A: Restart Simples (Recomendado para Teste)

**Se backend estiver rodando**:

1. Identificar processo:
```bash
ps aux | grep uvicorn
```

2. Parar backend (PID do processo):
```bash
kill <PID>
```

3. Reiniciar:
```bash
cd darwin/backend
./start_darwin_backend.sh
```

4. Verificar logs:
```bash
# Procurar por:
# "✅ Memory router loaded"
```

5. Testar:
```bash
curl localhost:8090/api/v1/memory/save -X POST \
  -H "Content-Type: application/json" \
  -d '{"content":"test","title":"test","platform":"test","domain":"general","tags":["test"]}'
```

### Opção B: Consolidação Definitiva (Recomendado para Produção)

**Problema**: 4 arquivos main.py causam confusão

**Solução**: Usar `fixed_main.py` como base única

**Passos**:

1. Renomear current mains:
```bash
cd darwin/backend/kec_unified_api/app
mv main.py main_OLD_minimal.py.backup
mv main_cloud.py main_OLD_cloud.py.backup
mv minimal_main.py minimal_main_OLD.py.backup
```

2. Promover fixed_main.py:
```bash
cp fixed_main.py main.py
```

3. Simplificar root loader:
```bash
cd ../
# Editar main.py para sempre usar app.main
```

4. Reiniciar backend

5. Verificar que bootstrap carrega memory router

**Vantagens**:
- ✅ Um único ponto de entrada
- ✅ Bootstrap system automático
- ✅ Não precisa modificar código para adicionar routers
- ✅ Feature flags para habilitar/desabilitar plugins
- ✅ Mais mantível

### Opção C: Verificar Estado Atual Primeiro (Conservador)

**Antes de fazer qualquer mudança**:

1. Verificar qual main.py está rodando:
```bash
# Ver processo completo
ps aux | grep uvicorn

# Ver variável ENVIRONMENT
echo $ENVIRONMENT

# Ver logs de inicialização
# (procurar título do app: "Darwin - Cloud Edition" ou "DARWIN MCP Backend")
```

2. Verificar se memory router foi carregado:
```bash
# Acessar docs do backend
curl localhost:8090/docs

# Buscar /api/v1/memory/save no OpenAPI spec
curl localhost:8090/openapi.json | grep "/api/v1/memory"
```

3. Se memory router NÃO aparecer:
   - Backend precisa restart
   - OU usar Opção B (consolidação)

4. Se memory router aparecer mas ainda dá 404:
   - Problema pode estar no nginx
   - Verificar configuração de proxy

---

## 📋 CHECKLIST DE AÇÃO

### Fase 1: Diagnóstico
- [ ] Verificar se backend Python está rodando (`ps aux | grep uvicorn`)
- [ ] Verificar em qual porta (`ss -tlnp | grep 809`)
- [ ] Verificar variável ENVIRONMENT
- [ ] Verificar logs de inicialização do backend
- [ ] Identificar qual main.py está ativo

### Fase 2: Correção
- [ ] Escolher Opção A, B ou C acima
- [ ] Executar passos da opção escolhida
- [ ] Reiniciar backend
- [ ] Verificar logs: "✅ Memory router loaded"

### Fase 3: Validação
- [ ] Testar local: `curl localhost:8090/api/v1/memory/save`
- [ ] Testar nginx: `curl https://api.agourakis.med.br/api/v1/memory/save`
- [ ] Testar MCP public: `curl https://mcp-public.agourakis.med.br/execute/darwin_save_memory`
- [ ] Testar via Custom GPT

### Fase 4: Monitoramento
- [ ] Verificar logs de todas as camadas
- [ ] Confirmar que memórias estão sendo salvas no ChromaDB
- [ ] Testar busca de memórias
- [ ] Documentar configuração final

---

## 🔧 COMANDOS ÚTEIS

### Verificar Serviços

```bash
# Backend Python
ps aux | grep uvicorn
ss -tlnp | grep 8090
ss -tlnp | grep 8091

# ChromaDB
ss -tlnp | grep 8001
curl localhost:8001/api/v1/heartbeat

# TypeScript MCP
ss -tlnp | grep 3333
curl localhost:3333/health

# Ollama
ss -tlnp | grep 11434
```

### Testar Endpoints

```bash
# Backend local
curl localhost:8090/health
curl localhost:8090/openapi.json | jq .paths | grep memory

# Backend via nginx
curl -k https://api.agourakis.med.br/health
curl -k https://api.agourakis.med.br/api/v1/memory/save -X POST \
  -H "Content-Type: application/json" \
  -d '{"content":"test","title":"test","platform":"test","domain":"general","tags":["test"]}'

# MCP public
curl https://mcp-public.agourakis.med.br/health
curl https://mcp-public.agourakis.med.br/execute/darwin_save_memory -X POST \
  -H "Content-Type: application/json" \
  -d '{"content":"test","title":"test","platform":"test","domain":"general","tags":["test"]}'
```

---

## 📚 DOCUMENTAÇÃO CRIADA

1. `DARWIN_ARCHITECTURE_ANALYSIS.md` - Análise completa da arquitetura
2. `EXECUTIVE_FINDINGS_MCP_404.md` - Este documento
3. `diagnose_full_system.sh` - Script de diagnóstico automático
4. `test_mcp_memory_endpoints.py` - Teste Python do MCP
5. `MCP_MEMORY_FIX_SUMMARY.md` - Sumário das correções anteriores

---

## ✅ PRÓXIMOS PASSOS IMEDIATOS

**Prioridade 1** (CRÍTICO):
1. Verificar se backend Python está rodando
2. Se não estiver: iniciar
3. Se estiver: reiniciar para carregar correções

**Prioridade 2** (IMPORTANTE):
1. Testar endpoints localmente
2. Confirmar que memory router está carregado
3. Testar via nginx/proxy

**Prioridade 3** (VALIDAÇÃO):
1. Testar end-to-end via Custom GPT
2. Salvar memória de teste
3. Buscar memória de teste
4. Confirmar sucesso

**Prioridade 4** (LONGO PRAZO):
1. Consolidar main.py em arquivo único
2. Documentar processo de deployment
3. Criar monitoramento automático
4. Setupguias de troubleshooting

---

**Status Final**: ✅ Código corrigido, ❌ Backend precisa restart/verificação



