# 🧠 Auto-Save Conversations to DARWIN

Sistema para salvar automaticamente conversas do Claude Code na knowledge base do DARWIN.

## 📋 Funcionalidades

- ✅ **Modo Interativo**: Interface guiada para salvar conversas manualmente
- ✅ **Importar de JSON**: Carregar conversas de arquivos estruturados
- ✅ **Quick Save**: Salvar texto rápido como conversa
- ✅ **Indexação RAG++**: Todas as conversas são indexadas no ChromaDB com embeddings
- ✅ **Busca Semântica**: Recupere conversas por similaridade de conteúdo

## 🚀 Uso Rápido

### 1. Modo Interativo (Recomendado)
```bash
cd ~/workspace/kec-biomaterials-scaffolds/darwin/scripts
python3 autosave_conversation.py
```

Você será guiado passo a passo para inserir:
- Título da conversa
- Domínio (biomaterials, neuroscience, infrastructure, general)
- Tags
- Mensagens (pares user/assistant)

### 2. Importar de Arquivo JSON
```bash
python3 autosave_conversation.py --mode file --file conversation.json
```

**Formato do JSON:**
```json
{
  "messages": [
    {"role": "user", "content": "Sua pergunta aqui"},
    {"role": "assistant", "content": "Resposta do assistente"}
  ],
  "title": "Título da Conversa",
  "domain": "biomaterials",
  "tags": ["scaffold", "porosity", "tissue-engineering"]
}
```

### 3. Quick Save (Texto Rápido)
```bash
python3 autosave_conversation.py \
  --mode quick \
  --title "Nota Rápida sobre Scaffolds" \
  --text "Scaffolds com 70% de porosidade apresentaram melhor vascularização" \
  --domain biomaterials \
  --tags "scaffold,porosity,vascularization"
```

## 🔧 Opções Avançadas

```bash
python3 autosave_conversation.py --help
```

**Argumentos:**
- `-m, --mode`: Modo (interactive, file, quick)
- `-f, --file`: Caminho para arquivo JSON
- `-t, --title`: Título da conversa
- `-d, --domain`: Domínio (default: general)
- `--tags`: Tags separadas por vírgula
- `--text`: Texto para quick save
- `--api-url`: URL da API DARWIN (default: http://127.0.0.1:8091)

## 🌐 Uso via API Pública

Se o backend estiver rodando nos domínios públicos:

```bash
python3 autosave_conversation.py \
  --mode file \
  --file my_conversation.json \
  --api-url https://api.agourakis.med.br
```

## 📊 Verificar Conversas Salvas

### Listar todas as conversas:
```bash
curl http://127.0.0.1:8091/api/v1/conversations/
```

### Buscar por domínio:
```bash
curl "http://127.0.0.1:8091/api/v1/conversations/?domain=biomaterials&limit=10"
```

### Buscar semanticamente:
```bash
curl -X POST http://127.0.0.1:8091/api/v1/conversations/search \
  -H "Content-Type: application/json" \
  -d '{
    "query": "Como otimizar porosidade de scaffolds?",
    "domain": "biomaterials",
    "limit": 5
  }'
```

### Estatísticas:
```bash
curl http://127.0.0.1:8091/api/v1/conversations/stats/summary
```

## 📁 Estrutura de Arquivos

```
darwin/scripts/
├── autosave_conversation.py      # Script principal
├── example_conversation.json     # Exemplo de formato JSON
└── save_conversation.py          # Script antigo (deprecated)
```

## 🔄 Workflow Recomendado

### Para Conversas Importantes:
1. Ao final de cada sessão do Claude Code, use o modo interativo
2. Categorize com domínio e tags apropriadas
3. Verifique se foi indexado com sucesso (retorna `indexed: true`)

### Para Notas Rápidas:
```bash
# Salvar descoberta rápida
python3 autosave_conversation.py --mode quick \
  --title "Descoberta: Biomaterial X" \
  --text "Material X demonstrou propriedades superiores..." \
  --domain biomaterials --tags "discovery,materials"
```

### Para Importação em Lote:
1. Exporte conversas do ChatGPT/Claude em JSON
2. Adapte o formato se necessário
3. Execute: `python3 autosave_conversation.py --mode file --file batch.json`

## 🧪 Exemplos Práticos

### Salvar esta conversa sobre Cloudflare:
```json
{
  "messages": [
    {
      "role": "user",
      "content": "configurei DNS para darwin.agourakis.med.br / api.agourakis.med.br / mcp.agourakis.med.br"
    },
    {
      "role": "assistant",
      "content": "Testei e configurei todos os domínios. API funcionando com tunnel, frontend iniciado na porta 3002, MCP adicionado ao ingress config."
    }
  ],
  "title": "Configuração Cloudflare Tunnel - Domínios Públicos",
  "domain": "infrastructure",
  "tags": ["cloudflare", "tunnel", "dns", "deployment"]
}
```

### Salvar pesquisa sobre scaffolds:
```json
{
  "messages": [
    {
      "role": "user",
      "content": "Qual a relação entre porosidade e propriedades mecânicas?"
    },
    {
      "role": "assistant",
      "content": "A porosidade impacta inversamente as propriedades mecânicas. Scaffolds com 70-80% de porosidade mantêm resistência adequada enquanto permitem crescimento celular."
    }
  ],
  "title": "Trade-off Porosidade vs Resistência Mecânica",
  "domain": "biomaterials",
  "tags": ["scaffold", "porosity", "mechanical-properties"]
}
```

## 🔍 Integrações Futuras

- [ ] Auto-detect Claude Code session e salvar automaticamente
- [ ] Chrome extension para salvar conversas do ChatGPT
- [ ] Webhook para Slack/Discord para notificar quando conversas são salvas
- [ ] Dashboard web para gerenciar conversas salvas
- [ ] Export para Markdown/PDF

## 🐛 Troubleshooting

### Backend não responde:
```bash
# Verificar se backend está rodando
curl http://127.0.0.1:8091/health

# Reiniciar se necessário
cd ~/workspace/kec-biomaterials-scaffolds/darwin/backend/kec_unified_api
uvicorn app.main:app --host 0.0.0.0 --port 8091
```

### ChromaDB não disponível:
```bash
# Verificar se ChromaDB está rodando
docker ps | grep chromadb

# Iniciar se necessário
docker start chromadb
```

### Erro ao indexar:
- Verifique se ChromaDB está acessível em localhost:8000
- Confirme que o embedding model foi baixado (all-MiniLM-L6-v2)

## 📚 Mais Informações

- **API Docs**: https://api.agourakis.med.br/docs
- **Frontend**: https://darwin.agourakis.med.br
- **MCP Server**: https://mcp.agourakis.med.br

---

*Última atualização: 2025-09-30*
