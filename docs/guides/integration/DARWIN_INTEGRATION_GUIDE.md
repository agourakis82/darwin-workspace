# 🚀 DARWIN 2.0 - Guia Completo de Integração

## 📋 Resumo das 3 Opções Implementadas

✅ **Opção 1**: Custom GPT (ChatGPT) - Via API REST  
✅ **Opção 2**: Interface Web - HTML puro  
✅ **Opção 3**: Extensão de Navegador - Chrome/Firefox  
✅ **Bonus**: Claude Desktop - Via MCP  

---

## 🎯 Opção 1: Custom GPT no ChatGPT

### Pré-requisitos
- Conta ChatGPT Plus
- Domínio configurado: `api.agourakis.med.br`
- Cloudflare Tunnel ativo

### Setup Cloudflare Tunnel

1. **Criar Tunnel Permanente**:
   ```bash
   # No dashboard Cloudflare: https://one.dash.cloudflare.com
   # Zero Trust > Access > Tunnels > Create a tunnel
   # Nome: darwin-api
   # Copie o token
   ```

2. **Configurar Tunnel Localmente**:
   ```bash
   cd /home/agourakis82/workspace/kec-biomaterials-scaffolds
   
   # Editar cloudflare-tunnel-config.yaml com o tunnel ID
   # Adicionar credentials-file
   
   # Rodar tunnel
   cloudflared tunnel --config cloudflare-tunnel-config.yaml run
   ```

3. **Adicionar DNS no Cloudflare**:
   - Name: `darwin`
   - Type: `CNAME`
   - Target: `UUID.cfargotunnel.com` (do tunnel)
   - Proxy: ✅ ON (nuvem laranja)

### Criar Custom GPT

1. Acesse: https://chat.openai.com/gpts/editor
2. **Name**: DARWIN Memory Assistant
3. **Description**: "Saves and searches scientific information using semantic memory"
4. **Instructions**:
   ```
   You are connected to DARWIN 2.0 semantic memory system. 
   
   Use saveMemory to store:
   - Research findings
   - Scientific notes
   - Important facts
   - Literature references
   
   Use searchMemory to recall:
   - Previously saved information
   - Related research
   - Cross-domain knowledge
   
   Always provide relevant domain (biomaterials, chemistry, medicine, etc.)
   ```

5. **Actions** (Configuração):
   
   **🔧 Se URL não funcionar (problema comum):**
   ```bash
   # 1. Copie o arquivo local:
   cat darwin-custom-gpt-schema.json
   
   # 2. No ChatGPT GPT Editor:
   # - Actions → Upload file
   # - Cole o conteúdo ou faça upload do arquivo
   ```
   
   **🔧 Tentar URL primeiro:**
   - Schema URL: `https://api.agourakis.med.br/darwin-custom-gpt-schema.json`
   - Base URL: `https://api.agourakis.med.br/api/v1`

6. **Testa**r:
   ```
   "Save this: PCL scaffold with 75% porosity shows excellent biocompatibility"
   "Search for: PCL scaffold biocompatibility"
   ```

---

## 🌐 Opção 2: Interface Web (SEGURA VIA WEB!)

### 🔒 **AUTENTICAÇÃO OBRIGATÓRIA**

A interface web agora requer login para acessar.

### Como Usar

1. **Acesso Web Público** (Recomendado):
   ```
   🌐 URL: https://api.agourakis.med.br/
   🔑 Login necessário: Use credenciais fornecidas no deploy
   ```
   
2. **Acesso Local** (Desenvolvimento):
   ```bash
   # Garantir serviços rodando:
   cd /home/agourakis82/workspace/kec-biomaterials-scaffolds
   ./start-darwin-production.sh
   
   # Credenciais serão exibidas no terminal
   # Então acessar: http://localhost:8092/
   ```

3. **Login e Uso**:
   - **Login**: Use as credenciais exibidas no deploy
   - **Save**: Preencha título, conteúdo, domínio, tags
   - **Search**: Digite query e veja resultados
   - **Logout**: Botão no canto superior direito
   - **Sessão**: Expira automaticamente em 1 hora

### Recursos
- ✅ Interface moderna e responsiva
- ✅ **Autenticação obrigatória** (sessões seguras)
- ✅ **Rate limiting** (100 req/hora por IP)
- ✅ **Headers de segurança** (CSP, XSS protection)
- ✅ Save com domínios e tags
- ✅ Search com filtros
- ✅ Resultados com scores de relevância
- ✅ Logout seguro com invalidação de sessão

---

## 🧩 Opção 3: Extensão de Navegador (DOWNLOAD WEB)

### Instalação Rápida via Web

1. **Download Automático**:
   ```
   🌐 URL: https://api.agourakis.med.br/extension
   ```
   - Clique no botão "📦 Download Extension"
   - Extraia o arquivo ZIP baixado

2. **Instalação Manual** (Local):
   ```bash
   # Se preferir instalar diretamente:
   # Pasta: /home/agourakis82/workspace/kec-biomaterials-scaffolds/darwin-browser-extension
   ```

3. **No Navegador**:
   - Chrome: `chrome://extensions`
   - Edge: `edge://extensions`
   - Ativar "Modo Desenvolvedor"
   - "Carregar sem compactação" / "Load unpacked"
   - Selecionar pasta extraída

4. **Fixar Extensão** (ícone de puzzle > pin)

### Uso no Claude.ai

1. **Acesse**: https://claude.ai
2. **Botão Flutuante** 🧠 aparece no canto inferior direito
3. **Salvar**:
   - Selecione texto na página
   - Clique no botão 🧠
   - Ou use popup da extensão
4. **Buscar**:
   - Clique no ícone da extensão
   - Digite query
   - Resultados aparecem na lateral

### Recursos
- ✅ Botão flutuante para save rápido
- ✅ Integração nativa com Claude.ai
- ✅ Panel lateral com resultados
- ✅ Notificações de sucesso/erro
- ✅ Configuração de API URL

---

## 🖥️ Bonus: Claude Desktop (JÁ CONFIGURADO)

### Iniciar

```bash
cd /home/agourakis82/workspace/kec-biomaterials-scaffolds
./start-darwin-mcp.sh
```

### Reiniciar Claude Desktop

Após reiniciar, você verá 3 tools disponíveis:
- 🔹 `darwin_save_memory`
- 🔹 `darwin_search_memory`
- 🔹 `darwin_health`

### Uso

```
Exemplo 1:
"Use darwin_save_memory para salvar: Scaffold de PCL..."

Exemplo 2:
"Use darwin_search_memory para buscar: PCL scaffold"

Exemplo 3:
"Verifique o status do DARWIN com darwin_health"
```

---

## 🔧 Configuração do Domínio

### Cloudflare Tunnel Config

**Arquivo**: `cloudflare-tunnel-config.yaml`

```yaml
tunnel: YOUR_TUNNEL_ID
credentials-file: /home/agourakis82/.cloudflared/YOUR_TUNNEL_ID.json

ingress:
  - hostname: api.agourakis.med.br
    service: http://localhost:8090
  - service: http_status:404
```

### Iniciar Tunnel

```bash
# Permanente (com config)
cloudflared tunnel --config cloudflare-tunnel-config.yaml run

# Ou quick (temporário - já rodando)
cloudflared tunnel --url http://localhost:8090
```

**URL Temporária Atual**: https://salvation-meanwhile-clips-losses.trycloudflare.com

---

## 📊 Comparação das Opções

| Feature | Custom GPT | Web Interface | Browser Extension | Claude Desktop |
|---------|-----------|---------------|-------------------|----------------|
| **Acesso** | Web (ChatGPT) | Qualquer navegador | Claude.ai | App Desktop |
| **Setup** | Médio | Fácil | Médio | Já feito |
| **Conveniência** | ⭐⭐⭐⭐⭐ | ⭐⭐⭐ | ⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ |
| **Offline** | ❌ | ✅ (local) | ❌ | ✅ (local) |
| **Integração** | ChatGPT | Standalone | Claude.ai | Claude Desktop |
| **Mobile** | ✅ | ✅ | ❌ | ❌ |

---

## 🚀 Quick Start

### Opção Mais Rápida (5 min)

1. **Abrir Interface Web**:
   ```bash
   cd /home/agourakis82/workspace/kec-biomaterials-scaffolds
   ./start-darwin-mcp.sh
   firefox darwin-web-interface.html &
   ```

2. **Testar**:
   - Save: "Teste de memória DARWIN"
   - Search: "teste"

### Opção Mais Poderosa (Custom GPT + Claude Desktop)

1. **Setup Cloudflare** (você precisa fazer)
2. **Custom GPT** (15 min - criar no ChatGPT)
3. **Claude Desktop** (já pronto - só reiniciar app)

---

## 🔒 Segurança

### Cloudflare Access (Recomendado para Produção)

1. **Zero Trust > Access > Applications > Add an application**
2. **Self-hosted**
3. **Subdomain**: `darwin`, **Domain**: `agourakis.med.br`
4. **Policy**: Whitelist your IP ou Email

### Rate Limiting

Cloudflare automaticamente protege contra:
- DDoS
- Brute force
- Rate limiting

---

## 🧪 Testes

### Teste Rápido

```bash
# Health check
curl https://api.agourakis.med.br/api/v1/health

# Save
curl -X POST https://api.agourakis.med.br/api/v1/memory/save \
  -H "Content-Type: application/json" \
  -d '{"content":"Teste","title":"Test","domain":"general"}'

# Search
curl -X POST https://api.agourakis.med.br/api/v1/memory/search \
  -H "Content-Type: application/json" \
  -d '{"query":"teste","top_k":5}'
```

---

## 📝 Próximos Passos

1. ✅ **Testar todas as opções**
2. ✅ **Configurar Cloudflare Tunnel permanente**
3. ✅ **Criar Custom GPT**
4. ⏭️ **Adicionar autenticação** (JWT/OAuth)
5. ⏭️ **Metrics e analytics**
6. ⏭️ **Backup automático**

---

## 🆘 Troubleshooting

### Port-forward não está rodando
```bash
cd /home/agourakis82/workspace/kec-biomaterials-scaffolds
./start-darwin-mcp.sh
```

### Cloudflare Tunnel não conecta
```bash
# Ver logs
cat /tmp/cloudflared.log

# Reiniciar
pkill cloudflared
cloudflared tunnel --url http://localhost:8090
```

### Extensão não funciona
1. Verificar se DARWIN API está acessível externamente
2. Configurar API URL na extensão
3. Recarregar extensão: `chrome://extensions` > Reload

### Custom GPT erro 503
1. Verificar Cloudflare Tunnel está rodando
2. Verificar DNS está configurado
3. Testar URL diretamente no navegador

---

## 📞 Suporte

**Logs**:
```bash
# DARWIN Core
kubectl logs -n darwin deployment/darwin-core --tail=100

# Cloudflare Tunnel
cat /tmp/cloudflared.log

# Port-forward
ps aux | grep "port-forward"
```

**Status**:
```bash
# Pods
kubectl get pods -n darwin

# API Health
curl http://localhost:8090/api/v1/health
```

---

**Status**: ✅ **TODAS AS 3 OPÇÕES IMPLEMENTADAS**  
**Domínio**: api.agourakis.med.br (aguardando configuração)  
**Acesso Local**: http://localhost:8090  
**Interface Web**: darwin-web-interface.html  
**Extensão**: darwin-browser-extension/

