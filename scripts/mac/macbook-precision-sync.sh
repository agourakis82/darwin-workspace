#!/bin/bash
# macbook-precision-sync.sh - Intelligent sync between MacBook M3 Max and Precision 5860
# Optimized for hybrid workflow with bandwidth and storage awareness

echo "🔄 Iniciando sincronização inteligente MacBook ↔ Precision"
echo "Workflow híbrido: M3 Max (local/rápido) + RTX 4000 ADA (pesado/remoto)"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
PURPLE='\033[0;35m'
CYAN='\033[0;36m'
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

print_error() {
    echo -e "${RED}❌ $1${NC}"
}

print_section() {
    echo -e "${PURPLE}━━━ $1 ━━━${NC}"
}

print_sync() {
    echo -e "${CYAN}🔄 $1${NC}"
}

# Configuration
PRECISION_HOST="precision-gpu.tail-scale.ts.net"
PRECISION_USER="agourakis82"
LOCAL_BASE="$HOME/Storage"
DEV_BASE="$HOME/Development"
SYNC_CONFIG="$HOME/.config/darwin/sync-config.json"
SYNC_LOG="$HOME/Storage/sync-logs/sync-$(date +%Y%m%d_%H%M%S).log"

# Create necessary directories
mkdir -p "$LOCAL_BASE"/{sync-staging,sync-logs,sync-archive}
mkdir -p "$DEV_BASE"/{conversation-cache,model-experiments,sync-buffer}
mkdir -p "$(dirname $SYNC_CONFIG)"

# Logging function
log_action() {
    echo "$(date -Iseconds) - $1" >> "$SYNC_LOG"
    echo "$1"
}

# Check connectivity to Precision
check_precision_connection() {
    print_info "Verificando conectividade com Precision..."

    if ping -c 1 "$PRECISION_HOST" &> /dev/null; then
        print_status "Precision acessível via Tailscale"
        return 0
    else
        print_error "Precision não acessível"
        return 1
    fi
}

# Check available bandwidth
check_bandwidth() {
    print_info "Estimando largura de banda disponível..."

    # Simple bandwidth test using curl
    local test_url="http://$PRECISION_HOST:8090/healthz"
    local start_time=$(date +%s)

    if curl -s --connect-timeout 5 "$test_url" > /dev/null; then
        local end_time=$(date +%s)
        local duration=$((end_time - start_time))

        if [ "$duration" -lt 2 ]; then
            echo "fast"
        elif [ "$duration" -lt 5 ]; then
            echo "medium"
        else
            echo "slow"
        fi
    else
        echo "unknown"
    fi
}

# Create or update sync configuration
create_sync_config() {
    print_info "Criando configuração de sincronização..."

    cat > "$SYNC_CONFIG" << 'EOF'
{
  "version": "2.0",
  "last_updated": "$(date -Iseconds)",
  "macbook": {
    "model": "M3 Max",
    "memory": "48GB",
    "storage": {
      "local_fast": "~/Storage",
      "development": "~/Development",
      "cache": "~/.cache-darwin",
      "models": "~/Models"
    },
    "capabilities": {
      "local_inference": ["llama3.2:3b", "qwen2.5:7b", "phi3:mini"],
      "max_model_size": "20GB",
      "preferred_tasks": ["code_completion", "chat", "light_processing"]
    }
  },
  "precision": {
    "model": "Dell Precision 5860",
    "gpu": "RTX 4000 ADA 20GB",
    "memory": "64GB",
    "storage": {
      "ssd_cache": "/mnt/d",
      "ml_dedicated": "/mnt/e",
      "web_backup": "/mnt/f"
    },
    "capabilities": {
      "heavy_inference": ["llama3.1:70b", "mixtral:8x7b", "llama3.1:405b"],
      "training": true,
      "batch_processing": true,
      "preferred_tasks": ["training", "heavy_inference", "batch_analysis"]
    }
  },
  "sync_rules": {
    "conversations": {
      "local_path": "~/Development/conversation-cache",
      "remote_path": "/mnt/d/sync-staging/macbook/conversations",
      "direction": "bidirectional",
      "compress": true,
      "max_age_days": 30
    },
    "experiments": {
      "local_path": "~/Development/model-experiments",
      "remote_path": "/mnt/e/ml-experiments/macbook",
      "direction": "to_remote",
      "compress": true,
      "exclude": ["*.tmp", "*.cache"]
    },
    "results": {
      "local_path": "~/Development/sync-buffer/results",
      "remote_path": "/mnt/d/sync-staging/macbook-results",
      "direction": "from_remote",
      "decompress": true,
      "auto_organize": true
    },
    "models": {
      "local_path": "~/Models/shared",
      "remote_path": "/mnt/e/models/shared",
      "direction": "bidirectional",
      "size_limit": "5GB",
      "priority": "high"
    },
    "code": {
      "local_path": "~/Development/active-projects",
      "remote_path": "/mnt/d/active-projects/macbook",
      "direction": "bidirectional",
      "real_time": false,
      "exclude": ["node_modules", ".git", "__pycache__"]
    }
  },
  "bandwidth_optimization": {
    "compression_level": 6,
    "parallel_transfers": 2,
    "chunk_size": "10MB",
    "resume_support": true,
    "delta_sync": true
  },
  "scheduling": {
    "auto_sync_interval": 300,
    "full_sync_time": "02:00",
    "priority_sync_time": "*/15 * * * *",
    "bandwidth_aware": true
  }
}
EOF

    print_status "Configuração de sincronização criada"
}

# Intelligent file classification
classify_file_priority() {
    local file_path="$1"
    local file_size=$(stat -f%z "$file_path" 2>/dev/null || echo 0)
    local file_age=$(( ($(date +%s) - $(stat -f%m "$file_path" 2>/dev/null || echo 0)) / 86400 ))

    # High priority: recent, small files
    if [ "$file_age" -lt 1 ] && [ "$file_size" -lt 10485760 ]; then # < 10MB
        echo "high"
    # Medium priority: recent or small files
    elif [ "$file_age" -lt 7 ] || [ "$file_size" -lt 104857600 ]; then # < 100MB
        echo "medium"
    # Low priority: old or large files
    else
        echo "low"
    fi
}

# Sync conversations with priority handling
sync_conversations() {
    local direction="$1"
    local bandwidth="$2"

    print_section "SINCRONIZAÇÃO DE CONVERSAÇÕES"

    local local_path="$DEV_BASE/conversation-cache"
    local remote_path="/mnt/d/sync-staging/macbook/conversations"
    local staging_path="$LOCAL_BASE/sync-staging/conversations"

    mkdir -p "$local_path" "$staging_path"

    case "$direction" in
        "upload"|"to_remote")
            print_sync "Enviando conversações para Precision..."

            if [ -d "$local_path" ] && [ "$(ls -A "$local_path" 2>/dev/null)" ]; then
                # Create timestamped archive
                local archive_name="conversations_$(date +%Y%m%d_%H%M%S).tar.gz"

                # Classify and prioritize files
                local high_priority=()
                local medium_priority=()
                local low_priority=()

                for file in "$local_path"/*.json; do
                    [ -f "$file" ] || continue

                    local priority=$(classify_file_priority "$file")
                    case "$priority" in
                        "high") high_priority+=("$file") ;;
                        "medium") medium_priority+=("$file") ;;
                        "low") low_priority+=("$file") ;;
                    esac
                done

                # Upload based on bandwidth and priority
                if [ "$bandwidth" = "fast" ]; then
                    print_info "Largura de banda alta - enviando todos os arquivos"
                    tar -czf "$staging_path/$archive_name" -C "$local_path" . 2>/dev/null
                elif [ "$bandwidth" = "medium" ]; then
                    print_info "Largura de banda média - priorizando arquivos importantes"
                    tar -czf "$staging_path/$archive_name" "${high_priority[@]}" "${medium_priority[@]}" 2>/dev/null
                else
                    print_info "Largura de banda baixa - apenas arquivos prioritários"
                    tar -czf "$staging_path/$archive_name" "${high_priority[@]}" 2>/dev/null
                fi

                # Upload to Precision
                if rsync -avz --progress "$staging_path/$archive_name" \
                    "${PRECISION_USER}@${PRECISION_HOST}:${remote_path}/" 2>/dev/null; then

                    print_status "Conversações enviadas com sucesso"
                    log_action "Uploaded conversations: $archive_name"

                    # Archive locally uploaded files
                    mkdir -p "$LOCAL_BASE/sync-archive/conversations/$(date +%Y%m%d)"
                    mv "$local_path"/*.json "$LOCAL_BASE/sync-archive/conversations/$(date +%Y%m%d)/" 2>/dev/null

                    # Clean staging
                    rm -f "$staging_path/$archive_name"
                else
                    print_error "Falha no envio de conversações"
                    log_action "Failed to upload conversations"
                fi
            else
                print_info "Nenhuma conversação para sincronizar"
            fi
            ;;

        "download"|"from_remote")
            print_sync "Baixando conversações do Precision..."

            # Download processed conversations
            if rsync -avz --progress \
                "${PRECISION_USER}@${PRECISION_HOST}:${remote_path}/processed/" \
                "$staging_path/" 2>/dev/null; then

                print_status "Conversações baixadas com sucesso"

                # Extract and organize
                for archive in "$staging_path"/*.tar.gz; do
                    [ -f "$archive" ] || continue
                    tar -xzf "$archive" -C "$DEV_BASE/sync-buffer/" 2>/dev/null
                    rm -f "$archive"
                done

                log_action "Downloaded processed conversations"
            else
                print_warning "Nenhuma conversação processada disponível"
            fi
            ;;
    esac
}

# Sync model experiments
sync_experiments() {
    local bandwidth="$1"

    print_section "SINCRONIZAÇÃO DE EXPERIMENTOS"

    local local_path="$DEV_BASE/model-experiments"
    local remote_path="/mnt/e/ml-experiments/macbook"

    print_sync "Enviando experimentos para processamento no Precision..."

    if [ -d "$local_path" ] && [ "$(ls -A "$local_path" 2>/dev/null)" ]; then
        # Create experiment package
        local exp_package="experiment_$(date +%Y%m%d_%H%M%S).tar.gz"

        # Exclude large temporary files
        tar -czf "$LOCAL_BASE/sync-staging/$exp_package" \
            --exclude="*.tmp" \
            --exclude="*.cache" \
            --exclude="__pycache__" \
            --exclude="*.pyc" \
            -C "$local_path" . 2>/dev/null

        # Upload based on bandwidth
        local rsync_opts="-avz --progress"
        if [ "$bandwidth" = "slow" ]; then
            rsync_opts="$rsync_opts --bwlimit=1000"  # Limit to 1MB/s
        fi

        if rsync $rsync_opts "$LOCAL_BASE/sync-staging/$exp_package" \
            "${PRECISION_USER}@${PRECISION_HOST}:${remote_path}/" 2>/dev/null; then

            print_status "Experimentos enviados para processamento"
            log_action "Uploaded experiments: $exp_package"

            # Clean local staging
            rm -f "$LOCAL_BASE/sync-staging/$exp_package"
        else
            print_error "Falha no envio de experimentos"
        fi
    else
        print_info "Nenhum experimento para sincronizar"
    fi
}

# Download results from Precision
sync_results() {
    print_section "SINCRONIZAÇÃO DE RESULTADOS"

    local remote_path="/mnt/d/sync-staging/macbook-results"
    local local_path="$DEV_BASE/sync-buffer/results"

    mkdir -p "$local_path"

    print_sync "Baixando resultados processados do Precision..."

    if rsync -avz --progress \
        "${PRECISION_USER}@${PRECISION_HOST}:${remote_path}/" \
        "$local_path/" 2>/dev/null; then

        print_status "Resultados baixados com sucesso"
        log_action "Downloaded results from Precision"

        # Auto-organize results
        if [ "$(ls -A "$local_path" 2>/dev/null)" ]; then
            print_info "Organizando resultados automaticamente..."

            for result_file in "$local_path"/*; do
                [ -f "$result_file" ] || continue

                local file_type=$(file -b --mime-type "$result_file")
                local target_dir=""

                case "$file_type" in
                    "application/json") target_dir="$local_path/json" ;;
                    "text/csv") target_dir="$local_path/data" ;;
                    "image/*") target_dir="$local_path/images" ;;
                    "application/zip"|"application/gzip") target_dir="$local_path/archives" ;;
                    *) target_dir="$local_path/misc" ;;
                esac

                mkdir -p "$target_dir"
                mv "$result_file" "$target_dir/" 2>/dev/null
            done

            print_status "Resultados organizados por tipo"
        fi
    else
        print_info "Nenhum resultado disponível para download"
    fi
}

# Sync shared models
sync_models() {
    local direction="$1"
    local bandwidth="$2"

    print_section "SINCRONIZAÇÃO DE MODELOS"

    local local_path="$HOME/Models/shared"
    local remote_path="/mnt/e/models/shared"

    mkdir -p "$local_path"

    case "$direction" in
        "upload"|"to_remote")
            print_sync "Enviando modelos para Precision..."

            if [ -d "$local_path" ] && [ "$(ls -A "$local_path" 2>/dev/null)" ]; then
                # Check model sizes and bandwidth limitations
                for model_dir in "$local_path"/*; do
                    [ -d "$model_dir" ] || continue

                    local model_size=$(du -sm "$model_dir" | awk '{print $1}')
                    local model_name=$(basename "$model_dir")

                    # Skip large models on slow connections
                    if [ "$bandwidth" = "slow" ] && [ "$model_size" -gt 1000 ]; then
                        print_warning "Pulando modelo grande '$model_name' (${model_size}MB) devido à largura de banda"
                        continue
                    fi

                    print_info "Enviando modelo: $model_name (${model_size}MB)"

                    if rsync -avz --progress "$model_dir/" \
                        "${PRECISION_USER}@${PRECISION_HOST}:${remote_path}/${model_name}/" 2>/dev/null; then
                        print_status "Modelo '$model_name' enviado"
                        log_action "Uploaded model: $model_name (${model_size}MB)"
                    else
                        print_error "Falha no envio do modelo '$model_name'"
                    fi
                done
            else
                print_info "Nenhum modelo para enviar"
            fi
            ;;

        "download"|"from_remote")
            print_sync "Baixando modelos do Precision..."

            # List available models on Precision
            if ssh "${PRECISION_USER}@${PRECISION_HOST}" "ls -la ${remote_path}" 2>/dev/null; then
                # Download only small/medium models to MacBook
                ssh "${PRECISION_USER}@${PRECISION_HOST}" \
                    "find ${remote_path} -maxdepth 1 -type d -exec du -sm {} \;" 2>/dev/null | \
                    while read size model_path; do
                        local model_name=$(basename "$model_path")

                        # Skip if too large for local storage
                        if [ "$size" -gt 5000 ]; then # > 5GB
                            print_info "Pulando modelo grande '$model_name' (${size}MB)"
                            continue
                        fi

                        print_info "Baixando modelo: $model_name (${size}MB)"

                        if rsync -avz --progress \
                            "${PRECISION_USER}@${PRECISION_HOST}:${model_path}/" \
                            "$local_path/${model_name}/" 2>/dev/null; then
                            print_status "Modelo '$model_name' baixado"
                            log_action "Downloaded model: $model_name (${size}MB)"
                        fi
                    done
            else
                print_info "Nenhum modelo disponível para download"
            fi
            ;;
    esac
}

# Sync active projects (code)
sync_code() {
    local direction="$1"

    print_section "SINCRONIZAÇÃO DE CÓDIGO"

    local local_path="$DEV_BASE/active-projects"
    local remote_path="/mnt/d/active-projects/macbook"

    mkdir -p "$local_path"

    case "$direction" in
        "upload"|"to_remote")
            print_sync "Enviando projetos ativos para Precision..."

            if [ -d "$local_path" ] && [ "$(ls -A "$local_path" 2>/dev/null)" ]; then
                rsync -avz --progress \
                    --exclude="node_modules" \
                    --exclude=".git" \
                    --exclude="__pycache__" \
                    --exclude="*.pyc" \
                    --exclude=".env" \
                    --exclude="*.log" \
                    "$local_path/" \
                    "${PRECISION_USER}@${PRECISION_HOST}:${remote_path}/" 2>/dev/null && \
                    print_status "Código sincronizado com Precision" || \
                    print_error "Falha na sincronização de código"
            fi
            ;;

        "download"|"from_remote")
            print_sync "Baixando atualizações de código do Precision..."

            rsync -avz --progress \
                "${PRECISION_USER}@${PRECISION_HOST}:${remote_path}/" \
                "$local_path/" 2>/dev/null && \
                print_status "Código atualizado do Precision" || \
                print_info "Nenhuma atualização de código disponível"
            ;;
    esac
}

# Main sync function
perform_sync() {
    local sync_type="$1"
    local direction="$2"

    # Check connection first
    if ! check_precision_connection; then
        print_error "Não é possível conectar ao Precision. Verifique o Tailscale."
        exit 1
    fi

    # Assess bandwidth
    local bandwidth=$(check_bandwidth)
    print_info "Largura de banda detectada: $bandwidth"

    # Create sync configuration if it doesn't exist
    if [ ! -f "$SYNC_CONFIG" ]; then
        create_sync_config
    fi

    # Start sync log
    log_action "Starting sync - Type: $sync_type, Direction: $direction, Bandwidth: $bandwidth"

    case "$sync_type" in
        "conversations")
            sync_conversations "$direction" "$bandwidth"
            ;;
        "experiments")
            sync_experiments "$bandwidth"
            ;;
        "results")
            sync_results
            ;;
        "models")
            sync_models "$direction" "$bandwidth"
            ;;
        "code")
            sync_code "$direction"
            ;;
        "full")
            print_section "SINCRONIZAÇÃO COMPLETA"
            sync_conversations "upload" "$bandwidth"
            sync_experiments "$bandwidth"
            sync_results
            sync_models "bidirectional" "$bandwidth"
            sync_code "bidirectional"
            ;;
        "priority")
            print_section "SINCRONIZAÇÃO PRIORITÁRIA"
            sync_conversations "upload" "$bandwidth"
            sync_results
            ;;
        *)
            print_error "Tipo de sincronização inválido: $sync_type"
            echo "Uso: $0 {conversations|experiments|results|models|code|full|priority} [upload|download|bidirectional]"
            exit 1
            ;;
    esac

    log_action "Sync completed - Type: $sync_type"
}

# Status check function
check_sync_status() {
    print_section "STATUS DE SINCRONIZAÇÃO"

    print_info "Conectividade:"
    check_precision_connection && print_status "Precision acessível" || print_error "Precision inacessível"

    print_info "Arquivos pendentes para sync:"
    local pending_conversations=$(find "$DEV_BASE/conversation-cache" -name "*.json" 2>/dev/null | wc -l)
    local pending_experiments=$(find "$DEV_BASE/model-experiments" -type f 2>/dev/null | wc -l)
    local available_results=$(ssh "${PRECISION_USER}@${PRECISION_HOST}" "ls /mnt/d/sync-staging/macbook-results 2>/dev/null | wc -l" 2>/dev/null || echo "0")

    echo "  • Conversações: $pending_conversations"
    echo "  • Experimentos: $pending_experiments"
    echo "  • Resultados disponíveis: $available_results"

    print_info "Último sync:"
    if [ -f "$SYNC_LOG" ]; then
        tail -n 1 "$SYNC_LOG"
    else
        echo "  • Nenhum sync registrado"
    fi

    print_info "Espaço de armazenamento:"
    df -h "$LOCAL_BASE" "$DEV_BASE" 2>/dev/null | tail -n +2
}

# Main execution
case "$1" in
    "status")
        check_sync_status
        ;;
    "")
        echo "🔄 Sincronização Inteligente MacBook ↔ Precision"
        echo
        echo "Uso: $0 <comando> [direção]"
        echo
        echo "Comandos:"
        echo "  conversations  - Sincronizar conversações"
        echo "  experiments    - Enviar experimentos para processamento"
        echo "  results        - Baixar resultados processados"
        echo "  models         - Sincronizar modelos compartilhados"
        echo "  code           - Sincronizar código de projetos"
        echo "  full           - Sincronização completa"
        echo "  priority       - Apenas itens prioritários"
        echo "  status         - Verificar status da sincronização"
        echo
        echo "Direções (opcional):"
        echo "  upload         - Enviar para Precision"
        echo "  download       - Baixar do Precision"
        echo "  bidirectional  - Ambas as direções (padrão)"
        echo
        echo "Exemplos:"
        echo "  $0 conversations upload"
        echo "  $0 full"
        echo "  $0 priority"
        echo "  $0 status"
        ;;
    *)
        perform_sync "$1" "${2:-bidirectional}"
        ;;
esac