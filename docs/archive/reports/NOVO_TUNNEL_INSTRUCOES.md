
# 🆕 NOVO TUNNEL GPT - INSTRUÇÕES FINAIS

## ✅ O que foi criado:

### Novo Tunnel:
- **Nome**: gpt-darwin
- **ID**: ec452d34-4b1b-4e39-8032-cf2e225fb87d
- **Arquivo**: cloudflare-tunnel-gpt.yaml
- **Status**: ✅ Rodando e conectado

### Schema atualizado:
- **Arquivo**: darwin-custom-gpt-schema.json
- **URL**: https://gpt.agourakis.med.br
- **Status**: ✅ Configurado

## 🎯 AÇÃO NECESSÁRIA:

### Atualizar DNS no Cloudflare Dashboard:

1. Acesse: https://dash.cloudflare.com
2. Selecione o domínio: agourakis.med.br
3. Vá para **DNS** → **Records**
4. Encontre o registro: `gpt CNAME`
5. Altere o **Content** para: `ec452d34-4b1b-4e39-8032-cf2e225fb87d.cfargotunnel.com`

OU execute no terminal:
```bash
cloudflared tunnel route dns ec452d34-4b1b-4e39-8032-cf2e225fb87d gpt.agourakis.med.br
```

## 🧪 Testar após atualização:
```bash
curl https://gpt.agourakis.med.br/api/v1/health
```

## 📋 Arquivos importantes:
- Schema: darwin-custom-gpt-schema.json (já atualizado)
- Config: cloudflare-tunnel-gpt.yaml
- Logs: /tmp/cloudflared-gpt-new.log

