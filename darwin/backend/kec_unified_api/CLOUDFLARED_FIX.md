# 🔧 Cloudflared Fix - Custom GPT Access

**Data:** 2025-10-21 07:25 UTC  
**Problema:** Token inválido/expirado  
**Impacto:** Custom GPT não consegue acessar Darwin de fora da rede local

---

## 🔍 DIAGNÓSTICO

### Status Atual
```
Pod: cloudflared-ff8646b57-bqdp6
Status: Error/CrashLoopBackOff
Erro: "Provided Tunnel token is not valid"
Secret: cloudflared-secret (existe mas token expirado)
```

### O que é Cloudflared
- Túnel Cloudflare para expor serviços internos
- Permite Custom GPT acessar de qualquer lugar via HTTPS
- Sem necessidade de abrir portas no firewall
- URL pública: darwin.seu-dominio.com (ou similar)

---

## 🛠️ COMO CORRIGIR

### Opção 1: Renovar Token Cloudflare (RECOMENDADO)

#### Passo 1: Criar/Renovar Tunnel no Cloudflare
```bash
# 1. Login no Cloudflare Dashboard
https://dash.cloudflare.com/

# 2. Zero Trust > Networks > Tunnels
# 3. Create/Edit Tunnel "darwin"
# 4. Copiar o novo TOKEN

# Vai ser algo como:
# eyJhIjoiXXXXXXXX...muito-longo...XXXXXXXXXXXXx"
```

#### Passo 2: Atualizar Secret no K8s
```bash
# Deletar secret antigo
kubectl delete secret cloudflared-secret -n darwin

# Criar novo secret com TOKEN válido
kubectl create secret generic cloudflared-secret \
  --from-literal=token='SEU_TOKEN_AQUI' \
  -n darwin

# Reiniciar pods
kubectl rollout restart deployment cloudflared -n darwin
```

#### Passo 3: Verificar
```bash
# Ver logs (deve conectar sem erro)
kubectl logs -f -n darwin -l app=cloudflared

# Deve ver:
# "Connection established"
# "Registered tunnel connection"
```

---

### Opção 2: Configurar Tunnel Completo (do zero)

#### Se não tem tunnel criado ainda:

```bash
# 1. Instalar cloudflared local (para setup)
# Linux
wget https://github.com/cloudflare/cloudflared/releases/latest/download/cloudflared-linux-amd64.deb
sudo dpkg -i cloudflared-linux-amd64.deb

# 2. Login
cloudflared tunnel login

# 3. Criar tunnel
cloudflared tunnel create darwin

# 4. Vai gerar:
# - Tunnel ID: xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx
# - Credentials file: ~/.cloudflared/xxxxxxxx.json
# - Tunnel Token: eyJhIjoiXXXXXXXX...

# 5. Configurar rotas
cloudflared tunnel route dns darwin darwin.seu-dominio.com

# 6. Criar config.yaml
cat > config.yaml << EOF
tunnel: darwin
credentials-file: /etc/cloudflared/credentials.json

ingress:
  # Darwin Core
  - hostname: darwin.seu-dominio.com
    service: http://darwin-core.darwin.svc.cluster.local:8090
  
  # Darwin RAG++
  - hostname: rag.darwin.seu-dominio.com
    service: http://darwin-rag-service.darwin-rag.svc.cluster.local:8091
  
  # MCP Server  
  - hostname: mcp.darwin.seu-dominio.com
    service: http://darwin-remote-mcp.darwin.svc.cluster.local:8093
  
  # Catch-all
  - service: http_status:404
EOF

# 7. Criar secret com credentials
kubectl create secret generic cloudflared-credentials \
  --from-file=credentials.json=~/.cloudflared/xxxxxxxx.json \
  -n darwin

# 8. Atualizar deployment para usar config
# (requer editar deployment)
```

---

### Opção 3: Alternativa - Ngrok (mais rápido para teste)

Se quiser testar Custom GPT rapidamente:

```bash
# 1. Instalar ngrok
curl -s https://ngrok-agent.s3.amazonaws.com/ngrok.asc | \
  sudo tee /etc/apt/trusted.gpg.d/ngrok.asc >/dev/null && \
  echo "deb https://ngrok-agent.s3.amazonaws.com buster main" | \
  sudo tee /etc/apt/sources.list.d/ngrok.list && \
  sudo apt update && sudo apt install ngrok

# 2. Autenticar (precisa conta grátis)
ngrok config add-authtoken SEU_TOKEN_NGROK

# 3. Expor RAG API
ngrok http 192.168.3.207:8091

# Vai gerar URL: https://xxxx-xx-xx-xx-xx.ngrok-free.app
# Use essa URL no Custom GPT
```

---

## 🎯 URLs PARA CUSTOM GPT

### Com Cloudflared (quando corrigido)
```
Base URL: https://rag.darwin.seu-dominio.com
OU
Base URL: https://darwin.seu-dominio.com

Endpoints Custom GPT:
- /rag-local/query
- /rag-local/status
- /health
```

### Com Ngrok (temporário)
```
Base URL: https://xxxx-xx-xx-xx-xx.ngrok-free.app

Endpoints Custom GPT:
- /rag-local/query
- /rag-local/status
- /health
```

### Rede Local (192.168.x.x)
```
Base URL: http://192.168.3.207:8091

⚠️ NÃO funciona para Custom GPT (OpenAI não acessa IPs privados)
```

---

## 📝 CUSTOM GPT ACTIONS - OpenAPI Schema

Quando tiver URL pública (Cloudflare ou Ngrok):

```yaml
openapi: 3.0.0
info:
  title: Darwin RAG++ API
  version: 1.0.0
servers:
  - url: https://rag.darwin.seu-dominio.com  # OU ngrok URL
paths:
  /rag-local/query:
    post:
      operationId: queryRAG
      summary: Query the RAG system
      requestBody:
        required: true
        content:
          application/json:
            schema:
              type: object
              properties:
                query:
                  type: string
                  description: The question to ask
                strategy:
                  type: string
                  enum: [hybrid_search, agentic_rag, graph_rag, hippo_rag]
                  default: hybrid_search
                max_results:
                  type: integer
                  default: 5
      responses:
        '200':
          description: Successful query
          
  /rag-local/status:
    get:
      operationId: getRAGStatus
      summary: Get RAG system status
      responses:
        '200':
          description: System status
```

---

## 🚨 IMPORTANTE

### Por que LoadBalancer não funciona para Custom GPT?

```
❌ http://192.168.3.207:8091
   └─ IP privado, OpenAI não consegue acessar

✅ https://rag.darwin.seu-dominio.com
   └─ DNS público, OpenAI acessa normalmente

✅ https://xxxx.ngrok-free.app
   └─ URL pública, OpenAI acessa normalmente
```

### Custom GPT Requirements:
1. ✅ **URL pública** (HTTPS preferred)
2. ✅ **CORS habilitado** (já está no FastAPI)
3. ✅ **OpenAPI schema** (já criamos)
4. ❌ **IPs privados NÃO funcionam**

---

## 🎯 RECOMENDAÇÃO IMEDIATA

### Para testar Custom GPT AGORA (5 min):

```bash
# 1. Instalar ngrok
curl -sSL https://ngrok-agent.s3.amazonaws.com/install.sh | sh

# 2. Login (crie conta grátis em ngrok.com)
ngrok config add-authtoken SEU_TOKEN

# 3. Port-forward RAG API (em um terminal)
kubectl port-forward -n darwin-rag svc/darwin-rag-service 8091:8091

# 4. Expor via ngrok (em outro terminal)
ngrok http 8091

# 5. Copiar URL gerada (ex: https://a1b2-c3d4.ngrok-free.app)

# 6. Usar no Custom GPT Actions:
# Base URL: https://a1b2-c3d4.ngrok-free.app
```

### Para produção (30 min):
1. Renovar token Cloudflared
2. Configurar DNS (darwin.seu-dominio.com)
3. Atualizar secret K8s
4. Configurar Custom GPT com URL definitiva

---

## 📊 STATUS DOS SERVIÇOS

| Serviço | Acesso Local | Acesso Público | Custom GPT |
|---------|-------------|----------------|------------|
| Darwin RAG++ | ✅ 192.168.3.207:8091 | ⏳ Aguardando Cloudflared | ❌ Precisa URL pública |
| MCP Server | ✅ 192.168.3.207:8093 | ⏳ Aguardando Cloudflared | ❌ Precisa URL pública |
| Darwin Core | ✅ 192.168.3.207:80 | ⏳ Aguardando Cloudflared | ❌ Precisa URL pública |

---

## 🔐 ONDE ESTÁ O TOKEN?

```bash
# Ver token atual (provavelmente expirado)
kubectl get secret cloudflared-secret -n darwin -o jsonpath='{.data.token}' | base64 -d

# Vai mostrar um token longo tipo:
# eyJhIjoiXXXXXXXX...

# Se der erro "invalid token", precisa renovar no Cloudflare Dashboard
```

---

## 📚 LINKS ÚTEIS

- Cloudflare Dashboard: https://dash.cloudflare.com/
- Cloudflare Tunnels Docs: https://developers.cloudflare.com/cloudflare-one/connections/connect-apps/
- Ngrok: https://ngrok.com/
- Custom GPT Actions Docs: https://platform.openai.com/docs/actions

---

**Criado:** 2025-10-21 07:25 UTC  
**Próximo passo:** Renovar token Cloudflared OU usar Ngrok para teste  
**Custom GPT:** Precisa URL pública (Cloudflare/Ngrok)



