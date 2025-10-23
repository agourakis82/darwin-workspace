# 🖥️ Estratégia de Storage V2 - Especializada
## Dell Precision 5860 | RTX 4000 ADA 20GB | 64GB RAM

## 🎯 Nova Distribuição Otimizada

### SSD C: (Sistema Limpo) - ~300GB usado
```
C:\
├── Windows (limpo)
├── Program Files essenciais (CUDA, Docker Desktop)
├── Users\[user]\ (apenas configs)
└── WSL2 (distribuição base)
```

### SSD D: (Hot Cache + Apps) - 1TB
```
D:\
├── applications\              # Apps locais não-ML
│   ├── web-servers\          # Nginx, Apache, Node.js apps
│   ├── databases\            # PostgreSQL, MySQL para outros projetos
│   └── development\          # IDEs, tools de desenvolvimento
├── cache\                    # Cache ultra-rápido
│   ├── docker-base\          # Imagens Docker base
│   ├── redis\               # Cache Redis
│   └── temp-processing\     # Processamento temporário
├── active-projects\          # Projetos em desenvolvimento ativo
│   ├── kec-biomaterials\    # Darwin (código)
│   ├── web-portfolio\       # Site pessoal
│   └── other-apps\          # Outros aplicativos
└── jupyter-active\          # Notebooks em uso
```

### HDD E: (ML/AI Dedicated) - 8TB
```
E:\
├── models\                   # Todos os modelos AI
│   ├── ollama\              # Llama, Mistral, etc (100GB+)
│   ├── huggingface\         # Transformers cache (200GB+)
│   ├── custom-trained\      # Seus modelos treinados
│   ├── tensorflow\          # Modelos TF/Keras
│   └── pytorch\             # Modelos PyTorch
├── datasets\                 # Datasets ML
│   ├── biomaterials\        # Dados biomateriais
│   ├── medical-imaging\     # Imagens médicas (TB)
│   ├── molecular-data\      # Dados moleculares
│   ├── training-sets\       # Sets de treinamento
│   └── validation-sets\     # Sets de validação
├── ml-experiments\           # Experimentos ML
│   ├── kec-2.0\            # Experimentos mestrado
│   ├── darwin-training\     # Treinamentos Darwin
│   └── archived\            # Experimentos antigos
└── ml-workspace\            # Workspace ML completo
    ├── notebooks\           # Jupyter notebooks arquivo
    ├── scripts\             # Scripts Python/R
    └── results\             # Resultados experimentos
```

### HDD F: (Web Hosting + Backup) - 8TB
```
F:\
├── web-hosting\              # Hosting local
│   ├── websites\            # Sites estáticos/dinâmicos
│   ├── apis\                # APIs REST/GraphQL
│   ├── databases\           # DBs para web (MySQL, Mongo)
│   └── media\               # Imagens, vídeos para web
├── backups\                  # Backups críticos
│   ├── system\              # Backup sistema
│   ├── models\              # Backup modelos importantes
│   ├── code\                # Repositórios git
│   └── databases\           # Dumps databases
├── archive\                  # Arquivo geral
│   ├── completed-projects\  # Projetos finalizados
│   ├── publications\        # Papers, dissertações
│   └── presentations\       # Slides, videos
└── mirror\                   # Mirror crítico de E:
    ├── models-backup\       # Backup dos melhores modelos
    └── datasets-backup\     # Backup datasets críticos
```

## 🚀 Vantagens desta Configuração

### Performance Máxima:
- **C: SSD** → Sistema ultra-rápido, sem bloat
- **D: SSD** → Cache e desenvolvimento ágil
- **E: HDD ML** → Todos modelos em um lugar, organizados
- **F: HDD Multi** → Web hosting + backups

### Flexibilidade:
- **Web hosting completo** no F: (sites, APIs, DBs)
- **ML dedicado** no E: (modelos, datasets, experimentos)
- **Cache inteligente** no D: (hot data)
- **Sistema limpo** no C: (apenas OS)

### Escalabilidade:
- **Modelos grandes**: Espaço dedicado 8TB
- **Web projects**: Hosting local robusto
- **Backups**: Estratégia dedicada
- **Cache**: SSD para hot data

## 🐳 Docker Configuration V2

### docker-compose.ml.yml (ML/AI Stack)
```yaml
version: '3.8'

services:
  ollama:
    image: ollama/ollama:latest
    runtime: nvidia
    volumes:
      - E:/models/ollama:/root/.ollama           # Modelos no HDD ML
      - D:/cache/ollama:/tmp                     # Cache no SSD
      - E:/datasets:/datasets:ro                 # Datasets ML
    environment:
      - NVIDIA_VISIBLE_DEVICES=0
      - TMPDIR=/tmp  # Cache temporário no SSD
    ports:
      - "11434:11434"

  jupyter-ml:
    image: jupyter/tensorflow-notebook:latest
    runtime: nvidia
    volumes:
      - D:/jupyter-active:/home/jovyan/active    # Notebooks ativos SSD
      - E:/ml-workspace:/home/jovyan/ml          # Workspace ML HDD
      - E:/models:/models                        # Modelos ML
      - E:/datasets:/datasets:ro                 # Datasets readonly
    ports:
      - "8888:8888"

  redis-ml:
    image: redis:7-alpine
    volumes:
      - D:/cache/redis:/data                     # Cache no SSD
    ports:
      - "6379:6379"

  postgres-ml:
    image: postgres:15-alpine
    volumes:
      - D:/cache/postgres:/var/lib/postgresql/data  # DB ativo SSD
      - F:/backups/databases:/backups               # Backup HDD
    environment:
      - POSTGRES_DB=darwin_ml
      - POSTGRES_USER=ml_user
      - POSTGRES_PASSWORD=secure_pass
    ports:
      - "5432:5432"
```

### docker-compose.web.yml (Web Hosting Stack)
```yaml
version: '3.8'

services:
  nginx-web:
    image: nginx:alpine
    volumes:
      - F:/web-hosting/websites:/usr/share/nginx/html
      - D:/active-projects/nginx-configs:/etc/nginx/conf.d
    ports:
      - "80:80"
      - "443:443"

  mysql-web:
    image: mysql:8
    volumes:
      - F:/web-hosting/databases/mysql:/var/lib/mysql
      - F:/backups/web-databases:/backups
    environment:
      - MYSQL_ROOT_PASSWORD=secure_web_pass
    ports:
      - "3306:3306"

  node-apps:
    image: node:20-alpine
    volumes:
      - D:/active-projects/web-portfolio:/app
      - F:/web-hosting/node-apps:/apps
    ports:
      - "3000:3000"
      - "3001:3001"
      - "3002:3002"

  mongodb-web:
    image: mongo:7
    volumes:
      - F:/web-hosting/databases/mongo:/data/db
    ports:
      - "27017:27017"
```

## ⚡ Scripts de Setup V2

### setup-storage-v2.ps1
```powershell
# Configuração especializada
# C: Sistema limpo (300GB)
# D: Cache + Development (1TB SSD)
# E: ML/AI Dedicated (8TB HDD)
# F: Web Hosting + Backup (8TB HDD)

# Formatar E: como "ML-AI"
Format-Volume -DriveLetter E -FileSystem NTFS -NewFileSystemLabel "ML-AI"

# Formatar F: como "Web-Backup"
Format-Volume -DriveLetter F -FileSystem NTFS -NewFileSystemLabel "Web-Backup"

# Criar estruturas especializadas...
```

## 🌐 Web Hosting Capabilities

### Sites que você pode hospedar:
```
F:\web-hosting\websites\
├── portfolio-pessoal\       # Seu site pessoal
├── darwin-demo\             # Demo do Darwin
├── kec-research\            # Site da pesquisa
├── blog-biomaterials\       # Blog técnico
└── api-gateway\             # Gateway para APIs
```

### APIs locais:
```
F:\web-hosting\apis\
├── darwin-public-api\       # API pública Darwin
├── research-data-api\       # API dados pesquisa
├── model-serving-api\       # API servindo modelos
└── portfolio-backend\       # Backend portfolio
```

## 📊 Monitoramento Especializado

### ML Performance:
```bash
# Modelos ativos
du -sh E:/models/*/

# Cache hit rate
redis-cli info stats

# GPU usage por modelo
nvidia-smi pmon
```

### Web Performance:
```bash
# Sites ativos
ls -la F:/web-hosting/websites/

# Database sizes
du -sh F:/web-hosting/databases/*/

# Access logs
tail -f /var/log/nginx/access.log
```

## 🎯 Casos de Uso

### 1. Desenvolvimento ML:
- **Modelo novo**: Treina em E:, cache em D:, backup em F:
- **Experimento**: Notebook em D:, dados em E:, resultados em E:
- **Deploy**: Modelo em E:, API em F:, cache em D:

### 2. Web Development:
- **Site novo**: Desenvolve em D:, deploy em F:, backup em F:
- **API**: Código em D:, produção em F:, logs em F:
- **Database**: Dev em D:, produção em F:, backup em F:

### 3. Portfolio Showcase:
- **Darwin demo**: Interface em F:, modelos em E:, cache em D:
- **Research gallery**: Imagens em F:, processamento em E:
- **Blog**: CMS em F:, media em F:, analytics em D:

## 💡 Benefícios Únicos

✅ **ML Dedicado**: 8TB só para AI/ML, organizadíssimo
✅ **Web Hosting**: Capacidade de hospedar múltiplos sites/APIs
✅ **Cache Inteligente**: SSD para hot data, HDD para cold
✅ **Sistema Limpo**: C: só com OS, máxima performance
✅ **Backup Robusto**: Estratégia dedicada no F:
✅ **Escalabilidade**: Cada uso case tem seu espaço

Quer que eu ajuste o script para esta nova configuração? 🚀