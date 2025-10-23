#!/bin/bash
# DARWIN Complete System Startup
# Inicia ChromaDB + Backend + MCP Server

set -e

echo "========================================="
echo "🧬 DARWIN Complete System Startup"
echo "========================================="
echo ""

PROJECT_ROOT="/home/agourakis82/workspace/kec-biomaterials-scaffolds"

# Colors
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Step 1: Check ChromaDB
echo "[1/3] Checking ChromaDB..."
if docker ps | grep -q "chroma"; then
    echo -e "${GREEN}✓ ChromaDB running${NC}"
    CHROMA_PORT=$(docker ps | grep chroma | grep -oP '0.0.0.0:\K[0-9]+' | head -1)
    echo "  Port: ${CHROMA_PORT} → 8000 (container)"
else
    echo -e "${RED}✗ ChromaDB not running${NC}"
    echo "  Starting ChromaDB..."
    cd "$PROJECT_ROOT/infra/docker-compose"
    docker-compose -f docker-compose.local.yml up -d chroma
    sleep 5
    CHROMA_PORT="8001"
fi

# Test ChromaDB
python3 -c "
import chromadb
client = chromadb.HttpClient(host='localhost', port=${CHROMA_PORT})
heartbeat = client.heartbeat()
print(f'  Heartbeat: {heartbeat}')
" 2>&1 | grep -v "UserWarning"

if [ $? -ne 0 ]; then
    echo -e "${RED}✗ ChromaDB connection failed${NC}"
    exit 1
fi

echo ""

# Step 2: Start DARWIN Backend
echo "[2/3] Starting DARWIN Backend API..."

# Kill existing processes
pkill -f "uvicorn.*app.main" 2>/dev/null || true
sleep 2

cd "$PROJECT_ROOT/darwin/backend/kec_unified_api"

# Export environment
export CHROMA_HOST=localhost
export CHROMA_PORT=${CHROMA_PORT}
export OLLAMA_URL=http://localhost:11434
export OLLAMA_ENABLED=true
export API_TOKEN=darwin_MCP_2025_PERMANENT_TOKEN_FOR_CLAUDE
export LOG_LEVEL=INFO

# Start backend
nohup uvicorn app.main:app \
    --host 0.0.0.0 \
    --port 8090 \
    --reload \
    --log-level info \
    > "$PROJECT_ROOT/darwin/backend/backend.log" 2>&1 &

BACKEND_PID=$!
echo -e "${GREEN}✓ Backend started (PID: $BACKEND_PID)${NC}"
echo "  URL: http://localhost:8090"
echo "  MCP: http://localhost:8090/api/v1/mcp/*"

# Wait for backend
echo "  Waiting for backend to be ready..."
for i in {1..15}; do
    if curl -s http://localhost:8090/health > /dev/null 2>&1; then
        echo -e "${GREEN}  ✓ Backend healthy${NC}"
        break
    fi
    sleep 1
    echo -n "."
done

echo ""

# Step 3: Start MCP Server (optional)
echo "[3/3] MCP Server Status..."

if [ -d "$PROJECT_ROOT/mcp-darwin-server" ]; then
    echo "  MCP TypeScript server available at: mcp-darwin-server/"
    echo "  To start: cd mcp-darwin-server && npm start"
else
    echo -e "${YELLOW}  MCP server not needed (backend has MCP endpoints)${NC}"
fi

echo ""
echo "========================================="
echo "✅ DARWIN System Ready!"
echo "========================================="
echo ""
echo "Services:"
echo "  • ChromaDB:  http://localhost:${CHROMA_PORT}"
echo "  • Backend:   http://localhost:8090"
echo "  • API Docs:  http://localhost:8090/docs"
echo "  • MCP Save:  POST http://localhost:8090/api/v1/mcp/save"
echo ""
echo "Test MCP:"
echo "  curl -X POST http://localhost:8090/api/v1/mcp/save \\"
echo "    -H 'Content-Type: application/json' \\"
echo "    -H 'Authorization: Bearer darwin_MCP_2025_PERMANENT_TOKEN_FOR_CLAUDE' \\"
echo "    -d '{\"title\":\"Test\",\"content\":\"Hello DARWIN\",\"domain\":\"test\",\"tags\":[],\"platform\":\"claude-code\"}'"
echo ""
echo "Logs:"
echo "  Backend: tail -f $PROJECT_ROOT/darwin/backend/backend.log"
echo ""
echo "Stop all:"
echo "  pkill -f 'uvicorn.*app.main'"
echo ""




