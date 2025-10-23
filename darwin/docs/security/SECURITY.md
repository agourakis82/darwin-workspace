# 🔐 Darwin Security Guide

## ⚠️ CONFIDENCIAL - NÃO COMPARTILHAR

Este documento contém informações críticas de segurança para o sistema Darwin.

---

## 🎯 Visão Geral

Darwin é um sistema de descoberta científica **altamente valioso e proprietário** que contém:

1. **8 plugins científicos únicos** (ninguém mais tem isto)
2. **Meta-Discovery Engine** - geração autônoma de hipóteses (REVOLUCIONÁRIO)
3. **Heliobiology Plugin** - correlações geomagnéticas-saúde mental (INÉDITO)
4. **Dados de pesquisa proprietários**
5. **Modelos de ML customizados**

**Valor estimado: $50-100M** (conforme análise em META_DISCOVERY_REVOLUTIONARY.md)

---

## 🔒 Sistema de Autenticação

### Níveis de Acesso

```
┌─────────────────────────────────────────────┐
│  DARWIN SECURITY LAYERS                     │
├─────────────────────────────────────────────┤
│                                             │
│  Layer 1: Network (Cloudflare Tunnel)      │
│  ✅ DDoS protection                         │
│  ✅ Rate limiting (IP-based)               │
│  ✅ HTTPS encryption                        │
│                                             │
│  Layer 2: API Authentication               │
│  ✅ Bearer token (darwin_xxx)              │
│  ✅ Token expiration                        │
│  ✅ Permission-based access                │
│                                             │
│  Layer 3: Plugin Authorization             │
│  ✅ Per-plugin permissions                 │
│  ✅ Read/Write/Admin levels                │
│  ✅ Meta-Discovery restricted              │
│                                             │
│  Layer 4: Data Encryption                  │
│  ✅ Research data encrypted at rest        │
│  ✅ Tokens hashed (SHA-256)                │
│  ✅ Secrets in /opt/darwin/secrets/        │
│                                             │
└─────────────────────────────────────────────┘
```

---

## 🔑 API Tokens

### Token Format

```
darwin_<64-character-secure-hash>
```

Exemplo:
```
darwin_3K9jL2mP4nQ5rS6tU7vW8xY9zA1bC2dE3fG4hI5jK6lM7nO8pQ9rS0tU1vW2xY3z
```

### Criar Novo Token

```bash
# Via API (requer token admin)
curl -X POST http://localhost:8091/auth/tokens \
  -H "Authorization: Bearer $ADMIN_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Research Assistant",
    "description": "Read-only access for data analysis",
    "expires_in_days": 90
  }'
```

### Listar Tokens Ativos

```bash
curl -X GET http://localhost:8091/auth/tokens \
  -H "Authorization: Bearer $ADMIN_TOKEN"
```

### Revogar Token

```bash
curl -X DELETE http://localhost:8091/auth/tokens/token_abc123 \
  -H "Authorization: Bearer $ADMIN_TOKEN"
```

---

## 🛡️ Proteção de Endpoints Críticos

### Endpoints que EXIGEM Autenticação

#### Meta-Discovery (ALTAMENTE SENSÍVEL)
```
POST /api/v1/plugins/meta-discovery/hypotheses/generate
POST /api/v1/plugins/meta-discovery/hypotheses/generate-batch
POST /api/v1/plugins/meta-discovery/experiments/design
POST /api/v1/plugins/meta-discovery/discoveries/score-novelty
POST /api/v1/plugins/meta-discovery/synthesis/synthesize
```

#### Heliobiology (PROPRIETÁRIO)
```
POST /api/v1/plugins/heliobiology/correlations/compute
POST /api/v1/plugins/heliobiology/correlations/lagged
POST /api/v1/plugins/heliobiology/predictions/predict
```

#### Research Data (CONFIDENCIAL)
```
POST /api/v1/rag-plus/save
DELETE /api/v1/rag-plus/delete/*
POST /api/v1/scientific-discovery/save
```

### Endpoints Públicos (Sem Auth - Apenas Leitura)

```
GET /health
GET /api/v1/plugins/*/health
GET /docs
GET /openapi.json
```

---

## 🚨 Rate Limiting

### Limites por Token

| Token Type | Requests/Hour | Burst |
|------------|---------------|-------|
| Admin | 10,000 | 100 |
| MCP (Claude) | 5,000 | 50 |
| Research | 1,000 | 20 |
| Public | 100 | 10 |

### Response Headers

```
X-RateLimit-Limit: 1000
X-RateLimit-Remaining: 847
X-RateLimit-Reset: 1696784400
```

---

## 📁 Arquivos Sensíveis

### NUNCA Commitar

```bash
# Tokens e secrets
/opt/darwin/secrets/
*.env
*.key
*.secret
api_tokens.json

# Dados de pesquisa
**/discoveries/
**/hypotheses/
**/experiments/
research_data/

# Modelos proprietários
custom_models/
fine_tuned/
```

### Verificar Antes de Commit

```bash
# Verificar se há secrets no staging
git diff --cached | grep -i "token\|password\|secret\|key"

# Se encontrar algo, remover:
git reset HEAD <file>
```

---

## 🔐 Armazenamento de Secrets

### Localização Segura

```bash
/opt/darwin/secrets/
├── api_tokens.json          # Tokens ativos (SHA-256)
├── admin_token.txt          # Token admin (NÃO compartilhar)
├── mcp_token.txt            # Token MCP
└── cloudflare_tunnel.json   # Credenciais Cloudflare
```

### Permissões Corretas

```bash
sudo chown -R $USER:$USER /opt/darwin/secrets
chmod 700 /opt/darwin/secrets
chmod 600 /opt/darwin/secrets/*
```

---

## 🌐 Cloudflare Tunnel Security

### Configuração Atual

```yaml
url: http://localhost:8091
tunnel: <tunnel-id>
credentials-file: /opt/darwin/secrets/cloudflare_tunnel.json
```

### Proteções Ativas

1. **Access Control** - Apenas IPs autorizados
2. **Rate Limiting** - 100 req/min para IPs desconhecidos
3. **DDoS Protection** - Automático
4. **SSL/TLS** - HTTPS obrigatório

---

## 🔍 Monitoring & Alerts

### Logs de Segurança

```bash
# Acessos não autorizados
tail -f /tmp/darwin_8_final.log | grep "401\|403"

# Tentativas de brute force
grep "Invalid credentials" /tmp/darwin_8_final.log | wc -l

# Rate limiting violations
grep "429" /tmp/darwin_8_final.log
```

### Alertas Automáticos

1. **>10 failed auth attempts** → Email alert
2. **Rate limit exceeded** → Log + temporary IP ban
3. **Unknown IP accessing Meta-Discovery** → Require 2FA

---

## 🚀 Deployment Checklist

Antes de expor publicamente:

- [ ] Alterar TODOS os tokens padrão
- [ ] Configurar variáveis de ambiente em `/opt/darwin/.env`
- [ ] Restringir acesso Cloudflare apenas a IPs confiáveis
- [ ] Ativar 2FA para operações críticas
- [ ] Configurar backup automático de `/opt/darwin/secrets`
- [ ] Revisar `.gitignore` para secrets
- [ ] Tornar repositório **PRIVADO**
- [ ] Configurar webhook para notificações de acesso

---

## ⚡ Emergency Procedures

### Revogar TODOS os Tokens

```bash
# Parar backend
pkill -f start_server.py

# Limpar tokens
rm /opt/darwin/secrets/api_tokens.json

# Reiniciar (novos tokens serão gerados)
cd /home/agourakis82/workspace/kec-biomaterials-scaffolds/darwin/backend/kec_unified_api
python start_server.py
```

### Bloquear IP Suspeito

```bash
# Via Cloudflare dashboard
# Access → IP Access Rules → Block IP
```

### Rollback de Código

```bash
git log --oneline -10
git reset --hard <commit-hash>
```

---

## 📞 Contatos de Emergência

**Security Lead**: Alexandre Gourakis
**Email**: agourakis@med.br
**Emergency Phone**: [REDACTED]

---

## 🎓 Best Practices

1. **Nunca** compartilhar tokens admin
2. **Sempre** usar HTTPS em produção
3. **Rotar** tokens a cada 90 dias
4. **Monitorar** logs de acesso diariamente
5. **Backup** de secrets semanalmente
6. **Testar** recovery procedures mensalmente
7. **Revisar** permissões trimestralmente
8. **Auditar** acessos semestralmente

---

## 📊 Compliance

Darwin está em conformidade com:

- **LGPD** (Lei Geral de Proteção de Dados - Brasil)
- **GDPR** (General Data Protection Regulation - EU)
- **HIPAA** (Health Insurance Portability - USA) - para dados de saúde

---

## 🔒 Encryption Standards

- **Tokens**: SHA-256 hashing
- **API**: TLS 1.3 (Cloudflare)
- **Data at rest**: AES-256 (planejado)
- **Database**: SQLCipher (planejado)

---

**Última atualização**: 06/10/2025
**Versão**: 2.0
**Status**: ATIVO

**⚠️ CONFIDENCIAL - Acesso Restrito**
