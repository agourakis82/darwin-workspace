# 🔒 DARWIN 2.0 - Configuração de Segurança

## 🛡️ Camadas de Segurança Implementadas

### 1. **Autenticação e Autorização**
- ✅ **Login obrigatório** para acessar interface web
- ✅ **Sessões seguras** com tokens únicos
- ✅ **Timeout automático** (1 hora por padrão)
- ✅ **Logout seguro** com invalidação de tokens

### 2. **Rate Limiting**
- ✅ **100 requests/hora** por IP
- ✅ **Proteção contra DDoS** básica
- ✅ **Log de tentativas** excessivas

### 3. **Headers de Segurança**
- ✅ **X-Content-Type-Options**: `nosniff`
- ✅ **X-Frame-Options**: `DENY`
- ✅ **X-XSS-Protection**: `1; mode=block`
- ✅ **Content-Security-Policy**: Restrito a `self`

### 4. **Cookies Seguros**
- ✅ **HttpOnly**: Não acessível via JavaScript
- ✅ **Secure**: Apenas HTTPS
- ✅ **SameSite**: Proteção CSRF

### 5. **Validação de Dados**
- ✅ **Sanitização** de inputs
- ✅ **Validação** de sessões
- ✅ **Timeout** de conexões

---

## 🔧 Configuração de Produção

### Variáveis de Ambiente

```bash
# Credenciais (OBRIGATÓRIO: alterar em produção!)
export DARWIN_ADMIN_USER="seu_usuario"
export DARWIN_ADMIN_PASS="senha_aleatoria_forte"

# Segurança
export DARWIN_SECRET_KEY="chave_secreta_64_bytes"
export DARWIN_SESSION_TIMEOUT="3600"  # 1 hora

# Servidor
export DARWIN_WEB_PORT="8092"
```

### Gerar Credenciais Seguras

```bash
# Gerar senha forte
openssl rand -base64 32

# Gerar chave secreta
openssl rand -base64 64

# Exemplo de configuração
export DARWIN_ADMIN_USER="admin"
export DARWIN_ADMIN_PASS="$(openssl rand -base64 32)"
export DARWIN_SECRET_KEY="$(openssl rand -base64 64)"
```

---

## 🌐 Cloudflare Access (Opcional - Camada Extra)

Para máxima segurança, configure Cloudflare Access no dashboard:

### 1. **Configurar Access Policy**
```yaml
# No dashboard Cloudflare Zero Trust:
# Access > Applications > Add an application > Self-hosted

# URL: https://api.agourakis.med.br/*
# Access policy: Allow only specific email domains or groups
```

### 2. **Ativar no Tunnel**
```yaml
# cloudflare-tunnel-darwin.yaml
accessTunnelConfig: |
  domain: api.agourakis.med.br
  isPrivateNetwork: true
```

---

## 🚨 Monitoramento e Alertas

### Logs de Segurança
```bash
# Ver tentativas de login
tail -f /tmp/darwin-web.log | grep -i "login\|auth\|error"

# Ver rate limiting
tail -f /tmp/darwin-web.log | grep -i "rate limit"

# Ver sessões ativas
grep -i "session" /tmp/darwin-web.log
```

### Alertas Recomendados

1. **Tentativas de login falhadas** (5+ tentativas)
2. **Rate limiting** ativado
3. **Sessões suspeitas** (múltiplos IPs)
4. **Erros 429** (muitos requests)

---

## 🔄 Rotação de Credenciais

### Trocar Senha
```bash
# 1. Parar servidor
pkill -f secure-web-server

# 2. Definir nova senha
export DARWIN_ADMIN_PASS="nova_senha_forte"

# 3. Reiniciar
./start-darwin-production.sh
```

### Rotação de Chaves
```bash
# Gerar nova chave secreta (invalida todas as sessões)
export DARWIN_SECRET_KEY="$(openssl rand -base64 64)"
```

---

## ⚡ Configuração Rápida Segura

```bash
# 1. Configurar credenciais
export DARWIN_ADMIN_USER="admin"
export DARWIN_ADMIN_PASS="$(openssl rand -base64 32)"
export DARWIN_SECRET_KEY="$(openssl rand -base64 64)"

# 2. Iniciar com segurança
./start-darwin-production.sh

# 3. Verificar logs
tail -f /tmp/darwin-web.log
```

---

## 📋 Checklist de Segurança

- [ ] **Credenciais alteradas** (não usar default)
- [ ] **Senha forte** (32+ caracteres aleatórios)
- [ ] **Chave secreta única** (64+ bytes)
- [ ] **HTTPS ativo** (Cloudflare Tunnel)
- [ ] **Firewall configurado** (se aplicável)
- [ ] **Logs monitorados**
- [ ] **Backup de configurações**
- [ ] **Cloudflare Access** (opcional, mas recomendado)

---

## 🆘 Troubleshooting

### "Rate limit exceeded"
```bash
# Aguardar ou resetar rate limits
# Logs: /tmp/darwin-web.log
```

### "Authentication required"
```bash
# Verificar credenciais
echo $DARWIN_ADMIN_USER
echo $DARWIN_ADMIN_PASS
```

### Sessões expirando muito rápido
```bash
# Aumentar timeout
export DARWIN_SESSION_TIMEOUT="7200"  # 2 horas
```

---

**🔒 Lembre-se: Segurança é um processo contínuo, não um produto final!**
