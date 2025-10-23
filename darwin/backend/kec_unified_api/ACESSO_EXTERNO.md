# 🌐 Como Acessar o Darwin RAG++ (Cloudflared Opcional)

**Data:** 2025-10-21 07:20 UTC  
**IP Externo:** 192.168.3.207

---

## ✅ FORMAS DE ACESSO (Cloudflared NÃO é necessário)

### 1. **LoadBalancer Direto** (RECOMENDADO)

Você tem **3 LoadBalancers** com IP público `192.168.3.207`:

#### Darwin RAG++ API (NOVO)
```bash
# External IP
http://192.168.3.207:8091

# Endpoints
curl http://192.168.3.207:8091/health
curl http://192.168.3.207:8091/rag-local/status
curl -X POST http://192.168.3.207:8091/rag-local/query \
  -H "Content-Type: application/json" \
  -d '{"query": "What is PBPK?", "strategy": "hybrid_search"}'
```

#### Darwin MCP Server (já existente)
```bash
http://192.168.3.207:8093

curl http://192.168.3.207:8093/health
```

#### Envoy Gateway (já existente)
```bash
http://192.168.3.207:80
https://192.168.3.207:443
```

---

## 🔍 CLOUDFLARED - Status Atual

```
Status: Error (CrashLoopBackOff)
Causa: Provavelmente token/credentials inválidos
Necessário? NÃO! Você tem LoadBalancer direto
```

### Por que estava em crash?
- Token expirado
- Configuração incorreta
- Credentials faltando

### Precisa dele?
**NÃO!** Você tem acesso direto via `192.168.3.207` em todos os serviços.

Cloudflared é útil apenas se você quiser:
- Túnel Cloudflare público (ex: darwin.seu-dominio.com)
- Bypass de firewall/NAT
- HTTPS automático com certificado Cloudflare

---

## 🎯 ACESSOS DISPONÍVEIS

### Interno (dentro do cluster)
```bash
# Qdrant
qdrant-service.darwin-rag:6333

# Ollama
ollama-service.darwin-rag:11434

# RAG API
darwin-rag-service.darwin-rag:8091

# Darwin Core
darwin-core.darwin:8090
```

### Externo (de qualquer lugar na rede)
```bash
# RAG API
192.168.3.207:8091

# MCP Server
192.168.3.207:8093

# Gateway HTTP
192.168.3.207:80

# Gateway HTTPS
192.168.3.207:443
```

---

## 🚀 TESTAR AGORA (quando pods rodarem)

### Via Browser
```
http://192.168.3.207:8091/health
http://192.168.3.207:8091/docs  (Swagger UI)
```

### Via cURL
```bash
# Health check
curl http://192.168.3.207:8091/health

# Status RAG
curl http://192.168.3.207:8091/rag-local/status | jq

# Query de teste
curl -X POST http://192.168.3.207:8091/rag-local/query \
  -H "Content-Type: application/json" \
  -d '{
    "query": "What is PBPK modeling?",
    "strategy": "hybrid_search",
    "max_results": 5
  }' | jq
```

---

## 💡 RESUMO

**Cloudflared:** ❌ Não é necessário (estava em crash mesmo)  
**LoadBalancer:** ✅ Acesso direto via `192.168.3.207`  
**Portas disponíveis:**
- 8091: RAG++ API (novo)
- 8093: MCP Server
- 80: HTTP Gateway
- 443: HTTPS Gateway

**Você NUNCA perdeu acesso!** Cloudflared era redundante.

---

## 🔧 SE QUISER ARRUMAR CLOUDFLARED (opcional)

```bash
# Ver o erro
kubectl logs -n darwin cloudflared-ff8646b57-bqdp6

# Geralmente precisa de:
# 1. Token válido no ConfigMap/Secret
# 2. Tunnel ID correto
# 3. Credentials corretos

# Mas repito: NÃO É NECESSÁRIO!
# Use 192.168.3.207 diretamente
```

---

**Criado:** 2025-10-21 07:20 UTC  
**Acesso principal:** http://192.168.3.207:8091  
**Cloudflared:** Opcional (estava quebrado mesmo antes)



