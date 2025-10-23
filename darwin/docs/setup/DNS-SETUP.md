# Darwin - Configuração DNS Customizado

## Domínios Necessários

### 1. Backend API - Cloud Run
**Domínio**: `api.agourakis.med.br`
**Tipo**: CNAME
**Valor**: `ghs.googlehosted.com`

### 2. Frontend App - Cloud Run
**Domínio**: `app.agourakis.med.br` (ou `darwin.agourakis.med.br`)
**Tipo**: CNAME
**Valor**: `ghs.googlehosted.com`

### 3. Ollama Local - Cloudflare Tunnel
**Domínio**: `ollama.agourakis.med.br`
**Tipo**: CNAME
**Valor**: `<tunnel-id>.cfargotunnel.com`
**Tunnel ID**: `e22d8b77-730f-48c3-9c61-f3c4b1fc7327`
**Valor Completo**: `e22d8b77-730f-48c3-9c61-f3c4b1fc7327.cfargotunnel.com`

### 4. ChromaDB Local - Cloudflare Tunnel
**Domínio**: `chroma.agourakis.med.br`
**Tipo**: CNAME
**Valor**: `e22d8b77-730f-48c3-9c61-f3c4b1fc7327.cfargotunnel.com`

### 5. Custom GPT - Cloudflare Tunnel
**Domínio**: `gpt.agourakis.med.br`
**Tipo**: CNAME
**Valor**: `e22d8b77-730f-48c3-9c61-f3c4b1fc7327.cfargotunnel.com`

---

## Passo a Passo

### Para Cloud Run (api + app)

1. Acesse seu provedor de DNS (Cloudflare, GoDaddy, etc)
2. Adicione os CNAMEs acima
3. No Cloud Run, adicione domínio customizado:
   ```bash
   # Backend
   gcloud run services update darwin-backend \
     --region us-central1 \
     --platform managed \
     --add-cloudsql-instances pcs-helio

   gcloud beta run domain-mappings create \
     --service darwin-backend \
     --domain api.agourakis.med.br \
     --region us-central1

   # Frontend
   gcloud beta run domain-mappings create \
     --service darwin-frontend \
     --domain app.agourakis.med.br \
     --region us-central1
   ```

### Para Cloudflare Tunnel (ollama + chroma + gpt)

Se estiver usando Cloudflare como provedor de DNS, os domínios já devem estar automáticos.

Se usar outro provedor, adicione os CNAMEs manualmente apontando para:
`e22d8b77-730f-48c3-9c61-f3c4b1fc7327.cfargotunnel.com`

---

## Verificação

Após configurar, teste:

```bash
# Backend
curl https://api.agourakis.med.br/health

# Frontend
curl https://app.agourakis.med.br

# Ollama (local via Cloudflare)
curl https://ollama.agourakis.med.br/api/tags

# ChromaDB (local via Cloudflare)
curl https://chroma.agourakis.med.br/api/v1/heartbeat
```

---

## Status Atual (2025-10-03)

### ✅ Cloud Run Services
- Backend: `https://darwin-backend-k33uefpruq-uc.a.run.app` (DEPLOYED)
  - Custom Domain: `api.agourakis.med.br` (configured, awaiting DNS)
- Frontend: `https://darwin-frontend-862291807500.us-central1.run.app` (DEPLOYED)
  - Custom Domain: `app.agourakis.med.br` (configured, awaiting DNS)

### ⚠️ Cloudflare Tunnel
- Tunnel rodando localmente
- DNS configurado via Cloudflare
- Serviços locais funcionando (Ollama + ChromaDB)

---

## Comandos Úteis

```bash
# Verificar mappings de domínio
gcloud beta run domain-mappings list --region us-central1

# Deletar mapping
gcloud beta run domain-mappings delete --domain api.agourakis.med.br --region us-central1

# Verificar status do Cloudflare Tunnel
cloudflared tunnel info darwin
```
