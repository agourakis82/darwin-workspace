#!/bin/bash
# DARWIN Backend Startup Script
# Configura e inicia o backend com ChromaDB

set -e

echo "================================"
echo "DARWIN Backend Startup"
echo "================================"
echo ""

# Go to backend directory
cd "$(dirname "$0")/kec_unified_api"

# Export environment variables
export CHROMA_HOST=localhost
export CHROMA_PORT=8001
export OLLAMA_URL=http://localhost:11434
export OLLAMA_ENABLED=true
export AI_PROVIDER_STRATEGY=ollama_only
export VERTEX_AI_ENABLED=false
export API_TOKEN=darwin_MCP_2025_PERMANENT_TOKEN_FOR_CLAUDE
export LOG_LEVEL=INFO

echo "✓ Environment configured:"
echo "  CHROMA_HOST: $CHROMA_HOST"
echo "  CHROMA_PORT: $CHROMA_PORT"
echo "  OLLAMA_URL: $OLLAMA_URL"
echo ""

# Check ChromaDB
echo "Checking ChromaDB connection..."
python -c "
import chromadb
try:
    client = chromadb.HttpClient(host='localhost', port=8001)
    heartbeat = client.heartbeat()
    collections = client.list_collections()
    print(f'✓ ChromaDB OK: {len(collections)} collections')
except Exception as e:
    print(f'✗ ChromaDB ERROR: {e}')
    exit(1)
"

if [ $? -ne 0 ]; then
    echo "❌ ChromaDB not available. Start it first:"
    echo "   docker-compose -f ../../infra/docker-compose/docker-compose.local.yml up -d chroma"
    exit 1
fi

echo ""
echo "Starting DARWIN backend on http://localhost:8090"
echo "MCP endpoints: http://localhost:8090/api/v1/mcp/*"
echo ""
echo "Press Ctrl+C to stop"
echo ""

# Start server
uvicorn app.main:app \
    --host 0.0.0.0 \
    --port 8090 \
    --reload \
    --log-level info

