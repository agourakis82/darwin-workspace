#!/bin/bash
# macbook-storage-monitor.sh - Advanced storage monitoring for M3 Max
# Real-time storage analytics with intelligent alerts and recommendations

echo "📊 Monitor de Armazenamento - MacBook M3 Max"
echo "Análise em tempo real com alertas inteligentes"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
PURPLE='\033[0;35m'
CYAN='\033[0;36m'
BOLD='\033[1m'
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
    echo -e "${PURPLE}${BOLD}━━━ $1 ━━━${NC}"
}

print_metric() {
    echo -e "${CYAN}📈 $1${NC}"
}

# Configuration
MONITOR_CONFIG="$HOME/.config/darwin/storage-monitor.json"
REPORTS_DIR="$HOME/Storage/storage-reports"
ALERTS_LOG="$HOME/Storage/storage-alerts.log"
THRESHOLDS_CONFIG="$HOME/.config/darwin/storage-thresholds.json"

# Create necessary directories
mkdir -p "$(dirname $MONITOR_CONFIG)" "$REPORTS_DIR" "$(dirname $ALERTS_LOG)"

# Initialize configuration
initialize_config() {
    if [ ! -f "$MONITOR_CONFIG" ]; then
        print_info "Criando configuração do monitor..."

        cat > "$MONITOR_CONFIG" << 'EOF'
{
  "version": "1.0",
  "monitoring": {
    "interval_seconds": 300,
    "detailed_scan_hours": [2, 14],
    "report_retention_days": 30,
    "alert_cooldown_minutes": 60
  },
  "watched_directories": {
    "storage_base": "~/Storage",
    "development": "~/Development",
    "cache": "~/.cache-darwin",
    "models": "~/Models",
    "downloads": "~/Downloads",
    "desktop": "~/Desktop",
    "documents": "~/Documents"
  },
  "file_categories": {
    "large_files": "> 1GB",
    "ml_models": "*.bin, *.safetensors, *.gguf",
    "cache_files": "*.cache, *.tmp",
    "logs": "*.log",
    "archives": "*.zip, *.tar.gz, *.dmg",
    "media": "*.mov, *.mp4, *.jpg, *.png"
  },
  "integrations": {
    "precision_sync": true,
    "ollama_monitoring": true,
    "docker_monitoring": true,
    "development_tools": true
  }
}
EOF

        print_status "Configuração do monitor criada"
    fi

    if [ ! -f "$THRESHOLDS_CONFIG" ]; then
        print_info "Criando configuração de alertas..."

        cat > "$THRESHOLDS_CONFIG" << 'EOF'
{
  "disk_space": {
    "critical": "< 5GB",
    "warning": "< 20GB",
    "info": "< 50GB"
  },
  "directory_sizes": {
    "cache_max": "10GB",
    "models_max": "30GB",
    "downloads_max": "5GB",
    "logs_max": "1GB"
  },
  "file_age": {
    "cache_cleanup": "7 days",
    "downloads_cleanup": "30 days",
    "logs_cleanup": "14 days"
  },
  "growth_rate": {
    "daily_growth_warning": "1GB",
    "weekly_growth_critical": "10GB"
  }
}
EOF

        print_status "Configuração de alertas criada"
    fi
}

# Get disk usage in bytes
get_disk_usage() {
    df ~ | tail -1 | awk '{print $2 " " $3 " " $4}'
}

# Convert bytes to human readable
bytes_to_human() {
    local bytes=$1
    if [ "$bytes" -gt 1073741824 ]; then
        echo "$(echo "scale=2; $bytes/1073741824" | bc)GB"
    elif [ "$bytes" -gt 1048576 ]; then
        echo "$(echo "scale=2; $bytes/1048576" | bc)MB"
    else
        echo "$(echo "scale=2; $bytes/1024" | bc)KB"
    fi
}

# Check if threshold is exceeded
check_threshold() {
    local current=$1
    local threshold=$2
    local unit=$3

    # Convert threshold to bytes
    local threshold_bytes
    case "$unit" in
        "GB") threshold_bytes=$((threshold * 1073741824)) ;;
        "MB") threshold_bytes=$((threshold * 1048576)) ;;
        "KB") threshold_bytes=$((threshold * 1024)) ;;
        *) threshold_bytes=$threshold ;;
    esac

    [ "$current" -gt "$threshold_bytes" ]
}

# Log alert
log_alert() {
    local level="$1"
    local message="$2"
    echo "$(date -Iseconds) [$level] $message" >> "$ALERTS_LOG"

    case "$level" in
        "CRITICAL") print_error "$message" ;;
        "WARNING") print_warning "$message" ;;
        "INFO") print_info "$message" ;;
    esac
}

# System overview
show_system_overview() {
    print_section "VISÃO GERAL DO SISTEMA"

    # Disk space
    local disk_info=($(get_disk_usage))
    local total_space=${disk_info[0]}
    local used_space=${disk_info[1]}
    local free_space=${disk_info[2]}

    local total_gb=$(echo "scale=2; $total_space/1024/1024" | bc)
    local used_gb=$(echo "scale=2; $used_space/1024/1024" | bc)
    local free_gb=$(echo "scale=2; $free_space/1024/1024" | bc)
    local usage_percent=$(echo "scale=1; $used_space*100/$total_space" | bc)

    echo "💿 Armazenamento Principal:"
    echo "  Total: ${total_gb}GB"
    echo "  Usado: ${used_gb}GB (${usage_percent}%)"
    echo "  Livre: ${free_gb}GB"

    # Color-coded usage bar
    local bar_length=40
    local used_bars=$((${usage_percent%.*} * bar_length / 100))
    local free_bars=$((bar_length - used_bars))

    echo -n "  ["
    for ((i=0; i<used_bars; i++)); do echo -n "█"; done
    for ((i=0; i<free_bars; i++)); do echo -n "░"; done
    echo "] ${usage_percent}%"

    # Alert check
    if [ "${free_gb%.*}" -lt 5 ]; then
        log_alert "CRITICAL" "Espaço em disco crítico: ${free_gb}GB restantes"
    elif [ "${free_gb%.*}" -lt 20 ]; then
        log_alert "WARNING" "Espaço em disco baixo: ${free_gb}GB restantes"
    fi

    # Memory pressure
    echo
    echo "🧠 Pressão de Memória (M3 Max):"
    memory_pressure | head -5

    # System load
    echo
    echo "⚡ Carga do Sistema:"
    uptime
}

# Directory analysis
analyze_directories() {
    print_section "ANÁLISE DE DIRETÓRIOS"

    local base_dirs=(
        "$HOME/Storage:Storage"
        "$HOME/Development:Development"
        "$HOME/.cache-darwin:Cache"
        "$HOME/Models:Models"
        "$HOME/Downloads:Downloads"
        "$HOME/Desktop:Desktop"
        "$HOME/Documents:Documents"
    )

    echo "📁 Uso por Diretório:"
    printf "%-15s %-10s %-10s %-s\n" "DIRETÓRIO" "TAMANHO" "ARQUIVOS" "STATUS"
    printf "%.15s %.10s %.10s %.s\n" "───────────────" "──────────" "──────────" "──────────"

    for dir_info in "${base_dirs[@]}"; do
        local dir_path=$(echo $dir_info | cut -d':' -f1)
        local dir_name=$(echo $dir_info | cut -d':' -f2)

        if [ -d "$dir_path" ]; then
            local size_kb=$(du -sk "$dir_path" 2>/dev/null | awk '{print $1}')
            local size_human=$(bytes_to_human $((size_kb * 1024)))
            local file_count=$(find "$dir_path" -type f 2>/dev/null | wc -l | tr -d ' ')

            # Status based on size and content
            local status="✅"
            case "$dir_name" in
                "Cache")
                    if [ "$size_kb" -gt 10485760 ]; then status="⚠️"; fi # > 10GB
                    ;;
                "Models")
                    if [ "$size_kb" -gt 31457280 ]; then status="⚠️"; fi # > 30GB
                    ;;
                "Downloads")
                    if [ "$size_kb" -gt 5242880 ]; then status="🧹"; fi # > 5GB
                    ;;
            esac

            printf "%-15s %-10s %-10s %-s\n" "$dir_name" "$size_human" "$file_count" "$status"
        else
            printf "%-15s %-10s %-10s %-s\n" "$dir_name" "N/A" "0" "❌"
        fi
    done
}

# File type analysis
analyze_file_types() {
    print_section "ANÁLISE POR TIPO DE ARQUIVO"

    print_info "Analisando tipos de arquivo no sistema..."

    # Large files analysis
    echo "🔍 Arquivos Grandes (>1GB):"
    find ~ -type f -size +1G -exec ls -lh {} \; 2>/dev/null | \
    head -10 | \
    while read -r line; do
        local size=$(echo "$line" | awk '{print $5}')
        local file=$(echo "$line" | awk '{print $9}')
        local filename=$(basename "$file")
        echo "  $size - $filename"
    done

    echo
    echo "📦 Arquivos por Categoria:"

    # ML Models
    local ml_models_size=$(find ~ -name "*.bin" -o -name "*.safetensors" -o -name "*.gguf" 2>/dev/null | \
                          xargs du -sc 2>/dev/null | tail -1 | awk '{print $1}')
    if [ "$ml_models_size" -gt 0 ]; then
        echo "  🤖 Modelos ML: $(bytes_to_human $((ml_models_size * 1024)))"
    fi

    # Archives
    local archives_size=$(find ~ -name "*.zip" -o -name "*.tar.gz" -o -name "*.dmg" 2>/dev/null | \
                         xargs du -sc 2>/dev/null | tail -1 | awk '{print $1}')
    if [ "$archives_size" -gt 0 ]; then
        echo "  📦 Arquivos: $(bytes_to_human $((archives_size * 1024)))"
    fi

    # Media files
    local media_size=$(find ~ -name "*.mov" -o -name "*.mp4" -o -name "*.jpg" -o -name "*.png" 2>/dev/null | \
                      xargs du -sc 2>/dev/null | tail -1 | awk '{print $1}')
    if [ "$media_size" -gt 0 ]; then
        echo "  🎬 Mídia: $(bytes_to_human $((media_size * 1024)))"
    fi

    # Cache files
    local cache_size=$(find ~ -name "*.cache" -o -name "*.tmp" 2>/dev/null | \
                      xargs du -sc 2>/dev/null | tail -1 | awk '{print $1}')
    if [ "$cache_size" -gt 0 ]; then
        echo "  🗄️ Cache: $(bytes_to_human $((cache_size * 1024)))"
    fi

    # Log files
    local logs_size=$(find ~ -name "*.log" 2>/dev/null | \
                     xargs du -sc 2>/dev/null | tail -1 | awk '{print $1}')
    if [ "$logs_size" -gt 0 ]; then
        echo "  📝 Logs: $(bytes_to_human $((logs_size * 1024)))"
    fi
}

# Development tools monitoring
monitor_dev_tools() {
    print_section "MONITORAMENTO DE FERRAMENTAS"

    # Ollama monitoring
    if command -v ollama &> /dev/null; then
        echo "🦙 Ollama:"
        echo "  Status: $(pgrep ollama >/dev/null && echo '🟢 Rodando' || echo '🔴 Parado')"

        if ollama list &> /dev/null; then
            local model_count=$(ollama list | tail -n +2 | wc -l | tr -d ' ')
            echo "  Modelos: $model_count instalados"

            # Show model sizes
            ollama list | tail -n +2 | head -5 | while read -r line; do
                local model_name=$(echo "$line" | awk '{print $1}')
                local model_size=$(echo "$line" | awk '{print $2}')
                echo "    • $model_name ($model_size)"
            done
        fi

        # Ollama cache size
        if [ -d ~/.ollama ]; then
            local ollama_cache_size=$(du -sh ~/.ollama 2>/dev/null | awk '{print $1}')
            echo "  Cache: $ollama_cache_size"
        fi
    fi

    # Docker monitoring
    if command -v docker &> /dev/null; then
        echo
        echo "🐳 Docker:"
        if docker info &> /dev/null; then
            echo "  Status: 🟢 Rodando"

            # Docker system usage
            local docker_usage=$(docker system df --format "table {{.Type}}\t{{.TotalCount}}\t{{.Size}}" 2>/dev/null)
            if [ -n "$docker_usage" ]; then
                echo "  Uso do sistema:"
                echo "$docker_usage" | tail -n +2 | while read -r line; do
                    echo "    $line"
                done
            fi
        else
            echo "  Status: 🔴 Parado"
        fi
    fi

    # Node.js monitoring
    if command -v npm &> /dev/null; then
        echo
        echo "📦 Node.js:"
        local npm_cache_size=$(du -sh ~/.cache-darwin/npm 2>/dev/null | awk '{print $1}')
        echo "  Cache NPM: ${npm_cache_size:-0}"

        local node_modules_size=$(find ~/Development -name "node_modules" -type d 2>/dev/null | \
                                 xargs du -sc 2>/dev/null | tail -1 | awk '{print $1}')
        if [ "$node_modules_size" -gt 0 ]; then
            echo "  node_modules: $(bytes_to_human $((node_modules_size * 1024)))"
        fi
    fi

    # Python monitoring
    if command -v pip &> /dev/null; then
        echo
        echo "🐍 Python:"
        local pip_cache_size=$(du -sh ~/.cache-darwin/pip 2>/dev/null | awk '{print $1}')
        echo "  Cache pip: ${pip_cache_size:-0}"

        local python_packages=$(pip list 2>/dev/null | wc -l | tr -d ' ')
        echo "  Pacotes: $python_packages instalados"
    fi
}

# Sync status monitoring
monitor_sync_status() {
    print_section "STATUS DE SINCRONIZAÇÃO"

    # Check Precision connectivity
    local precision_host="precision-gpu.tail-scale.ts.net"
    echo "🔗 Conectividade:"
    if ping -c 1 "$precision_host" &> /dev/null; then
        echo "  Precision: 🟢 Acessível"

        # Check sync staging
        local staging_files=$(find ~/Storage/sync-staging -type f 2>/dev/null | wc -l)
        echo "  Arquivos pendentes: $staging_files"

        # Last sync info
        local sync_log="$HOME/Storage/sync-logs"
        if [ -d "$sync_log" ]; then
            local last_sync=$(ls -t "$sync_log"/*.log 2>/dev/null | head -1)
            if [ -n "$last_sync" ]; then
                local sync_time=$(stat -f %Sm -t "%Y-%m-%d %H:%M" "$last_sync" 2>/dev/null)
                echo "  Último sync: $sync_time"
            fi
        fi
    else
        echo "  Precision: 🔴 Inacessível"
    fi

    # Tailscale status
    if command -v tailscale &> /dev/null; then
        echo
        echo "🔧 Tailscale:"
        local tailscale_status=$(tailscale status --json 2>/dev/null | jq -r '.BackendState' 2>/dev/null || echo "unknown")
        case "$tailscale_status" in
            "Running") echo "  Status: 🟢 Conectado" ;;
            "Stopped") echo "  Status: 🔴 Parado" ;;
            *) echo "  Status: ⚠️ Desconhecido" ;;
        esac
    fi
}

# Growth analysis
analyze_growth() {
    print_section "ANÁLISE DE CRESCIMENTO"

    local growth_file="$REPORTS_DIR/growth_tracking.json"
    local current_timestamp=$(date +%s)

    # Current disk usage
    local current_usage=$(get_disk_usage | awk '{print $2}')

    if [ -f "$growth_file" ]; then
        # Read previous data
        local prev_timestamp=$(jq -r '.last_update' "$growth_file" 2>/dev/null || echo "0")
        local prev_usage=$(jq -r '.usage_bytes' "$growth_file" 2>/dev/null || echo "$current_usage")

        # Calculate growth
        local time_diff=$((current_timestamp - prev_timestamp))
        local usage_diff=$((current_usage - prev_usage))

        if [ "$time_diff" -gt 0 ]; then
            local hours_diff=$((time_diff / 3600))

            if [ "$hours_diff" -gt 0 ]; then
                local growth_per_hour=$((usage_diff / hours_diff))
                local growth_per_hour_human=$(bytes_to_human $growth_per_hour)

                echo "📈 Crescimento de Armazenamento:"
                echo "  Última verificação: $(date -r $prev_timestamp '+%Y-%m-%d %H:%M')"
                echo "  Crescimento: $(bytes_to_human $usage_diff) em ${hours_diff}h"
                echo "  Taxa: $growth_per_hour_human por hora"

                # Alert for rapid growth
                if [ "$growth_per_hour" -gt 1073741824 ]; then # > 1GB/hour
                    log_alert "WARNING" "Crescimento rápido detectado: $growth_per_hour_human por hora"
                fi
            fi
        fi
    fi

    # Update growth tracking
    cat > "$growth_file" << EOF
{
  "last_update": $current_timestamp,
  "usage_bytes": $current_usage,
  "timestamp_human": "$(date -Iseconds)"
}
EOF
}

# Cleanup recommendations
generate_recommendations() {
    print_section "RECOMENDAÇÕES DE OTIMIZAÇÃO"

    local recommendations=()

    # Check cache sizes
    local cache_size=$(du -sk ~/.cache-darwin 2>/dev/null | awk '{print $1}')
    if [ "$cache_size" -gt 10485760 ]; then # > 10GB
        recommendations+=("🧹 Cache grande detectado ($(bytes_to_human $((cache_size * 1024)))). Execute macbook-deep-clean.sh")
    fi

    # Check Downloads
    local downloads_size=$(du -sk ~/Downloads 2>/dev/null | awk '{print $1}')
    if [ "$downloads_size" -gt 5242880 ]; then # > 5GB
        recommendations+=("📥 Downloads ocupando $(bytes_to_human $((downloads_size * 1024))). Considere limpeza")
    fi

    # Check old files in Downloads
    local old_downloads=$(find ~/Downloads -type f -mtime +30 2>/dev/null | wc -l)
    if [ "$old_downloads" -gt 0 ]; then
        recommendations+=("🗑️ $old_downloads arquivos antigos em Downloads (>30 dias)")
    fi

    # Check large log files
    local large_logs=$(find ~ -name "*.log" -size +100M 2>/dev/null | wc -l)
    if [ "$large_logs" -gt 0 ]; then
        recommendations+=("📝 $large_logs arquivos de log grandes (>100MB) encontrados")
    fi

    # Check Docker
    if command -v docker &> /dev/null && docker info &> /dev/null; then
        local docker_size=$(docker system df --format "{{.Size}}" 2>/dev/null | grep -o '[0-9.]*GB' | head -1)
        if [[ "$docker_size" =~ ([0-9.]+)GB ]] && (( $(echo "${BASH_REMATCH[1]} > 20" | bc -l) )); then
            recommendations+=("🐳 Docker usando ${docker_size}. Execute: docker system prune -af")
        fi
    fi

    # Check duplicate Ollama models
    if command -v ollama &> /dev/null; then
        local model_count=$(ollama list 2>/dev/null | tail -n +2 | wc -l)
        if [ "$model_count" -gt 5 ]; then
            recommendations+=("🦙 $model_count modelos Ollama. Considere remover modelos não utilizados")
        fi
    fi

    # Display recommendations
    if [ ${#recommendations[@]} -gt 0 ]; then
        echo "💡 Ações Recomendadas:"
        for rec in "${recommendations[@]}"; do
            echo "  $rec"
        done
    else
        echo "✅ Sistema otimizado! Nenhuma ação necessária no momento."
    fi

    echo
    echo "🛠️ Scripts Disponíveis:"
    echo "  • macbook-storage-optimize.sh - Otimização inicial"
    echo "  • macbook-deep-clean.sh - Limpeza profunda"
    echo "  • macbook-precision-sync.sh - Sincronização com Precision"
}

# Generate detailed report
generate_report() {
    local report_file="$REPORTS_DIR/storage-report-$(date +%Y%m%d_%H%M%S).json"
    local disk_info=($(get_disk_usage))

    print_info "Gerando relatório detalhado..."

    cat > "$report_file" << EOF
{
  "report_date": "$(date -Iseconds)",
  "system": {
    "model": "MacBook M3 Max",
    "os_version": "$(sw_vers -productVersion)",
    "architecture": "$(uname -m)"
  },
  "disk_usage": {
    "total_bytes": ${disk_info[0]},
    "used_bytes": ${disk_info[1]},
    "free_bytes": ${disk_info[2]},
    "usage_percent": $(echo "scale=1; ${disk_info[1]}*100/${disk_info[0]}" | bc)
  },
  "directory_analysis": {
    "storage": $(du -sk ~/Storage 2>/dev/null | awk '{print $1}' || echo 0),
    "development": $(du -sk ~/Development 2>/dev/null | awk '{print $1}' || echo 0),
    "cache": $(du -sk ~/.cache-darwin 2>/dev/null | awk '{print $1}' || echo 0),
    "models": $(du -sk ~/Models 2>/dev/null | awk '{print $1}' || echo 0),
    "downloads": $(du -sk ~/Downloads 2>/dev/null | awk '{print $1}' || echo 0)
  },
  "tools_status": {
    "ollama_running": $(pgrep ollama >/dev/null && echo "true" || echo "false"),
    "docker_running": $(docker info &>/dev/null && echo "true" || echo "false"),
    "tailscale_status": "$(tailscale status --json 2>/dev/null | jq -r '.BackendState' 2>/dev/null || echo 'unknown')"
  },
  "alerts": [
$(tail -n 10 "$ALERTS_LOG" 2>/dev/null | sed 's/^/    "/' | sed 's/$/",/' | sed '$s/,$//')
  ]
}
EOF

    print_status "Relatório salvo: $report_file"
}

# Main monitoring function
run_monitor() {
    local mode="$1"

    # Initialize configuration
    initialize_config

    case "$mode" in
        "overview"|"")
            show_system_overview
            analyze_directories
            ;;
        "detailed")
            show_system_overview
            analyze_directories
            analyze_file_types
            monitor_dev_tools
            monitor_sync_status
            analyze_growth
            generate_recommendations
            ;;
        "report")
            show_system_overview
            analyze_directories
            analyze_file_types
            monitor_dev_tools
            monitor_sync_status
            analyze_growth
            generate_recommendations
            generate_report
            ;;
        "alerts")
            print_section "ÚLTIMOS ALERTAS"
            if [ -f "$ALERTS_LOG" ]; then
                tail -n 20 "$ALERTS_LOG"
            else
                echo "Nenhum alerta registrado"
            fi
            ;;
        "clean")
            print_section "SUGESTÕES DE LIMPEZA"
            generate_recommendations
            ;;
        *)
            echo "Monitor de Armazenamento - MacBook M3 Max"
            echo
            echo "Uso: $0 [modo]"
            echo
            echo "Modos:"
            echo "  overview   - Visão geral básica (padrão)"
            echo "  detailed   - Análise detalhada completa"
            echo "  report     - Gerar relatório completo"
            echo "  alerts     - Mostrar últimos alertas"
            echo "  clean      - Sugestões de limpeza"
            echo
            echo "Exemplos:"
            echo "  $0              # Visão geral"
            echo "  $0 detailed     # Análise completa"
            echo "  $0 report       # Gerar relatório"
            ;;
    esac
}

# Execute monitor
run_monitor "$1"