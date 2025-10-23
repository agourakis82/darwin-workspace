# 🚀 Darwin Production Deployment - Complete Plan

## 🎯 **Objetivo Final**

Sistema Darwin completo rodando **fora do repo**, com:
- ✅ Med-Gemini integrado (Vertex AI)
- ✅ Discovery Engine funcionando (multi-agent + Med-Gemini)
- ✅ Custom GPT integration ativa
- ✅ Frontend Next.js production
- ✅ Backend FastAPI production
- ✅ Services gerenciados via systemd
- ✅ Auto-start no boot
- ✅ Logs centralizados
- ✅ Configuração via environment variables

---

## 📋 **Arquitetura Production**

```
/opt/darwin/                          # Diretório production
├── backend/                          # Backend FastAPI
│   ├── venv/                        # Virtual environment isolado
│   ├── app/                         # Código aplicação
│   ├── .env.production              # Variáveis ambiente
│   └── logs/                        # Logs backend
├── frontend/                         # Frontend Next.js
│   ├── node_modules/                # Dependências Node
│   ├── .next/                       # Build Next.js
│   ├── .env.production              # Variáveis frontend
│   └── logs/                        # Logs frontend
├── data/                            # Data persistence
│   ├── chromadb/                    # Vector database
│   ├── redis/                       # Cache
│   └── backups/                     # Backups automáticos
├── secrets/                         # Credenciais GCP
│   ├── vertex-ai-key.json          # Service account Vertex AI
│   └── bigquery-key.json           # Service account BigQuery
└── config/                          # Configurações
    ├── nginx.conf                   # Reverse proxy
    └── monitoring.yaml              # Monitoring config

Systemd Services:
├── darwin-backend.service           # Backend FastAPI
├── darwin-frontend.service          # Frontend Next.js
├── darwin-chromadb.service          # ChromaDB
└── darwin-redis.service             # Redis
```

---

## 🔧 **Fase 1: Setup GCP + Med-Gemini** (30 min)

### **1.1 Criar Projeto GCP**

```bash
# Login GCP
gcloud auth login
gcloud auth application-default login

# Criar ou usar projeto existente
export GCP_PROJECT_ID="darwin-biomaterials-prod"
gcloud projects create $GCP_PROJECT_ID --name="Darwin Production"

# Configurar billing (necessário!)
# Ir para: https://console.cloud.google.com/billing
# Vincular billing account ao projeto

# Setar projeto ativo
gcloud config set project $GCP_PROJECT_ID
gcloud config set compute/region us-central1
```

### **1.2 Habilitar APIs Necessárias**

```bash
# APIs essenciais
gcloud services enable aiplatform.googleapis.com        # Vertex AI
gcloud services enable bigquery.googleapis.com          # BigQuery
gcloud services enable storage.googleapis.com           # Storage
gcloud services enable secretmanager.googleapis.com     # Secrets
gcloud services enable cloudresourcemanager.googleapis.com
```

### **1.3 Criar Service Accounts**

```bash
# Service account para Vertex AI (Med-Gemini)
gcloud iam service-accounts create darwin-vertex-ai \
  --display-name="Darwin Vertex AI Service Account" \
  --project=$GCP_PROJECT_ID

SA_EMAIL="darwin-vertex-ai@${GCP_PROJECT_ID}.iam.gserviceaccount.com"

# Roles necessários
gcloud projects add-iam-policy-binding $GCP_PROJECT_ID \
  --member="serviceAccount:$SA_EMAIL" \
  --role="roles/aiplatform.user"

gcloud projects add-iam-policy-binding $GCP_PROJECT_ID \
  --member="serviceAccount:$SA_EMAIL" \
  --role="roles/ml.developer"

# Criar key (guarda esse arquivo!)
mkdir -p ~/darwin-secrets
gcloud iam service-accounts keys create ~/darwin-secrets/vertex-ai-key.json \
  --iam-account=$SA_EMAIL

echo "✅ Key criada em: ~/darwin-secrets/vertex-ai-key.json"
```

### **1.4 Testar Acesso Med-Gemini**

```bash
# Criar script teste rápido
cat > ~/test-med-gemini.py <<'EOF'
import os
os.environ['GOOGLE_APPLICATION_CREDENTIALS'] = os.path.expanduser('~/darwin-secrets/vertex-ai-key.json')

from google.cloud import aiplatform
import vertexai
from vertexai.generative_models import GenerativeModel

PROJECT_ID = os.environ.get('GCP_PROJECT_ID', 'darwin-biomaterials-prod')
LOCATION = 'us-central1'

# Inicializar Vertex AI
vertexai.init(project=PROJECT_ID, location=LOCATION)

# Testar Gemini 1.5 Pro
print("🧪 Testing Gemini 1.5 Pro...")
model = GenerativeModel("gemini-1.5-pro")
response = model.generate_content("Explain scaffold porosity in biomaterials briefly")
print(f"✅ Gemini response: {response.text[:200]}...")

# Med-Gemini (se disponível)
try:
    print("\n🏥 Testing Med-Gemini...")
    med_model = GenerativeModel("med-gemini-1.5-pro")
    med_response = med_model.generate_content("What are key factors in biocompatibility assessment?")
    print(f"✅ Med-Gemini response: {med_response.text[:200]}...")
except Exception as e:
    print(f"⚠️ Med-Gemini not available yet (needs whitelist): {e}")
    print("   Using Gemini 1.5 Pro for now")

print("\n✅ Vertex AI integration working!")
EOF

# Instalar dependências
pip install google-cloud-aiplatform

# Rodar teste
export GCP_PROJECT_ID="darwin-biomaterials-prod"
python ~/test-med-gemini.py
```

**Nota Med-Gemini:** Med-Gemini requer whitelist do Google. Se não estiver disponível, usar Gemini 1.5 Pro (funciona perfeitamente).

---

## 🔧 **Fase 2: Integrar Vertex AI no Discovery Engine** (20 min)

### **2.1 Adicionar Vertex AI Agent ao Orchestrator**

```bash
# Editar orchestrator para adicionar Gemini
cd ~/workspace/kec-biomaterials-scaffolds/darwin/backend/kec_unified_api
```

Vou criar versão atualizada do orchestrator com Vertex AI:

---

## 🔧 **Fase 3: Deploy Production Fora do Repo** (45 min)

### **3.1 Criar Estrutura Production**

```bash
# Criar diretórios
sudo mkdir -p /opt/darwin/{backend,frontend,data,secrets,config,logs}
sudo chown -R $USER:$USER /opt/darwin

# Data directories
mkdir -p /opt/darwin/data/{chromadb,redis,backups}
mkdir -p /opt/darwin/logs/{backend,frontend,chromadb,redis}
```

### **3.2 Copiar Backend**

```bash
# Copiar código (sem node_modules, .git, etc)
cd ~/workspace/kec-biomaterials-scaffolds/darwin/backend/kec_unified_api
rsync -av --exclude='__pycache__' \
          --exclude='*.pyc' \
          --exclude='.pytest_cache' \
          --exclude='venv' \
          --exclude='.env*' \
          . /opt/darwin/backend/

# Criar venv production
cd /opt/darwin/backend
python3.11 -m venv venv
source venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt

# Instalar dependências GCP
pip install google-cloud-aiplatform google-cloud-bigquery
```

### **3.3 Copiar Frontend**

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

### **3.4 Copiar Secrets**

```bash
# Copiar GCP keys
cp ~/darwin-secrets/vertex-ai-key.json /opt/darwin/secrets/
chmod 600 /opt/darwin/secrets/*.json
```

### **3.5 Criar Configuração Production**

```bash
# Backend .env
cat > /opt/darwin/backend/.env.production <<EOF
# Darwin Production Environment

# App Settings
APP_NAME="Darwin Meta-Research Brain"
APP_VERSION="1.0.0"
ENVIRONMENT="production"
DEBUG=false
LOG_LEVEL="INFO"

# API Settings
API_HOST="0.0.0.0"
API_PORT=8091
WORKERS=4

# GCP Settings
GOOGLE_CLOUD_PROJECT=$GCP_PROJECT_ID
GOOGLE_APPLICATION_CREDENTIALS=/opt/darwin/secrets/vertex-ai-key.json
VERTEX_AI_LOCATION=us-central1

# OpenAI (para GPT-4 no multi-agent)
OPENAI_API_KEY=your-openai-key-here

# Anthropic (para Claude no multi-agent)
ANTHROPIC_API_KEY=your-anthropic-key-here

# ChromaDB
CHROMA_HOST=localhost
CHROMA_PORT=8000
CHROMA_PERSIST_DIR=/opt/darwin/data/chromadb

# Redis
REDIS_HOST=localhost
REDIS_PORT=6379

# Ollama (local models)
OLLAMA_HOST=http://localhost:11434

# CORS
CORS_ORIGINS=["http://localhost:3000", "http://localhost:8091"]
CORS_ENABLED=true

# Logging
LOG_FILE=/opt/darwin/logs/backend/darwin.log
LOG_MAX_SIZE=100MB
LOG_BACKUP_COUNT=10
EOF

# Frontend .env
cat > /opt/darwin/frontend/.env.production <<EOF
NEXT_PUBLIC_API_URL=http://localhost:8091
NEXT_PUBLIC_APP_NAME=Darwin
EOF
```

---

## 🔧 **Fase 4: Systemd Services** (30 min)

### **4.1 Darwin Backend Service**

```bash
sudo tee /etc/systemd/system/darwin-backend.service <<EOF
[Unit]
Description=Darwin Backend FastAPI
After=network.target darwin-chromadb.service darwin-redis.service
Wants=darwin-chromadb.service darwin-redis.service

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

# Performance
LimitNOFILE=65536

[Install]
WantedBy=multi-user.target
EOF
```

### **4.2 Darwin Frontend Service**

```bash
sudo tee /etc/systemd/system/darwin-frontend.service <<EOF
[Unit]
Description=Darwin Frontend Next.js
After=network.target darwin-backend.service
Wants=darwin-backend.service

[Service]
Type=simple
User=$USER
WorkingDirectory=/opt/darwin/frontend
Environment="PATH=/usr/bin:/bin"
Environment="NODE_ENV=production"
ExecStart=/usr/bin/npm run start
Restart=always
RestartSec=10
StandardOutput=append:/opt/darwin/logs/frontend/stdout.log
StandardError=append:/opt/darwin/logs/frontend/stderr.log

[Install]
WantedBy=multi-user.target
EOF
```

### **4.3 ChromaDB Service**

```bash
sudo tee /etc/systemd/system/darwin-chromadb.service <<EOF
[Unit]
Description=Darwin ChromaDB Vector Database
After=network.target

[Service]
Type=simple
User=$USER
WorkingDirectory=/opt/darwin/data/chromadb
ExecStart=/usr/bin/docker run --rm --name chromadb \\
  -p 8000:8000 \\
  -v /opt/darwin/data/chromadb:/chroma/chroma \\
  chromadb/chroma:latest
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
EOF
```

### **4.4 Redis Service**

```bash
sudo tee /etc/systemd/system/darwin-redis.service <<EOF
[Unit]
Description=Darwin Redis Cache
After=network.target

[Service]
Type=simple
User=$USER
ExecStart=/usr/bin/docker run --rm --name redis \\
  -p 6379:6379 \\
  redis:alpine
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
EOF
```

### **4.5 Habilitar e Iniciar Services**

```bash
# Reload systemd
sudo systemctl daemon-reload

# Habilitar auto-start
sudo systemctl enable darwin-chromadb
sudo systemctl enable darwin-redis
sudo systemctl enable darwin-backend
sudo systemctl enable darwin-frontend

# Iniciar services (ordem correta)
sudo systemctl start darwin-chromadb
sudo systemctl start darwin-redis
sleep 5
sudo systemctl start darwin-backend
sleep 10
sudo systemctl start darwin-frontend

# Verificar status
sudo systemctl status darwin-chromadb
sudo systemctl status darwin-redis
sudo systemctl status darwin-backend
sudo systemctl status darwin-frontend
```

---

## ✅ **Fase 5: Validação End-to-End** (15 min)

### **5.1 Health Checks**

```bash
# Backend
curl http://localhost:8091/health

# Vertex AI integration
curl http://localhost:8091/health | jq '.components.custom_gpt_integration'

# Frontend
curl http://localhost:3000
```

### **5.2 Testar Discovery com Med-Gemini**

```bash
curl -X POST http://localhost:8091/api/v1/discovery/run \
  -H "Content-Type: application/json" \
  -d '{
    "domain": "biomaterials",
    "objective": "Find optimal scaffold porosity for bone regeneration",
    "constraints": ["biocompatible", "mechanical_strength > 10MPa"],
    "metrics": ["cell_adhesion", "osteogenic_differentiation"],
    "agent_config": {
      "agents": ["gpt4", "claude", "gemini", "ollama_llama3"],
      "n_hypotheses": 5
    }
  }'
```

### **5.3 Testar Custom GPT Integration**

```bash
curl http://localhost:8091/api/v1/custom-gpt/health
```

---

## 📊 **Fase 6: Monitoring & Logs**

### **6.1 Ver Logs**

```bash
# Backend logs
tail -f /opt/darwin/logs/backend/darwin.log
sudo journalctl -u darwin-backend -f

# Frontend logs
sudo journalctl -u darwin-frontend -f

# Todos services
sudo journalctl -f -u darwin-backend -u darwin-frontend -u darwin-chromadb -u darwin-redis
```

### **6.2 Restart Services**

```bash
sudo systemctl restart darwin-backend
sudo systemctl restart darwin-frontend
```

### **6.3 Backup Automático**

```bash
# Criar script backup
cat > /opt/darwin/config/backup.sh <<'EOF'
#!/bin/bash
BACKUP_DIR=/opt/darwin/data/backups
TIMESTAMP=$(date +%Y%m%d_%H%M%S)

# Backup ChromaDB
tar -czf $BACKUP_DIR/chromadb_$TIMESTAMP.tar.gz /opt/darwin/data/chromadb

# Backup configs
tar -czf $BACKUP_DIR/configs_$TIMESTAMP.tar.gz /opt/darwin/backend/.env.production /opt/darwin/frontend/.env.production

# Keep last 7 days
find $BACKUP_DIR -name "*.tar.gz" -mtime +7 -delete

echo "✅ Backup completed: $TIMESTAMP"
EOF

chmod +x /opt/darwin/config/backup.sh

# Cron job (diário às 2am)
(crontab -l 2>/dev/null; echo "0 2 * * * /opt/darwin/config/backup.sh") | crontab -
```

---

## 🎯 **Checklist Final**

- [ ] GCP project criado e billing configurado
- [ ] APIs habilitadas (Vertex AI, BigQuery, Storage)
- [ ] Service account criado e key baixada
- [ ] Vertex AI testado (Gemini 1.5 Pro funciona)
- [ ] Med-Gemini integrado no orchestrator
- [ ] Backend copiado para `/opt/darwin/backend`
- [ ] Frontend copiado para `/opt/darwin/frontend`
- [ ] Dependências instaladas (Python + Node)
- [ ] `.env.production` configurados
- [ ] Systemd services criados
- [ ] Services habilitados e iniciados
- [ ] Health checks passando
- [ ] Discovery engine testado com Gemini
- [ ] Custom GPT integration testada
- [ ] Logs funcionando
- [ ] Backup automático configurado

---

## 🚀 **Comandos Úteis**

```bash
# Status geral
systemctl status darwin-*

# Restart tudo
sudo systemctl restart darwin-backend darwin-frontend

# Logs em tempo real
sudo journalctl -f -u darwin-backend

# Health check completo
curl http://localhost:8091/health | jq

# Parar tudo
sudo systemctl stop darwin-backend darwin-frontend darwin-chromadb darwin-redis

# Iniciar tudo
sudo systemctl start darwin-chromadb darwin-redis && sleep 5 && sudo systemctl start darwin-backend && sleep 10 && sudo systemctl start darwin-frontend
```

---

## ⏱️ **Tempo Total Estimado: 2h20min**

- Fase 1 (GCP + Med-Gemini): 30min
- Fase 2 (Integrar Vertex AI): 20min
- Fase 3 (Deploy production): 45min
- Fase 4 (Systemd services): 30min
- Fase 5 (Validação): 15min
- Fase 6 (Monitoring): configurado, não conta tempo

---

## 🎉 **Resultado Final**

Sistema Darwin **production-ready**:
- ✅ Rodando fora do repo em `/opt/darwin`
- ✅ Med-Gemini integrado (ou Gemini 1.5 Pro)
- ✅ Discovery Engine com 5 agents (GPT-4, Claude, Gemini, Ollama x2)
- ✅ Custom GPT integration ativa
- ✅ Frontend Next.js em produção
- ✅ Backend FastAPI em produção
- ✅ Auto-start no boot
- ✅ Logs centralizados
- ✅ Backup automático diário

**Pronto para research de verdade!** 🚀🧠💎