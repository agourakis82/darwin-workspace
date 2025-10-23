#!/bin/bash
set -euo pipefail

echo "🚀 Installing DARWIN MCP Connector..."

# Check if we're in the right directory
if [ ! -f "darwin-mcp-connector.py" ]; then
    echo "❌ Error: darwin-mcp-connector.py not found. Run this from the project root."
    exit 1
fi

# Install required dependencies
echo "📦 Installing Python dependencies..."
pip install --user mcp aiohttp

# Make the connector executable
chmod +x darwin-mcp-connector.py

# Create Claude Desktop config directory if it doesn't exist
CLAUDE_CONFIG_DIR="$HOME/.claude"
mkdir -p "$CLAUDE_CONFIG_DIR"

# Copy MCP configuration
echo "⚙️  Setting up Claude Desktop MCP configuration..."
cp claude-mcp-config.json "$CLAUDE_CONFIG_DIR/mcp.json"

echo "✅ DARWIN MCP Connector installed successfully!"
echo ""
echo "📋 Next steps:"
echo "1. Restart Claude Desktop"
echo "2. Go to Settings → Model Context Protocol"
echo "3. Enable the 'darwin' server"
echo "4. You should now have access to DARWIN tools in Claude!"
echo ""
echo "🔧 Available tools:"
echo "  • darwin_save_memory - Save information to semantic memory"
echo "  • darwin_search_memory - Search saved memories"
echo "  • darwin_system_health - Check system status"
echo "  • darwin_research_biomaterials - Biomaterials research"
echo "  • darwin_analyze_kec - KEC analysis for scaffolds"
echo "  • darwin_query_ai - Query AI models"
echo "  • darwin_discovery_search - Discovery and innovation"
echo "  • darwin_memory_stats - Memory statistics"
echo ""
echo "🧪 Test with: 'Check DARWIN system health'"
