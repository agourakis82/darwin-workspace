# 🚀 Darwin Quick Reference Card

## 📚 **Documentação Principal**

| Arquivo | Descrição | Quando Usar |
|---------|-----------|-------------|
| **START_HERE.md** | 🎯 Guia completo setup production | **Leia primeiro!** |
| SETUP_SUMMARY.md | Resumo executivo implementação | Overview técnico |
| PRODUCTION_DEPLOYMENT_PLAN.md | Plano detalhado deploy | Deploy fase por fase |
| CUSTOM_GPT_SETUP.md | Setup ChatGPT Actions API | Integrar ChatGPT |
| IMPORT_ALL_AI_CONVERSATIONS.md | Importar conversas AI | Alimentar knowledge base |
| DISCOVERY_README.md | Discovery Engine usage | Rodar discoveries |

---

## ⚡ **Comandos Essenciais**

### **Setup Inicial (Uma Vez)**

```bash
# 1. Setup Vertex AI (30min)
cd darwin/scripts
./setup_vertex_ai_quick.sh

# 2. Configure .env
cat ~/darwin-secrets/darwin-vertex-ai.env >> ../backend/kec_unified_api/.env
nano ../backend/kec_unified_api/.env  # Add OPENAI_API_KEY, ANTHROPIC_API_KEY

# 3. Install dependencies
cd ../backend/kec_unified_api
pip install -r requirements.txt
pip install google-cloud-aiplatform

# 4. Test local
python -m app.main
# ✅ Look for: "🌟 Gemini initialized" and "🤖 6 agents"
```

### **Rodar Localmente (Dev)**

```bash
cd darwin/backend/kec_unified_api
python -m app.main

# Backend: http://localhost:8091
# Health: http://localhost:8091/health
# Docs: http://localhost:8091/docs
```

### **Deploy Production**

```bash
# Seguir START_HERE.md Fase 2-3
# Resultado: /opt/darwin com systemd services
```

### **Gerenciar Services (Production)**

```bash
# Status
systemctl status darwin-*

# Restart all
sudo systemctl restart darwin-backend darwin-frontend

# Logs
sudo journalctl -u darwin-backend -f
tail -f /opt/darwin/logs/backend/darwin.log

# Stop/Start
sudo systemctl stop darwin-backend
sudo systemctl start darwin-backend
```

---

## 🧪 **Testar Discovery**

### **Request Básico**

```bash
curl -X POST http://localhost:8091/api/v1/discovery/run \
  -H "Content-Type: application/json" \
  -d '{
    "domain": "biomaterials",
    "objective": "Find optimal scaffold porosity for bone regeneration",
    "constraints": ["biocompatible"],
    "metrics": ["cell_adhesion"]
  }'
```

### **Request com Gemini**

```bash
curl -X POST http://localhost:8091/api/v1/discovery/run \
  -H "Content-Type: application/json" \
  -d '{
    "domain": "biomaterials",
    "objective": "Develop clinically translatable scaffold for cartilage repair",
    "constraints": ["FDA approvable", "cost < $100/unit"],
    "metrics": ["chondrocyte_viability", "GAG_production"],
    "agent_config": {
      "enable_gpt4": true,
      "enable_claude": true,
      "enable_gemini": true,
      "enable_ollama": true
    }
  }' | jq
```

### **Check Status/Results**

```bash
# Get discovery_id from response above
DISCOVERY_ID="uuid-abc123"

# Status
curl http://localhost:8091/api/v1/discovery/status/$DISCOVERY_ID | jq

# Results
curl http://localhost:8091/api/v1/discovery/results/$DISCOVERY_ID | jq

# AI-Use Statement
curl http://localhost:8091/api/v1/discovery/ai-use-statement/$DISCOVERY_ID | jq
```

---

## 📥 **Importar Conversas**

### **ChatGPT**

```bash
# Export oficial
cd darwin/scripts
python import_manual_research.py chatgpt ~/Downloads/conversations.json
```

### **Claude**

```bash
# Download markdown
python import_manual_research.py claude ~/claude_conversation.md
```

### **Grok / Gemini / Perplexity**

```bash
# Copy-paste conversation to .txt
python import_manual_research.py grok ~/grok_chat.txt
python import_manual_research.py gemini ~/gemini_chat.txt
python import_manual_research.py perplexity ~/perplexity_chat.txt
```

### **Batch Import**

```bash
# Múltiplas conversas em pasta
python import_manual_research.py batch ~/conversations_folder/
```

---

## 🔍 **Buscar Knowledge Base**

### **Busca Simples**

```bash
curl -X POST http://localhost:8091/api/v1/custom-gpt/search \
  -H "Content-Type: application/json" \
  -d '{
    "query": "scaffold porosity optimization",
    "top_k": 10
  }' | jq
```

### **Busca Filtrada**

```bash
# Por plataforma
curl -X POST http://localhost:8091/api/v1/custom-gpt/search \
  -d '{
    "query": "consciousness mechanisms",
    "platforms": ["ChatGPT", "Claude"],
    "top_k": 20
  }' | jq

# Por domínio
curl -X POST http://localhost:8091/api/v1/custom-gpt/search \
  -d '{
    "query": "neural regeneration",
    "domains": ["neuroscience", "biomaterials"]
  }' | jq
```

### **Conversation History**

```bash
curl -X POST http://localhost:8091/api/v1/custom-gpt/conversation-history \
  -d '{
    "topic": "meaning of life",
    "limit": 50
  }' | jq
```

---

## 🔧 **Troubleshooting Rápido**

### **Gemini não disponível**

```bash
# Check vars
echo $GOOGLE_CLOUD_PROJECT
echo $GOOGLE_APPLICATION_CREDENTIALS

# Test
python3 - <<EOF
import vertexai
from vertexai.generative_models import GenerativeModel
vertexai.init(project="your-project", location="us-central1")
print(GenerativeModel("gemini-1.5-pro").generate_content("Test").text)
EOF
```

### **Backend não inicia**

```bash
# Ver erro
tail -f logs/darwin.log

# Check dependencies
pip list | grep -E "openai|anthropic|google-cloud-aiplatform|fastapi"

# Reinstall
pip install -r requirements.txt --force-reinstall
```

### **Discovery failing**

```bash
# Ver logs
grep "discovery" logs/darwin.log | tail -20

# Test individual agents
curl http://localhost:8091/health | jq '.components'
```

### **ChromaDB error**

```bash
# Check service
docker ps | grep chroma

# Restart
docker restart chromadb

# Or systemd
sudo systemctl restart darwin-chromadb
```

---

## 📊 **Endpoints Principais**

### **Core**

```bash
GET  /health                        # Health check
GET  /docs                          # OpenAPI docs
```

### **Discovery**

```bash
POST /api/v1/discovery/run          # Start discovery
GET  /api/v1/discovery/status/{id}  # Check status
GET  /api/v1/discovery/results/{id} # Get results
GET  /api/v1/discovery/ai-use-statement/{id}
```

### **Custom GPT**

```bash
POST /api/v1/custom-gpt/search               # Search knowledge base
POST /api/v1/custom-gpt/conversation-history # Get history
GET  /api/v1/custom-gpt/stats                # KB stats
GET  /api/v1/custom-gpt/health               # Health
```

### **RAG++**

```bash
POST /api/v1/rag-plus/documents     # Upload document
POST /api/v1/rag-plus/search        # Search
GET  /api/v1/rag-plus/stats         # Stats
```

---

## 🎯 **Agents Disponíveis**

| Agent | Model | Provider | Cost/1M tokens (output) | Enable Flag |
|-------|-------|----------|------------------------|-------------|
| GPT-4 | gpt-4-turbo-preview | OpenAI | $30 | `enable_gpt4=true` |
| Claude | claude-3-5-sonnet | Anthropic | $15 | `enable_claude=true` |
| **Gemini** | **gemini-1.5-pro / med-gemini** | **Google Vertex AI** | **$10.50** | `enable_gemini=true` |
| Ollama 1 | llama3 | Local | Free | `enable_ollama=true` |
| Ollama 2 | mistral | Local | Free | `enable_ollama=true` |
| o3 | o3-mini | OpenAI | ~$60 | `enable_o3=false` (expensive!) |

---

## 💰 **Custos por Discovery**

### **Configuração Econômica:**
- Ollama (llama3 + mistral): Free
- Gemini 1.5 Pro: ~$0.30
- **Total: ~$0.30**

### **Configuração Balanceada:**
- GPT-4: ~$0.40
- Claude: ~$0.20
- Gemini: ~$0.30
- Ollama: Free
- **Total: ~$0.90**

### **Configuração Premium (com o3):**
- Todos acima + o3: ~$2.50
- **Só usar para discoveries críticos!**

---

## 🔐 **Variáveis Ambiente Essenciais**

```bash
# OpenAI
OPENAI_API_KEY=sk-...

# Anthropic
ANTHROPIC_API_KEY=sk-ant-...

# Google Cloud / Vertex AI
GOOGLE_CLOUD_PROJECT=darwin-biomaterials-prod
GOOGLE_APPLICATION_CREDENTIALS=/path/to/vertex-ai-key.json
VERTEX_AI_LOCATION=us-central1

# ChromaDB
CHROMA_HOST=localhost
CHROMA_PORT=8000

# Ollama
OLLAMA_HOST=http://localhost:11434
```

---

## 📂 **Estrutura Production**

```
/opt/darwin/
├── backend/
│   ├── venv/              # Python env
│   ├── app/               # Darwin code
│   └── .env.production    # Config
├── frontend/
│   ├── .next/             # Next.js build
│   └── .env.production
├── data/
│   ├── chromadb/          # Vector DB
│   └── redis/             # Cache
├── secrets/
│   └── vertex-ai-key.json # GCP credentials
└── logs/
    ├── backend/
    └── frontend/
```

---

## ⚡ **3-Command Quickstart**

```bash
# 1. Setup
cd darwin/scripts && ./setup_vertex_ai_quick.sh

# 2. Config
cat ~/darwin-secrets/darwin-vertex-ai.env >> ../backend/kec_unified_api/.env

# 3. Run
cd ../backend/kec_unified_api && python -m app.main
```

**Done!** 🚀

Backend em http://localhost:8091 com 6 AI agents rodando.

---

## 🆘 **Precisa de Ajuda?**

1. **Leia START_HERE.md** - Guia completo
2. **Check logs** - `tail -f logs/darwin.log`
3. **Test health** - `curl http://localhost:8091/health`
4. **Documentação específica** - Ver tabela acima

**Prioridade:**
1. START_HERE.md (setup completo)
2. SETUP_SUMMARY.md (overview técnico)
3. Este arquivo (quick reference)

---

**🧠 Darwin is ready to discover! 🚀💎🏥**