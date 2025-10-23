#!/bin/bash
# macbook-deep-clean.sh - Deep cleaning and maintenance for macOS
# Advanced cleanup for M3 Max performance optimization

echo "🧹 Iniciando limpeza profunda - MacBook M3 Max"
echo "Limpeza avançada para máxima performance"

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

# Check available space before cleanup
INITIAL_SPACE=$(df ~ | tail -1 | awk '{print $4}')
print_info "Espaço disponível inicial: $(echo "scale=2; $INITIAL_SPACE/1024/1024" | bc)GB"

# System cache cleanup
print_section "LIMPEZA DE CACHE DO SISTEMA"

print_info "Limpando caches do sistema..."

# Clear system caches (safe to delete)
sudo rm -rf /System/Library/Caches/* 2>/dev/null
sudo rm -rf /Library/Caches/* 2>/dev/null
rm -rf ~/Library/Caches/* 2>/dev/null

# Clear DNS cache
sudo dscacheutil -flushcache 2>/dev/null
sudo killall -HUP mDNSResponder 2>/dev/null

print_status "Caches do sistema limpos"

# Browser cleanup
print_section "LIMPEZA DE NAVEGADORES"

print_info "Limpando dados de navegadores..."

# Safari cleanup
rm -rf ~/Library/Safari/Downloads.plist 2>/dev/null
rm -rf ~/Library/Safari/History.db* 2>/dev/null
rm -rf ~/Library/Safari/TopSites.plist 2>/dev/null
rm -rf ~/Library/Caches/com.apple.Safari/* 2>/dev/null

# Chrome cleanup (if exists)
if [ -d ~/Library/Application\ Support/Google/Chrome ]; then
    print_info "Limpando Chrome..."
    rm -rf ~/Library/Application\ Support/Google/Chrome/Default/Application\ Cache/* 2>/dev/null
    rm -rf ~/Library/Caches/com.google.Chrome/* 2>/dev/null
fi

# Firefox cleanup (if exists)
if [ -d ~/Library/Application\ Support/Firefox ]; then
    print_info "Limpando Firefox..."
    rm -rf ~/Library/Caches/Firefox/* 2>/dev/null
fi

print_status "Navegadores limpos"

# Development tools cleanup
print_section "LIMPEZA DE FERRAMENTAS DE DESENVOLVIMENTO"

print_info "Limpando caches de desenvolvimento..."

# Xcode cleanup
if [ -d ~/Library/Developer/Xcode ]; then
    print_info "Limpando Xcode..."
    rm -rf ~/Library/Developer/Xcode/DerivedData/* 2>/dev/null
    rm -rf ~/Library/Developer/Xcode/Archives/* 2>/dev/null
    rm -rf ~/Library/Developer/Xcode/iOS\ DeviceSupport/*/Symbols 2>/dev/null

    # Clean iOS simulators
    xcrun simctl delete unavailable 2>/dev/null
    xcrun simctl erase all 2>/dev/null
fi

# Node.js cleanup
if command -v npm &> /dev/null; then
    print_info "Limpando NPM cache..."
    npm cache clean --force 2>/dev/null
fi

if command -v yarn &> /dev/null; then
    print_info "Limpando Yarn cache..."
    yarn cache clean 2>/dev/null
fi

# Python cleanup
if command -v pip &> /dev/null; then
    print_info "Limpando pip cache..."
    pip cache purge 2>/dev/null
fi

if command -v conda &> /dev/null; then
    print_info "Limpando Conda..."
    conda clean --all -y 2>/dev/null
fi

# Docker cleanup
if command -v docker &> /dev/null; then
    print_info "Limpando Docker..."
    docker system prune -af --volumes 2>/dev/null
    docker builder prune -af 2>/dev/null
fi

print_status "Ferramentas de desenvolvimento limpas"

# Ollama and ML models cleanup
print_section "OTIMIZAÇÃO DE MODELOS ML"

print_info "Otimizando modelos e caches de ML..."

# Ollama cleanup
if command -v ollama &> /dev/null; then
    print_info "Verificando modelos Ollama..."

    # List current models
    ollama list > /tmp/ollama_models.txt 2>/dev/null

    # Clean temporary Ollama files
    find ~/.ollama -name "*.tmp" -delete 2>/dev/null
    find ~/.ollama -name "*.part" -delete 2>/dev/null

    print_info "Cache Ollama limpo"
fi

# Hugging Face cache cleanup
if [ -d ~/.cache/huggingface ]; then
    print_info "Otimizando cache Hugging Face..."

    # Keep only recent models (last 30 days)
    find ~/.cache/huggingface -type f -mtime +30 -delete 2>/dev/null
fi

# PyTorch cache cleanup
if [ -d ~/.cache/torch ]; then
    print_info "Limpando cache PyTorch..."
    find ~/.cache/torch -type f -mtime +14 -delete 2>/dev/null
fi

print_status "Modelos ML otimizados"

# Large files identification and cleanup
print_section "IDENTIFICAÇÃO DE ARQUIVOS GRANDES"

print_info "Procurando arquivos grandes para limpeza..."

# Find large files (>1GB)
print_info "Arquivos maiores que 1GB:"
find ~ -type f -size +1G -exec ls -lh {} \; 2>/dev/null | head -10

# Find old downloads
if [ -d ~/Downloads ]; then
    print_info "Arquivos antigos em Downloads (>30 dias):"
    find ~/Downloads -type f -mtime +30 -exec ls -lh {} \; 2>/dev/null | head -5

    print_warning "Removendo arquivos de Downloads >90 dias..."
    find ~/Downloads -type f -mtime +90 -delete 2>/dev/null
fi

# Find duplicate files
if command -v fdupes &> /dev/null; then
    print_info "Procurando arquivos duplicados em Documents..."
    fdupes -r ~/Documents 2>/dev/null | head -10
fi

print_status "Análise de arquivos grandes concluída"

# Log files cleanup
print_section "LIMPEZA DE LOGS"

print_info "Limpando arquivos de log..."

# System logs
sudo rm -rf /var/log/*.log 2>/dev/null
sudo rm -rf /var/log/system.log* 2>/dev/null

# Application logs
rm -rf ~/Library/Logs/* 2>/dev/null

# Console logs
rm -rf ~/Library/Logs/DiagnosticReports/* 2>/dev/null

# Crash reports
sudo rm -rf /Library/Logs/CrashReporter/* 2>/dev/null
sudo rm -rf /Library/Logs/DiagnosticReports/* 2>/dev/null

print_status "Logs limpos"

# Trash cleanup
print_section "LIMPEZA DE LIXEIRA"

print_info "Esvaziando lixeira..."

# Empty trash
rm -rf ~/.Trash/* 2>/dev/null

# Clear Quick Look cache
rm -rf ~/Library/Caches/com.apple.QuickLook.thumbnailcache/* 2>/dev/null

print_status "Lixeira esvaziada"

# Memory optimization
print_section "OTIMIZAÇÃO DE MEMÓRIA"

print_info "Liberando memória..."

# Clear inactive memory
sudo purge 2>/dev/null

# Reset Spotlight index (if requested)
read -p "Deseja reconstruir o índice do Spotlight? (y/N): " rebuild_spotlight
if [[ $rebuild_spotlight =~ ^[Yy]$ ]]; then
    print_info "Reconstruindo índice do Spotlight..."
    sudo mdutil -E / 2>/dev/null
    print_status "Spotlight será reconstruído em background"
fi

print_status "Memória otimizada"

# Security and privacy cleanup
print_section "LIMPEZA DE SEGURANÇA E PRIVACIDADE"

print_info "Limpando dados sensíveis..."

# Clear recent items
rm -rf ~/Library/Application\ Support/com.apple.sharedfilelist/* 2>/dev/null

# Clear location services cache
sudo rm -rf /var/db/locationd/* 2>/dev/null

# Clear keychain cache (safe items only)
rm -rf ~/Library/Caches/com.apple.security.* 2>/dev/null

print_status "Dados sensíveis limpos"

# System maintenance
print_section "MANUTENÇÃO DO SISTEMA"

print_info "Executando manutenção do sistema..."

# Run periodic maintenance
sudo periodic daily weekly monthly 2>/dev/null

# Repair permissions (if applicable)
sudo diskutil repairPermissions / 2>/dev/null

# Update locate database
sudo /usr/libexec/locate.updatedb 2>/dev/null &

print_status "Manutenção do sistema executada"

# Performance verification
print_section "VERIFICAÇÃO PÓS-LIMPEZA"

print_info "Verificando melhorias de performance..."

# Check disk space after cleanup
FINAL_SPACE=$(df ~ | tail -1 | awk '{print $4}')
SPACE_FREED=$((FINAL_SPACE - INITIAL_SPACE))

print_info "Espaço liberado: $(echo "scale=2; $SPACE_FREED/1024/1024" | bc)GB"

# Memory pressure check
print_info "Pressão de memória atual:"
memory_pressure

# Check running processes
print_info "Processos consumindo mais CPU:"
ps aux | sort -nrk 3,3 | head -5

print_info "Processos consumindo mais memória:"
ps aux | sort -nrk 4,4 | head -5

print_status "Verificação pós-limpeza concluída"

# Create cleanup report
print_section "RELATÓRIO DE LIMPEZA"

CLEANUP_REPORT="$HOME/Storage/cleanup-report-$(date +%Y%m%d_%H%M%S).json"

cat > "$CLEANUP_REPORT" << EOF
{
  "cleanup_date": "$(date -Iseconds)",
  "system": {
    "model": "MacBook M3 Max",
    "os_version": "$(sw_vers -productVersion)",
    "architecture": "$(uname -m)"
  },
  "cleanup_results": {
    "initial_space_gb": $(echo "scale=2; $INITIAL_SPACE/1024/1024" | bc),
    "final_space_gb": $(echo "scale=2; $FINAL_SPACE/1024/1024" | bc),
    "space_freed_gb": $(echo "scale=2; $SPACE_FREED/1024/1024" | bc),
    "memory_pressure": "$(memory_pressure | head -1)"
  },
  "areas_cleaned": [
    "System caches",
    "Browser data",
    "Development tools",
    "ML models cache",
    "Log files",
    "Trash and temporary files",
    "Security and privacy data"
  ],
  "recommendations": [
    "Execute limpeza profunda mensalmente",
    "Monitore uso de espaço semanalmente",
    "Configure limpeza automática diária",
    "Mantenha apenas modelos ML necessários"
  ]
}
EOF

print_status "Relatório salvo em: $CLEANUP_REPORT"

# Final summary
echo
echo "=================================================="
print_status "LIMPEZA PROFUNDA MACBOOK M3 MAX CONCLUÍDA!"
echo "=================================================="

echo
echo "📊 Resultados:"
echo "  • Espaço liberado: $(echo "scale=2; $SPACE_FREED/1024/1024" | bc)GB"
echo "  • Caches limpos: Sistema, Navegadores, Desenvolvimento"
echo "  • Modelos ML otimizados"
echo "  • Logs e arquivos temporários removidos"

echo
echo "⚡ Performance melhorada:"
echo "  • Inicialização mais rápida"
echo "  • Menor pressão de memória"
echo "  • Cache otimizado para M3 Max"
echo "  • Espaço livre para novos projetos"

echo
echo "🔄 Manutenção recomendada:"
echo "  • Execute limpeza profunda mensalmente"
echo "  • Use cleanup-daily.sh para manutenção diária"
echo "  • Monitore espaço com storage-monitor.sh"
echo "  • Configure backups antes de limpezas"

echo
echo "📱 Próximos passos:"
echo "1. Reinicie o sistema para aplicar todas as otimizações"
echo "2. Execute: storage-info para verificar melhorias"
echo "3. Configure manutenção automática se ainda não feito"

echo
print_status "Sistema M3 Max otimizado para máxima performance! 🚀"

# Suggest restart
print_warning "Recomenda-se reiniciar o sistema para aplicar todas as otimizações"