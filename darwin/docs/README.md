# 🧠 Darwin Meta-Research Brain

**Universal Scientific Discovery Engine** with Multi-Agent AI, Med-Gemini Integration, and Cross-Platform Memory.

> **Universal discovery system for biomaterials, neuroscience, philosophy, and medicine.**

---

## ✨ **Features**

### **🤖 Multi-Agent Discovery Engine**
- **6 AI Agents** working in ensemble:
  - GPT-4 (Generalist - OpenAI)
  - Claude 3.5 (Specialist - Anthropic)
  - **Med-Gemini/Gemini 1.5 Pro (Medical Expert - Google Vertex AI)** 🆕
  - Ollama llama3 (Explorer 1)
  - Ollama mistral (Explorer 2)
  - o3 (Contrarian - optional)
- Socratic debate for hypothesis generation
- Multi-judge evaluation (KEC metrics, domain-specific)
- Multi-level verification (empirical, formal, novelty)

### **💬 Custom GPT Integration**
- ChatGPT Actions API integration
- Cross-platform conversation memory
- Automatic context retrieval from all AI platforms
- Works in ChatGPT Web (not just desktop)

### **🔍 RAG++ Knowledge Base**
- Import conversations from ALL AI platforms:
  - ChatGPT, Claude, Grok, Gemini, Perplexity
- Vector search via ChromaDB
- Semantic cross-platform synthesis
- Paper and notes integration

### **🏥 Medical Expertise (Med-Gemini)**
- Specialized medical/biomaterials knowledge
- Clinical translatability assessment
- Biocompatibility analysis
- FDA/regulatory considerations
- Fallback to Gemini 1.5 Pro if Med-Gemini unavailable

### **📊 Production-Ready**
- Systemd services (auto-start on boot)
- Centralized logging
- Health monitoring
- Docker-based dependencies (ChromaDB, Redis, Ollama)
- Environment-based configuration

---

## 🚀 **Quick Start**

### **Prerequisites**
- Python 3.11+
- Node.js 18+
- Docker & Docker Compose
- GCP account (for Vertex AI/Med-Gemini)
- API keys: OpenAI, Anthropic

### **3-Command Setup (Local)**

```bash
# 1. Setup Vertex AI
cd darwin/scripts
./setup_vertex_ai_quick.sh

# 2. Configure environment
cat ~/darwin-secrets/darwin-vertex-ai.env >> backend/kec_unified_api/.env
echo "OPENAI_API_KEY=sk-..." >> backend/kec_unified_api/.env
echo "ANTHROPIC_API_KEY=sk-ant-..." >> backend/kec_unified_api/.env

# 3. Run Darwin
cd backend/kec_unified_api
pip install -r requirements.txt
pip install google-cloud-aiplatform
python -m app.main

# ✅ Backend running at http://localhost:8091
```

### **Test Discovery**

```bash
curl -X POST http://localhost:8091/api/v1/discovery/run \
  -H "Content-Type: application/json" \
  -d '{
    "domain": "biomaterials",
    "objective": "Find optimal scaffold porosity for bone regeneration",
    "constraints": ["biocompatible"],
    "metrics": ["cell_adhesion"],
    "agent_config": {
      "enable_gemini": true
    }
  }'
```

---

## 📚 **Documentation**

| Document | Description |
|----------|-------------|
| **[START_HERE.md](START_HERE.md)** | 🎯 Complete setup guide (read this first!) |
| [QUICK_REFERENCE.md](QUICK_REFERENCE.md) | ⚡ Quick command reference |
| [SETUP_SUMMARY.md](SETUP_SUMMARY.md) | 📊 Implementation summary |
| [PRODUCTION_DEPLOYMENT_PLAN.md](PRODUCTION_DEPLOYMENT_PLAN.md) | 🏗️ Production deployment plan |
| [CUSTOM_GPT_SETUP.md](CUSTOM_GPT_SETUP.md) | 💬 Custom GPT integration guide |
| [IMPORT_ALL_AI_CONVERSATIONS.md](IMPORT_ALL_AI_CONVERSATIONS.md) | 📥 Import AI conversations |
| [DISCOVERY_README.md](DISCOVERY_README.md) | 🧪 Discovery Engine usage |

---

## 🏗️ **Architecture**

```
Darwin
├── Backend (FastAPI)
│   ├── Discovery Engine
│   │   ├── Multi-Agent Orchestrator (6 agents)
│   │   ├── Judges (KEC, domain-specific)
│   │   └── Verifiers (empirical, formal)
│   ├── RAG++ (knowledge base)
│   ├── Custom GPT API
│   └── KEC Metrics
├── Frontend (Next.js)
├── Data Layer
│   ├── ChromaDB (vector search)
│   ├── Redis (cache)
│   └── Ollama (local LLMs)
└── External Services
    ├── OpenAI (GPT-4, o3)
    ├── Anthropic (Claude)
    └── Google Vertex AI (Gemini, Med-Gemini)
```

---

## 🛠️ **Tech Stack**

**Backend:**
- FastAPI (Python 3.11)
- JAX (ultra-performance computing)
- OpenAI API
- Anthropic API
- Google Vertex AI
- ChromaDB (vector database)
- Redis (cache)

**Frontend:**
- Next.js 14
- React
- TypeScript
- Tailwind CSS

**Infrastructure:**
- Docker & Docker Compose
- Systemd (production services)
- GCP (Vertex AI, optional BigQuery)

**AI Models:**
- OpenAI: gpt-4-turbo-preview, o3-mini
- Anthropic: claude-3-5-sonnet
- Google: gemini-1.5-pro, med-gemini-1.5-pro
- Ollama: llama3, mistral, deepseek-coder

---

## 📊 **Endpoints**

### **Discovery**
```
POST   /api/v1/discovery/run                # Start discovery
GET    /api/v1/discovery/status/{id}        # Check status
GET    /api/v1/discovery/results/{id}       # Get results
GET    /api/v1/discovery/ai-use-statement/{id}
```

### **Custom GPT**
```
POST   /api/v1/custom-gpt/search            # Search knowledge base
POST   /api/v1/custom-gpt/conversation-history
GET    /api/v1/custom-gpt/stats
GET    /api/v1/custom-gpt/health
```

### **RAG++**
```
POST   /api/v1/rag-plus/documents           # Upload document
POST   /api/v1/rag-plus/search              # Search
GET    /api/v1/rag-plus/stats
```

### **KEC Metrics**
```
POST   /api/v1/kec-metrics/calculate        # Calculate KEC metrics
GET    /api/v1/kec-metrics/health
```

Full API docs: http://localhost:8091/docs

---

## 💰 **Costs**

### **Per Discovery (5 hypotheses, 6 agents):**

**Economical:**
- Ollama (llama3 + mistral): Free
- Gemini 1.5 Pro: ~$0.30
- **Total: ~$0.30**

**Balanced:**
- GPT-4: ~$0.40
- Claude: ~$0.20
- Gemini: ~$0.30
- Ollama: Free
- **Total: ~$0.90**

**Premium (with o3):**
- All above + o3: ~$2.50

---

## 🧪 **Example Discovery**

```bash
curl -X POST http://localhost:8091/api/v1/discovery/run \
  -H "Content-Type: application/json" \
  -d '{
    "domain": "biomaterials",
    "objective": "Develop clinically translatable scaffold for cartilage repair",
    "constraints": [
      "FDA approvable materials",
      "biocompatible",
      "cost < $100/unit"
    ],
    "metrics": [
      "chondrocyte_viability",
      "GAG_production",
      "mechanical_integrity"
    ],
    "agent_config": {
      "enable_gpt4": true,
      "enable_claude": true,
      "enable_gemini": true,
      "enable_ollama": true
    }
  }'
```

**Output:**
```json
{
  "discovery_id": "550e8400-e29b-41d4-a716-446655440000",
  "status": "running",
  "agents_used": 6,
  "models": [
    "gpt-4-turbo-preview",
    "claude-3-5-sonnet",
    "gemini-1.5-pro",
    "llama3",
    "mistral"
  ],
  "estimated_time_minutes": 5
}
```

Check results:
```bash
curl http://localhost:8091/api/v1/discovery/results/550e8400-e29b-41d4-a716-446655440000 | jq
```

---

## 🗂️ **Project Structure**

```
darwin/
├── backend/kec_unified_api/
│   ├── app/
│   │   ├── domains/discovery/       # Discovery Engine
│   │   │   ├── agents/             # Multi-agent orchestrator
│   │   │   ├── judges/             # Evaluation judges
│   │   │   ├── verifiers/          # Verification layer
│   │   │   └── domains/            # Domain adapters
│   │   ├── routers/
│   │   │   ├── discovery.py        # Discovery API
│   │   │   ├── custom_gpt.py       # Custom GPT API
│   │   │   └── rag_plus.py         # RAG++ API
│   │   ├── services/
│   │   │   ├── rag_engine.py       # RAG++ engine
│   │   │   ├── vertex_ai_client.py # Vertex AI client
│   │   │   └── bigquery_client.py  # BigQuery client
│   │   └── performance/
│   │       └── jax_kec_engine.py   # JAX KEC metrics
│   ├── requirements.txt
│   └── .env
├── frontend/ui/                     # Next.js frontend
├── scripts/
│   ├── setup_vertex_ai_quick.sh    # Vertex AI setup
│   ├── import_manual_research.py   # Import conversations
│   └── ingest_knowledge.py         # Import papers
├── docs/                            # Documentation
├── START_HERE.md                    # Main guide
├── QUICK_REFERENCE.md               # Quick reference
├── SETUP_SUMMARY.md                 # Implementation summary
└── README.md                        # This file
```

---

## 🔧 **Development**

### **Setup Dev Environment**

```bash
# Backend
cd backend/kec_unified_api
python -m venv venv
source venv/bin/activate  # or `venv\Scripts\activate` on Windows
pip install -r requirements.txt
pip install -r requirements-dev.txt  # Testing tools

# Frontend
cd frontend/ui
npm install
```

### **Run Tests**

```bash
# Backend tests
cd backend/kec_unified_api
pytest

# Frontend tests
cd frontend/ui
npm test
```

### **Linting**

```bash
# Backend
black app/
flake8 app/

# Frontend
npm run lint
```

---

## 🚀 **Production Deployment**

See [PRODUCTION_DEPLOYMENT_PLAN.md](PRODUCTION_DEPLOYMENT_PLAN.md) for complete guide.

**Quick version:**
```bash
# 1. Setup Vertex AI
cd scripts && ./setup_vertex_ai_quick.sh

# 2. Deploy to /opt/darwin
# Follow START_HERE.md Fase 2-3

# 3. Configure systemd services
# Follow START_HERE.md Fase 3

# 4. Start services
sudo systemctl start darwin-chromadb darwin-redis darwin-backend darwin-frontend
```

**Production structure:**
```
/opt/darwin/
├── backend/        # FastAPI + venv
├── frontend/       # Next.js build
├── data/          # ChromaDB + Redis
├── secrets/       # GCP keys
└── logs/          # Centralized logs
```

---

## 📥 **Import AI Conversations**

```bash
# ChatGPT
python scripts/import_manual_research.py chatgpt ~/Downloads/conversations.json

# Claude
python scripts/import_manual_research.py claude ~/claude_conversation.md

# Grok
python scripts/import_manual_research.py grok ~/grok_chat.txt

# Gemini
python scripts/import_manual_research.py gemini ~/gemini_chat.txt

# Batch import
python scripts/import_manual_research.py batch ~/conversations_folder/
```

See [IMPORT_ALL_AI_CONVERSATIONS.md](IMPORT_ALL_AI_CONVERSATIONS.md) for details.

---

## 💬 **Custom GPT Integration**

1. Follow [CUSTOM_GPT_SETUP.md](CUSTOM_GPT_SETUP.md)
2. Create Custom GPT in ChatGPT
3. Configure Actions pointing to Darwin API
4. Test: ChatGPT now has memory of ALL your AI conversations!

---

## 🔐 **Environment Variables**

Required `.env` file:

```bash
# OpenAI
OPENAI_API_KEY=sk-...

# Anthropic
ANTHROPIC_API_KEY=sk-ant-...

# Google Cloud / Vertex AI
GOOGLE_CLOUD_PROJECT=your-project-id
GOOGLE_APPLICATION_CREDENTIALS=/path/to/vertex-ai-key.json
VERTEX_AI_LOCATION=us-central1

# ChromaDB
CHROMA_HOST=localhost
CHROMA_PORT=8000

# Redis
REDIS_HOST=localhost
REDIS_PORT=6379

# Ollama
OLLAMA_HOST=http://localhost:11434
```

---

## 🆘 **Troubleshooting**

See [QUICK_REFERENCE.md](QUICK_REFERENCE.md) for common issues and solutions.

**Quick checks:**
```bash
# Health check
curl http://localhost:8091/health | jq

# Logs
tail -f logs/darwin.log

# Test Vertex AI
python -c "import vertexai; from vertexai.generative_models import GenerativeModel; vertexai.init(project='your-project'); print(GenerativeModel('gemini-1.5-pro').generate_content('test').text)"
```

---

## 📜 **License**

MIT License - See [LICENSE](LICENSE) file

---

## 🙏 **Acknowledgments**

- OpenAI (GPT-4, o3)
- Anthropic (Claude)
- Google (Gemini, Med-Gemini, Vertex AI)
- Meta (Llama)
- Mistral AI
- ChromaDB team
- FastAPI, Next.js, JAX communities

---

## 📞 **Contact**

For questions or issues:
1. Check [documentation](START_HERE.md)
2. Review [troubleshooting](QUICK_REFERENCE.md#troubleshooting)
3. Open an issue on GitHub

---

**🧠 Darwin Meta-Research Brain - Discover the Undiscovered! 🚀💎🏥**

---

**Version:** 1.0.0
**Last Updated:** 2025-01-30
**Status:** Production Ready ✅