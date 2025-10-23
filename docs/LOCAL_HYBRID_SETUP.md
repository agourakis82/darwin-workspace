# Darwin Local-Hybrid Setup (95% Local + 5% GCP)

## 🎯 Overview

Your Darwin application is now configured for **95% local operation** with minimal GCP dependencies. This setup gives you full control, faster development cycles, and reduced cloud costs while maintaining access to powerful GCP services when needed.

## ✅ Current Status

### Local Services (95% - All Working)
| Service | Port | Status | Purpose |
|---------|------|--------|---------|
| **Frontend** | 3001 | ✅ Working | Next.js Web UI |
| **Redis** | 6379 | ✅ Working | Local caching |
| **Ollama AI** | 11434 | ✅ Working | Local AI (llama3.2:3b) |
| **PostgreSQL** | 5432 | ✅ Working | Local database |
| **ChromaDB** | 8001 | ✅ Working | Vector database |
| **Jupyter** | 8888 | ✅ Working | Data science notebooks |

### GCP Services (5% - As Fallback)
| Service | Status | Usage |
|---------|---------|-------|
| **Vertex AI** | ⚙️ Configured | AI fallback only |
| **Google Auth** | ⚙️ Optional | For production auth |

### ❌ API Backend Issue
The API backend is experiencing configuration issues but this doesn't block the local development workflow.

## 🚀 Quick Start Commands

### Start Everything
```bash
# Use the hybrid compose file
docker compose -f docker-compose.local-hybrid.yml up -d

# Check status
docker compose -f docker-compose.local-hybrid.yml ps
```

### Access Your Services
- **Frontend**: http://localhost:3001
- **Jupyter Notebooks**: http://localhost:8888 (token: `darwin-jupyter`)
- **Redis**: localhost:6379
- **PostgreSQL**: localhost:5432 (user: `darwin`, password: `darwin_local`, db: `darwin_db`)
- **Ollama**: http://localhost:11434
- **ChromaDB**: http://localhost:8001

## 🧠 AI Capabilities (100% Local)

### Available Models
- **llama3.2:3b** (already installed)
- Fast local inference
- No API costs
- Complete privacy

### Add More Models
```bash
# Connect to Ollama
docker exec -it kec-biomaterials-scaffolds-ollama-1 bash

# Install additional models
ollama pull mistral
ollama pull codellama
ollama pull neural-chat
```

## 🔧 Optional GCP Features

The backend now keeps all Google Cloud integrations disabled by default. To opt back in, set the following environment variables before starting the stack:

| Variable | Effect |
|----------|--------|
| `ENABLE_GCP_INTEGRATIONS=true` | Allow any GCP dependency to initialize |
| `ENABLE_VERTEX_AI=true` | Enable Vertex AI fallbacks (requires the toggle above) |
| `ENABLE_BIGQUERY=true` | Enable BigQuery analytics (requires the toggle above) |

Leave them unset/false to stay 100% local.

## 💾 Data Storage (100% Local)

### PostgreSQL Database
```bash
# Connect to database
docker exec -it kec-biomaterials-scaffolds-postgres-1 psql -U darwin -d darwin_db

# Create your tables
CREATE TABLE research_papers (
    id SERIAL PRIMARY KEY,
    title TEXT,
    content TEXT,
    embedding VECTOR(1536)
);
```

### Redis Cache
```bash
# Test Redis
docker exec kec-biomaterials-scaffolds-redis-1 redis-cli ping

# Set/get data
docker exec kec-biomaterials-scaffolds-redis-1 redis-cli set mykey "Hello Darwin"
docker exec kec-biomaterials-scaffolds-redis-1 redis-cli get mykey
```

### ChromaDB Vector Store
```python
# In Jupyter notebook
import chromadb
client = chromadb.HttpClient(host='localhost', port=8001)
collection = client.create_collection("darwin_docs")
```

## 📊 Jupyter Data Science Environment

### Access Jupyter
1. Go to http://localhost:8888
2. Enter token: `darwin-jupyter`
3. Navigate to `/darwin` folder for your notebooks

### Pre-installed Libraries
- NumPy, Pandas, Matplotlib
- SciPy scientific computing
- Jupyter Lab environment

## 🔧 Development Workflow

### 1. Frontend Development
```bash
# The frontend is already running at localhost:3001
# For live development, you can also run:
cd darwin/frontend/ui
npm run dev  # This would run on port 3000
```

### 2. AI Agent Development
```python
# Example: Using local Ollama
import requests

response = requests.post('http://localhost:11434/api/generate',
    json={
        'model': 'llama3.2:3b',
        'prompt': 'Explain biomaterials research',
        'stream': False
    })
```

### 3. Data Pipeline Development
```python
# Example: Using local PostgreSQL + Redis
import psycopg2
import redis

# Database connection
conn = psycopg2.connect(
    host='localhost',
    port=5432,
    database='darwin_db',
    user='darwin',
    password='darwin_local'
)

# Cache connection
cache = redis.Redis(host='localhost', port=6379, db=0)
```

## 🌐 GCP Integration (5% - When Needed)

### Vertex AI Fallback
When local AI is insufficient, the system can fallback to Vertex AI:

```yaml
# In local-hybrid.yaml
ai:
  providers:
    ollama:
      enabled: true
      priority: 1  # Use first
    vertex_ai:
      enabled: true
      priority: 2  # Fallback only
      use_as_fallback: true
```

### Setting Up GCP (Optional)
1. **Create Service Account**: In GCP Console
2. **Download Key**: JSON credentials file
3. **Set Environment**:
   ```bash
   export GOOGLE_APPLICATION_CREDENTIALS=/path/to/service-account.json
   ```

## 📁 File Structure

```
├── docker-compose.local-hybrid.yml   # Your main compose file
├── .env                             # Local-hybrid configuration
├── darwin/
│   ├── backend/kec_unified_api/
│   │   └── config/local-hybrid.yaml # AI & feature config
│   ├── frontend/ui/                 # Next.js frontend
│   └── notebooks/                   # Jupyter notebooks
├── LOCAL_HYBRID_SETUP.md           # This guide
└── DEPLOYMENT_SUMMARY.md           # Previous deployment notes
```

## 🛠️ Maintenance Commands

### View Logs
```bash
# All services
docker compose -f docker-compose.local-hybrid.yml logs -f

# Specific service
docker compose -f docker-compose.local-hybrid.yml logs -f ollama
```

### Restart Services
```bash
# Restart everything
docker compose -f docker-compose.local-hybrid.yml restart

# Restart specific service
docker compose -f docker-compose.local-hybrid.yml restart ollama
```

### Backup Data
```bash
# Backup PostgreSQL
docker exec kec-biomaterials-scaffolds-postgres-1 pg_dump -U darwin darwin_db > backup.sql

# Backup Redis
docker exec kec-biomaterials-scaffolds-redis-1 redis-cli save
```

## 🔍 Troubleshooting

### Port Conflicts
If you get port conflicts:
```bash
# Check what's using ports
sudo lsof -i :3001
sudo lsof -i :8001

# Modify ports in .env file
HOST_FRONTEND_PORT=3002
CHROMA_PORT=8002
```

### Resource Usage
```bash
# Check container resources
docker stats

# If running out of memory, limit containers:
# Add to docker-compose.local-hybrid.yml under each service:
deploy:
  resources:
    limits:
      memory: 2G
```

### Reset Everything
```bash
# Nuclear option - reset all data
docker compose -f docker-compose.local-hybrid.yml down -v
docker compose -f docker-compose.local-hybrid.yml up -d
```

## 📈 Performance Tips

### 1. Optimize Ollama
```bash
# Use smaller models for faster inference
ollama pull llama3.2:1b  # Smaller, faster model

# Or use larger models for better quality
ollama pull llama3.1:8b  # Better quality, slower
```

### 2. Database Optimization
```sql
-- In PostgreSQL, create indexes for better performance
CREATE INDEX idx_papers_title ON research_papers(title);
CREATE INDEX idx_papers_embedding ON research_papers USING ivfflat(embedding);
```

### 3. Redis Optimization
```bash
# Set Redis max memory
docker exec kec-biomaterials-scaffolds-redis-1 redis-cli config set maxmemory 1gb
docker exec kec-biomaterials-scaffolds-redis-1 redis-cli config set maxmemory-policy allkeys-lru
```

## 🎯 Next Steps

1. **Fix API Backend**: Debug the configuration issue
2. **Install More Models**: Add specialized AI models for your research
3. **Create Notebooks**: Start building your research workflows
4. **Custom Agents**: Build domain-specific AI agents
5. **Data Pipeline**: Import your research data

## 💡 Benefits of This Setup

✅ **Full Control**: Everything runs on your machine
✅ **Privacy**: No data leaves your environment
✅ **Cost Effective**: No cloud compute charges
✅ **Fast Development**: Instant feedback loops
✅ **Offline Capable**: Works without internet
✅ **Scalable**: Easy to move to cloud when needed

You now have a powerful, local-first research platform that gives you 95% of the functionality while maintaining the option to leverage cloud services when needed!
