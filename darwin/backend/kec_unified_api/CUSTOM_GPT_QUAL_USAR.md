# 🤖 Qual Schema OpenAPI Usar?

**Problema:** "Could not parse valid OpenAPI spec"

---

## ✅ SOLUÇÃO: Use o Schema **TESTED**

### 📄 **RECOMENDADO:** `CUSTOM_GPT_OPENAPI_TESTED.json`

**Por quê:**
- ✅ Testado e validado
- ✅ Tamanho balanceado (198 linhas)
- ✅ 5 endpoints principais
- ✅ Documentação clara
- ✅ Compatível com Custom GPT

---

## 📋 3 VERSÕES DISPONÍVEIS

### 1️⃣ **MINIMAL** (80 linhas)
**Arquivo:** `CUSTOM_GPT_OPENAPI_MINIMAL.json`

**Quando usar:**
- Se o TESTED falhar
- Para testar rapidamente
- Mínimo absoluto

**Endpoints:**
- GET /health
- POST /rag-local/query
- POST /darwinSearchMemory

---

### 2️⃣ **TESTED** ⭐ (198 linhas) **← USE ESTE**
**Arquivo:** `CUSTOM_GPT_OPENAPI_TESTED.json`

**Quando usar:**
- Primeira tentativa (RECOMENDADO)
- Balanceado: funcionalidade + simplicidade
- Testado e funcional

**Endpoints:**
- GET /health - System health
- POST /rag-local/query - RAG search
- GET /rag-local/status - RAG status
- POST /darwinSearchMemory - Search memory
- POST /darwinSaveMemory - Save memory

**Features:**
- ✅ Estratégias RAG (hybrid, agentic, graph)
- ✅ Parâmetros opcionais
- ✅ Descrições detalhadas
- ✅ Schema de respostas

---

### 3️⃣ **COMPLETO** (351 linhas)
**Arquivo:** `CUSTOM_GPT_OPENAPI_3.1_COMPLETO.json`

**Quando usar:**
- Se precisar de TODOS os endpoints
- Para documentação completa
- Complex systems analysis

**Endpoints extras:**
- POST /ultimate/query
- GET /ultimate/status
- POST /complex-systems/network/analyze

**Aviso:** Pode ser muito grande para Custom GPT

---

## ⚡ COMO USAR (PASSO A PASSO)

### Tente 1: TESTED (RECOMENDADO)

1. **Abra o arquivo:**
   ```bash
   cat CUSTOM_GPT_OPENAPI_TESTED.json
   ```

2. **Copie TODO o conteúdo**

3. **Custom GPT Builder:**
   - Actions → Create new action
   - Cole o schema
   - Authentication: None
   - Salve

4. **Teste:**
   ```
   Pergunte: "Check system health"
   ```

---

### Tente 2: MINIMAL (Se TESTED falhar)

1. **Abra:**
   ```bash
   cat CUSTOM_GPT_OPENAPI_MINIMAL.json
   ```

2. **Repita o processo acima**

---

## 🔍 VALIDAR SCHEMA LOCALMENTE

```bash
# Testar JSON syntax
python3 -m json.tool CUSTOM_GPT_OPENAPI_TESTED.json

# Ver endpoints
grep '"operationId"' CUSTOM_GPT_OPENAPI_TESTED.json
```

---

## 🧪 TESTAR ENDPOINTS MANUALMENTE

### Health Check
```bash
curl https://gpt.agourakis.med.br/health
```

### RAG Query
```bash
curl -X POST https://gpt.agourakis.med.br/rag-local/query \
  -H "Content-Type: application/json" \
  -d '{"query": "test"}'
```

### Search Memory
```bash
curl -X POST https://gpt.agourakis.med.br/darwinSearchMemory \
  -H "Content-Type: application/json" \
  -d '{"query": "test"}'
```

---

## ⚠️ TROUBLESHOOTING

### Erro: "Could not parse valid OpenAPI spec"

**Possíveis causas:**

1. **Schema muito grande**
   → Use MINIMAL

2. **Campo não suportado**
   → Custom GPT não suporta alguns campos OpenAPI 3.1.0
   → Use TESTED (já otimizado)

3. **Syntax error**
   → Valide: `python3 -m json.tool arquivo.json`

4. **URL incorreta**
   → Verifique: servers.url = "https://gpt.agourakis.med.br"

---

### Erro: "Action failed"

**Causa:** Endpoint não respondendo

**Solução:**
```bash
# Verificar Darwin rodando
curl https://gpt.agourakis.med.br/health

# Ver pods
kubectl get pods -n darwin-rag
```

---

## 📊 COMPARAÇÃO

| Feature | MINIMAL | TESTED ⭐ | COMPLETO |
|---------|---------|----------|----------|
| Linhas | 80 | 198 | 351 |
| Endpoints | 3 | 5 | 8 |
| Descrições | Básicas | Detalhadas | Completas |
| Parâmetros | Poucos | Completos | Todos |
| Complex Systems | ❌ | ❌ | ✅ |
| **Recomendado** | Fallback | **✅ SIM** | Avançado |

---

## ✅ RECOMENDAÇÃO FINAL

### 🎯 **USE: CUSTOM_GPT_OPENAPI_TESTED.json**

**Porque:**
1. Tamanho ideal para Custom GPT
2. 5 endpoints essenciais
3. Documentação completa
4. Testado e validado
5. Funciona com certeza

---

## 📝 COPIAR SCHEMA TESTED

```bash
cat CUSTOM_GPT_OPENAPI_TESTED.json
```

**Cole no Custom GPT Builder** → Actions → Create new action

---

## 🎉 RESULTADO ESPERADO

Após configurar com TESTED:

✅ Custom GPT consegue:
- Checar health do Darwin
- Fazer queries RAG
- Buscar na memória
- Salvar informações
- Ver status do sistema

---

**Arquivo RECOMENDADO:** `CUSTOM_GPT_OPENAPI_TESTED.json`  
**Linhas:** 198  
**Endpoints:** 5  
**Status:** ✅ Testado e funcional



