# 🚀 Darwin Production Setup - START HERE

**Sistema completo rodando em produção com Med-Gemini, Discovery Engine, Custom GPT, Frontend/Backend.**

---

## 📋 **O Que Você Vai Ter**

✅ **Discovery Engine** com 6 agents:
- GPT-4 (Generalist)
- Claude 3.5 (Specialist)
- **Med-Gemini/Gemini 1.5 Pro (Medical Expert)** 🆕
- Ollama llama3 (Explorer 1)
- Ollama mistral (Explorer 2)
- o3 (Contrarian) - opcional

✅ **Custom GPT Integration**: ChatGPT com memória de TODAS conversas AI

✅ **RAG++**: Knowledge base com conversas importadas

✅ **Frontend Next.js** + **Backend FastAPI**

✅ **Rodando em `/opt/darwin`** (fora do repo)

✅ **Systemd services** (auto-start no boot)

---

## ⏱️ **Tempo Total: ~2h30min**

- Fase 1 (Vertex AI): 30min
- Fase 2 (Deploy): 1h
- Fase 3 (Services): 30min
- Fase 4 (Teste): 30min

---

## 🚀 **FASE 1: Setup Vertex AI + Med-Gemini** (30 min)

### **1.1 Rodar Script Automatizado**

```bash
cd ~/workspace/kec-biomaterials-scaffolds/darwin/scripts
./setup_vertex_ai_quick.sh
```

**O script vai:**
- Criar projeto GCP (ou usar existente)
- Habilitar APIs (Vertex AI, Storage, etc)
- Criar service account
- Gerar key JSON
- Testar Gemini 1.5 Pro
- Verificar Med-Gemini (requer whitelist Google)

**Output esperado:**
```
✅ Setup complete!
✅ Vertex AI Test Successful!
🏥 Med-Gemini available!  OU  ⚠️ Med-Gemini not available (using Gemini 1.5 Pro)

📝 Add to your .env file:
GOOGLE_CLOUD_PROJECT=darwin-biomaterials-abc123
GOOGLE_APPLICATION_CREDENTIALS=/home/user/darwin-secrets/vertex-ai-key.json
VERTEX_AI_LOCATION=us-central1
```

### **1.2 Configurar .env**

```bash
# Adicionar variables ao .env
cat ~/darwin-secrets/darwin-vertex-ai.env >> ~/workspace/kec-biomaterials-scaffolds/darwin/backend/kec_unified_api/.env

# Adicionar outras keys (OpenAI, Anthropic)
echo "OPENAI_API_KEY=your-key-here" >> ~/workspace/kec-biomaterials-scaffolds/darwin/backend/kec_unified_api/.env
echo "ANTHROPIC_API_KEY=your-key-here" >> ~/workspace/kec-biomaterials-scaffolds/darwin/backend/kec_unified_api/.env
```

### **1.3 Testar Localmente**

```bash
cd ~/workspace/kec-biomaterials-scaffolds/darwin/backend/kec_unified_api

# Instalar dependência Vertex AI
pip install google-cloud-aiplatform

# Rodar Darwin
python -m app.main

# Verificar log:
# 🌟 Gemini 1.5 Pro initialized
# 🤖 MultiAgentOrchestrator initialized | agents=6 | gemini=True
```

**Testar Discovery com Gemini:**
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

**Sucesso se ver:**
- `"generated_by": "Med-Gemini/Gemini Medical Expert"`
- Hipóteses com expertise médica/biomaterials

---

## 🚀 **FASE 2: Deploy Production** (1h)

### **2.1 Criar Estrutura**

```bash
sudo mkdir -p /opt/darwin/{backend,frontend,data,secrets,config,logs}
sudo chown -R $USER:$USER /opt/darwin
mkdir -p /opt/darwin/data/{chromadb,redis,backups}
mkdir -p /opt/darwin/logs/{backend,frontend,chromadb,redis}
```

### **2.2 Copiar Backend**

```bash
cd ~/workspace/kec-biomaterials-scaffolds/darwin/backend/kec_unified_api

# Copiar código
rsync -av --exclude='__pycache__' \
          --exclude='*.pyc' \
          --exclude='.pytest_cache' \
          --exclude='venv' \
          --exclude='.env' \
          . /opt/darwin/backend/

# Criar venv production
cd /opt/darwin/backend
python3 -m venv venv
source venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt

# GCP dependencies
pip install google-cloud-aiplatform google-cloud-bigquery
```

### **2.3 Copiar Frontend**

```bash
cd ~/workspace/kec-biomaterials-scaffolds/darwin/frontend/ui

rsync -av --exclude='node_modules' \
          --exclude='.next' \
          --exclude='.env*' \
          . /opt/darwin/frontend/

cd /opt/darwin/frontend
npm install
npm run build
```

### **2.4 Copiar Secrets**

```bash
cp ~/darwin-secrets/vertex-ai-key.json /opt/darwin/secrets/
chmod 600 /opt/darwin/secrets/*.json
```

### **2.5 Configurar .env Production**

```bash
cat > /opt/darwin/backend/.env.production <<'EOF'
# Darwin Production Environment

# App
APP_NAME="Darwin Meta-Research Brain"
ENVIRONMENT="production"
DEBUG=false
API_HOST="0.0.0.0"
API_PORT=8091

# GCP / Vertex AI
GOOGLE_CLOUD_PROJECT=SEU-PROJECT-ID-AQUI
GOOGLE_APPLICATION_CREDENTIALS=/opt/darwin/secrets/vertex-ai-key.json
VERTEX_AI_LOCATION=us-central1

# OpenAI
OPENAI_API_KEY=your-openai-key-here

# Anthropic
ANTHROPIC_API_KEY=your-anthropic-key-here

# ChromaDB
CHROMA_HOST=localhost
CHROMA_PORT=8000
CHROMA_PERSIST_DIR=/opt/darwin/data/chromadb

# Redis
REDIS_HOST=localhost
REDIS_PORT=6379

# Ollama
OLLAMA_HOST=http://localhost:11434

# Logs
LOG_FILE=/opt/darwin/logs/backend/darwin.log
EOF

# Frontend .env
cat > /opt/darwin/frontend/.env.production <<'EOF'
NEXT_PUBLIC_API_URL=http://localhost:8091
EOF
```

**Editar e adicionar suas keys:**
```bash
nano /opt/darwin/backend/.env.production
# Substituir: GOOGLE_CLOUD_PROJECT, OPENAI_API_KEY, ANTHROPIC_API_KEY
```

---

## 🚀 **FASE 3: Systemd Services** (30 min)

### **3.1 ChromaDB Service**

```bash
sudo tee /etc/systemd/system/darwin-chromadb.service <<EOF
[Unit]
Description=Darwin ChromaDB
After=network.target docker.service
Wants=docker.service

[Service]
Type=simple
User=$USER
ExecStart=/usr/bin/docker run --rm --name chromadb -p 8000:8000 -v /opt/darwin/data/chromadb:/chroma/chroma chromadb/chroma:latest
Restart=always

[Install]
WantedBy=multi-user.target
EOF
```

### **3.2 Redis Service**

```bash
sudo tee /etc/systemd/system/darwin-redis.service <<EOF
[Unit]
Description=Darwin Redis
After=network.target docker.service

[Service]
Type=simple
User=$USER
ExecStart=/usr/bin/docker run --rm --name redis -p 6379:6379 redis:alpine
Restart=always

[Install]
WantedBy=multi-user.target
EOF
```

### **3.3 Backend Service**

```bash
sudo tee /etc/systemd/system/darwin-backend.service <<EOF
[Unit]
Description=Darwin Backend FastAPI
After=network.target darwin-chromadb.service darwin-redis.service

[Service]
Type=simple
User=$USER
WorkingDirectory=/opt/darwin/backend
Environment="PATH=/opt/darwin/backend/venv/bin"
EnvironmentFile=/opt/darwin/backend/.env.production
ExecStart=/opt/darwin/backend/venv/bin/python -m app.main
Restart=always
RestartSec=10
StandardOutput=append:/opt/darwin/logs/backend/stdout.log
StandardError=append:/opt/darwin/logs/backend/stderr.log

[Install]
WantedBy=multi-user.target
EOF
```

### **3.4 Frontend Service**

```bash
sudo tee /etc/systemd/system/darwin-frontend.service <<EOF
[Unit]
Description=Darwin Frontend Next.js
After=darwin-backend.service

[Service]
Type=simple
User=$USER
WorkingDirectory=/opt/darwin/frontend
Environment="NODE_ENV=production"
ExecStart=/usr/bin/npm run start
Restart=always
StandardOutput=append:/opt/darwin/logs/frontend/stdout.log
StandardError=append:/opt/darwin/logs/frontend/stderr.log

[Install]
WantedBy=multi-user.target
EOF
```

### **3.5 Habilitar e Iniciar**

```bash
# Reload systemd
sudo systemctl daemon-reload

# Enable (auto-start)
sudo systemctl enable darwin-chromadb darwin-redis darwin-backend darwin-frontend

# Start all (ordem correta)
sudo systemctl start darwin-chromadb
sudo systemctl start darwin-redis
sleep 5
sudo systemctl start darwin-backend
sleep 10
sudo systemctl start darwin-frontend

# Check status
systemctl status darwin-*
```

---

## 🚀 **FASE 4: Validação End-to-End** (30 min)

### **4.1 Health Checks**

```bash
# Backend
curl http://localhost:8091/health | jq

# Verificar Gemini habilitado
curl http://localhost:8091/health | jq '.components.custom_gpt_integration'

# Frontend
curl http://localhost:3000
```

### **4.2 Testar Discovery com Med-Gemini**

```bash
curl -X POST http://localhost:8091/api/v1/discovery/run \
  -H "Content-Type: application/json" \
  -d '{
    "domain": "biomaterials",
    "objective": "Find optimal scaffold porosity and pore size for bone tissue regeneration",
    "constraints": [
      "biocompatible materials only",
      "mechanical strength > 10 MPa"
    ],
    "metrics": [
      "cell_adhesion",
      "osteogenic_differentiation",
      "vascularization"
    ],
    "agent_config": {
      "enable_gpt4": true,
      "enable_claude": true,
      "enable_gemini": true,
      "enable_ollama": true
    }
  }' | jq
```

**Output esperado:**
```json
{
  "discovery_id": "uuid-abc123",
  "status": "running",
  "agents_used": 6,
  "models": [
    "gpt-4-turbo-preview",
    "claude-3-5-sonnet",
    "gemini-1.5-pro",
    "llama3",
    "mistral"
  ]
}
```

Acompanhar progresso:
```bash
# Ver discovery_id retornado acima
curl http://localhost:8091/api/v1/discovery/status/uuid-abc123 | jq
```

### **4.3 Ver Resultados**

```bash
curl http://localhost:8091/api/v1/discovery/results/uuid-abc123 | jq > discovery_results.json
```

**Verificar:**
- Hipóteses geradas por "Med-Gemini/Gemini Medical Expert"
- Insights médicos/biomaterials específicos
- Scores de avaliação (KEC metrics)
- AI-Use Statement (ethical disclosure)

### **4.4 Testar Custom GPT**

```bash
curl http://localhost:8091/api/v1/custom-gpt/health
curl http://localhost:8091/api/v1/custom-gpt/stats
```

---

## 📊 **Gerenciar Sistema**

### **Ver Logs**

```bash
# Real-time backend
sudo journalctl -u darwin-backend -f

# Real-time tudo
sudo journalctl -f -u darwin-backend -u darwin-frontend -u darwin-chromadb -u darwin-redis

# File logs
tail -f /opt/darwin/logs/backend/darwin.log
```

### **Restart Services**

```bash
# Restart backend
sudo systemctl restart darwin-backend

# Restart tudo
sudo systemctl restart darwin-chromadb darwin-redis darwin-backend darwin-frontend
```

### **Stop/Start**

```bash
# Stop all
sudo systemctl stop darwin-backend darwin-frontend darwin-chromadb darwin-redis

# Start all (ordem correta)
sudo systemctl start darwin-chromadb darwin-redis && sleep 5 && sudo systemctl start darwin-backend && sleep 10 && sudo systemctl start darwin-frontend
```

### **Status**

```bash
systemctl status darwin-*
```

---

## 🔧 **Troubleshooting**

### **Backend não inicia**

```bash
# Ver erro
sudo journalctl -u darwin-backend -n 50

# Common issues:
# 1. .env.production não configurado
nano /opt/darwin/backend/.env.production

# 2. Dependências faltando
cd /opt/darwin/backend
source venv/bin/activate
pip install google-cloud-aiplatform

# 3. ChromaDB/Redis não rodando
systemctl status darwin-chromadb darwin-redis
```

### **Gemini não disponível**

```bash
# Verificar credenciais GCP
cat /opt/darwin/secrets/vertex-ai-key.json

# Testar manualmente
export GOOGLE_APPLICATION_CREDENTIALS=/opt/darwin/secrets/vertex-ai-key.json
export GOOGLE_CLOUD_PROJECT=seu-project-id

python3 - <<EOF
import vertexai
from vertexai.generative_models import GenerativeModel
vertexai.init(project='seu-project-id', location='us-central1')
model = GenerativeModel("gemini-1.5-pro")
response = model.generate_content("Test")
print(response.text)
EOF
```

### **Discovery failing**

```bash
# Ver logs detalhados
grep "discovery" /opt/darwin/logs/backend/darwin.log

# Testar agents individualmente
curl http://localhost:8091/api/v1/discovery/health  # endpoint a criar se necessário
```

---

## 📚 **Documentação Completa**

- `PRODUCTION_DEPLOYMENT_PLAN.md` - Plano detalhado fase por fase
- `CUSTOM_GPT_SETUP.md` - Setup Custom GPT integration
- `IMPORT_ALL_AI_CONVERSATIONS.md` - Importar conversas AI
- `DISCOVERY_README.md` - Discovery Engine usage
- `VERTEX_AI_SETUP_GUIDE.md` - Setup Vertex AI avançado

---

## ✅ **Checklist Final**

- [ ] Vertex AI configurado (script executado)
- [ ] Gemini testado (funciona no Python)
- [ ] Backend copiado para `/opt/darwin/backend`
- [ ] Frontend copiado para `/opt/darwin/frontend`
- [ ] `.env.production` configurados com keys
- [ ] Systemd services criados e habilitados
- [ ] Todos services rodando (systemctl status darwin-*)
- [ ] Health checks passando
- [ ] Discovery testado com Gemini
- [ ] Resultados contêm hipóteses Med-Gemini
- [ ] Custom GPT integration ativa

---

## 🎉 **Sistema Pronto!**

**Você agora tem:**

✅ Darwin rodando em **produção** (`/opt/darwin`)
✅ **6 AI agents** (GPT-4, Claude, Gemini, Ollama x2)
✅ **Med-Gemini/Gemini 1.5 Pro** integrado via Vertex AI
✅ Discovery Engine gerando hipóteses científicas
✅ Custom GPT com memória cross-platform
✅ Auto-start no boot (systemd)
✅ Logs centralizados
✅ Frontend + Backend production-ready

**Próximo passo:**
1. Importar suas conversas AI: veja `IMPORT_ALL_AI_CONVERSATIONS.md`
2. Criar Custom GPT no ChatGPT: veja `CUSTOM_GPT_SETUP.md`
3. Rodar discoveries reais: veja `DISCOVERY_README.md`

**Fazer research de verdade!** 🚀🧠💎🏥