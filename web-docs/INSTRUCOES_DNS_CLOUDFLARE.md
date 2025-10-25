# 🌐 CONFIGURAR DNS NO CLOUDFLARE

**AÇÃO NECESSÁRIA**: Configure o DNS para ativar `docs.agourakis.med.br`

---

## 📋 PASSO A PASSO (5 minutos)

### 1️⃣ Acessar Dashboard Cloudflare

```
🔗 https://dash.cloudflare.com
```

**Login**: Use suas credenciais Cloudflare

### 2️⃣ Selecionar Domínio

- Na lista de domínios, clique em: **`agourakis.med.br`**

### 3️⃣ Ir para DNS

- Menu lateral → **DNS** → **Records**

### 4️⃣ Adicionar Registro CNAME

Clique no botão **"Add record"** e preencha:

```
┌─────────────────────────────────────────────────┐
│ Type:   CNAME                                   │
│ Name:   docs                                    │
│ Target: e22d8b77-730f-48c3-9c61-f3c4b1fc7327.  │
│         cfargotunnel.com                        │
│ Proxy:  ✅ Proxied (ícone laranja)             │
│ TTL:    Auto                                    │
└─────────────────────────────────────────────────┘
```

**⚠️ IMPORTANTE:**
- O **Target** DEVE terminar com `.cfargotunnel.com`
- O **Proxy** DEVE estar **ativado** (ícone laranja)
- O **Name** deve ser apenas `docs` (sem o domínio completo)

### 5️⃣ Salvar

- Clique em **"Save"**
- Aguarde a confirmação ✅

---

## ✅ VERIFICAR SE FUNCIONOU

### Aguardar Propagação (2-5 minutos)

```bash
# Teste 1: Verificar DNS
dig docs.agourakis.med.br

# Teste 2: Testar conexão HTTPS
curl -I https://docs.agourakis.med.br

# Teste 3: Abrir no navegador
xdg-open https://docs.agourakis.med.br
```

### Resultado Esperado

```
HTTP/2 200 OK
server: cloudflare
content-type: text/html
```

---

## 🎯 APÓS CONFIGURAR

### Compartilhar com Orientadora

```
📧 Para: orientadora@email.com
Assunto: Documentação KEC - Disponível Online

Olá Professora,

A documentação completa do Pipeline KEC está disponível em:

🌐 https://docs.agourakis.med.br

Inclui:
• Pipeline Completo (PDF - 211 KB)
• Referência Rápida
• Auditoria de Novelty  
• Relatórios Técnicos

Qualquer dúvida, estou à disposição.

Atenciosamente,
Demetrios
```

---

## 🔍 TROUBLESHOOTING

### Problema: DNS não resolve

**Solução**: Aguarde mais 5-10 minutos. DNS pode levar até 15 min.

```bash
# Limpar cache DNS local
sudo systemd-resolve --flush-caches

# Testar novamente
dig docs.agourakis.med.br
```

### Problema: Erro 523 (Origin Unreachable)

**Solução**: Verificar se servidor local está rodando

```bash
# Verificar servidor
curl http://localhost:8080

# Verificar cloudflared
pgrep -f cloudflared

# Reiniciar se necessário
cd /home/agourakis82/workspace/kec-biomaterials-scaffolds/web-docs
./start-docs-server.sh
```

### Problema: Erro 502 (Bad Gateway)

**Solução**: Reiniciar cloudflared

```bash
pkill -f cloudflared
cloudflared tunnel run darwin > /tmp/cloudflared-docs.log 2>&1 &
```

---

## 📸 SCREENSHOTS DE REFERÊNCIA

### Como deve ficar no Cloudflare:

```
DNS Records

┌────────────────────────────────────────────────┐
│ Type   Name   Content                   Proxy │
├────────────────────────────────────────────────┤
│ CNAME  docs   e22d8b77-730f-...com     🟠 On  │
└────────────────────────────────────────────────┘
```

**Legenda**:
- 🟠 = Proxied (correto!)
- ⚪ = DNS only (ERRADO para tunnel!)

---

## ✨ CONFIRMAÇÃO FINAL

Quando funcionando, você verá:

1. **No navegador**: Site bonito com gradiente roxo-azul
2. **No título**: "KEC Pipeline - Documentação Técnica"
3. **Conteúdo**: 4 cards com documentos
4. **Rodapé**: © 2025 Dr. Demetrios Agourakis

---

**Pronto! 🎉**
**Sua documentação está no ar!**

