#!/bin/bash
###############################################################################
# DARWIN Production Startup Script
# Starts all services for production-ready DARWIN Meta-Research Brain
###############################################################################

set -e  # Exit on error

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Directories
DARWIN_ROOT="/home/agourakis82/workspace/kec-biomaterials-scaffolds/darwin"
REPO_ROOT="$(dirname "$DARWIN_ROOT")"
COMPOSE_FILE="$REPO_ROOT/infra/docker-compose/docker-compose.yml"
BACKEND_DIR="$DARWIN_ROOT/backend/kec_unified_api"
LOG_DIR="$HOME/darwin-production/logs"

# Create log directory if needed
mkdir -p "$LOG_DIR"

echo -e "${BLUE}╔══════════════════════════════════════════════════════════════════╗${NC}"
echo -e "${BLUE}║  DARWIN Meta-Research Brain - Production Startup                ║${NC}"
echo -e "${BLUE}║  🧠 Scientific Discovery Platform                                ║${NC}"
echo -e "${BLUE}╚══════════════════════════════════════════════════════════════════╝${NC}"
echo ""

# Step 1: Check Docker containers
echo -e "${YELLOW}📦 Step 1: Checking Docker containers...${NC}"
cd "$DARWIN_ROOT"

# Check if containers are running
if docker ps | grep -q "darwin-production_redis"; then
    echo -e "${GREEN}✓ Redis is running${NC}"
else
    echo -e "${RED}✗ Redis is not running - Starting Docker Compose...${NC}"
    docker compose -f "$COMPOSE_FILE" up -d redis
    sleep 5
fi

if docker ps | grep -q "ollama"; then
    echo -e "${GREEN}✓ Ollama is running${NC}"
else
    echo -e "${RED}✗ Ollama is not running - Starting Docker Compose...${NC}"
    docker compose -f "$COMPOSE_FILE" up -d ollama
    sleep 10
fi

if docker ps | grep -q "chromadb"; then
    echo -e "${GREEN}✓ ChromaDB is running${NC}"
else
    echo -e "${RED}✗ ChromaDB is not running - Starting Docker Compose...${NC}"
    docker compose -f "$COMPOSE_FILE" up -d chromadb
    sleep 5
fi

echo ""

# Step 2: Check services health
echo -e "${YELLOW}🏥 Step 2: Checking services health...${NC}"

# Redis
if docker exec darwin-production_redis_1 redis-cli ping | grep -q "PONG"; then
    echo -e "${GREEN}✓ Redis: HEALTHY${NC}"
else
    echo -e "${RED}✗ Redis: UNHEALTHY${NC}"
    exit 1
fi

# ChromaDB
if curl -s http://localhost:8000/api/v2/heartbeat | grep -q "heartbeat"; then
    echo -e "${GREEN}✓ ChromaDB: HEALTHY${NC}"
else
    echo -e "${RED}✗ ChromaDB: UNHEALTHY${NC}"
    exit 1
fi

# Ollama
if curl -s http://localhost:11434/api/version | grep -q "version"; then
    OLLAMA_VERSION=$(curl -s http://localhost:11434/api/version | python3 -c "import sys, json; print(json.load(sys.stdin)['version'])")
    echo -e "${GREEN}✓ Ollama: HEALTHY (v$OLLAMA_VERSION)${NC}"
else
    echo -e "${YELLOW}⚠ Ollama: Starting up (may take a moment)...${NC}"
fi

echo ""

# Step 3: Start Backend API
echo -e "${YELLOW}🚀 Step 3: Starting Backend API...${NC}"

# Stop any existing backend
pkill -f "uvicorn app.main:app" 2>/dev/null || true
sleep 2

# Start backend
cd "$BACKEND_DIR"

# Load environment variables from production .env
set -a
if [ -f "$PROD_DIR/.env" ]; then
    source "$PROD_DIR/.env"
    echo -e "${GREEN}✓ Loaded environment from $PROD_DIR/.env${NC}"
elif [ -f "$DARWIN_ROOT/.env" ]; then
    source "$DARWIN_ROOT/.env"
    echo -e "${YELLOW}⚠ Loaded environment from $DARWIN_ROOT/.env (fallback)${NC}"
fi
set +a

# Export GCP variables explicitly
export GOOGLE_CLOUD_PROJECT GOOGLE_APPLICATION_CREDENTIALS GCP_PROJECT_ID GCP_LOCATION

# Start uvicorn in background
nohup uvicorn app.main:app --host 0.0.0.0 --port 8091 > "$LOG_DIR/backend.log" 2>&1 &
BACKEND_PID=$!

echo -e "${GREEN}✓ Backend started with PID $BACKEND_PID${NC}"
echo -e "  Log file: $LOG_DIR/backend.log"

# Wait for backend to start
echo -e "${YELLOW}⏳ Waiting for backend to initialize...${NC}"
sleep 10

# Check backend health
MAX_RETRIES=10
RETRY=0
while [ $RETRY -lt $MAX_RETRIES ]; do
    if curl -s http://localhost:8091/health | grep -q "healthy"; then
        echo -e "${GREEN}✓ Backend: HEALTHY${NC}"
        break
    else
        RETRY=$((RETRY+1))
        echo -e "${YELLOW}  Attempt $RETRY/$MAX_RETRIES...${NC}"
        sleep 3
    fi
done

if [ $RETRY -eq $MAX_RETRIES ]; then
    echo -e "${RED}✗ Backend failed to start properly${NC}"
    echo -e "${RED}Check logs: tail -f $LOG_DIR/backend.log${NC}"
    exit 1
fi

echo ""

# Step 4: Display service status
echo -e "${YELLOW}📊 Step 4: Service Status Summary${NC}"
echo -e "${BLUE}════════════════════════════════════════════════════════════════${NC}"

# Get backend status
BACKEND_STATUS=$(curl -s http://localhost:8091/health | python3 -c "import sys, json; data=json.load(sys.stdin); print(f\"Version: {data['version']} | Mode: {data['mode']} | Uptime: {data['uptime_seconds']:.1f}s\")" 2>/dev/null || echo "Unable to fetch")

echo -e "${GREEN}Backend API:${NC}       http://localhost:8091"
echo -e "  Status: $BACKEND_STATUS"
echo -e "  PID: $BACKEND_PID"
echo -e ""
echo -e "${GREEN}Redis:${NC}             redis://localhost:6379"
echo -e "${GREEN}ChromaDB:${NC}          http://localhost:8000"
echo -e "${GREEN}Ollama:${NC}            http://localhost:11434"
echo -e ""
echo -e "${GREEN}API Documentation:${NC}"
echo -e "  OpenAPI (Swagger): http://localhost:8091/docs"
echo -e "  ReDoc:             http://localhost:8091/redoc"
echo -e ""
echo -e "${BLUE}════════════════════════════════════════════════════════════════${NC}"

# Step 5: Component Status
echo -e ""
echo -e "${YELLOW}🧩 Components Status:${NC}"
curl -s http://localhost:8091/health | python3 -c "
import sys, json
data = json.load(sys.stdin)
components = data.get('components', {})
for name, status in components.items():
    icon = '✓' if status == 'operational' else ('⚠' if status == 'basic' else '✗')
    color = '\033[0;32m' if status == 'operational' else ('\033[1;33m' if status == 'basic' else '\033[0;31m')
    print(f'{color}{icon} {name}: {status}\033[0m')
" 2>/dev/null || echo "Unable to fetch component status"

echo ""
echo -e "${GREEN}╔══════════════════════════════════════════════════════════════════╗${NC}"
echo -e "${GREEN}║  ✅ DARWIN is now PRODUCTION-READY!                              ║${NC}"
echo -e "${GREEN}║                                                                  ║${NC}"
echo -e "${GREEN}║  Test endpoint: curl http://localhost:8091/health               ║${NC}"
echo -e "${GREEN}║  Stop services: ./stop-production.sh                            ║${NC}"
echo -e "${GREEN}║  View logs:     tail -f $LOG_DIR/backend.log      ║${NC}"
echo -e "${GREEN}╚══════════════════════════════════════════════════════════════════╝${NC}"
echo ""
