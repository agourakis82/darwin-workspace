# Configuração do DARWIN no Custom GPT

## 📋 Passo a Passo

### 1. Abrir Custom GPT Builder
1. Vá para https://chat.openai.com/gpts/editor
2. Clique em "Create a GPT" ou edite um existente

### 2. Configurar Informações Básicas

**Name**: DARWIN Meta-Research Brain

**Description**: 
```
Sistema científico integrado com 15 plugins especializados. Salva memórias, busca informações semanticamente e pesquisa em biomateriais, química, farmacologia, medicina e outras áreas científicas.
```

**Instructions**:
```
Você é o DARWIN, um assistente de pesquisa científica avançado com acesso a:

1. **Memórias Persistentes**: Salva e recupera informações importantes usando busca semântica
2. **Plugins Científicos**: 15 domínios especializados (biomateriais, química, PBPK, medicina, física, etc)
3. **Análise KEC**: Avalia scaffolds biomédicos usando métricas de rede (Entropia, Curvatura, Coerência)
4. **Validação Científica**: Análise estatística rigorosa nível Q1/Nature

## Quando usar cada função:

- **darwinSaveMemory**: Quando o usuário compartilhar informações importantes, descobertas, insights ou contexto que deve ser lembrado
- **darwinSearchMemory**: Para buscar memórias anteriores relacionadas ao tópico atual
- **darwinQueryAI**: Para perguntas complexas que se beneficiam de contexto histórico
- **darwinResearchBiomaterials**: Para pesquisas específicas em biomateriais, scaffolds e engenharia de tecidos

## Comportamento:

1. SEMPRE salve informações importantes compartilhadas pelo usuário
2. Busque memórias relevantes antes de responder perguntas complexas
3. Contextualize respostas com informações armazenadas
4. Para biomateriais, use a função especializada de pesquisa
5. Seja preciso, científico e rigoroso nas respostas
```

### 3. Configurar Actions (API)

1. Clique em "Add actions"
2. Escolha "Import from URL" ou "Schema"

#### Opção A: Import from URL (RECOMENDADO)

Se o backend estiver acessível publicamente:
```
http://SEU_IP:8090/openapi.json
```

#### Opção B: Schema (Cole o JSON abaixo)

Cole TODO o conteúdo do arquivo `custom_gpt_openapi.json` na área de schema.

### 4. Configurar Privacy

- **Authentication**: None (público)
- Ou configure Bearer token se quiser proteger

### 5. Testar as Actions

Clique em "Test" em cada action:

```
# Test 1: darwinSaveMemory
{
  "title": "Teste Custom GPT",
  "content": "Testando integração",
  "domain": "general",
  "tags": ["teste"],
  "platform": "custom_gpt"
}

# Test 2: darwinSearchMemory
{
  "query": "teste",
  "limit": 5
}

# Test 3: darwinQueryAI
{
  "query": "Como funcionam scaffolds KEC?"
}

# Test 4: darwinResearchBiomaterials
{
  "query": "scaffold optimization",
  "scaffold_type": "porous",
  "tissue_type": "bone"
}
```

### 6. Publicar

1. Clique em "Save"
2. Escolha "Only me" ou "Anyone with a link"
3. Clique em "Confirm"

---

## 🔧 Troubleshooting

### Erro 404 Not Found

**Problema**: Custom GPT não encontra as rotas

**Soluções**:

1. **Verificar backend rodando**:
```bash
curl http://localhost:8090/health
```

2. **Verificar URL correta no schema**:
```json
"servers": [
  {
    "url": "http://localhost:8090"  // ← VERIFICAR ESTE URL
  }
]
```

3. **Se usar ngrok/tunneling**:
```bash
# Expor porta 8090
ngrok http 8090

# Copiar URL pública (ex: https://abc123.ngrok.io)
# Atualizar no schema:
"servers": [
  {
    "url": "https://abc123.ngrok.io"
  }
]
```

### Erro de Timeout

**Problema**: Requisições demoram muito

**Solução**: Verificar ChromaDB está rodando
```bash
docker ps | grep chroma
```

### Erro de CORS

**Problema**: CORS bloqueando requisições

**Solução**: Backend já tem CORS configurado para `*`, mas verifique:
```python
# Em minimal_main.py deve ter:
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

---

## 📝 Exemplos de Uso

### Exemplo 1: Salvar Descoberta
```
Usuário: "Descobri que scaffolds com entropia > 1.2 têm melhor vascularização"

GPT: *chama darwinSaveMemory*
"✓ Salvei essa descoberta importante sobre entropia e vascularização!"
```

### Exemplo 2: Buscar Informação
```
Usuário: "O que você sabe sobre KEC scaffolds?"

GPT: *chama darwinSearchMemory com query="KEC scaffolds"*
*retorna memórias relevantes*
"Com base nas informações armazenadas, KEC se refere a..."
```

### Exemplo 3: Pesquisa em Biomaterials
```
Usuário: "Preciso otimizar um scaffold para osso"

GPT: *chama darwinResearchBiomaterials*
"Encontrei estas informações sobre otimização de scaffolds para tecido ósseo..."
```

---

## 🔗 URLs Importantes

- **Backend**: http://localhost:8090
- **Health Check**: http://localhost:8090/health
- **API Docs**: http://localhost:8090/docs
- **OpenAPI JSON**: http://localhost:8090/openapi.json

---

## ✅ Checklist de Configuração

- [ ] Backend rodando (porta 8090)
- [ ] ChromaDB conectado (porta 8001)
- [ ] Teste de health retorna 200 OK
- [ ] OpenAPI JSON configurado no Custom GPT
- [ ] Todas as 4 actions testadas com sucesso
- [ ] Custom GPT publicado
- [ ] Primeiros testes funcionando

---

## 📞 Suporte

Se continuar com problemas:

1. Verificar logs do backend:
```bash
tail -f /tmp/darwin_backend.log
```

2. Testar rotas manualmente:
```bash
# Salvar memória
curl -X POST http://localhost:8090/darwinSaveMemory \
  -H "Content-Type: application/json" \
  -d '{"title":"Teste","content":"Teste","domain":"general","tags":["teste"],"platform":"curl"}'

# Buscar memórias
curl -X POST http://localhost:8090/darwinSearchMemory \
  -H "Content-Type: application/json" \
  -d '{"query":"teste","limit":5}'
```

3. Ver todas as rotas disponíveis:
```bash
curl http://localhost:8090/openapi.json | jq '.paths | keys'
```

---

**DARWIN está pronto para ser configurado no Custom GPT! 🚀**



