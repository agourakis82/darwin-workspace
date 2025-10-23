# 🌐 Guia Cloudflare API para DARWIN

## ✅ Sim! Cloudflare tem API Completa

A API do Cloudflare permite gerenciar DNS, túneis, firewall, analytics e muito mais!

---

## 🔑 1. Obter Credenciais da API

### Passo 1: Criar API Token
1. Acesse: https://dash.cloudflare.com/profile/api-tokens
2. Clique em **"Create Token"**
3. Use o template **"Edit zone DNS"** ou crie um custom com:
   - Permissions:
     - `Zone > DNS > Edit`
     - `Zone > Zone > Read`
   - Zone Resources:
     - `Include > Specific zone > agourakis.med.br`
4. Copie o token gerado (aparece apenas uma vez!)

### Passo 2: Obter Zone ID
1. Acesse: https://dash.cloudflare.com
2. Selecione o domínio: **agourakis.med.br**
3. Na sidebar direita, role até "API" e copie o **Zone ID**

---

## 📦 2. Configurar Credenciais

```bash
# Criar arquivo de configuração
cat > ~/.cloudflare/config << 'EOF'
# Cloudflare API Configuration
CLOUDFLARE_API_TOKEN="seu_token_aqui"
CLOUDFLARE_ZONE_ID="seu_zone_id_aqui"
CLOUDFLARE_EMAIL="seu_email@exemplo.com"
EOF

# Proteger o arquivo
chmod 600 ~/.cloudflare/config

# Carregar as variáveis
source ~/.cloudflare/config
```

---

## 🚀 3. Exemplos de Uso da API

### 3.1 Listar Registros DNS
```bash
curl -X GET "https://api.cloudflare.com/client/v4/zones/${CLOUDFLARE_ZONE_ID}/dns_records" \
  -H "Authorization: Bearer ${CLOUDFLARE_API_TOKEN}" \
  -H "Content-Type: application/json" | python3 -m json.tool
```

### 3.2 Criar Registro DNS (CNAME)
```bash
# Criar CNAME para app.agourakis.med.br
curl -X POST "https://api.cloudflare.com/client/v4/zones/${CLOUDFLARE_ZONE_ID}/dns_records" \
  -H "Authorization: Bearer ${CLOUDFLARE_API_TOKEN}" \
  -H "Content-Type: application/json" \
  --data '{
    "type": "CNAME",
    "name": "app",
    "content": "e22d8b77-730f-48c3-9c61-f3c4b1fc7327.cfargotunnel.com",
    "ttl": 1,
    "proxied": true
  }' | python3 -m json.tool
```

### 3.3 Atualizar Registro DNS
```bash
# Primeiro, obter o ID do registro
RECORD_ID=$(curl -s -X GET "https://api.cloudflare.com/client/v4/zones/${CLOUDFLARE_ZONE_ID}/dns_records?name=app.agourakis.med.br" \
  -H "Authorization: Bearer ${CLOUDFLARE_API_TOKEN}" | jq -r '.result[0].id')

# Atualizar o registro
curl -X PUT "https://api.cloudflare.com/client/v4/zones/${CLOUDFLARE_ZONE_ID}/dns_records/${RECORD_ID}" \
  -H "Authorization: Bearer ${CLOUDFLARE_API_TOKEN}" \
  -H "Content-Type: application/json" \
  --data '{
    "type": "CNAME",
    "name": "app",
    "content": "e22d8b77-730f-48c3-9c61-f3c4b1fc7327.cfargotunnel.com",
    "ttl": 1,
    "proxied": true
  }' | python3 -m json.tool
```

### 3.4 Deletar Registro DNS
```bash
curl -X DELETE "https://api.cloudflare.com/client/v4/zones/${CLOUDFLARE_ZONE_ID}/dns_records/${RECORD_ID}" \
  -H "Authorization: Bearer ${CLOUDFLARE_API_TOKEN}" \
  -H "Content-Type: application/json" | python3 -m json.tool
```

### 3.5 Buscar Registro Específico
```bash
# Buscar registro por nome
curl -s -X GET "https://api.cloudflare.com/client/v4/zones/${CLOUDFLARE_ZONE_ID}/dns_records?name=app.agourakis.med.br" \
  -H "Authorization: Bearer ${CLOUDFLARE_API_TOKEN}" | python3 -m json.tool
```

---

## 🛠️ 4. Script de Automação Completo

```bash
#!/bin/bash
# Script para gerenciar DNS do DARWIN via Cloudflare API

# Carregar configuração
source ~/.cloudflare/config

# Função: Criar/Atualizar CNAME
setup_darwin_dns() {
    local subdomain=$1
    local tunnel_hostname="e22d8b77-730f-48c3-9c61-f3c4b1fc7327.cfargotunnel.com"

    echo "🔍 Verificando se ${subdomain}.agourakis.med.br já existe..."

    RECORD=$(curl -s -X GET \
        "https://api.cloudflare.com/client/v4/zones/${CLOUDFLARE_ZONE_ID}/dns_records?name=${subdomain}.agourakis.med.br" \
        -H "Authorization: Bearer ${CLOUDFLARE_API_TOKEN}")

    RECORD_ID=$(echo $RECORD | jq -r '.result[0].id // empty')

    if [ -z "$RECORD_ID" ]; then
        echo "➕ Criando novo registro CNAME para ${subdomain}..."
        curl -X POST \
            "https://api.cloudflare.com/client/v4/zones/${CLOUDFLARE_ZONE_ID}/dns_records" \
            -H "Authorization: Bearer ${CLOUDFLARE_API_TOKEN}" \
            -H "Content-Type: application/json" \
            --data "{
                \"type\": \"CNAME\",
                \"name\": \"${subdomain}\",
                \"content\": \"${tunnel_hostname}\",
                \"ttl\": 1,
                \"proxied\": true
            }"
    else
        echo "🔄 Atualizando registro existente para ${subdomain}..."
        curl -X PUT \
            "https://api.cloudflare.com/client/v4/zones/${CLOUDFLARE_ZONE_ID}/dns_records/${RECORD_ID}" \
            -H "Authorization: Bearer ${CLOUDFLARE_API_TOKEN}" \
            -H "Content-Type: application/json" \
            --data "{
                \"type\": \"CNAME\",
                \"name\": \"${subdomain}\",
                \"content\": \"${tunnel_hostname}\",
                \"ttl\": 1,
                \"proxied\": true
            }"
    fi
}

# Configurar todos os subdomínios do DARWIN
echo "🚀 Configurando DNS para DARWIN..."
setup_darwin_dns "app"
setup_darwin_dns "api"
setup_darwin_dns "ollama"
setup_darwin_dns "chroma"
setup_darwin_dns "gpt"

echo "✅ Configuração DNS concluída!"
```

---

## 📊 5. Gerenciar Cloudflare Tunnels via API

### 5.1 Listar Túneis
```bash
# Requer Account ID (encontre em: dash.cloudflare.com -> Overview)
ACCOUNT_ID="seu_account_id"

curl -X GET \
  "https://api.cloudflare.com/client/v4/accounts/${ACCOUNT_ID}/cfd_tunnel" \
  -H "Authorization: Bearer ${CLOUDFLARE_API_TOKEN}" | python3 -m json.tool
```

### 5.2 Obter Detalhes de um Túnel
```bash
TUNNEL_ID="e22d8b77-730f-48c3-9c61-f3c4b1fc7327"

curl -X GET \
  "https://api.cloudflare.com/client/v4/accounts/${ACCOUNT_ID}/cfd_tunnel/${TUNNEL_ID}" \
  -H "Authorization: Bearer ${CLOUDFLARE_API_TOKEN}" | python3 -m json.tool
```

### 5.3 Listar Configurações do Túnel
```bash
curl -X GET \
  "https://api.cloudflare.com/client/v4/accounts/${ACCOUNT_ID}/cfd_tunnel/${TUNNEL_ID}/configurations" \
  -H "Authorization: Bearer ${CLOUDFLARE_API_TOKEN}" | python3 -m json.tool
```

---

## 🔥 6. Analytics e Monitoramento

### 6.1 Ver Tráfego HTTP
```bash
# Últimas 24 horas
curl -X GET \
  "https://api.cloudflare.com/client/v4/zones/${CLOUDFLARE_ZONE_ID}/analytics/dashboard?since=-1440&until=0" \
  -H "Authorization: Bearer ${CLOUDFLARE_API_TOKEN}" | python3 -m json.tool
```

### 6.2 Ver Logs em Tempo Real (Logpush)
```bash
# Requer Cloudflare Enterprise plan
curl -X GET \
  "https://api.cloudflare.com/client/v4/zones/${CLOUDFLARE_ZONE_ID}/logpush/jobs" \
  -H "Authorization: Bearer ${CLOUDFLARE_API_TOKEN}" | python3 -m json.tool
```

---

## 🐍 7. SDK Python (Opcional)

### Instalar SDK
```bash
pip install cloudflare
```

### Exemplo de Uso
```python
import CloudFlare

# Inicializar cliente
cf = CloudFlare.CloudFlare(token='seu_token_aqui')

# Listar zonas
zones = cf.zones.get()
for zone in zones:
    print(f"Zone: {zone['name']} - ID: {zone['id']}")

# Listar DNS records
zone_id = 'seu_zone_id'
dns_records = cf.zones.dns_records.get(zone_id)
for record in dns_records:
    print(f"{record['name']} -> {record['content']}")

# Criar registro DNS
new_record = {
    'name': 'app',
    'type': 'CNAME',
    'content': 'e22d8b77-730f-48c3-9c61-f3c4b1fc7327.cfargotunnel.com',
    'proxied': True
}
result = cf.zones.dns_records.post(zone_id, data=new_record)
print(f"Created: {result['name']}")
```

---

## 📚 8. Recursos Úteis

### Documentação Oficial
- **API Docs**: https://developers.cloudflare.com/api/
- **Tunnel Docs**: https://developers.cloudflare.com/cloudflare-one/connections/connect-apps/
- **DNS Docs**: https://developers.cloudflare.com/dns/manage-dns-records/

### Ferramentas
- **API Explorer**: https://developers.cloudflare.com/api/operations
- **Postman Collection**: Disponível na documentação
- **CLI Tool**: `cloudflared` (já instalado)

---

## ✅ 9. Verificar se DNS Está Funcionando

```bash
# Testar DNS
nslookup app.agourakis.med.br 8.8.8.8

# Testar HTTPS
curl -I https://app.agourakis.med.br/darwin

# Ver propagação global
dig app.agourakis.med.br @8.8.8.8
dig app.agourakis.med.br @1.1.1.1
```

---

## 🎯 Próximos Passos

1. **Criar API Token** no Cloudflare Dashboard
2. **Salvar credenciais** em `~/.cloudflare/config`
3. **Testar API** com os exemplos acima
4. **Automatizar gerenciamento** de DNS para DARWIN
5. **Monitorar tráfego** via Analytics API

**A API do Cloudflare é extremamente poderosa e permite automatizar tudo!** 🚀
