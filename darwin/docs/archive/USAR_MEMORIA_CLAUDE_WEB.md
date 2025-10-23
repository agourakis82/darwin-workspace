# 🌐 Como Usar DARWIN Memory no Claude Web

**Importante:** Claude Web (claude.ai) NÃO tem suporte MCP nativo.

Mas você pode usar a memória de 3 formas:

---

## ✅ Opção 1: Bookmarklets (Mais Fácil!)

### Passo 1: Criar Bookmarklets no Navegador

#### Bookmarklet 1: Salvar Conversa

1. Crie um novo bookmark
2. Nome: `💾 Salvar no DARWIN`
3. URL:
```javascript
javascript:(function(){const title=prompt('Título da conversa:');const content=document.body.innerText;if(title&&content){fetch('https://darwin-backend-862291807500.us-central1.run.app/api/v1/mcp/save-gcs',{method:'POST',headers:{'Authorization':'Bearer darwin_MCP_2025_PERMANENT_TOKEN_FOR_CLAUDE','Content-Type':'application/json'},body:JSON.stringify({title:title,content:content.substring(0,5000),domain:'general',platform:'claude-web',tags:['claude-web','bookmark']})}).then(r=>r.json()).then(d=>alert('✅ Salvo! ID: '+d.conversation_id)).catch(e=>alert('❌ Erro: '+e));}})();
```

#### Bookmarklet 2: Buscar Memória

1. Crie outro bookmark
2. Nome: `🔍 Buscar DARWIN`
3. URL:
```javascript
javascript:(function(){const query=prompt('Buscar por:');if(query){fetch('https://darwin-backend-862291807500.us-central1.run.app/api/v1/mcp/search-gcs?query='+encodeURIComponent(query)+'&top_k=5',{headers:{'Authorization':'Bearer darwin_MCP_2025_PERMANENT_TOKEN_FOR_CLAUDE'}}).then(r=>r.json()).then(d=>{let msg='Encontradas '+d.total_results+' conversas:\n\n';d.results.forEach((r,i)=>msg+=(i+1)+'. '+r.title+' ('+r.platform+')\n');alert(msg);}).catch(e=>alert('❌ Erro: '+e));}})();
```

### Como Usar:

1. **Salvar:** Clique no bookmark "💾 Salvar no DARWIN" enquanto estiver em uma conversa
2. **Buscar:** Clique no bookmark "🔍 Buscar DARWIN" para buscar conversas

---

## ✅ Opção 2: Extension do Chrome/Firefox (Mais Completo)

### Criar Extension Simples

1. Crie uma pasta: `darwin-web-extension`
2. Crie `manifest.json`:

```json
{
  "manifest_version": 3,
  "name": "DARWIN Memory",
  "version": "1.0",
  "description": "Save and search Claude conversations in DARWIN memory",
  "permissions": ["activeTab", "storage"],
  "action": {
    "default_popup": "popup.html",
    "default_icon": "icon.png"
  },
  "host_permissions": [
    "https://darwin-backend-862291807500.us-central1.run.app/*"
  ]
}
```

3. Crie `popup.html`:

```html
<!DOCTYPE html>
<html>
<head>
  <style>
    body { width: 300px; padding: 10px; font-family: sans-serif; }
    button { width: 100%; margin: 5px 0; padding: 10px; cursor: pointer; }
    input { width: 100%; padding: 8px; margin: 5px 0; }
    #results { max-height: 200px; overflow-y: auto; font-size: 12px; }
  </style>
</head>
<body>
  <h3>🧠 DARWIN Memory</h3>

  <button onclick="saveConversation()">💾 Salvar Conversa</button>

  <input type="text" id="searchQuery" placeholder="Buscar...">
  <button onclick="searchMemory()">🔍 Buscar</button>

  <div id="results"></div>

  <script>
    const API_URL = 'https://darwin-backend-862291807500.us-central1.run.app/api/v1/mcp';
    const TOKEN = 'darwin_MCP_2025_PERMANENT_TOKEN_FOR_CLAUDE';

    async function saveConversation() {
      const title = prompt('Título da conversa:');
      if (!title) return;

      const [tab] = await chrome.tabs.query({active: true, currentWindow: true});
      const content = await chrome.scripting.executeScript({
        target: {tabId: tab.id},
        function: () => document.body.innerText
      });

      const response = await fetch(`${API_URL}/save-gcs`, {
        method: 'POST',
        headers: {
          'Authorization': `Bearer ${TOKEN}`,
          'Content-Type': 'application/json'
        },
        body: JSON.stringify({
          title: title,
          content: content[0].result.substring(0, 5000),
          domain: 'general',
          platform: 'claude-web',
          tags: ['claude-web', 'extension']
        })
      });

      const data = await response.json();
      alert('✅ Salvo! ID: ' + data.conversation_id);
    }

    async function searchMemory() {
      const query = document.getElementById('searchQuery').value;
      if (!query) return;

      const response = await fetch(`${API_URL}/search-gcs?query=${encodeURIComponent(query)}&top_k=5`, {
        headers: {'Authorization': `Bearer ${TOKEN}`}
      });

      const data = await response.json();
      const resultsDiv = document.getElementById('results');

      resultsDiv.innerHTML = '<h4>Resultados:</h4>';
      data.results.forEach((r, i) => {
        resultsDiv.innerHTML += `
          <div style="border: 1px solid #ddd; padding: 5px; margin: 5px 0;">
            <b>${i+1}. ${r.title}</b><br>
            <small>${r.platform} | Score: ${r.score.toFixed(2)}</small>
          </div>
        `;
      });
    }
  </script>
</body>
</html>
```

4. Instalar:
   - Chrome: chrome://extensions → "Load unpacked" → selecione a pasta
   - Firefox: about:debugging → "Load Temporary Add-on"

---

## ✅ Opção 3: API Direta (Manual)

### Usar Fetch no Console do Navegador

Aperte `F12` no Claude Web e cole no Console:

#### Salvar Conversa:
```javascript
fetch('https://darwin-backend-862291807500.us-central1.run.app/api/v1/mcp/save-gcs', {
  method: 'POST',
  headers: {
    'Authorization': 'Bearer darwin_MCP_2025_PERMANENT_TOKEN_FOR_CLAUDE',
    'Content-Type': 'application/json'
  },
  body: JSON.stringify({
    title: 'Conversa do Claude Web',
    content: document.body.innerText.substring(0, 5000),
    domain: 'general',
    platform: 'claude-web',
    tags: ['claude-web', 'manual']
  })
})
.then(r => r.json())
.then(d => console.log('✅ Salvo!', d))
```

#### Buscar:
```javascript
fetch('https://darwin-backend-862291807500.us-central1.run.app/api/v1/mcp/search-gcs?query=memoria&top_k=5', {
  headers: {'Authorization': 'Bearer darwin_MCP_2025_PERMANENT_TOKEN_FOR_CLAUDE'}
})
.then(r => r.json())
.then(d => console.log('Resultados:', d.results))
```

---

## 📊 Comparação de Opções

| Método | Facilidade | Funcionalidade | Recomendado |
|--------|------------|----------------|-------------|
| **Bookmarklets** | ⭐⭐⭐⭐⭐ | ⭐⭐⭐ | ✅ Sim (mais fácil) |
| **Extension** | ⭐⭐⭐ | ⭐⭐⭐⭐⭐ | ✅ Sim (mais completo) |
| **Console (F12)** | ⭐⭐ | ⭐⭐⭐⭐ | Para testes |
| **Claude Desktop** | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ | ✅ Melhor opção! |

---

## 🎯 Recomendação

**Para uso no navegador:**
1. **Agora:** Use Bookmarklets (copiar e colar nos favoritos)
2. **Depois:** Crie a Extension (15 minutos)

**Para melhor experiência:**
- Use **Claude Desktop** (tem MCP nativo!)
- Ou **Claude Code** (scripts prontos)
- Ou **ChatGPT** (Custom GPT)

---

## 💡 Dica Extra: Automatizar

Você pode criar um script Tampermonkey/Greasemonkey que adiciona botões diretamente na interface do Claude Web:

```javascript
// ==UserScript==
// @name         DARWIN Memory for Claude Web
// @namespace    http://tampermonkey.net/
// @version      1.0
// @description  Add DARWIN memory buttons to Claude Web
// @author       You
// @match        https://claude.ai/*
// @grant        none
// ==/UserScript==

(function() {
    'use strict';

    // Adicionar botão "Salvar no DARWIN"
    const saveBtn = document.createElement('button');
    saveBtn.innerText = '💾 Salvar DARWIN';
    saveBtn.style.cssText = 'position: fixed; top: 10px; right: 10px; z-index: 9999; padding: 10px;';
    saveBtn.onclick = () => {
        const title = prompt('Título:');
        if (!title) return;

        fetch('https://darwin-backend-862291807500.us-central1.run.app/api/v1/mcp/save-gcs', {
            method: 'POST',
            headers: {
                'Authorization': 'Bearer darwin_MCP_2025_PERMANENT_TOKEN_FOR_CLAUDE',
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                title: title,
                content: document.body.innerText.substring(0, 5000),
                domain: 'general',
                platform: 'claude-web',
                tags: ['claude-web', 'userscript']
            })
        })
        .then(r => r.json())
        .then(d => alert('✅ Salvo! ID: ' + d.conversation_id));
    };

    document.body.appendChild(saveBtn);
})();
```

---

## ✅ Resumo

**Claude Web → DARWIN Memory:**
- ✅ Possível com Bookmarklets
- ✅ Possível com Extension
- ✅ Possível com Userscript
- ❌ NÃO tem MCP nativo

**Melhor Solução:**
Use **Claude Desktop** (tem MCP e é oficial!)

---

**Quer que eu te ajude a configurar alguma dessas opções?**
