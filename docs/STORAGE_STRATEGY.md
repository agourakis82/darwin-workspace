# 🖥️ Estratégia de Armazenamento - Dell Precision 5860
## Hardware: RTX 4000 ADA 20GB | 64GB RAM | SSDs + HDDs

## 📊 Distribuição Recomendada

### SSD C: (Sistema) - ~500GB
```
C:\
├── Windows/WSL2
├── Program Files (CUDA, Docker Desktop)
├── Users\[user]\workspace\      # Projetos ativos APENAS
│   └── kec-biomaterials-scaffolds\  # Darwin (código fonte)
└── ProgramData\Docker\          # Docker images base
```

### SSD D: (ML/AI Hot Storage) - 1TB
```
D:\
├── models\                      # Modelos AI ativos
│   ├── ollama\                 # Modelos Ollama (llama3.2, etc)
│   ├── huggingface\            # Cache HuggingFace
│   └── custom\                 # Seus modelos treinados
├── cache\
│   ├── docker-volumes\         # Volumes Docker performance-critical
│   ├── redis\                  # Redis persistence
│   └── chromadb\               # Vector DB indices
├── active-datasets\            # Datasets em uso ativo
│   ├── kec-2.0\               # Dados mestrado em processamento
│   └── current-experiments\   # Experimentos atuais
└── jupyter-workspaces\         # Notebooks ativos
```

### HDD E: (Cold Storage + Datasets) - 8TB
```
E:\
├── datasets\                   # Datasets grandes
│   ├── biomaterials\          # Literatura/papers
│   ├── medical-imaging\       # Imagens médicas
│   ├── molecular-data\        # Dados moleculares
│   └── archived-experiments\  # Experimentos antigos
├── backups\
│   ├── models\                # Backup modelos treinados
│   ├── code\                  # Snapshots código
│   └── databases\             # Dumps PostgreSQL/Redis
└── raw-data\                  # Dados brutos não processados
```

### HDD F: (Backup Mirror + Archive) - 8TB
```
F:\
├── mirror\                    # Mirror crítico do E:
│   ├── datasets\             # Replica datasets importantes
│   └── backups\              # Replica backups
├── archive\
│   ├── completed-projects\   # Projetos finalizados
│   ├── publications\         # Papers/dissertações
│   └── versions\             # Versões antigas modelos
└── media\                    # Videos, apresentações, etc
```

## 🐳 Docker Configuration

### docker-compose.storage.yml
```yaml
version: '3.8'

services:
  ollama:
    volumes:
      - D:/models/ollama:/root/.ollama        # SSD para modelos
      - E:/datasets:/datasets:ro              # HDD para datasets

  redis:
    volumes:
      - D:/cache/redis:/data                  # SSD para cache

  postgres:
    volumes:
      - D:/cache/postgres:/var/lib/postgresql/data  # SSD para DB
      - E:/backups/databases:/backups         # HDD para backups

  jupyter:
    volumes:
      - D:/jupyter-workspaces:/home/jovyan/work  # SSD workspace
      - E:/datasets:/datasets:ro                 # HDD datasets
      - D:/models:/models                        # SSD models

  chromadb:
    volumes:
      - D:/cache/chromadb:/chroma/chroma       # SSD para indices

volumes:
  # Usar drivers locais com paths específicos
  models:
    driver: local
    driver_opts:
      type: none
      device: D:/models
      o: bind
```

## 🚀 Performance Optimizations

### 1. Windows WSL2 Config
```bash
# .wslconfig em %UserProfile%
[wsl2]
memory=48GB              # 75% da RAM
processors=16           # Todos os cores
swap=16GB              # Swap no SSD D:
swapfile=D:\\wslswap.vhd
localhostForwarding=true

[experimental]
autoMemoryReclaim=gradual
sparseVhd=true
```

### 2. Docker Desktop Settings
```json
{
  "data-root": "D:\\cache\\docker",
  "storage-driver": "overlay2",
  "log-driver": "local",
  "log-opts": {
    "max-size": "10m",
    "max-file": "3"
  },
  "default-runtime": "nvidia",
  "runtimes": {
    "nvidia": {
      "path": "/usr/bin/nvidia-container-runtime"
    }
  }
}
```

### 3. CUDA/GPU Optimization
```bash
# Environment variables
export CUDA_VISIBLE_DEVICES=0
export TF_GPU_ALLOCATOR=cuda_malloc_async
export TF_FORCE_GPU_ALLOW_GROWTH=true
export JAX_CUDA_VERSION=12.0
export XLA_PYTHON_CLIENT_MEM_FRACTION=0.8  # 80% VRAM for JAX
```

## 📁 Estrutura de Projetos

### Darwin (KEC Biomaterials)
```
C:\Users\[user]\workspace\kec-biomaterials-scaffolds\  # Código
D:\models\custom\darwin\                               # Modelos
D:\active-datasets\kec-2.0\biomaterials\              # Datasets ativos
E:\datasets\biomaterials\                             # Arquivo completo
```

### Pipeline ML Mestrado
```
C:\Users\[user]\workspace\kec-2.0-pipeline\           # Código
D:\jupyter-workspaces\mestrado\                       # Notebooks
D:\active-datasets\kec-2.0\                          # Dados em processamento
E:\datasets\medical-imaging\                         # Imagens brutas
```

## 🔄 Backup Strategy

### Automated Backups
```bash
# Script backup diário (cron/Task Scheduler)
#!/bin/bash
# backup-darwin.sh

# Hot backup - SSD to HDD
rsync -av --delete D:/models/ E:/backups/models/
rsync -av --delete D:/cache/redis/ E:/backups/redis/

# Cold backup - HDD to HDD
rsync -av --delete E:/datasets/critical/ F:/mirror/datasets/
rsync -av --delete E:/backups/ F:/mirror/backups/

# PostgreSQL dump
docker exec postgres pg_dumpall > E:/backups/databases/dump_$(date +%Y%m%d).sql
```

### Git LFS for Large Files
```bash
# .gitattributes
*.model filter=lfs diff=lfs merge=lfs -text
*.weights filter=lfs diff=lfs merge=lfs -text
*.h5 filter=lfs diff=lfs merge=lfs -text
*.pkl filter=lfs diff=lfs merge=lfs -text
```

## 🎯 Comandos de Setup

### 1. Formatar HDDs (Windows)
```powershell
# PowerShell como Admin
Initialize-Disk -Number 1 -PartitionStyle GPT
New-Partition -DiskNumber 1 -UseMaximumSize -DriveLetter E
Format-Volume -DriveLetter E -FileSystem NTFS -NewFileSystemLabel "ML-Data"

Initialize-Disk -Number 2 -PartitionStyle GPT
New-Partition -DiskNumber 2 -UseMaximumSize -DriveLetter F
Format-Volume -DriveLetter F -FileSystem NTFS -NewFileSystemLabel "Backup"
```

### 2. Criar Estrutura
```bash
# No WSL2
mkdir -p /mnt/d/{models,cache,active-datasets,jupyter-workspaces}
mkdir -p /mnt/d/models/{ollama,huggingface,custom}
mkdir -p /mnt/d/cache/{docker-volumes,redis,chromadb,postgres}

mkdir -p /mnt/e/{datasets,backups,raw-data}
mkdir -p /mnt/e/datasets/{biomaterials,medical-imaging,molecular-data}
mkdir -p /mnt/e/backups/{models,code,databases}

mkdir -p /mnt/f/{mirror,archive,media}
```

### 3. Mover Darwin para Nova Estrutura
```bash
# Mover modelos Ollama
docker cp darwin-ollama:/root/.ollama /mnt/d/models/ollama/

# Atualizar docker-compose
sed -i 's|ollama_data:/root/.ollama|/mnt/d/models/ollama:/root/.ollama|g' docker-compose.local-hybrid.yml
```

## 📊 Monitoramento

### Disk Usage
```bash
# Monitor usage
df -h /mnt/d /mnt/e /mnt/f
du -sh /mnt/d/models/*
```

### GPU Monitor
```bash
# Watch GPU usage
watch -n 1 nvidia-smi
```

### IO Performance
```bash
# Test SSD speed
dd if=/dev/zero of=/mnt/d/test bs=1G count=1 oflag=direct
```

## 🚨 Importante

1. **SSD D:** Apenas dados "quentes" - máximo 70% ocupação
2. **HDD E:** Dados frios e datasets - pode usar 90%
3. **HDD F:** Sempre manter 20% livre para backups emergenciais
4. **Modelos grandes:** Symlinks do HDD para SSD quando em uso
5. **Cache Docker:** Limpar semanalmente com `docker system prune`

Essa estratégia maximiza a RTX 4000 ADA e os 64GB RAM! 🚀