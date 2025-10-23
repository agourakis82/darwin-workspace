# 🚀 Início Rápido: MCP + Custom GPT

**Tempo total:** 25 minutos (10 min MCP + 15 min GPT)

---

## 🎯 O Que Você Vai Conseguir

Ao final deste guia:
- ✅ Claude Desktop integrado com DARWIN (busca histórico de conversas)
- ✅ Custom GPT no ChatGPT com acesso ao DARWIN
- ✅ Memória contínua entre ChatGPT, Claude, Gemini e outras AIs
- ✅ Busca semântica em TODO seu histórico

---

## 📋 Pré-requisitos Rápidos

```bash
# 1. Verificar backend
curl http://localhost:8091/health

# 2. Verificar domínio público
curl https://api.agourakis.med.br/health

# Ambos devem retornar: {"status":"healthy",...}
```

Se não funcionarem, inicie o backend primeiro.

---

## PARTE 1: Claude Desktop (10 minutos)

### **Passo 1: Localizar config do Claude**

**Windows:**
```
%APPDATA%\Claude\claude_desktop_config.json
```

**Mac:**
```
~/Library/Application Support/Claude/claude_desktop_config.json
```

**Linux:**
```
~/.config/Claude/claude_desktop_config.json
```

### **Passo 2: Editar config**

Adicione este bloco:

```json
{
  "mcpServers": {
    "darwin": {
      "command": "node",
      "args": [
        "/home/agourakis82/workspace/kec-biomaterials-scaffolds/darwin/config/mcp/mcp-server.js"
      ],
      "env": {
        "DARWIN_API_URL": "https://mcp.agourakis.med.br",
        "DARWIN_API_KEY": "darwin_qC5uq4-QzckXFhXT_B-ms4AfeK0xodjaKI5-5Hos8S0"
      }
    }
  }
}
```

**⚠️ Windows WSL:** Use path `\\wsl$\Ubuntu\...`

### **Passo 3: Reiniciar Claude Desktop**

1. Feche completamente (Quit)
2. Aguarde 3 segundos
3. Abra novamente

### **Passo 4: Testar**

```
Busque conversas sobre "scaffold porosity" no DARWIN
```

✅ **Funcionou?** Prossiga para Custom GPT
❌ **Não funcionou?** Veja o guia detalhado: `GUIA_PASSO_A_PASSO_MCP_CLAUDE.md`

---

## PARTE 2: Custom GPT (15 minutos)

### **Passo 1: Criar GPT**

1. Acesse: https://chat.openai.com/gpts/editor
2. Clique em **"Create"**
3. Vá para aba **"Configure"**

### **Passo 2: Configurar básico**

**Name:**
```
DARWIN Research Assistant
```

**Description:**
```
Assistente com acesso ao DARWIN - busca em todo histórico de conversas AI
```

**Instructions:** (cole completo)
```
Você é o DARWIN Research Assistant com acesso ao histórico completo de conversas AI do usuário.

SEMPRE use search_context quando o usuário perguntar sobre algo que pode ter sido discutido antes.

Cite a data e plataforma (ChatGPT, Claude, Gemini) das conversas encontradas.

Ao final de conversas importantes, sugira salvar no DARWIN.
```

### **Passo 3: Adicionar Actions**

Role até **"Actions"** → **"Create new action"**

Cole este schema:

```json
{
  "openapi": "3.1.0",
  "info": {
    "title": "DARWIN API",
    "version": "1.0.0"
  },
  "servers": [
    {
      "url": "https://api.agourakis.med.br/api/v1"
    }
  ],
  "paths": {
    "/custom-gpt/search": {
      "post": {
        "operationId": "searchContext",
        "summary": "Buscar conversas",
        "requestBody": {
          "required": true,
          "content": {
            "application/json": {
              "schema": {
                "type": "object",
                "properties": {
                  "query": {"type": "string"},
                  "top_k": {"type": "integer", "default": 5}
                },
                "required": ["query"]
              }
            }
          }
        },
        "responses": {
          "200": {
            "description": "Resultados",
            "content": {
              "application/json": {
                "schema": {"type": "object"}
              }
            }
          }
        }
      }
    }
  }
}
```

### **Passo 4: Autenticação (Opcional)**

1. **Authentication:** API Key
2. **API Key:** `darwin_qC5uq4-QzckXFhXT_B-ms4AfeK0xodjaKI5-5Hos8S0`
3. **Header Name:** `Authorization`
4. **Header Value:** `Bearer {API_KEY}`

**Ou** deixe **"None"** se não funcionar.

### **Passo 5: Salvar e Testar**

1. **Save** → **"Only me"**
2. Teste:
```
Busque conversas sobre biomaterials
```

✅ **Funcionou?** Parabéns!
❌ **Não funcionou?** Veja o guia detalhado: `GUIA_PASSO_A_PASSO_CUSTOM_GPT.md`

---

## 🎯 Você Configurou!

Agora você tem:

### **Claude Desktop:**
- ✅ `darwin_search_context` - Buscar conversas
- ✅ `darwin_save_conversation` - Salvar conversa atual
- ✅ `darwin_list_recent` - Listar conversas recentes

### **Custom GPT:**
- ✅ `searchContext` - Buscar conversas e conhecimento
- ✅ `getConversationHistory` - Recuperar histórico

---

## 🧪 Testes Rápidos

### **No Claude Desktop:**
```
1. Busque conversas sobre "biomaterials"
2. Salve nossa conversa com tags: setup, mcp
3. Liste minhas últimas 5 conversas
```

### **No Custom GPT:**
```
1. Procure discussões sobre neuroplasticidade
2. Mostre meu histórico sobre filosofia da mente
3. Busque conversas do Claude sobre consciência
```

---

## 🐛 Problemas Comuns

### **"DARWIN not found" (Claude)**
→ Verifique path do mcp-server.js
→ Reinicie Claude Desktop completamente

### **"Action failed" (ChatGPT)**
→ Verifique https://api.agourakis.med.br/health
→ Tente sem autenticação (Auth: None)

### **"No results"**
→ Salve algumas conversas primeiro
→ Use os scripts Python em `/scripts`

---

## 📚 Guias Detalhados

**Problemas?** Consulte os guias completos:

1. **Claude Desktop:** `GUIA_PASSO_A_PASSO_MCP_CLAUDE.md`
2. **Custom GPT:** `GUIA_PASSO_A_PASSO_CUSTOM_GPT.md`
3. **Documentação completa:** `docs/integrations/`

---

## 🎉 Próximos Passos

1. **Salve conversas importantes** no DARWIN
2. **Use a busca** para encontrar informações rapidamente
3. **Aproveite a memória contínua** entre plataformas

---

**Token de API:**
```
darwin_1OVPfWvs-ZYn9x1L5HIyaRKcA7-v9uPhwnnr6Sj2VU4
```
(Expira: 2026-10-01)

**URLs:**
- Backend: https://api.agourakis.med.br
- Docs: https://api.agourakis.med.br/docs
- Health: https://api.agourakis.med.br/health

---

**Data:** 2025-09-30
**Status:** ✅ Pronto para uso
