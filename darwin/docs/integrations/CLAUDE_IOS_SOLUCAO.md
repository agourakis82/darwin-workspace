# 📱 Claude iOS - Solução para "could not generate URL auth"

**Problema:** Claude iOS detecta "darwin" mas não consegue autenticar.

**Causa:** iOS espera OAuth flow, mas nosso backend usa Bearer Token.

---

## 🔍 O Que Está Acontecendo

```
Claude Desktop (Desktop)
    ↓
Configuração MCP salva no iCloud
    ↓
Claude iOS detecta "darwin"
    ↓
Tenta autenticar via OAuth ❌
    ↓
Erro: "could not generate URL auth"
```

**Explicação:**
- ✅ Claude Desktop: Suporta Bearer Token direto
- ❌ Claude iOS: Só aceita OAuth flow
- 🤔 Nosso backend: Usa Bearer Token (não OAuth)

---

## ✅ Soluções (3 Opções)

### Opção 1: Usar Claude Desktop (Recomendado)

**O Claude Desktop funciona perfeitamente!**

- ✅ Já configurado
- ✅ MCP funcionando
- ✅ Acessa mesma memória
- ✅ Sincroniza via GCS

**Vantagem:** Funciona 100% agora

**Desvantagem:** Precisa do computador

---

### Opção 2: Criar Wrapper OAuth (Avançado)

Criar servidor intermediário que faz:
```
Claude iOS → OAuth → Wrapper → Bearer Token → DARWIN Backend
```

**Implementação:**

```python
# oauth_wrapper.py
from fastapi import FastAPI, Request, Response
from fastapi.responses import RedirectResponse
import secrets

app = FastAPI()

# Store de tokens temporários
auth_codes = {}

@app.get("/oauth/authorize")
async def authorize(client_id: str, redirect_uri: str, state: str):
    """OAuth authorization endpoint"""
    # Gerar código temporário
    code = secrets.token_urlsafe(32)
    auth_codes[code] = {
        "redirect_uri": redirect_uri,
        "state": state
    }

    # Redirecionar com código
    return RedirectResponse(
        f"{redirect_uri}?code={code}&state={state}"
    )

@app.post("/oauth/token")
async def token(code: str, client_id: str, client_secret: str):
    """Trocar código por access token"""
    if code not in auth_codes:
        return {"error": "invalid_code"}

    # Retornar nosso Bearer token
    return {
        "access_token": "darwin_MCP_2025_PERMANENT_TOKEN_FOR_CLAUDE",
        "token_type": "Bearer",
        "expires_in": 31536000  # 1 ano
    }

@app.api_route("/{path:path}", methods=["GET", "POST", "PUT", "DELETE"])
async def proxy(path: str, request: Request):
    """Proxy para backend DARWIN"""
    import httpx

    # Pegar token do header
    auth = request.headers.get("Authorization", "")

    # Forward request
    async with httpx.AsyncClient() as client:
        response = await client.request(
            method=request.method,
            url=f"https://darwin-backend-862291807500.us-central1.run.app/{path}",
            headers={
                "Authorization": auth,
                "Content-Type": "application/json"
            },
            content=await request.body()
        )

        return Response(
            content=response.content,
            status_code=response.status_code,
            headers=dict(response.headers)
        )
```

**Deploy wrapper:**
```bash
# Deploy no Cloud Run
gcloud run deploy darwin-oauth-wrapper \
  --source . \
  --region us-central1 \
  --allow-unauthenticated
```

**Configurar no iOS:**
Usar URL do wrapper ao invés do backend direto.

**Vantagem:** iOS funciona
**Desvantagem:** Complexo, precisa deploy adicional

---

### Opção 3: Usar PWA/WebApp (Simples!)

Criar Progressive Web App que funciona como app nativo.

**Implementação:**

```html
<!-- darwin-mobile.html -->
<!DOCTYPE html>
<html>
<head>
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <meta name="apple-mobile-web-app-capable" content="yes">
    <meta name="apple-mobile-web-app-title" content="DARWIN">
    <title>DARWIN Memory</title>
    <style>
        body {
            font-family: -apple-system, sans-serif;
            max-width: 500px;
            margin: 0 auto;
            padding: 20px;
        }
        input, button {
            width: 100%;
            padding: 12px;
            margin: 5px 0;
            font-size: 16px;
        }
        button {
            background: #6366f1;
            color: white;
            border: none;
            border-radius: 8px;
        }
        #results {
            margin-top: 20px;
            font-size: 14px;
        }
        .result {
            border: 1px solid #ddd;
            padding: 10px;
            margin: 10px 0;
            border-radius: 8px;
        }
    </style>
</head>
<body>
    <h1>🧠 DARWIN Memory</h1>

    <h3>💾 Salvar Conversa</h3>
    <input id="saveTitle" placeholder="Título da conversa">
    <textarea id="saveContent" placeholder="Conteúdo..." rows="4" style="width: 100%; padding: 8px;"></textarea>
    <button onclick="save()">Salvar</button>

    <h3>🔍 Buscar</h3>
    <input id="searchQuery" placeholder="Buscar por...">
    <button onclick="search()">Buscar</button>

    <div id="results"></div>

    <script>
        const API = 'https://darwin-backend-862291807500.us-central1.run.app/api/v1/mcp';
        const TOKEN = 'darwin_MCP_2025_PERMANENT_TOKEN_FOR_CLAUDE';

        async function save() {
            const title = document.getElementById('saveTitle').value;
            const content = document.getElementById('saveContent').value;

            const response = await fetch(`${API}/save-gcs`, {
                method: 'POST',
                headers: {
                    'Authorization': `Bearer ${TOKEN}`,
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({
                    title, content,
                    domain: 'general',
                    platform: 'mobile-web',
                    tags: ['mobile', 'pwa']
                })
            });

            const data = await response.json();
            alert('✅ Salvo! ID: ' + data.conversation_id);

            document.getElementById('saveTitle').value = '';
            document.getElementById('saveContent').value = '';
        }

        async function search() {
            const query = document.getElementById('searchQuery').value;

            const response = await fetch(`${API}/search-gcs?query=${encodeURIComponent(query)}&top_k=10`, {
                headers: {'Authorization': `Bearer ${TOKEN}`}
            });

            const data = await response.json();
            const resultsDiv = document.getElementById('results');

            resultsDiv.innerHTML = '<h4>📋 Resultados:</h4>';
            data.results.forEach((r, i) => {
                resultsDiv.innerHTML += `
                    <div class="result">
                        <strong>${i+1}. ${r.title}</strong><br>
                        <small>${r.platform} | Score: ${r.score.toFixed(2)}</small><br>
                        <p>${r.content.substring(0, 150)}...</p>
                    </div>
                `;
            });
        }

        // Permitir salvar no iOS home screen
        if ('serviceWorker' in navigator) {
            navigator.serviceWorker.register('/sw.js');
        }
    </script>
</body>
</html>
```

**Usar:**
1. Acesse no Safari iOS: https://seu-servidor.com/darwin-mobile.html
2. Toque em "Share" → "Add to Home Screen"
3. Ícone aparece como app nativo!

**Vantagem:** Simples, funciona como app
**Desvantagem:** Não integra com Claude iOS

---

## 🎯 Recomendação

### Para AGORA:

**Use Claude Desktop** (já funciona 100%)
```
✅ Configurado
✅ MCP funcionando
✅ Mesma memória que Claude Code e ChatGPT
```

### Para Celular:

**Opção A: ChatGPT Mobile**
- Configure Custom GPT (como fizemos)
- Funciona no app mobile do ChatGPT
- Acessa mesma memória DARWIN

**Opção B: PWA**
- Crie webapp simples
- Adicione na home screen
- Funciona como app

### No Futuro:

Quando Claude iOS suportar Bearer Token direto ou se você precisar muito, faça o wrapper OAuth.

---

## 📱 Workaround Imediato: ChatGPT Mobile

**SOLUÇÃO MAIS RÁPIDA:**

1. Configure ChatGPT Custom GPT (já temos o guia)
2. Use app ChatGPT no celular
3. Acesse Custom GPT "DARWIN Memory"
4. Mesma memória unificada! ✅

**Vantagem:**
- Funciona AGORA
- Sem código extra
- App oficial
- Mesma memória

---

## 🔧 Debug: Por Que iOS Mostra "darwin"?

Claude Desktop salvou config em:
```
~/.config/claude/claude_desktop_config.json
```

iOS sincronizou via iCloud:
```
iCloud/Claude/config.json
```

iOS vê "darwin" mas:
- Desktop: Conecta diretamente (funciona ✅)
- iOS: Tenta OAuth (não funciona ❌)

**Solução:** Use outra plataforma mobile (ChatGPT) ou Desktop

---

## ✅ Resumo das Opções

| Plataforma | Status | Como Usar |
|------------|--------|-----------|
| **Claude Desktop** | ✅ FUNCIONA | Use agora (já configurado) |
| **Claude Code** | ✅ FUNCIONA | Scripts prontos |
| **ChatGPT Web** | ✅ FUNCIONA | Custom GPT |
| **ChatGPT Mobile** | ✅ FUNCIONA | Mesmo Custom GPT |
| **Claude iOS** | ❌ OAuth Error | Use Desktop ou ChatGPT |

---

## 🎁 Bonus: Script de Deploy PWA

Se quiser criar PWA mobile:

```bash
# Criar PWA
cat > /tmp/deploy-pwa.sh << 'EOF'
#!/bin/bash
mkdir -p darwin-pwa
cd darwin-pwa

# Copiar HTML acima
# Criar manifest.json
cat > manifest.json << 'MANIFEST'
{
  "name": "DARWIN Memory",
  "short_name": "DARWIN",
  "start_url": "/",
  "display": "standalone",
  "background_color": "#ffffff",
  "theme_color": "#6366f1",
  "icons": [
    {
      "src": "icon.png",
      "sizes": "192x192",
      "type": "image/png"
    }
  ]
}
MANIFEST

# Deploy
gcloud run deploy darwin-pwa --source . --region us-central1
EOF

chmod +x /tmp/deploy-pwa.sh
```

---

**TL;DR:** Claude iOS não funciona por limitação OAuth. Use Claude Desktop (funciona perfeitamente) ou ChatGPT Mobile (mesma memória).
