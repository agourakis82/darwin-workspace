# Cloudflare Access - Configuração de Segurança

**Data**: 14 de Outubro de 2025  
**Versão**: 1.0  
**Status**: Guia de Implementação

---

## 🔒 Overview

Cloudflare Access adiciona camada de autenticação/autorização **antes** do tráfego chegar ao DARWIN Core, protegendo rotas administrativas e sensíveis.

### Benefícios

- ✅ Zero Trust security model
- ✅ IP allowlist / blocklist
- ✅ Multi-factor authentication (MFA)
- ✅ Audit logs completos
- ✅ Sem configuração de VPN

---

## 📋 Pré-Requisitos

1. **Cloudflare Account** (Free tier funciona)
2. **Domínio**: `mcp-public.agourakis.med.br`
3. **Cloudflare Tunnel** já configurado
4. **DARWIN Core** rodando e acessível

---

## 🛠️ Configuração Passo a Passo

### 1. Habilitar Cloudflare Access

```bash
# No dashboard Cloudflare
1. Acesse: https://dash.cloudflare.com
2. Selecione domínio: agourakis.med.br
3. Menu lateral: Zero Trust
4. Access → Applications → Add an application
```

### 2. Criar Application

**Self-hosted Application**:

```yaml
Application Name: DARWIN Admin Routes
Session Duration: 24 hours
Application Domain: mcp-public.agourakis.med.br
```

### 3. Definir Rotas Protegidas

**Paths a Proteger**:

```
/api/v1/admin/*
/api/v1/models/register
/api/v1/models/unregister
/api/v1/corpus/delete
/api/v1/memory/admin/*
/grafana/*
/prometheus/*
```

**Paths Públicos** (sem autenticação):

```
/api/v1/mcp/darwinSaveMemory
/api/v1/mcp/darwinSearchMemory
/darwinQueryAI
/health
/api/v1/health
```

### 4. Configurar Access Policy

**Policy 1: Admin Access (IP Allowlist)**

```yaml
Policy Name: Admin IP Allowlist
Action: Allow
Include:
  - IP ranges: [YOUR_OFFICE_IP/32, YOUR_HOME_IP/32]
  - Emails: [admin@agourakis.med.br]
Require:
  - One-time PIN (via email)
Session duration: 8 hours
```

**Policy 2: MFA Required**

```yaml
Policy Name: MFA for Sensitive Routes
Action: Allow
Include:
  - Emails: [admin@agourakis.med.br, ops@agourakis.med.br]
Require:
  - One-time PIN
  - Country: Brazil
Session duration: 4 hours
```

**Policy 3: Block Suspicious IPs**

```yaml
Policy Name: Block Known Threats
Action: Block
Include:
  - IP ranges: [Cloudflare Threat Intelligence]
  - Countries: [Known abuse sources]
```

---

## 🔧 Configuração via Terraform (IaC)

```hcl
# cloudflare_access.tf

resource "cloudflare_access_application" "darwin_admin" {
  zone_id          = var.cloudflare_zone_id
  name             = "DARWIN Admin Routes"
  domain           = "mcp-public.agourakis.med.br"
  type             = "self_hosted"
  session_duration = "24h"
  
  cors_headers {
    allowed_origins = ["https://mcp-public.agourakis.med.br"]
    allow_all_methods = false
    allowed_methods = ["GET", "POST", "PUT", "DELETE"]
    allow_all_headers = false
    allowed_headers = ["Authorization", "Content-Type"]
  }
}

resource "cloudflare_access_policy" "admin_ip_allowlist" {
  application_id = cloudflare_access_application.darwin_admin.id
  zone_id        = var.cloudflare_zone_id
  name           = "Admin IP Allowlist"
  precedence     = "1"
  decision       = "allow"

  include {
    ip = [
      var.office_ip,
      var.home_ip
    ]
  }
  
  require {
    email = [var.admin_email]
  }
}

resource "cloudflare_access_policy" "block_threats" {
  application_id = cloudflare_access_application.darwin_admin.id
  zone_id        = var.cloudflare_zone_id
  name           = "Block Threats"
  precedence     = "2"
  decision       = "deny"

  include {
    everyone = true
  }
  
  exclude {
    ip = [
      var.office_ip,
      var.home_ip
    ]
  }
}
```

---

## 📊 Audit Logs

### Habilitar Logs

```bash
# Cloudflare Dashboard
Zero Trust → Logs → Access
```

**Eventos Registrados**:
- Login attempts (success/fail)
- IP addresses
- User agents
- Access granted/denied
- Session durations

### Exportar para SIEM

```bash
# Via API
curl -X GET "https://api.cloudflare.com/client/v4/accounts/{account_id}/access/logs/access_requests" \
  -H "Authorization: Bearer {api_token}" \
  -H "Content-Type: application/json"
```

### Integração com Splunk/ELK

```python
# cloudflare_log_forwarder.py
import requests
import json

def fetch_access_logs():
    url = f"https://api.cloudflare.com/client/v4/accounts/{ACCOUNT_ID}/access/logs/access_requests"
    headers = {"Authorization": f"Bearer {API_TOKEN}"}
    response = requests.get(url, headers=headers)
    return response.json()

def forward_to_splunk(logs):
    splunk_url = "https://splunk.company.com:8088/services/collector"
    headers = {"Authorization": f"Splunk {SPLUNK_TOKEN}"}
    for log in logs:
        requests.post(splunk_url, headers=headers, json={"event": log})

if __name__ == "__main__":
    logs = fetch_access_logs()
    forward_to_splunk(logs["result"])
```

---

## 🚨 Alertas Automáticos

### Configurar Slack Notifications

```yaml
# Cloudflare Dashboard
Zero Trust → Settings → Notifications

Alert on:
  - Failed login attempts (> 5 in 1 minute)
  - Access from new IP
  - Access from blacklisted country
  - MFA bypass attempts

Send to:
  - Slack: #darwin-security
  - Email: ops@agourakis.med.br
```

---

## 🧪 Testar Configuração

### 1. Teste Público (Sem Auth)

```bash
# Deve funcionar
curl https://mcp-public.agourakis.med.br/health

# Response:
{"status":"healthy","service":"DARWIN Core 2.0"}
```

### 2. Teste Admin (Com Auth)

```bash
# Deve redirecionar para Cloudflare Access
curl -I https://mcp-public.agourakis.med.br/api/v1/admin/status

# Response:
HTTP/2 302
location: https://agourakis.cloudflareaccess.com/...
```

### 3. Bypass com Token

```bash
# Após login, usar CF-Access-JWT-Assertion header
curl -H "CF-Access-JWT-Assertion: {jwt_token}" \
     https://mcp-public.agourakis.med.br/api/v1/admin/status
```

---

## 🔐 Best Practices

### 1. Least Privilege

```
Públicos:
  - /health
  - /darwinSaveMemory
  - /darwinSearchMemory

Admin Only:
  - /api/v1/admin/*
  - /api/v1/models/register
  - /grafana/*
```

### 2. Session Management

- **MCP/Custom GPT**: Sem auth (rate limiting via Cloudflare)
- **Admin routes**: MFA obrigatório
- **Monitoring**: IP allowlist estrito

### 3. Rotate Credentials

```bash
# Rotacionar Cloudflare API tokens a cada 90 dias
1. Criar novo token
2. Atualizar em Terraform
3. Apply mudanças
4. Revogar token antigo
```

### 4. Monitor Anomalies

```
Alertar se:
  - > 100 failed logins/hour
  - Access de país não esperado
  - User agent suspeito
  - Spike em /admin/* requests
```

---

## 📚 Referências

- [Cloudflare Access Docs](https://developers.cloudflare.com/cloudflare-one/applications/)
- [Zero Trust Architecture](https://www.cloudflare.com/learning/security/glossary/what-is-zero-trust/)
- [Access Policies Guide](https://developers.cloudflare.com/cloudflare-one/policies/access/)

---

## ✅ Checklist de Implementação

- [ ] Criar Cloudflare Access Application
- [ ] Definir rotas protegidas vs públicas
- [ ] Configurar IP allowlist
- [ ] Habilitar MFA para admin
- [ ] Configurar audit logs
- [ ] Integrar com Slack (alerts)
- [ ] Testar acesso público
- [ ] Testar acesso admin
- [ ] Documentar IPs autorizados
- [ ] Rotação de credenciais (schedule)

---

**DARWIN 2.0 com Zero Trust Security via Cloudflare Access!** 🔒✨

**Tempo de implementação**: ~15-20 minutos  
**Custo**: $0 (Free tier) ou $7/month (Teams tier para mais features)

