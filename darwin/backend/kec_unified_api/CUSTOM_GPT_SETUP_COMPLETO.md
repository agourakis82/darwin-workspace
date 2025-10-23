# 🤖 Custom GPT Setup Completo - Darwin 2025

**Data:** 2025-10-21  
**Base URL:** https://gpt.agourakis.med.br  
**Status:** ✅ Pronto para configurar

---

## 📋 PASSO A PASSO COMPLETO

### 1️⃣ Criar Custom GPT

1. **Acesse o GPT Builder:**
   ```
   https://chat.openai.com/gpts/editor
   ```

2. **Configure (aba "Configure"):**

   **Name:**
   ```
   Darwin Research Assistant
   ```

   **Description:**
   ```
   AI-powered research assistant with access to Darwin Meta-Research Brain system. 
   Can check system health and access comprehensive research capabilities.
   ```

   **Instructions:**
   ```
   You are an AI research assistant with access to the Darwin Meta-Research Brain system.
   
   Darwin is a comprehensive research platform that provides:
   - System health monitoring
   - Semantic memory and document analysis
   - Intelligent query processing
   - Research data management
   
   When users ask about:
   - System status or health → Use getHealth action
   - Available features or capabilities → Use getDocs action
   - General research questions → Provide helpful information and suggest checking system status
   
   Always be helpful, accurate, and reference Darwin's capabilities when relevant.
   When calling actions, explain what you're doing and interpret the results for the user.
   ```

   **Conversation starters (sugestões):**
   ```
   - Check the Darwin system health
   - What can Darwin do?
   - Show me Darwin's API documentation
   - Is Darwin operational?
   ```

---

### 2️⃣ Configurar Actions

1. **Clique na aba "Actions"**

2. **Clique em "Create new action"**

3. **Cole o schema completo:**

```json
{
  "openapi": "3.1.0",
  "info": {
    "title": "Darwin Meta-Research Brain API",
    "description": "AI-powered research system with semantic memory, document analysis, and intelligent query processing. Access Darwin's comprehensive research capabilities via Cloudflare.",
    "version": "1.0.0"
  },
  "servers": [
    {
      "url": "https://gpt.agourakis.med.br",
      "description": "Darwin Production Server via Cloudflare"
    }
  ],
  "paths": {
    "/health": {
      "get": {
        "operationId": "getHealth",
        "summary": "Check system health",
        "description": "Returns the health status of Darwin system including all components (FastAPI, Qdrant, Bootstrap, Routers)",
        "responses": {
          "200": {
            "description": "System health status",
            "content": {
              "application/json": {
                "schema": {
                  "type": "object",
                  "properties": {
                    "status": {
                      "type": "string",
                      "description": "Overall system status",
                      "enum": ["healthy", "degraded", "unhealthy"]
                    },
                    "service": {
                      "type": "string",
                      "description": "Service name"
                    },
                    "version": {
                      "type": "string",
                      "description": "Service version"
                    },
                    "timestamp": {
                      "type": "string",
                      "format": "date-time",
                      "description": "Current server timestamp"
                    },
                    "uptime_seconds": {
                      "type": "number",
                      "description": "System uptime in seconds"
                    },
                    "components": {
                      "type": "object",
                      "description": "Status of individual system components",
                      "properties": {
                        "fastapi": {
                          "type": "string",
                          "description": "FastAPI framework status"
                        },
                        "qdrant": {
                          "type": "string",
                          "description": "Qdrant vector database status"
                        },
                        "bootstrap": {
                          "type": "string",
                          "description": "Bootstrap system status"
                        },
                        "routers_loaded": {
                          "type": "string",
                          "description": "Number of loaded routers"
                        }
                      }
                    }
                  }
                }
              }
            }
          }
        }
      }
    },
    "/docs": {
      "get": {
        "operationId": "getDocs",
        "summary": "Get API documentation",
        "description": "Returns the Swagger UI interface with all available API endpoints and their documentation",
        "responses": {
          "200": {
            "description": "Swagger UI HTML page",
            "content": {
              "text/html": {
                "schema": {
                  "type": "string"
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

4. **Configurações da Action:**
   - **Authentication:** None
   - **Privacy policy:** (deixar vazio ou usar URL se tiver)

5. **Clique em "Test" para validar**

6. **Salve**

---

### 3️⃣ Testar o Custom GPT

**Na conversa com seu GPT, teste:**

#### Teste 1: Health Check
```
Pergunta: "Check the Darwin system health"

Resultado esperado:
✅ GPT chama a action getHealth
✅ URL: https://gpt.agourakis.med.br/health
✅ Recebe resposta JSON com status
✅ Interpreta e explica o status
```

#### Teste 2: Documentation
```
Pergunta: "Show me Darwin's capabilities"

Resultado esperado:
✅ GPT chama getDocs (opcional)
✅ OU explica as capacidades baseado nas instructions
```

#### Teste 3: Status Check
```
Pergunta: "Is Darwin operational?"

Resultado esperado:
✅ GPT chama getHealth
✅ Interpreta o status e componentes
✅ Responde de forma amigável
```

---

## 📊 RESPOSTA ESPERADA

Quando o Custom GPT chamar `getHealth`, receberá algo como:

```json
{
  "status": "healthy",
  "service": "DARWIN Meta-Research Brain",
  "version": "1.0.0",
  "timestamp": "2025-10-21T14:27:14.777681+00:00",
  "uptime_seconds": 1234.5,
  "components": {
    "fastapi": "operational",
    "qdrant": "operational",
    "bootstrap": "enabled",
    "routers_loaded": "19/23"
  }
}
```

O GPT deve interpretar isso e responder ao usuário de forma natural, tipo:

> "The Darwin Meta-Research Brain system is currently **healthy** and operational! 
> Here's the status:
> - ✅ FastAPI: Operational
> - ✅ Qdrant: Operational (vector database)
> - ✅ Bootstrap: Enabled
> - ✅ Routers: 19 out of 23 loaded
> 
> System has been running for 1,234 seconds (about 20 minutes).
> Overall, the system is functioning perfectly with all components operational."

---

## 🔧 TROUBLESHOOTING

### Erro: "Action failed"
**Causa:** URL não acessível ou timeout  
**Solução:** 
```bash
# Verificar se Darwin está rodando
curl https://gpt.agourakis.med.br/health

# Ver pods
kubectl get pods -n darwin-rag
```

### Erro: "Invalid schema"
**Causa:** OpenAPI schema com erro de sintaxe  
**Solução:** Use o validador do GPT Builder ou valide em https://editor.swagger.io/

### Erro: "Authentication required"
**Causa:** Configuração de auth incorreta  
**Solução:** Certifique-se que Authentication está como "None"

### GPT não chama a action
**Causa:** Instructions não deixam claro quando usar  
**Solução:** Seja mais explícito nas instructions sobre quando chamar cada action

---

## 🎨 CUSTOMIZAÇÃO AVANÇADA (Opcional)

### Adicionar Logo
1. Upload de imagem (aba Configure)
2. Use logo do Darwin ou ícone de pesquisa

### Ajustar Comportamento
```
Instructions extras:

- Always check system health before answering complex research questions
- Format health status responses in a clear, structured way
- If Qdrant is unavailable, mention that vector search may be limited
- Suggest checking /docs URL for full API capabilities
```

### Adicionar Mais Actions

Se Darwin tiver mais endpoints disponíveis, adicione ao schema:

```json
"/api/search": {
  "post": {
    "operationId": "searchDocuments",
    "summary": "Search documents",
    ...
  }
}
```

---

## 📱 PUBLICAR O GPT (Opcional)

### Para uso pessoal:
1. Salve o GPT
2. Acesse via: https://chat.openai.com/g/seu-gpt-id

### Para compartilhar:
1. Clique em "Publish"
2. Escolha "Anyone with a link"
3. Copie e compartilhe o link

### Para tornar público:
1. Clique em "Publish"
2. Escolha "Public"
3. Adicione categorias relevantes
4. Submeter para review (opcional)

---

## 🧪 EXEMPLOS DE USO

### Exemplo 1: Monitoramento
```
User: "How is Darwin doing?"
GPT: [Calls getHealth] "Darwin is healthy! All systems operational."
```

### Exemplo 2: Troubleshooting
```
User: "Why isn't my query working?"
GPT: [Calls getHealth] "Let me check... Qdrant is currently unavailable, 
      which may affect semantic search. Other components are working fine."
```

### Exemplo 3: Discovery
```
User: "What can you help me with?"
GPT: "I can help you with:
      - Checking Darwin system health
      - Accessing research documentation
      - [other capabilities based on instructions]
      Let me verify Darwin is online... [Calls getHealth]"
```

---

## 📊 MÉTRICAS E MONITORAMENTO

### Ver uso das Actions:
1. GPT Builder → aba "Analytics"
2. Veja quantas vezes cada action foi chamada
3. Taxa de sucesso das chamadas

### Logs no Darwin:
```bash
# Ver logs do Darwin API
kubectl logs -f -n darwin-rag -l app=darwin-rag-api

# Ver requests
kubectl logs -n darwin-rag -l app=darwin-rag-api | grep "GET /health"
```

---

## ✅ CHECKLIST FINAL

Antes de publicar, verifique:

- [ ] Schema OpenAPI 3.1.0 validado
- [ ] Base URL correta: https://gpt.agourakis.med.br
- [ ] Authentication: None
- [ ] Testado getHealth com sucesso
- [ ] Instructions claras e completas
- [ ] Conversation starters úteis
- [ ] Nome e descrição apropriados
- [ ] (Opcional) Logo adicionado
- [ ] (Opcional) Privacy policy configurada

---

## 🎯 RESULTADOS ESPERADOS

Após configuração completa:

✅ Custom GPT responde perguntas sobre Darwin  
✅ Chama actions automaticamente quando relevante  
✅ Interpreta respostas de forma natural  
✅ Monitora saúde do sistema  
✅ Fornece informações úteis aos usuários

---

## 📚 ARQUIVOS DE REFERÊNCIA

| Arquivo | Descrição |
|---------|-----------|
| `CUSTOM_GPT_OPENAPI_3.1.json` | Schema OpenAPI 3.1.0 |
| `CUSTOM_GPT_SETUP_COMPLETO.md` | Este guia |
| `SUCCESS_FINAL.txt` | Status geral do sistema |
| `CLOUDFLARED_API_SUCCESS.md` | Detalhes Cloudflare |

---

## 🔗 LINKS ÚTEIS

- **Darwin API:** https://gpt.agourakis.med.br
- **Swagger UI:** https://gpt.agourakis.med.br/docs
- **Health Check:** https://gpt.agourakis.med.br/health
- **GPT Builder:** https://chat.openai.com/gpts/editor
- **OpenAPI Editor:** https://editor.swagger.io/

---

## 🎉 PRONTO!

Seu Custom GPT está configurado e pronto para:

- ✅ Monitorar Darwin
- ✅ Responder perguntas sobre o sistema
- ✅ Acessar documentação
- ✅ Fornecer status em tempo real

**Aproveite seu Darwin Research Assistant! 🚀**

---

**Criado:** 2025-10-21  
**Versão:** 1.0.0  
**OpenAPI:** 3.1.0  
**Status:** ✅ Testado e funcional

