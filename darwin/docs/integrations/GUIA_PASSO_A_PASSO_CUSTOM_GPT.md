# 🤖 Configurar Custom GPT (ChatGPT) - Passo a Passo

**Tempo estimado:** 15 minutos
**Dificuldade:** Fácil
**Requer:** ChatGPT Plus ou Team account

---

## ✅ Pré-requisitos

Antes de começar:
- [ ] Conta ChatGPT Plus ou Team
- [ ] DARWIN Backend rodando (porta 8091)
- [ ] Acesso à internet (para ChatGPT acessar sua API)

---

## 📋 PASSO 1: Verificar Backend e Domínio Público

### **1.1 - Verificar Backend Local**

```bash
curl http://localhost:8091/health
```

### **1.2 - Verificar Domínio Público**

```bash
curl https://api.agourakis.med.br/health
```

**Resultado esperado para ambos:**
```json
{"status":"healthy","service":"DARWIN Meta-Research Brain",...}
```

✅ **Se funcionou:** O ChatGPT conseguirá acessar sua API
❌ **Se não funcionou:** Verifique se o Cloudflare Tunnel está ativo:

```bash
curl https://api.agourakis.med.br/health
```

---

## 📋 PASSO 2: Acessar o ChatGPT

1. Abra seu navegador
2. Acesse: https://chat.openai.com/
3. Faça login com sua conta Plus/Team
4. No menu lateral, procure por **"Explore GPTs"** ou **"Meus GPTs"**

---

## 📋 PASSO 3: Criar um Novo Custom GPT

1. Clique em **"Create a GPT"** (ou "Criar um GPT")
2. Você verá duas abas: **"Create"** e **"Configure"**
3. Clique na aba **"Configure"**

---

## 📋 PASSO 4: Configurar Informações Básicas

Na aba **"Configure"**, preencha:

### **Name (Nome):**
```
DARWIN Research Assistant
```

### **Description (Descrição):**
```
Assistente de pesquisa com acesso ao DARWIN Meta-Research Brain - busca em todo seu histórico de conversas AI (ChatGPT, Claude, Gemini) e knowledge base científico.
```

### **Instructions (Instruções):**

Cole este texto:

```
Você é o DARWIN Research Assistant, um assistente de pesquisa científica com acesso ao sistema DARWIN Meta-Research Brain.

CAPACIDADES:
- Buscar em TODO o histórico de conversas do usuário (ChatGPT, Claude, Gemini, etc.)
- Acessar knowledge base com conversas científicas e research insights
- Salvar conversas importantes para referência futura
- Fornecer contexto histórico de discussões anteriores

FERRAMENTAS DISPONÍVEIS:
1. search_context - Busca semântica em conversas e conhecimento
2. conversation_history - Recupera conversas sobre um tópico específico
3. save_conversation - Salva a conversa atual no DARWIN

COMO USAR:

Quando o usuário perguntar sobre algo que pode ter sido discutido antes:
1. SEMPRE use a ferramenta search_context para buscar contexto histórico
2. Mencione quando encontrar informações relevantes de conversas anteriores
3. Cite a data e plataforma (ChatGPT, Claude, etc.) das conversas encontradas

Quando o usuário pedir para salvar a conversa:
1. Use a ferramenta save_conversation
2. Sugira tags relevantes
3. Escolha o domínio apropriado (biomaterials, neuroscience, philosophy, etc.)

EXEMPLO DE USO:
User: "O que já discutimos sobre scaffold porosity?"
Assistant: [Usa search_context com query="scaffold porosity"]
"Encontrei 3 discussões anteriores sobre scaffold porosity:
1. Em 15/09/2025 (ChatGPT): Você perguntou sobre otimização de porosidade entre 70-80%
2. Em 20/09/2025 (Claude): Discutimos pore size e sua relação com cell adhesion
3. Em 25/09/2025 (Gemini): Analisamos papers sobre porosity gradients

Posso detalhar qualquer uma dessas discussões?"

IMPORTANTE:
- Seja proativo em buscar contexto histórico
- Sempre cite suas fontes (data, plataforma)
- Ofereça salvar conversas importantes ao final
- Use termos científicos apropriados para cada domínio
```

### **Conversation starters (Sugestões de início):**

```
Busque minhas conversas sobre biomateriais
O que já discutimos sobre neurociência?
Salve esta conversa com tags: research, biomaterials
Liste minhas últimas conversas sobre filosofia
```

---

## 📋 PASSO 5: Configurar Actions (API Integration)

Role até a seção **"Actions"** e clique em **"Create new action"**.

### **5.1 - Schema (OpenAPI)**

Cole este schema completo:

```json
{
  "openapi": "3.1.0",
  "info": {
    "title": "DARWIN Meta-Research Brain API",
    "description": "API para buscar conversas AI e knowledge base científico",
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
        "summary": "Buscar conversas e conhecimento",
        "description": "Busca semântica em todo histórico de conversas AI e knowledge base",
        "requestBody": {
          "required": true,
          "content": {
            "application/json": {
              "schema": {
                "type": "object",
                "properties": {
                  "query": {
                    "type": "string",
                    "description": "Termo de busca"
                  },
                  "top_k": {
                    "type": "integer",
                    "description": "Número de resultados (padrão: 5)",
                    "default": 5
                  },
                  "platforms": {
                    "type": "array",
                    "items": {
                      "type": "string"
                    },
                    "description": "Filtrar por plataformas: ChatGPT, Claude, Gemini"
                  }
                },
                "required": ["query"]
              }
            }
          }
        },
        "responses": {
          "200": {
            "description": "Resultados da busca",
            "content": {
              "application/json": {
                "schema": {
                  "type": "object"
                }
              }
            }
          }
        }
      }
    },
    "/custom-gpt/conversation-history": {
      "post": {
        "operationId": "getConversationHistory",
        "summary": "Recuperar histórico de conversas",
        "description": "Busca conversas anteriores sobre um tópico específico",
        "requestBody": {
          "required": true,
          "content": {
            "application/json": {
              "schema": {
                "type": "object",
                "properties": {
                  "topic": {
                    "type": "string",
                    "description": "Tópico da conversa"
                  },
                  "limit": {
                    "type": "integer",
                    "description": "Número de conversas (padrão: 10)",
                    "default": 10
                  }
                },
                "required": ["topic"]
              }
            }
          }
        },
        "responses": {
          "200": {
            "description": "Histórico de conversas",
            "content": {
              "application/json": {
                "schema": {
                  "type": "object"
                }
              }
            }
          }
        }
      }
    }
  }
}
```

### **5.2 - Authentication**

1. Em **"Authentication"**, selecione **"API Key"**
2. **Auth Type:** API Key
3. **API Key:** `darwin_qC5uq4-QzckXFhXT_B-ms4AfeK0xodjaKI5-5Hos8S0`
4. **Auth Header Name:** `Authorization`
5. **Custom Header Value:** `Bearer {API_KEY}`

**OU** se não funcionar, use:
- **Auth Type:** None (sem autenticação por enquanto)

---

## 📋 PASSO 6: Testar as Actions

Ainda na página de Actions:

1. Clique em **"Test"** ao lado de cada ação
2. **Para searchContext:**
   - Query: `"biomaterials"`
   - Top_k: `5`
3. Clique em **"Test"**

**Resultado esperado:**
```json
{
  "results": [...],
  "total_results": 3,
  "query": "biomaterials"
}
```

✅ **Se funcionou:** Prossiga para o Passo 7
❌ **Se erro 404:** Verifique a URL do servidor: `https://api.agourakis.med.br/api/v1`
❌ **Se erro 401:** Verifique o token de API

---

## 📋 PASSO 7: Configurações Adicionais

### **Capabilities (Capacidades):**
- [ ] ✅ **Web Browsing** (navegação web)
- [ ] ✅ **DALL·E Image Generation** (se quiser)
- [ ] ✅ **Code Interpreter** (se quiser)

### **Additional Settings:**
- **Use conversation data:** **OFF** (para privacidade)

---

## 📋 PASSO 8: Salvar e Publicar

1. Clique em **"Save"** (Salvar) no canto superior direito
2. Escolha a visibilidade:
   - **"Only me"** (Só eu) - Recomendado
   - **"Anyone with a link"** (Qualquer um com o link)
   - **"Public"** (Público)
3. Clique em **"Confirm"** ou **"Create"**

---

## 📋 PASSO 9: Testar o Custom GPT

1. Após salvar, você será redirecionado para a conversa com seu Custom GPT
2. Teste com estas perguntas:

### **Teste 1: Busca Simples**
```
Busque conversas sobre "scaffold porosity"
```

**Resultado esperado:**
- Lista de conversas encontradas
- Trechos relevantes
- Datas e plataformas

### **Teste 2: Histórico por Tópico**
```
Mostre meu histórico de conversas sobre biomaterials
```

**Resultado esperado:**
- Lista de conversas sobre biomateriais
- Títulos e datas
- Resumos

### **Teste 3: Busca com Filtro**
```
Procure discussões sobre neuroplasticidade nas conversas do Claude
```

---

## 🎯 Exemplos de Uso

### **Pesquisa Científica:**
```
Busque todas as vezes que discuti "bone regeneration" e "growth factors"
```

### **Revisão de Literatura:**
```
O que já aprendi sobre metodologias de síntese de scaffolds?
```

### **Preparação de Artigo:**
```
Encontre insights sobre porosity optimization que discuti nos últimos 3 meses
```

### **Continuidade de Projetos:**
```
Qual foi minha última discussão sobre o projeto de cartilage repair?
```

---

## 🐛 Troubleshooting

### **Problema: "Action failed to execute"**

**Solução:**
1. Verifique se o backend está acessível:
   ```bash
   curl https://api.agourakis.med.br/health
   ```
2. Verifique se a URL no schema está correta
3. Tente remover a autenticação (Auth Type: None)

### **Problema: "Invalid API endpoint"**

**Solução:**
Verifique se a URL no schema está exatamente assim:
```
"url": "https://api.agourakis.med.br/api/v1"
```

### **Problema: "No results found"**

**Solução:**
Pode não haver conversas salvas. Salve algumas primeiro:

```bash
cd /home/agourakis82/workspace/kec-biomaterials-scaffolds/darwin/scripts
python3 save_conversation.py
```

### **Problema: Token expirado**

**Solução:**
Crie um novo token:

```bash
# Login
curl -X POST http://localhost:8091/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username":"agourakis","password":"medresearch"}'

# Criar token
curl -X POST http://localhost:8091/api/v1/auth/tokens \
  -H "Authorization: Bearer SEU-JWT" \
  -d '{"name":"Custom GPT","expires_in_days":365}'
```

Atualize o token nas Actions do GPT.

---

## 📊 Comparação: Custom GPT vs Claude MCP

| Característica | Custom GPT | Claude MCP |
|----------------|------------|------------|
| **Plataforma** | ChatGPT Web | Claude Desktop |
| **Configuração** | Via interface web | Arquivo JSON |
| **Acesso** | Qualquer navegador | Desktop app |
| **Autenticação** | API Key nas Actions | Token no config |
| **Ferramentas** | 2 (search, history) | 3 (search, save, list) |
| **Persistência** | Apenas online | Offline também |

**Recomendação:** Configure **ambos** para ter acesso em qualquer plataforma!

---

## ✅ Checklist Final

Verifique se completou:

- [ ] Backend rodando e acessível via https://api.agourakis.med.br
- [ ] Custom GPT criado no ChatGPT
- [ ] Actions configuradas (search, history)
- [ ] API Key adicionada (se necessário)
- [ ] Testes realizados com sucesso
- [ ] GPT salvo com visibilidade "Only me"
- [ ] Teste de busca funcionou
- [ ] Teste de histórico funcionou

---

## 🎉 Próximos Passos

Agora que seu Custom GPT está configurado:

1. **Salve conversas importantes** usando scripts Python
2. **Use o GPT regularmente** para aproveitar a memória contínua
3. **Refine as instruções** se necessário
4. **Adicione mais conversation starters** personalizados

---

## 📞 Suporte

**Dúvidas?**
- Documentação completa: `docs/integrations/CUSTOM_GPT_SETUP.md`
- API Docs: https://api.agourakis.med.br/docs
- Test endpoint: https://api.agourakis.med.br/api/v1/custom-gpt/health
- Email: contato@agourakis.med.br

---

## 🔗 Links Úteis

- **ChatGPT:** https://chat.openai.com/
- **Explorar GPTs:** https://chat.openai.com/gpts
- **Criar GPT:** https://chat.openai.com/gpts/editor
- **API DARWIN:** https://api.agourakis.med.br/docs

---

**Data:** 2025-09-30
**Versão:** 1.0.0
**Status:** ✅ Testado e Funcionando
