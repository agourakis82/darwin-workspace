#!/bin/bash
# macbook-setup.sh - M3 Max Optimization for Hybrid Workflow

echo "🍎 Configurando MacBook M3 Max para workflow híbrido..."
echo "Arquitetura: Apple Silicon M3 Max, 48GB Unified Memory"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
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

# Check if running on Apple Silicon
if [[ $(uname -m) != "arm64" ]]; then
    echo -e "${RED}❌ Este script é para Apple Silicon (M1/M2/M3)${NC}"
    exit 1
fi

print_info "Detectado: $(system_profiler SPHardwareDataType | grep 'Chip:' | awk '{print $2, $3, $4}')"

# Install Homebrew if not exists
if ! command -v brew &> /dev/null; then
    print_info "Instalando Homebrew..."
    /bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
    echo 'eval "$(/opt/homebrew/bin/brew shellenv)"' >> ~/.zshrc
    eval "$(/opt/homebrew/bin/brew shellenv)"
    print_status "Homebrew instalado"
else
    print_status "Homebrew já instalado"
fi

# Update Homebrew
print_info "Atualizando Homebrew..."
brew update

# Install essential development tools
print_info "Instalando ferramentas essenciais..."

# Core development tools
brew install --cask visual-studio-code
brew install --cask lm-studio
brew install git
brew install python@3.11
brew install node
brew install jq
brew install curl
brew install openssh

print_status "Ferramentas básicas instaladas"

# Install Ollama (Apple Silicon optimized)
print_info "Instalando Ollama (otimizado para Apple Silicon)..."
if ! command -v ollama &> /dev/null; then
    curl -fsSL https://ollama.ai/install.sh | sh
    print_status "Ollama instalado"
else
    print_status "Ollama já instalado"
fi

# Install Tailscale
print_info "Instalando Tailscale..."
if ! command -v tailscale &> /dev/null; then
    brew install --cask tailscale
    print_status "Tailscale instalado"
    print_warning "Configure Tailscale manualmente através do app"
else
    print_status "Tailscale já instalado"
fi

# Install Docker Desktop (Apple Silicon)
print_info "Verificando Docker Desktop..."
if ! command -v docker &> /dev/null; then
    print_warning "Docker Desktop não encontrado"
    print_info "Baixe: https://desktop.docker.com/mac/main/arm64/Docker.dmg"
else
    print_status "Docker Desktop disponível"
fi

# Create workspace structure
print_info "Criando estrutura de workspace..."
mkdir -p ~/Development/{active-projects,sync-buffer,conversation-cache,models-cache}
mkdir -p ~/.config/darwin

print_status "Estrutura de workspace criada"

# Download and install M3-optimized models
print_info "Baixando modelos otimizados para M3 Max..."

# Start Ollama service if not running
if ! pgrep -f ollama > /dev/null; then
    print_info "Iniciando serviço Ollama..."
    ollama serve &
    sleep 5
fi

# Models optimized for M3 Max (48GB RAM)
declare -A models=(
    ["llama3.2:3b"]="Modelo geral rápido (2.4GB)"
    ["qwen2.5:7b"]="Assistente de código (4.3GB)"
    ["deepseek-coder:6.7b"]="Geração de código (3.8GB)"
    ["phi3:mini"]="Raciocínio rápido (2.3GB)"
    ["llama3.2:1b"]="Ultra rápido para tasks simples (1.3GB)"
)

echo "📦 Instalando modelos otimizados:"
for model in "${!models[@]}"; do
    print_info "Baixando $model - ${models[$model]}"
    ollama pull "$model"
    print_status "$model instalado"
done

# Calculate total model size
total_size=$(echo "2.4 + 4.3 + 3.8 + 2.3 + 1.3" | bc)
print_status "Total de modelos locais: ~${total_size}GB"

# Install VS Code extensions
print_info "Instalando extensões VS Code..."

extensions=(
    "continue.continue"
    "ms-python.python"
    "ms-vscode-remote.remote-ssh"
    "GitHub.copilot"
    "ms-toolsai.jupyter"
    "ms-vscode.remote-explorer"
    "bradlc.vscode-tailwindcss"
    "esbenp.prettier-vscode"
)

for ext in "${extensions[@]}"; do
    code --install-extension "$ext" --force
done

print_status "Extensões VS Code instaladas"

# Configure VS Code settings for hybrid workflow
print_info "Configurando VS Code para workflow híbrido..."

cat > ~/Library/Application\ Support/Code/User/settings.json << 'EOF'
{
    "continue.serverUrl": "http://localhost:11434",
    "continue.models": [
        {
            "title": "Llama 3.2 3B (Local M3)",
            "provider": "ollama",
            "model": "llama3.2:3b",
            "completionOptions": {
                "temperature": 0.2,
                "topP": 0.9
            }
        },
        {
            "title": "Qwen 2.5 7B (Code Assistant)",
            "provider": "ollama",
            "model": "qwen2.5:7b",
            "completionOptions": {
                "temperature": 0.1,
                "topP": 0.8
            }
        },
        {
            "title": "DeepSeek Coder (Code Gen)",
            "provider": "ollama",
            "model": "deepseek-coder:6.7b",
            "completionOptions": {
                "temperature": 0.0,
                "topP": 0.7
            }
        },
        {
            "title": "Darwin Heavy (Remote GPU)",
            "provider": "openai",
            "apiBase": "https://precision-gpu.tail-scale.ts.net:11434/v1",
            "model": "llama3.1:70b",
            "completionOptions": {
                "temperature": 0.3,
                "topP": 0.9
            }
        }
    ],
    "continue.tabAutocompleteModel": {
        "title": "Phi3 Mini (Tab Completion)",
        "provider": "ollama",
        "model": "phi3:mini"
    },
    "remote.SSH.remotePlatform": {
        "precision-gpu.tail-scale.ts.net": "linux"
    },
    "remote.SSH.configFile": "~/.ssh/config",
    "files.watcherExclude": {
        "**/node_modules/**": true,
        "**/.git/**": true,
        "**/conversation-cache/**": true,
        "**/sync-buffer/**": true
    },
    "terminal.integrated.defaultProfile.osx": "zsh",
    "python.defaultInterpreterPath": "/opt/homebrew/bin/python3",
    "jupyter.kernels.filter": [
        {
            "path": "/opt/homebrew/bin/python3",
            "type": "pythonEnvironment"
        }
    ]
}
EOF

print_status "VS Code configurado para híbrido"

# Configure SSH for Precision access
print_info "Configurando SSH para acesso ao Precision..."

cat >> ~/.ssh/config << 'EOF'

# Darwin Precision 5860 via Tailscale
Host precision-gpu
    HostName precision-gpu.tail-scale.ts.net
    User agourakis82
    ForwardAgent yes
    ServerAliveInterval 60
    ServerAliveCountMax 3

# Darwin local network (fallback)
Host precision-local
    HostName 10.0.0.100
    User agourakis82
    ForwardAgent yes
EOF

chmod 600 ~/.ssh/config
print_status "SSH configurado"

# Create Darwin client configuration
print_info "Configurando cliente Darwin..."

cat > ~/.config/darwin/client.json << 'EOF'
{
    "precision_endpoints": {
        "api": "https://precision-gpu.tail-scale.ts.net:8090",
        "mcp": "https://precision-gpu.tail-scale.ts.net:3333",
        "ollama": "https://precision-gpu.tail-scale.ts.net:11434",
        "jupyter": "https://precision-gpu.tail-scale.ts.net:8888",
        "code_server": "https://precision-gpu.tail-scale.ts.net:8080",
        "web": "https://precision-gpu.tail-scale.ts.net:3001"
    },
    "local_settings": {
        "cache_path": "~/Development/conversation-cache",
        "sync_interval": 300,
        "auto_sync": true,
        "prefer_local": true
    },
    "models": {
        "local_fast": "llama3.2:3b",
        "local_code": "qwen2.5:7b",
        "local_completion": "phi3:mini",
        "remote_heavy": "llama3.1:70b"
    }
}
EOF

print_status "Cliente Darwin configurado"

# Install Python packages for development
print_info "Instalando pacotes Python essenciais..."

pip3 install --upgrade pip
pip3 install jupyter notebook jupyterlab
pip3 install requests
pip3 install openai
pip3 install anthropic
pip3 install python-dotenv
pip3 install pydantic
pip3 install fastapi uvicorn
pip3 install streamlit

print_status "Pacotes Python instalados"

# Create helper scripts
print_info "Criando scripts auxiliares..."

# Quick LLM test script
cat > ~/Development/test-local-llm.sh << 'EOF'
#!/bin/bash
# test-local-llm.sh - Teste rápido dos LLMs locais

echo "🧪 Testando LLMs locais no M3 Max..."

models=("llama3.2:3b" "qwen2.5:7b" "phi3:mini")

for model in "${models[@]}"; do
    echo "Testing $model..."
    response=$(curl -s http://localhost:11434/api/generate \
        -d "{\"model\": \"$model\", \"prompt\": \"Hello from M3 Max!\", \"stream\": false}" | \
        jq -r '.response')
    echo "$model: $response"
    echo "---"
done
EOF

chmod +x ~/Development/test-local-llm.sh

# Precision connection test script
cat > ~/Development/test-precision-connection.sh << 'EOF'
#!/bin/bash
# test-precision-connection.sh - Teste conexão com Precision

echo "🔗 Testando conexão com Precision 5860..."

endpoints=(
    "https://precision-gpu.tail-scale.ts.net:8090/healthz|Darwin API"
    "https://precision-gpu.tail-scale.ts.net:3333/health|MCP Server"
    "https://precision-gpu.tail-scale.ts.net:11434/api/tags|Ollama Heavy"
    "https://precision-gpu.tail-scale.ts.net:8888|Jupyter"
    "https://precision-gpu.tail-scale.ts.net:8080|Code-server"
)

for endpoint in "${endpoints[@]}"; do
    url=$(echo $endpoint | cut -d'|' -f1)
    name=$(echo $endpoint | cut -d'|' -f2)

    if curl -s --connect-timeout 5 "$url" > /dev/null; then
        echo "✅ $name: OK"
    else
        echo "❌ $name: FAIL"
    fi
done
EOF

chmod +x ~/Development/test-precision-connection.sh

# Conversation sync script
cat > ~/Development/sync-conversations.sh << 'EOF'
#!/bin/bash
# sync-conversations.sh - Sincronizar conversações com Precision

echo "🔄 Sincronizando conversações com Precision..."

CACHE_DIR="$HOME/Development/conversation-cache"
PRECISION_HOST="precision-gpu.tail-scale.ts.net"

# Create timestamp for this sync
TIMESTAMP=$(date +%Y%m%d_%H%M%S)

# Upload local conversations to Precision
if [ -d "$CACHE_DIR" ] && [ "$(ls -A $CACHE_DIR)" ]; then
    echo "📤 Enviando conversações locais..."
    rsync -avz --progress "$CACHE_DIR/" "${PRECISION_HOST}:/mnt/d/sync-staging/macbook-sync/conversation-cache/"

    # Archive local conversations
    mkdir -p "$CACHE_DIR/archived/$TIMESTAMP"
    mv "$CACHE_DIR"/*.json "$CACHE_DIR/archived/$TIMESTAMP/" 2>/dev/null || true

    echo "✅ Conversações sincronizadas e arquivadas"
else
    echo "ℹ️  Nenhuma conversação local para sincronizar"
fi

# Download processed results from Precision
echo "📥 Baixando resultados processados..."
rsync -avz --progress "${PRECISION_HOST}:/mnt/d/sync-staging/macbook-results/" "$HOME/Development/sync-buffer/"

echo "✅ Sincronização completa"
EOF

chmod +x ~/Development/sync-conversations.sh

print_status "Scripts auxiliares criados"

# Setup automatic conversation sync (optional)
print_info "Configurando sincronização automática..."

# Create launchd plist for automatic sync every 4 hours
cat > ~/Library/LaunchAgents/com.darwin.conversation-sync.plist << 'EOF'
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>Label</key>
    <string>com.darwin.conversation-sync</string>
    <key>ProgramArguments</key>
    <array>
        <string>/bin/bash</string>
        <string>-c</string>
        <string>~/Development/sync-conversations.sh</string>
    </array>
    <key>StartInterval</key>
    <integer>14400</integer>
    <key>RunAtLoad</key>
    <false/>
    <key>StandardOutPath</key>
    <string>/tmp/darwin-sync.log</string>
    <key>StandardErrorPath</key>
    <string>/tmp/darwin-sync-error.log</string>
</dict>
</plist>
EOF

# Load the launchd job
launchctl load ~/Library/LaunchAgents/com.darwin.conversation-sync.plist 2>/dev/null || true

print_status "Sincronização automática configurada (a cada 4 horas)"

# Performance optimization for M3 Max
print_info "Aplicando otimizações de performance M3 Max..."

# Increase file descriptor limits
echo "ulimit -n 65536" >> ~/.zshrc

# Optimize Node.js for Apple Silicon
echo "export NODE_OPTIONS='--max-old-space-size=8192'" >> ~/.zshrc

# Optimize Python for M3
echo "export PYTORCH_ENABLE_MPS_FALLBACK=1" >> ~/.zshrc

# Set optimal CPU usage for Ollama
echo "export OLLAMA_NUM_PARALLEL=4" >> ~/.zshrc
echo "export OLLAMA_MAX_LOADED_MODELS=3" >> ~/.zshrc

print_status "Otimizações de performance aplicadas"

# Create system information script
cat > ~/Development/system-info.sh << 'EOF'
#!/bin/bash
# system-info.sh - Informações do sistema M3 Max

echo "🍎 MacBook M3 Max - System Information"
echo "======================================"

echo "Hardware:"
system_profiler SPHardwareDataType | grep -E "(Chip|Memory)"

echo -e "\nModelos Ollama:"
ollama list

echo -e "\nUso de memória:"
memory_pressure

echo -e "\nProcessos Ollama:"
ps aux | grep ollama | grep -v grep

echo -e "\nEspaço em disco:"
df -h ~ | tail -n 1

echo -e "\nConexão Tailscale:"
tailscale status | head -n 5

echo -e "\nEndpoints Darwin:"
cat ~/.config/darwin/client.json | jq '.precision_endpoints'
EOF

chmod +x ~/Development/system-info.sh

print_status "Script de informações do sistema criado"

# Final configuration
print_info "Finalizando configuração..."

# Source the new shell configuration
source ~/.zshrc 2>/dev/null || true

# Test Ollama installation
if ollama list > /dev/null 2>&1; then
    print_status "Ollama funcionando corretamente"
else
    print_warning "Ollama pode precisar ser reiniciado: 'ollama serve'"
fi

# Summary
echo
echo "=================================================="
print_status "MACBOOK M3 MAX CONFIGURADO PARA WORKFLOW HÍBRIDO!"
echo "=================================================="

echo
echo "🎯 Configuração Completa:"
echo "  • Ollama com modelos M3-otimizados"
echo "  • VS Code com Continue.dev configurado"
echo "  • Tailscale para acesso ao Precision"
echo "  • Scripts de sincronização automática"
echo "  • Cliente Darwin configurado"

echo
echo "📱 Modelos Locais (M3 Max):"
echo "  • llama3.2:3b - Conversas gerais (2.4GB)"
echo "  • qwen2.5:7b - Assistente código (4.3GB)"
echo "  • deepseek-coder:6.7b - Geração código (3.8GB)"
echo "  • phi3:mini - Tab completion (2.3GB)"
echo "  • llama3.2:1b - Tasks rápidas (1.3GB)"

echo
echo "🔗 Endpoints Precision (via Tailscale):"
echo "  • API: https://precision-gpu.tail-scale.ts.net:8090"
echo "  • MCP: https://precision-gpu.tail-scale.ts.net:3333"
echo "  • Ollama Heavy: https://precision-gpu.tail-scale.ts.net:11434"
echo "  • Jupyter: https://precision-gpu.tail-scale.ts.net:8888"
echo "  • Code-server: https://precision-gpu.tail-scale.ts.net:8080"

echo
echo "🛠️ Scripts Úteis:"
echo "  • ~/Development/test-local-llm.sh - Testar LLMs locais"
echo "  • ~/Development/test-precision-connection.sh - Testar conexão"
echo "  • ~/Development/sync-conversations.sh - Sincronizar manual"
echo "  • ~/Development/system-info.sh - Info do sistema"

echo
echo "🚀 Próximos Passos:"
echo "1. Configure Tailscale manualmente via app"
echo "2. Teste conexão: ~/Development/test-precision-connection.sh"
echo "3. Teste LLMs locais: ~/Development/test-local-llm.sh"
echo "4. Abra VS Code: code ~/Development/active-projects"

echo
print_status "Workflow híbrido pronto! 🎉"

# Open VS Code to test
if command -v code &> /dev/null; then
    print_info "Abrindo VS Code para teste..."
    code ~/Development/active-projects
fi