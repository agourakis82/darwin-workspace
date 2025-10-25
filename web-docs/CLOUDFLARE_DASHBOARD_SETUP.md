# Configurar docs.agourakis.med.br no Cloudflare Dashboard

## 🎯 Problema Identificado

Os pods do Kubernetes que rodam o túnel Cloudflare usam **TOKEN** (não config file), então eles puxam a configuração do Dashboard do Cloudflare, não do arquivo local.

A configuração atual (version=33) tem estas rotas:
- ✅ ollama.agourakis.med.br
- ✅ chroma.agourakis.med.br
- ✅ gpt.agourakis.med.br
- ✅ api.agourakis.med.br
- ✅ app.agourakis.med.br
- ✅ mcp.agourakis.med.br
- ✅ mcp-local.agourakis.med.br
- ✅ mcp-public.agourakis.med.br
- ❌ **docs.agourakis.med.br** (FALTANDO!)

## 📋 Passos para Adicionar

### 1. Acesse o Dashboard
```
https://one.dash.cloudflare.com/
```

### 2. Navegue até Tunnels
```
Zero Trust > Networks > Tunnels
```

### 3. Identifique o Túnel Correto
Procure pelo túnel que está ativo nos pods. Provavelmente é:
- Nome: **darwin** ou **darwin-core**
- ID: `641d26a6-c464-4180-85e9-2f713b3a5535`

### 4. Adicione Public Hostname
Clique no túnel e vá para a aba **"Public Hostname"**

Clique em **"Add a public hostname"**

### 5. Configure o Hostname

```
┌─────────────────────────────────────────────────┐
│ Subdomain: docs                                 │
│ Domain: agourakis.med.br                        │
│ Path: (deixe vazio)                             │
│                                                 │
│ Service Configuration:                          │
│   Type: HTTP                                    │
│   URL: 192.168.3.207:8080                       │
│                                                 │
│ Additional settings:                            │
│   ☑ No TLS Verify                               │
│   Connect Timeout: 60s                          │
└─────────────────────────────────────────────────┘
```

### 6. Salve e Aguarde

- Clique em **"Save hostname"**
- Os pods vão detectar a mudança automaticamente em ~30 segundos
- Não precisa reiniciar nada!

## ✅ Verificação

Após adicionar, aguarde 30-60 segundos e teste:

```bash
curl -I https://docs.agourakis.med.br
```

Deve retornar **HTTP/2 200 OK** (não mais 404).

## 📊 Status Atual

- ✅ DNS configurado (CNAME docs → e22d8b77-730f-48c3-9c61-f3c4b1fc7327.cfargotunnel.com)
- ✅ Servidor HTTP local rodando (192.168.3.207:8080)
- ✅ Pods do Kubernetes rodando (3 replicas)
- ❌ **Hostname faltando no Dashboard** ← VOCÊ ESTÁ AQUI
- ⏳ Acesso público pendente

## 🚀 URLs Finais

Após configurar:
- 📄 **Documentação HTML**: https://docs.agourakis.med.br
- 📕 **PDF Completo**: https://docs.agourakis.med.br/pdfs/KEC_PIPELINE_COMPLETO.pdf
- 📋 **Quick Reference**: https://docs.agourakis.med.br/markdown/KEC_PIPELINE_QUICK_REFERENCE.md

---

**Timestamp**: 2025-10-25 17:20:00 UTC
**Status**: Aguardando configuração manual no dashboard

