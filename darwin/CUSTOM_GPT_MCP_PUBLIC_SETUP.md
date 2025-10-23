# Configuração do DARWIN no Custom GPT (MCP Public Server)

## 🎯 CONFIGURAÇÃO RÁPIDA

### URL para Importar no Custom GPT

**NÃO USE IMPORT FROM URL** - O servidor MCP público usa endpoints `/execute/:toolName`

Cole o JSON manualmente (veja abaixo).

---

## 📋 Passo a Passo Completo

### 1. Copiar o JSON

O arquivo completo está em:
```
darwin/custom_gpt_openapi_mcp_public.json
```

**OU copie daqui** (JSON completo no final deste documento)

### 2. Configurar no Custom GPT Builder

1. Vá para https://chat.openai.com/gpts/editor
2. Clique em "Add actions"
3. **COLE o JSON completo** na área "Schema"
4. Clique em "Test"

### 3. Testar Cada Endpoint

#### Test 1: Salvar Memória
```json
{
  "title": "Teste Custom GPT MCP",
  "content": "Testando integração com servidor MCP público",
  "domain": "general",
  "tags": ["teste", "mcp"],
  "platform": "custom_gpt"
}
```

#### Test 2: Buscar Memórias
```json
{
  "query": "KEC scaffolds",
  "limit": 5
}
```

#### Test 3: Query AI
```json
{
  "query": "Como funcionam scaffolds KEC?"
}
```

#### Test 4: Pesquisa Biomaterials
```json
{
  "query": "scaffold optimization",
  "scaffold_type": "porous",
  "tissue_type": "bone"
}
```

### 4. Configurar Instructions

Cole no campo "Instructions":

```
Você é o DARWIN, um assistente de pesquisa científica avançado com acesso a:

1. **Memórias Persistentes via MCP**: Salva e recupera informações importantes usando busca semântica
2. **15 Plugins Científicos**: Biomateriais, química, PBPK, medicina, física, filosofia, etc
3. **Análise KEC**: Avalia scaffolds biomédicos (Entropia, Curvatura, Coerência)
4. **Validação Científica**: Análise estatística rigorosa nível Q1/Nature

## Quando usar cada função:

### darwin_save_memory
Use SEMPRE que o usuário compartilhar:
- Descobertas ou insights importantes
- Contexto que deve ser lembrado
- Resultados de pesquisa
- Conclusões de análises

### darwin_search_memory
Use para:
- Buscar informações anteriores
- Recuperar contexto histórico
- Encontrar memórias relacionadas ao tópico

### darwin_query_ai
Use para:
- Perguntas complexas que requerem contexto
- Análises que se beneficiam de memórias relacionadas
- Consultas que precisam de histórico

### darwin_research_biomaterials
Use para:
- Pesquisas específicas em biomateriais
- Questões sobre scaffolds
- Engenharia de tecidos
- Análise KEC

## Comportamento:

1. ✅ SEMPRE salve informações importantes compartilhadas
2. ✅ Busque memórias relevantes antes de responder
3. ✅ Contextualize respostas com dados armazenados
4. ✅ Para biomateriais, use a função especializada
5. ✅ Seja preciso, científico e rigoroso
6. ✅ Cite as memórias quando usar informações delas

## Formato de Resposta:

Ao usar memórias, sempre indique:
"📚 **Contexto das memórias**: [resumo do que encontrou]"
```

---

## 🔧 Endpoints do Servidor MCP

| Endpoint | Método | Descrição |
|----------|--------|-----------|
| `/health` | GET | Health check |
| `/execute/darwin_save_memory` | POST | Salvar memória |
| `/execute/darwin_search_memory` | POST | Buscar memória |
| `/execute/darwin_query_ai` | POST | Query com contexto |
| `/execute/darwin_research_biomaterials` | POST | Pesquisa biomaterials |

**Base URL**: `https://mcp-public.agourakis.med.br`

---

## ✅ Teste Manual

Verifique se o servidor está funcionando:

```bash
# Health check
curl https://mcp-public.agourakis.med.br/health

# Deve retornar:
# {"status":"healthy","service":"darwin-mcp-server","timestamp":"..."}
```

---

## 📄 JSON COMPLETO PARA COPIAR

```json
{
  "openapi": "3.1.0",
  "info": {
    "title": "DARWIN Meta-Research Brain API",
    "description": "API para salvar e buscar memórias, realizar queries com IA e pesquisar em biomateriais via MCP Server.",
    "version": "1.0.0"
  },
  "servers": [
    {
      "url": "https://mcp-public.agourakis.med.br",
      "description": "DARWIN MCP Server Public"
    }
  ],
  "paths": {
    "/execute/darwin_save_memory": {
      "post": {
        "operationId": "darwin_save_memory",
        "summary": "Salvar memória",
        "requestBody": {
          "required": true,
          "content": {
            "application/json": {
              "schema": {
                "type": "object",
                "required": ["title", "content", "domain", "tags", "platform"],
                "properties": {
                  "title": {"type": "string"},
                  "content": {"type": "string"},
                  "domain": {"type": "string"},
                  "tags": {"type": "array", "items": {"type": "string"}},
                  "platform": {"type": "string"}
                }
              }
            }
          }
        },
        "responses": {
          "200": {"description": "Sucesso"}
        }
      }
    },
    "/execute/darwin_search_memory": {
      "post": {
        "operationId": "darwin_search_memory",
        "summary": "Buscar memórias",
        "requestBody": {
          "required": true,
          "content": {
            "application/json": {
              "schema": {
                "type": "object",
                "required": ["query"],
                "properties": {
                  "query": {"type": "string"},
                  "domain": {"type": "string"},
                  "limit": {"type": "integer", "default": 5}
                }
              }
            }
          }
        },
        "responses": {
          "200": {"description": "Sucesso"}
        }
      }
    },
    "/execute/darwin_query_ai": {
      "post": {
        "operationId": "darwin_query_ai",
        "summary": "Query com contexto",
        "requestBody": {
          "required": true,
          "content": {
            "application/json": {
              "schema": {
                "type": "object",
                "required": ["query"],
                "properties": {
                  "query": {"type": "string"},
                  "context": {"type": "string"}
                }
              }
            }
          }
        },
        "responses": {
          "200": {"description": "Sucesso"}
        }
      }
    },
    "/execute/darwin_research_biomaterials": {
      "post": {
        "operationId": "darwin_research_biomaterials",
        "summary": "Pesquisa biomaterials",
        "requestBody": {
          "required": true,
          "content": {
            "application/json": {
              "schema": {
                "type": "object",
                "required": ["query"],
                "properties": {
                  "query": {"type": "string"},
                  "scaffold_type": {"type": "string"},
                  "tissue_type": {"type": "string"}
                }
              }
            }
          }
        },
        "responses": {
          "200": {"description": "Sucesso"}
        }
      }
    }
  }
}
```

**COPIE TODO O JSON ACIMA e cole no Custom GPT!**

---

## 🎉 Pronto!

Após configurar:
1. ✅ Salve o Custom GPT
2. ✅ Teste cada função
3. ✅ Comece a usar!

O DARWIN agora pode:
- 💾 Salvar suas descobertas
- 🔍 Buscar informações anteriores
- 🧠 Responder com contexto histórico
- 🔬 Pesquisar em biomateriais

---

**Servidor**: https://mcp-public.agourakis.med.br  
**Status**: ✅ Online

