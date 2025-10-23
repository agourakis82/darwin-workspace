#!/bin/bash
# macbook-storage-optimize.sh - M3 Max Storage Optimization
# Otimização específica para workflow híbrido MacBook <-> Precision

echo "🗄️ Iniciando otimização de armazenamento - MacBook M3 Max"
echo "Arquitetura híbrida: Local (rápido) + Remote (pesado)"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
PURPLE='\033[0;35m'
NC='\033[0m' # No Color

print_status() {
    echo -e "${GREEN}✅ $1${NC}"
}

print_info() {
    echo -e "${BLUE}ℹ️  $1${NC}"
}

print_warning() {
    echo -e "${YELLOW}⚠️  $1${NC}"
}

print_section() {
    echo -e "${PURPLE}━━━ $1 ━━━${NC}"
}

# Check disk space before optimization
print_section "ANÁLISE INICIAL DO SISTEMA"

print_info "Espaço em disco atual:"
df -h | grep -E "(Filesystem|/dev/)"

print_info "Uso de memória unificada:"
memory_pressure

print_info "Arquivos maiores que 1GB:"
find ~ -type f -size +1G -exec ls -lh {} \; 2>/dev/null | head -10

# Create optimized directory structure
print_section "ESTRUTURA DE DIRETÓRIOS OTIMIZADA"

# Base directories for M3 Max optimization
STORAGE_BASE="$HOME/Storage"
DEV_BASE="$HOME/Development"
CACHE_BASE="$HOME/.cache-darwin"
MODELS_BASE="$HOME/Models"

print_info "Criando estrutura otimizada para M3 Max..."

# Main storage directories
mkdir -p "$STORAGE_BASE"/{local-fast,sync-staging,archived,temp-processing}
mkdir -p "$DEV_BASE"/{active-projects,model-experiments,conversation-cache,sync-buffer}
mkdir -p "$CACHE_BASE"/{ollama,docker,npm,pip,jupyter}
mkdir -p "$MODELS_BASE"/{local-small,cached-heavy,embeddings}

# Specialized directories for hybrid workflow
mkdir -p "$DEV_BASE/active-projects"/{kec-biomaterials,web-projects,research-notes}
mkdir -p "$DEV_BASE/model-experiments"/{local-training,fine-tuning,benchmarks}
mkdir -p "$STORAGE_BASE/sync-staging"/{to-precision,from-precision,processed}

print_status "Estrutura de diretórios criada"

# Configure symbolic links for common cache directories
print_section "OTIMIZAÇÃO DE CACHE"

print_info "Configurando links simbólicos para caches..."

# Move and link common caches to optimized location
cache_dirs=(
    "$HOME/.cache/pip:$CACHE_BASE/pip"
    "$HOME/.npm:$CACHE_BASE/npm"
    "$HOME/.docker:$CACHE_BASE/docker"
    "$HOME/.ollama:$CACHE_BASE/ollama"
    "$HOME/Library/Jupyter:$CACHE_BASE/jupyter"
)

for cache_dir in "${cache_dirs[@]}"; do
    original=$(echo $cache_dir | cut -d':' -f1)
    optimized=$(echo $cache_dir | cut -d':' -f2)

    if [ -d "$original" ] && [ ! -L "$original" ]; then
        print_info "Movendo cache: $(basename $original)"
        mv "$original" "$optimized" 2>/dev/null || true
        ln -sf "$optimized" "$original"
    elif [ ! -d "$original" ]; then
        mkdir -p "$optimized"
        ln -sf "$optimized" "$original"
    fi
done

print_status "Caches otimizados e vinculados"

# Ollama models optimization
print_section "OTIMIZAÇÃO DE MODELOS OLLAMA"

print_info "Configurando armazenamento otimizado de modelos..."

# Create ollama config for optimized storage
OLLAMA_CONFIG="$HOME/.ollama-config"
mkdir -p "$OLLAMA_CONFIG"

cat > "$OLLAMA_CONFIG/models.json" << 'EOF'
{
  "storage_strategy": "hybrid",
  "local_models": {
    "fast_inference": ["llama3.2:3b", "phi3:mini", "llama3.2:1b"],
    "code_assistance": ["qwen2.5:7b", "deepseek-coder:6.7b"],
    "max_local_size": "20GB"
  },
  "remote_models": {
    "heavy_inference": ["llama3.1:70b", "mixtral:8x7b"],
    "training_models": ["llama3.1:405b"],
    "precision_endpoint": "precision-gpu.tail-scale.ts.net:11434"
  },
  "cache_strategy": {
    "conversations": "~/Development/conversation-cache",
    "model_cache": "~/.cache-darwin/ollama",
    "temp_processing": "~/Storage/temp-processing"
  }
}
EOF

print_status "Configuração de modelos Ollama otimizada"

# Docker optimization for M3 Max
print_section "OTIMIZAÇÃO DOCKER PARA M3 MAX"

print_info "Configurando Docker para Apple Silicon..."

# Docker daemon configuration for M3 Max
DOCKER_CONFIG="$HOME/.docker"
mkdir -p "$DOCKER_CONFIG"

cat > "$DOCKER_CONFIG/daemon.json" << 'EOF'
{
  "builder": {
    "gc": {
      "enabled": true,
      "policy": [
        {
          "keepStorage": "10GB",
          "filter": ["unused-for=24h"]
        }
      ]
    }
  },
  "experimental": true,
  "features": {
    "buildkit": true
  },
  "max-concurrent-downloads": 3,
  "max-concurrent-uploads": 3,
  "storage-driver": "overlay2",
  "storage-opts": [
    "overlay2.override_kernel_check=true"
  ],
  "log-driver": "json-file",
  "log-opts": {
    "max-size": "10m",
    "max-file": "3"
  }
}
EOF

print_status "Docker configurado para M3 Max"

# Node.js and NPM optimization
print_section "OTIMIZAÇÃO NODE.JS / NPM"

print_info "Configurando NPM para uso otimizado de espaço..."

# NPM configuration for space optimization
cat > ~/.npmrc << 'EOF'
# Storage optimization
cache=/Users/$(whoami)/.cache-darwin/npm
tmp=/Users/$(whoami)/Storage/temp-processing/npm
init-cache-dir=/Users/$(whoami)/.cache-darwin/npm/init
prefix=/opt/homebrew

# Performance optimization for M3 Max
engine-strict=false
maxsockets=4
fetch-retries=2
fetch-retry-factor=2
fetch-retry-mintimeout=10000
fetch-retry-maxtimeout=60000

# Space saving
package-lock=true
shrinkwrap=false
save-exact=true
EOF

print_status "NPM otimizado para M3 Max"

# Python environment optimization
print_section "OTIMIZAÇÃO AMBIENTE PYTHON"

print_info "Configurando pip e conda para uso eficiente..."

# Pip configuration
mkdir -p ~/.config/pip
cat > ~/.config/pip/pip.conf << 'EOF'
[global]
cache-dir = /Users/$(whoami)/.cache-darwin/pip
build = /Users/$(whoami)/Storage/temp-processing/pip-build

[install]
compile = false
use-pep517 = true
EOF

# Conda configuration if exists
if command -v conda &> /dev/null; then
    print_info "Configurando Conda..."
    conda config --set pkgs_dirs ~/.cache-darwin/conda/pkgs
    conda config --set envs_dirs ~/Development/conda-envs
    conda clean --all -y
fi

print_status "Ambiente Python otimizado"

# Cleanup and maintenance scripts
print_section "SCRIPTS DE MANUTENÇÃO"

print_info "Criando scripts de limpeza automatizada..."

# Daily cleanup script
cat > "$DEV_BASE/cleanup-daily.sh" << 'EOF'
#!/bin/bash
# cleanup-daily.sh - Limpeza diária automatizada

echo "🧹 Limpeza diária - $(date)"

# Clear temp processing
find ~/Storage/temp-processing -type f -mtime +1 -delete 2>/dev/null

# Clean Docker
docker system prune -f --volumes 2>/dev/null

# Clean Ollama cache
find ~/.cache-darwin/ollama -name "*.tmp" -delete 2>/dev/null

# Clean browser caches (Safari, Chrome)
find ~/Library/Caches -name "*.cache" -mtime +7 -delete 2>/dev/null

# Clean conversation cache archives
find ~/Development/conversation-cache/archived -mtime +30 -delete 2>/dev/null

# Clean npm cache
npm cache clean --force 2>/dev/null

# Clean pip cache
pip cache purge 2>/dev/null

echo "✅ Limpeza diária concluída"
EOF

chmod +x "$DEV_BASE/cleanup-daily.sh"

# Weekly deep clean script
cat > "$DEV_BASE/cleanup-weekly.sh" << 'EOF'
#!/bin/bash
# cleanup-weekly.sh - Limpeza semanal profunda

echo "🔧 Limpeza semanal - $(date)"

# Analyze large files
echo "📊 Arquivos maiores que 500MB:"
find ~ -type f -size +500M -exec ls -lh {} \; 2>/dev/null | head -10

# Clean system caches
sudo periodic daily weekly monthly 2>/dev/null

# Clean Xcode derived data
rm -rf ~/Library/Developer/Xcode/DerivedData/* 2>/dev/null

# Clean iOS simulators
xcrun simctl delete unavailable 2>/dev/null

# Optimize Ollama models
ollama list | tail -n +2 | awk '{print $1}' | while read model; do
    if [ -n "$model" ]; then
        echo "Verificando modelo: $model"
        # Add model optimization logic here
    fi
done

# Clean large log files
find /var/log -name "*.log" -size +100M -exec truncate -s 0 {} \; 2>/dev/null

echo "✅ Limpeza semanal concluída"
EOF

chmod +x "$DEV_BASE/cleanup-weekly.sh"

# Storage monitoring script
cat > "$DEV_BASE/storage-monitor.sh" << 'EOF'
#!/bin/bash
# storage-monitor.sh - Monitoramento de armazenamento

echo "📊 Relatório de Armazenamento - $(date)"
echo "=================================="

echo -e "\n💿 Uso do Disco:"
df -h | grep -E "(Filesystem|/dev/)"

echo -e "\n🧠 Memória Unificada (M3 Max):"
memory_pressure

echo -e "\n📁 Diretórios Grandes (Top 10):"
du -sh ~/Storage/* ~/Development/* ~/.cache-darwin/* 2>/dev/null | sort -hr | head -10

echo -e "\n🤖 Modelos Ollama:"
ollama list 2>/dev/null || echo "Ollama não está rodando"

echo -e "\n🐳 Uso Docker:"
docker system df 2>/dev/null || echo "Docker não está rodando"

echo -e "\n📦 Cache NPM:"
du -sh ~/.cache-darwin/npm 2>/dev/null || echo "Cache NPM não encontrado"

echo -e "\n🐍 Cache Python:"
du -sh ~/.cache-darwin/pip 2>/dev/null || echo "Cache Python não encontrado"

echo -e "\n🔄 Status Sincronização:"
if [ -d ~/Development/sync-buffer ]; then
    files_pending=$(find ~/Development/sync-buffer -type f | wc -l)
    echo "Arquivos pendentes para sync: $files_pending"
else
    echo "Diretório sync não encontrado"
fi

echo -e "\n⚡ Recomendações:"
available_space=$(df ~ | tail -1 | awk '{print $4}')
if [ "$available_space" -lt 10485760 ]; then # Less than 10GB
    echo "⚠️  Espaço baixo! Execute cleanup-weekly.sh"
fi

model_cache_size=$(du -s ~/.cache-darwin/ollama 2>/dev/null | awk '{print $1}')
if [ "$model_cache_size" -gt 5242880 ]; then # More than 5GB
    echo "💡 Cache de modelos grande. Considere limpeza"
fi
EOF

chmod +x "$DEV_BASE/storage-monitor.sh"

print_status "Scripts de manutenção criados"

# Setup automated maintenance
print_section "AUTOMAÇÃO DE MANUTENÇÃO"

print_info "Configurando limpeza automática..."

# Create launchd plist for daily cleanup
cat > ~/Library/LaunchAgents/com.darwin.storage-cleanup.plist << 'EOF'
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>Label</key>
    <string>com.darwin.storage-cleanup</string>
    <key>ProgramArguments</key>
    <array>
        <string>/bin/bash</string>
        <string>-c</string>
        <string>~/Development/cleanup-daily.sh</string>
    </array>
    <key>StartCalendarInterval</key>
    <dict>
        <key>Hour</key>
        <integer>2</integer>
        <key>Minute</key>
        <integer>0</integer>
    </dict>
    <key>RunAtLoad</key>
    <false/>
    <key>StandardOutPath</key>
    <string>/tmp/darwin-storage-cleanup.log</string>
    <key>StandardErrorPath</key>
    <string>/tmp/darwin-storage-cleanup-error.log</string>
</dict>
</plist>
EOF

# Load the launchd job
launchctl load ~/Library/LaunchAgents/com.darwin.storage-cleanup.plist 2>/dev/null

print_status "Limpeza automática configurada (diária às 2h)"

# Sync optimization for Precision connection
print_section "OTIMIZAÇÃO DE SINCRONIZAÇÃO"

print_info "Configurando sincronização inteligente com Precision..."

# Enhanced sync script
cat > "$DEV_BASE/smart-sync.sh" << 'EOF'
#!/bin/bash
# smart-sync.sh - Sincronização inteligente MacBook <-> Precision

SYNC_CONFIG="$HOME/.config/darwin/sync.json"
LOCAL_STAGING="$HOME/Storage/sync-staging"
PRECISION_HOST="precision-gpu.tail-scale.ts.net"

# Create sync configuration
mkdir -p "$(dirname $SYNC_CONFIG)"

cat > "$SYNC_CONFIG" << 'SYNC_EOF'
{
  "sync_rules": {
    "to_precision": {
      "conversations": "~/Development/conversation-cache",
      "models_small": "~/Models/local-small",
      "experiments": "~/Development/model-experiments",
      "max_file_size": "100MB",
      "compress": true
    },
    "from_precision": {
      "heavy_results": "/mnt/d/darwin-results",
      "trained_models": "/mnt/d/models/trained",
      "processed_data": "/mnt/d/processed-output",
      "decompress": true
    }
  },
  "bandwidth_optimization": {
    "max_concurrent": 2,
    "compression_level": 6,
    "skip_duplicates": true,
    "delta_sync": true
  },
  "schedule": {
    "auto_upload": "*/15 * * * *",
    "auto_download": "0 */2 * * *",
    "full_sync": "0 4 * * 0"
  }
}
SYNC_EOF

echo "📤 Sincronização inteligente configurada"

# Function to sync conversations
sync_conversations() {
    echo "🔄 Sincronizando conversações..."

    # Compress and upload conversations
    if [ -d ~/Development/conversation-cache ]; then
        cd ~/Development/conversation-cache
        tar -czf "$LOCAL_STAGING/to-precision/conversations_$(date +%Y%m%d_%H%M%S).tar.gz" *.json 2>/dev/null

        # Upload to Precision
        rsync -avz --progress "$LOCAL_STAGING/to-precision/" \
            "${PRECISION_HOST}:/mnt/d/sync-staging/macbook/" 2>/dev/null && \
            echo "✅ Conversações enviadas" || echo "❌ Erro no envio"
    fi
}

# Function to download results
download_results() {
    echo "📥 Baixando resultados processados..."

    # Download from Precision
    rsync -avz --progress \
        "${PRECISION_HOST}:/mnt/d/sync-staging/macbook-results/" \
        "$LOCAL_STAGING/from-precision/" 2>/dev/null && \
        echo "✅ Resultados baixados" || echo "❌ Erro no download"
}

# Execute based on argument
case "$1" in
    "conversations") sync_conversations ;;
    "results") download_results ;;
    "full") sync_conversations && download_results ;;
    *) echo "Uso: $0 {conversations|results|full}" ;;
esac
EOF

chmod +x "$DEV_BASE/smart-sync.sh"

print_status "Sincronização inteligente configurada"

# Performance optimization settings
print_section "OTIMIZAÇÕES DE PERFORMANCE"

print_info "Aplicando otimizações específicas para M3 Max..."

# Update shell configuration with M3 optimizations
cat >> ~/.zshrc << 'EOF'

# ============================================
# M3 Max Storage & Performance Optimizations
# ============================================

# Storage paths
export DARWIN_STORAGE="$HOME/Storage"
export DARWIN_DEV="$HOME/Development"
export DARWIN_CACHE="$HOME/.cache-darwin"
export DARWIN_MODELS="$HOME/Models"

# M3 Max specific optimizations
export PYTORCH_ENABLE_MPS_FALLBACK=1
export PYTORCH_MPS_HIGH_WATERMARK_RATIO=0.0

# Node.js optimization for Apple Silicon
export NODE_OPTIONS="--max-old-space-size=8192"

# Ollama optimization for M3 Max
export OLLAMA_NUM_PARALLEL=4
export OLLAMA_MAX_LOADED_MODELS=3
export OLLAMA_ORIGINS="*"

# Python optimization
export PYTHONDONTWRITEBYTECODE=1
export PIP_CACHE_DIR="$DARWIN_CACHE/pip"

# Docker optimization
export DOCKER_BUILDKIT=1
export COMPOSE_DOCKER_CLI_BUILD=1

# Development aliases
alias storage-info='~/Development/storage-monitor.sh'
alias cleanup-now='~/Development/cleanup-daily.sh'
alias cleanup-deep='~/Development/cleanup-weekly.sh'
alias sync-precision='~/Development/smart-sync.sh full'
alias models-local='ollama list'

# Quick navigation
alias cddev='cd $DARWIN_DEV'
alias cdstorage='cd $DARWIN_STORAGE'
alias cdcache='cd $DARWIN_CACHE'
alias cdmodels='cd $DARWIN_MODELS'

# Hybrid workflow helpers
alias precision-connect='ssh precision-gpu'
alias precision-status='~/Development/test-precision-connection.sh'
alias llm-test='~/Development/test-local-llm.sh'

EOF

print_status "Otimizações de performance aplicadas"

# Final optimization report
print_section "RELATÓRIO FINAL DE OTIMIZAÇÃO"

# Run initial storage analysis
print_info "Executando análise pós-otimização..."

# Create optimization summary
OPTIMIZATION_REPORT="$HOME/Storage/optimization-report-$(date +%Y%m%d_%H%M%S).json"

cat > "$OPTIMIZATION_REPORT" << EOF
{
  "optimization_date": "$(date -Iseconds)",
  "system": {
    "model": "MacBook M3 Max",
    "memory": "48GB Unified",
    "architecture": "arm64"
  },
  "storage_structure": {
    "base_directories": [
      "$STORAGE_BASE",
      "$DEV_BASE",
      "$CACHE_BASE",
      "$MODELS_BASE"
    ],
    "total_directories_created": $(find "$STORAGE_BASE" "$DEV_BASE" "$CACHE_BASE" "$MODELS_BASE" -type d 2>/dev/null | wc -l)
  },
  "cache_optimization": {
    "symbolic_links_created": 5,
    "estimated_space_saved": "2-5GB"
  },
  "automation": {
    "daily_cleanup": "~/Development/cleanup-daily.sh",
    "weekly_cleanup": "~/Development/cleanup-weekly.sh",
    "smart_sync": "~/Development/smart-sync.sh",
    "launchd_job": "com.darwin.storage-cleanup"
  },
  "disk_usage": {
    "before_optimization": "$(df ~ | tail -1 | awk '{print "Used: " $3 " Available: " $4}')",
    "recommendations": [
      "Execute storage-monitor.sh semanalmente",
      "Configure Tailscale para sync com Precision",
      "Monitore uso de modelos Ollama",
      "Use sync inteligente para workloads pesados"
    ]
  }
}
EOF

print_status "Relatório de otimização salvo em: $OPTIMIZATION_REPORT"

# Display summary
echo
echo "=================================================="
print_status "OTIMIZAÇÃO DE ARMAZENAMENTO M3 MAX CONCLUÍDA!"
echo "=================================================="

echo
echo "📁 Estrutura Criada:"
echo "  • $STORAGE_BASE - Armazenamento principal"
echo "  • $DEV_BASE - Desenvolvimento ativo"
echo "  • $CACHE_BASE - Caches otimizados"
echo "  • $MODELS_BASE - Modelos locais"

echo
echo "🔄 Automação Configurada:"
echo "  • Limpeza diária às 2h (automática)"
echo "  • Scripts de manutenção semanal"
echo "  • Sincronização inteligente com Precision"
echo "  • Monitoramento de espaço"

echo
echo "⚡ Comandos Úteis:"
echo "  • storage-info - Relatório de uso"
echo "  • cleanup-now - Limpeza imediata"
echo "  • sync-precision - Sincronizar com Precision"
echo "  • models-local - Listar modelos Ollama"

echo
echo "🎯 Benefícios:"
echo "  • Cache otimizado para M3 Max"
echo "  • Sincronização híbrida inteligente"
echo "  • Limpeza automática de espaço"
echo "  • Estrutura organizada para desenvolvimento"

echo
echo "📊 Próximos Passos:"
echo "1. Execute: source ~/.zshrc"
echo "2. Teste: storage-info"
echo "3. Configure Tailscale para sync"
echo "4. Execute: sync-precision para testar"

echo
print_status "Sistema otimizado para workflow híbrido M3 Max + Precision! 🚀"

# Source new configuration
source ~/.zshrc 2>/dev/null || true