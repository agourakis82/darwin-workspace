# 🔑 Como Obter Token do Cloudflare Tunnel

**Tunnel ID:** `641d26a6-c464-4180-85e9-2f713b3a5535`  
**Data:** 2025-10-21

---

## 🌐 OPÇÃO 1: Via Cloudflare Dashboard (Recomendado)

### Passo a Passo:

1. **Acesse o Dashboard:**
   ```
   https://dash.cloudflare.com/
   ```

2. **Navegue para Tunnels:**
   ```
   Zero Trust > Networks > Tunnels
   ```
   
   Caminho completo:
   - Menu lateral esquerdo: "Zero Trust"
   - Submenu: "Networks"  
   - Aba: "Tunnels"

3. **Encontre seu Tunnel:**
   - Procure pelo Tunnel ID: `641d26a6-c464-4180-85e9-2f713b3a5535`
   - OU procure pelo nome: "darwin" (ou similar)

4. **Configure/Edite o Tunnel:**
   - Clique nos 3 pontinhos (⋮) ao lado do tunnel
   - Selecione "Configure" ou "Edit"

5. **Copie o Token:**
   - Na página de configuração, procure por:
     - "Install and run connector"
     - OU "Run the following command"
   - Você verá um comando tipo:
     ```bash
     cloudflared tunnel run --token eyJhIjoiXXXXXXXX...muito_longo...XXX
     ```
   - **Copie APENAS o token** (parte depois de `--token`)
   - Começa com `eyJ` e é bem longo (centenas de caracteres)

6. **Use o Token:**
   ```bash
   cd /home/agourakis82/workspace/kec-biomaterials-scaffolds/darwin/backend/kec_unified_api
   ./UPDATE_CLOUDFLARED_TOKEN.sh 'eyJhIjoiXXXXXXXX...SEU_TOKEN_AQUI...'
   ```

---

## 💻 OPÇÃO 2: Via CLI (se tiver cloudflared instalado)

### Se cloudflared está instalado localmente:

```bash
# 1. Login (se necessário)
cloudflared tunnel login

# 2. Listar tunnels
cloudflared tunnel list

# Deve mostrar:
# ID: 641d26a6-c464-4180-85e9-2f713b3a5535
# NAME: darwin (ou similar)

# 3. Gerar token
cloudflared tunnel token 641d26a6-c464-4180-85e9-2f713b3a5535

# Vai imprimir o token completo
```

### Instalar cloudflared (se não tiver):

```bash
# Ubuntu/Debian
wget https://github.com/cloudflare/cloudflared/releases/latest/download/cloudflared-linux-amd64.deb
sudo dpkg -i cloudflared-linux-amd64.deb

# Verificar
cloudflared --version
```

---

## 🔄 Depois de Obter o Token

### Atualizar K8s:

```bash
cd /home/agourakis82/workspace/kec-biomaterials-scaffolds/darwin/backend/kec_unified_api

# Executar script
./UPDATE_CLOUDFLARED_TOKEN.sh 'eyJhIjoiXXXXXXXX...SEU_TOKEN_COMPLETO...'
```

### Verificar Funcionamento:

```bash
# Ver status dos pods
kubectl get pods -n darwin -l app=cloudflared

# Deve mostrar:
# NAME                          READY   STATUS    RESTARTS   AGE
# cloudflared-xxxxx-xxxxx       1/1     Running   0          30s
# cloudflared-xxxxx-xxxxx       1/1     Running   0          30s

# Ver logs (deve mostrar "Connection established")
kubectl logs -f -n darwin -l app=cloudflared
```

---

## 🎯 URLs Públicas Esperadas

Após o tunnel conectar, você terá acesso via:

### Darwin RAG++ API
```
https://rag.darwin.seu-dominio.com
https://rag.darwin.seu-dominio.com/docs
https://rag.darwin.seu-dominio.com/rag-local/query
```

### Darwin MCP Server
```
https://mcp.darwin.seu-dominio.com
https://mcp.darwin.seu-dominio.com/health
```

### Darwin Core
```
https://darwin.seu-dominio.com
https://darwin.seu-dominio.com/health
```

**Nota:** As URLs exatas dependem da sua configuração DNS no Cloudflare.

---

## 🔍 Verificar Configuração do Tunnel

### Ver rotas configuradas no Cloudflare:

1. Dashboard > Zero Trust > Networks > Tunnels
2. Clique no seu tunnel (641d26a6-c464-4180-85e9-2f713b3a5535)
3. Aba "Public Hostname"
4. Deve mostrar algo como:

```
Hostname: rag.darwin.seu-dominio.com
Service: http://darwin-rag-service.darwin-rag:8091

Hostname: mcp.darwin.seu-dominio.com  
Service: http://darwin-remote-mcp.darwin:8093

Hostname: darwin.seu-dominio.com
Service: http://darwin-core.darwin:8090
```

Se não tiver rotas configuradas, adicione:
- Type: Public Hostname
- Subdomain: rag (ou mcp, ou www)
- Domain: seu-dominio.com
- Path: (deixar vazio)
- Service: http://nome-do-service.namespace:porta

---

## 🚨 TROUBLESHOOTING

### Erro: "Token inválido"
```bash
# Gere um novo token via Dashboard ou CLI
cloudflared tunnel token 641d26a6-c464-4180-85e9-2f713b3a5535
```

### Erro: "Tunnel not found"
```bash
# Liste tunnels disponíveis
cloudflared tunnel list

# Crie novo se necessário
cloudflared tunnel create darwin-new
```

### Pods em CrashLoopBackOff
```bash
# Ver logs detalhados
kubectl logs -n darwin cloudflared-xxxxx --previous

# Deletar e recriar secret
kubectl delete secret cloudflared-secret -n darwin
kubectl create secret generic cloudflared-secret --from-literal=token='NOVO_TOKEN' -n darwin
kubectl rollout restart deployment cloudflared -n darwin
```

### Não consigo acessar URL pública
1. Verifique se pods estão Running (não apenas Ready)
2. Verifique logs para "Connection established"
3. Teste DNS: `nslookup rag.darwin.seu-dominio.com`
4. Verifique rotas no Cloudflare Dashboard
5. Teste curl: `curl https://rag.darwin.seu-dominio.com/health`

---

## 📋 CHECKLIST

- [ ] Acessei Cloudflare Dashboard
- [ ] Encontrei tunnel ID: 641d26a6-c464-4180-85e9-2f713b3a5535
- [ ] Copiei token completo (eyJ...)
- [ ] Executei `./UPDATE_CLOUDFLARED_TOKEN.sh 'TOKEN'`
- [ ] Pods cloudflared estão Running
- [ ] Logs mostram "Connection established"
- [ ] Rotas DNS configuradas no Cloudflare
- [ ] Consigo acessar URL pública via browser
- [ ] Custom GPT consegue acessar a API

---

## 📚 LINKS ÚTEIS

- Cloudflare Dashboard: https://dash.cloudflare.com/
- Zero Trust Tunnels: https://dash.cloudflare.com/zero-trust/networks/tunnels
- Docs Tunnels: https://developers.cloudflare.com/cloudflare-one/connections/connect-apps/
- Download cloudflared: https://github.com/cloudflare/cloudflared/releases

---

**Criado:** 2025-10-21 07:30 UTC  
**Tunnel ID:** 641d26a6-c464-4180-85e9-2f713b3a5535  
**Script:** UPDATE_CLOUDFLARED_TOKEN.sh



