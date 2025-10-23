#!/bin/bash

# Script de Migração Darwin para Nova Estrutura de Storage
# Dell Precision 5860 - RTX 4000 ADA

set -e

echo "🚀 Iniciando migração de storage para Darwin..."

# Detectar se está no WSL
if grep -qi microsoft /proc/version; then
    echo "✅ WSL detectado"
    IS_WSL=true
else
    IS_WSL=false
fi

# Criar estrutura de diretórios
echo "📁 Criando estrutura de diretórios..."

# SSD D: - Performance critical
mkdir -p /mnt/d/models/{ollama,huggingface,custom/darwin}
mkdir -p /mnt/d/cache/{docker-volumes,redis,chromadb,postgres}
mkdir -p /mnt/d/active-datasets/kec-2.0/{biomaterials,experiments}
mkdir -p /mnt/d/jupyter-workspaces/mestrado

# HDD E: - Cold storage
mkdir -p /mnt/e/datasets/{biomaterials,medical-imaging,molecular-data,archived-experiments}
mkdir -p /mnt/e/backups/{models,code,databases}
mkdir -p /mnt/e/raw-data

# HDD F: - Mirror/Archive
mkdir -p /mnt/f/mirror/{datasets,backups}
mkdir -p /mnt/f/archive/{completed-projects,publications,versions}
mkdir -p /mnt/f/media

echo "✅ Estrutura criada"

# Backup atual antes da migração
echo "💾 Fazendo backup dos dados atuais..."
BACKUP_DATE=$(date +%Y%m%d_%H%M%S)
mkdir -p /mnt/e/backups/migration_$BACKUP_DATE

# Backup dos containers Docker atuais
if docker ps -a | grep -q darwin; then
    echo "🐳 Exportando volumes Docker..."

    # Ollama models
    if docker ps -a | grep -q ollama; then
        docker run --rm -v darwin_ollama_data:/data -v /mnt/e/backups/migration_$BACKUP_DATE:/backup \
            alpine tar czf /backup/ollama_models.tar.gz -C /data .
        echo "  ✓ Modelos Ollama salvos"
    fi

    # Redis data
    if docker ps -a | grep -q redis; then
        docker run --rm -v darwin_redis_data:/data -v /mnt/e/backups/migration_$BACKUP_DATE:/backup \
            alpine tar czf /backup/redis_data.tar.gz -C /data .
        echo "  ✓ Dados Redis salvos"
    fi
fi

# Criar novo docker-compose com paths otimizados
echo "🔧 Criando nova configuração Docker..."
cat > docker-compose.optimized.yml << 'EOF'
version: '3.8'

services:
  ollama:
    image: ollama/ollama:latest
    container_name: darwin-ollama
    runtime: nvidia
    environment:
      - NVIDIA_VISIBLE_DEVICES=0
      - OLLAMA_HOST=0.0.0.0
    volumes:
      - /mnt/d/models/ollama:/root/.ollama
      - /mnt/e/datasets:/datasets:ro
    ports:
      - "11434:11434"
    deploy:
      resources:
        reservations:
          devices:
            - driver: nvidia
              count: 1
              capabilities: [gpu]
    restart: unless-stopped

  redis:
    image: redis:7-alpine
    container_name: darwin-redis
    volumes:
      - /mnt/d/cache/redis:/data
    command: redis-server --appendonly yes
    ports:
      - "6379:6379"
    restart: unless-stopped

  postgres:
    image: postgres:15-alpine
    container_name: darwin-postgres
    environment:
      - POSTGRES_DB=darwin
      - POSTGRES_USER=darwin
      - POSTGRES_PASSWORD=darwin_secure_pass
    volumes:
      - /mnt/d/cache/postgres:/var/lib/postgresql/data
      - /mnt/e/backups/databases:/backups
    ports:
      - "5432:5432"
    restart: unless-stopped

  chromadb:
    image: ghcr.io/chroma-core/chroma:latest
    container_name: darwin-chromadb
    volumes:
      - /mnt/d/cache/chromadb:/chroma/chroma
    environment:
      - IS_PERSISTENT=TRUE
    ports:
      - "8001:8000"
    restart: unless-stopped

  jupyter:
    image: jupyter/tensorflow-notebook:latest
    container_name: darwin-jupyter
    runtime: nvidia
    environment:
      - JUPYTER_ENABLE_LAB=yes
      - GRANT_SUDO=yes
    volumes:
      - /mnt/d/jupyter-workspaces:/home/jovyan/work
      - /mnt/e/datasets:/datasets:ro
      - /mnt/d/models:/models
    ports:
      - "8888:8888"
    deploy:
      resources:
        reservations:
          devices:
            - driver: nvidia
              count: 1
              capabilities: [gpu]
    restart: unless-stopped

  api:
    build:
      context: ./darwin/backend/kec_unified_api
      dockerfile: Dockerfile
    container_name: darwin-api
    runtime: nvidia
    environment:
      - CUDA_VISIBLE_DEVICES=0
      - JAX_PLATFORMS=cuda
      - XLA_PYTHON_CLIENT_MEM_FRACTION=0.8
    volumes:
      - /mnt/d/models/custom:/models
      - /mnt/d/active-datasets:/datasets
    ports:
      - "8090:8090"
    depends_on:
      - redis
      - postgres
      - ollama
    deploy:
      resources:
        reservations:
          devices:
            - driver: nvidia
              count: 1
              capabilities: [gpu]
    restart: unless-stopped

  web:
    build:
      context: ./darwin/frontend/ui
      dockerfile: Dockerfile
    container_name: darwin-web
    ports:
      - "3001:3000"
    environment:
      - NEXT_PUBLIC_API_URL=http://localhost:8090
    depends_on:
      - api
    restart: unless-stopped

networks:
  default:
    name: darwin-network
    driver: bridge
EOF

echo "✅ Nova configuração criada: docker-compose.optimized.yml"

# Migrar modelos Ollama se existirem
if [ -d ~/.ollama ] || [ -d /var/lib/docker/volumes/darwin_ollama_data ]; then
    echo "📦 Migrando modelos Ollama para SSD..."
    if [ -f /mnt/e/backups/migration_$BACKUP_DATE/ollama_models.tar.gz ]; then
        tar xzf /mnt/e/backups/migration_$BACKUP_DATE/ollama_models.tar.gz -C /mnt/d/models/ollama/
        echo "  ✓ Modelos migrados"
    fi
fi

# Setup de performance WSL2
echo "⚡ Configurando WSL2 para alta performance..."
cat > ~/.wslconfig << 'EOF'
[wsl2]
memory=48GB
processors=16
swap=16GB
swapfile=D:\\wslswap.vhd
localhostForwarding=true
guiApplications=false

[experimental]
autoMemoryReclaim=gradual
sparseVhd=true
EOF

# Criar script de backup automatizado
echo "💾 Criando script de backup automatizado..."
cat > backup-darwin.sh << 'EOF'
#!/bin/bash
# Backup automatizado Darwin

DATE=$(date +%Y%m%d_%H%M%S)
LOG_FILE="/mnt/e/backups/backup_$DATE.log"

echo "Starting backup at $(date)" > $LOG_FILE

# Hot backup - SSD to HDD
echo "Backing up models..." >> $LOG_FILE
rsync -av --delete /mnt/d/models/ /mnt/e/backups/models/ >> $LOG_FILE 2>&1

echo "Backing up cache..." >> $LOG_FILE
rsync -av --delete /mnt/d/cache/redis/ /mnt/e/backups/redis/ >> $LOG_FILE 2>&1

# Database dumps
echo "Dumping PostgreSQL..." >> $LOG_FILE
docker exec darwin-postgres pg_dumpall -U darwin > /mnt/e/backups/databases/dump_$DATE.sql 2>> $LOG_FILE

# Mirror critical data to F:
echo "Mirroring to backup drive..." >> $LOG_FILE
rsync -av --delete /mnt/e/datasets/biomaterials/ /mnt/f/mirror/datasets/biomaterials/ >> $LOG_FILE 2>&1
rsync -av --delete /mnt/e/backups/ /mnt/f/mirror/backups/ >> $LOG_FILE 2>&1

echo "Backup completed at $(date)" >> $LOG_FILE
echo "✅ Backup completo: $DATE"
EOF
chmod +x backup-darwin.sh

# Criar script de monitoramento
echo "📊 Criando script de monitoramento..."
cat > monitor-darwin.sh << 'EOF'
#!/bin/bash
# Monitor Darwin Performance

clear
echo "=== DARWIN SYSTEM MONITOR ==="
echo "Dell Precision 5860 | RTX 4000 ADA 20GB | 64GB RAM"
echo "=============================================="

# GPU Status
echo -e "\n🎮 GPU Status:"
nvidia-smi --query-gpu=name,temperature.gpu,utilization.gpu,utilization.memory,memory.used,memory.total --format=csv,noheader,nounits | \
    awk -F', ' '{printf "  %s\n  Temp: %s°C | GPU: %s%% | VRAM: %s/%s MB (%s%%)\n", $1, $2, $3, $5, $6, $4}'

# Disk Usage
echo -e "\n💾 Storage:"
echo "  SSD C: $(df -h /mnt/c | awk 'NR==2 {print $3 "/" $2 " (" $5 ")"}')"
echo "  SSD D: $(df -h /mnt/d | awk 'NR==2 {print $3 "/" $2 " (" $5 ")"}')"
echo "  HDD E: $(df -h /mnt/e | awk 'NR==2 {print $3 "/" $2 " (" $5 ")"}')"
echo "  HDD F: $(df -h /mnt/f | awk 'NR==2 {print $3 "/" $2 " (" $5 ")"}')"

# Docker Status
echo -e "\n🐳 Docker Services:"
docker ps --format "table {{.Names}}\t{{.Status}}\t{{.Ports}}" | grep darwin

# Model sizes
echo -e "\n🤖 AI Models:"
if [ -d /mnt/d/models/ollama ]; then
    du -sh /mnt/d/models/ollama/* 2>/dev/null | head -5
fi

# Memory usage
echo -e "\n💾 Memory:"
free -h | awk 'NR==2 {printf "  RAM: %s/%s (%.0f%%)\n", $3, $2, ($3/$2)*100}'

# Network
echo -e "\n🌐 Endpoints:"
echo "  API: http://localhost:8090"
echo "  MCP: http://localhost:3333"
echo "  Jupyter: http://localhost:8888"
echo "  Public: https://api.agourakis.med.br (se configurado)"
EOF
chmod +x monitor-darwin.sh

echo "✅ Scripts de migração criados!"
echo ""
echo "📋 Próximos passos:"
echo "1. Revise docker-compose.optimized.yml"
echo "2. Pare os containers atuais: docker compose down"
echo "3. Inicie com nova config: docker compose -f docker-compose.optimized.yml up -d"
echo "4. Execute backup regular: ./backup-darwin.sh"
echo "5. Monitor performance: ./monitor-darwin.sh"
echo ""
echo "💡 Dicas:"
echo "- Use 'watch -n 1 ./monitor-darwin.sh' para monitoramento contínuo"
echo "- Adicione backup-darwin.sh ao cron para backups diários"
echo "- A RTX 4000 ADA está configurada para usar 80% da VRAM com JAX"