#!/bin/bash
set -euo pipefail

echo "🚀 Starting DARWIN Remote MCP Server for ChatGPT"

# Configuration
export DARWIN_API_URL="https://gpt.agourakis.med.br"
export DARWIN_API_TOKEN="darwin-gpt-2024-secure-key"
export MCP_SERVER_HOST="0.0.0.0"
export MCP_SERVER_PORT="8093"

# Install dependencies if needed
if ! python3 -c "import mcp, fastapi, uvicorn" 2>/dev/null; then
    echo "📦 Installing dependencies..."
    pip install --user mcp fastapi uvicorn aiohttp
fi

# Make sure the script is executable
chmod +x darwin-remote-mcp-server.py

echo "🔧 Configuration:"
echo "   DARWIN API: $DARWIN_API_URL"
echo "   Server: http://$MCP_SERVER_HOST:$MCP_SERVER_PORT"
echo "   SSE Endpoint: http://$MCP_SERVER_HOST:$MCP_SERVER_PORT/sse/"
echo "   Health Check: http://$MCP_SERVER_HOST:$MCP_SERVER_PORT/health"
echo ""

echo "✅ Starting server..."
echo "   Press Ctrl+C to stop"
echo ""

# Start the server
python3 darwin-remote-mcp-server.py
