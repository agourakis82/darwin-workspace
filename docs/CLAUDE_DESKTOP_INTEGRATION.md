# Claude Desktop + Darwin Integration Guide

## 🎯 Overview

You can now use your local Darwin AI platform directly through Claude Desktop! This integration allows you to access your local AI models, research tools, and knowledge base without leaving Claude.

## ✅ What You Get

### Darwin Functions Available in Claude Desktop
1. **`darwin_health_check`** - Check if Darwin platform is running
2. **`darwin_query_ai`** - Ask questions to your local llama3.2:3b model
3. **`darwin_list_models`** - See available AI models
4. **`darwin_research_biomaterials`** - Specialized biomaterials research
5. **`darwin_research_literature`** - Scientific literature analysis

## 🚀 Quick Setup

### Step 1: Ensure Darwin is Running
```bash
# Start your Darwin platform
docker compose -f docker-compose.local-hybrid.yml up -d

# Verify it's working
curl http://localhost:11434/api/tags
```

### Step 2: Configure Claude Desktop

1. **Find your Claude Desktop config file**:
   - **macOS**: `~/Library/Application Support/Claude/claude_desktop_config.json`
   - **Windows**: `%APPDATA%\Claude\claude_desktop_config.json`
   - **Linux**: `~/.config/Claude/claude_desktop_config.json`

2. **Copy the configuration**:
   ```bash
   # Copy our generated config to Claude Desktop
   cp claude-desktop-config.json ~/.config/Claude/claude_desktop_config.json
   ```

   Or manually add this to your existing config:
   ```json
   {
     "mcpServers": {
       "darwin-ai": {
         "command": "node",
         "args": [
           "/home/agourakis82/workspace/kec-biomaterials-scaffolds/dist/index.js"
         ],
         "env": {
           "DARWIN_API_BASE": "http://localhost:8091",
           "OLLAMA_API_BASE": "http://localhost:11434"
         }
       }
     }
   }
   ```

### Step 3: Restart Claude Desktop
Close and reopen Claude Desktop to load the new configuration.

## 🧪 Testing the Integration

Once configured, you can test by asking Claude Desktop:

```
Can you check if Darwin is healthy?
```

Claude should be able to use the `darwin_health_check` function and show you the status of your local AI platform.

## 💡 Example Usage

### Basic AI Query
```
Use Darwin to explain biomaterials scaffold design
```

### Research Query
```
Use Darwin research to analyze tissue engineering applications of PLA scaffolds
```

### Model Information
```
What AI models are available in Darwin?
```

### Literature Analysis
```
Use Darwin to research the latest advances in bioactive glass composites
```

## 🔧 Available Functions

### 1. Health Check
**Function**: `darwin_health_check`
**Purpose**: Verify Darwin platform status
**Example**: "Check if Darwin is running"

### 2. AI Query
**Function**: `darwin_query_ai`
**Purpose**: Direct queries to local AI model
**Parameters**:
- `prompt` (required): Your question
- `model` (optional): AI model to use (default: llama3.2:3b)

**Example**: "Ask Darwin AI: What are the mechanical properties of PEEK?"

### 3. List Models
**Function**: `darwin_list_models`
**Purpose**: Show available AI models
**Example**: "What models does Darwin have?"

### 4. Biomaterials Research
**Function**: `darwin_research_biomaterials`
**Purpose**: Specialized biomaterials analysis
**Parameters**:
- `query` (required): Research question

**Example**: "Research biomaterials for cardiac tissue engineering"

### 5. Literature Research
**Function**: `darwin_research_literature`
**Purpose**: Scientific literature analysis
**Parameters**:
- `topic` (required): Research topic

**Example**: "Research literature on hydrogel drug delivery systems"

## 🛠️ Troubleshooting

### Darwin Not Found
If Claude says Darwin functions aren't available:
1. Check that Darwin containers are running: `docker ps`
2. Verify MCP server path is correct in config
3. Restart Claude Desktop
4. Check Claude Desktop logs (if available)

### Connection Issues
If functions fail:
1. Test Ollama directly: `curl http://localhost:11434/api/tags`
2. Check ports 11434 and 8091 are accessible
3. Ensure no firewall blocking local connections

### Model Errors
If AI queries fail:
1. Check available models: `curl http://localhost:11434/api/tags`
2. Pull required model: `docker exec kec-biomaterials-scaffolds-ollama-1 ollama pull llama3.2:3b`
3. Verify model name spelling

## 🔄 Development Workflow

### Updating the MCP Server
```bash
# After making changes to mcp-darwin-server/src/index.ts
npm run build

# Restart Claude Desktop to pick up changes
```

### Adding New Functions
1. Edit `mcp-darwin-server/src/index.ts`
2. Add new tool to the `tools` array
3. Add new case to the `switch` statement
4. Implement the function
5. Build and restart Claude Desktop

### Testing New Functions
```bash
# Test MCP server independently
echo '{"method": "tools/list"}' | node dist/index.js
```

## 🎓 Best Practices

### 1. Efficient Queries
- Be specific with your research questions
- Use the specialized functions for better results
- Combine multiple queries for comprehensive analysis

### 2. Model Selection
- Use llama3.2:3b for general queries (faster)
- Consider larger models for complex research
- Check available models periodically

### 3. Resource Management
- Monitor system resources during large queries
- Close Claude Desktop when not using Darwin functions
- Keep Darwin containers running for best performance

## 🚨 Security Notes

- **Local Only**: All data stays on your machine
- **No Cloud**: Darwin functions work entirely offline
- **Privacy**: Your research queries never leave your system
- **Control**: You can modify or disable functions anytime

## 🎯 Advanced Usage

### Custom Research Workflows
You can create complex research workflows by chaining Darwin functions:

1. **Start with literature research** to understand the field
2. **Use biomaterials research** for specific material questions
3. **Query AI directly** for detailed technical analysis
4. **Check health** to monitor system performance

### Integration with Other Tools
- Use Darwin alongside other MCP servers
- Combine with file operations for research documentation
- Export results to your preferred research tools

## 📚 Additional Resources

- **Darwin Platform**: See `LOCAL_HYBRID_SETUP.md` for platform details
- **MCP Protocol**: Learn more at [Model Context Protocol docs](https://modelcontextprotocol.io/)
- **Claude Desktop**: Check Anthropic's documentation for Claude Desktop

## 🆘 Support

If you encounter issues:
1. Check Darwin platform health first
2. Verify all containers are running
3. Test individual components
4. Review Claude Desktop configuration
5. Check system resources and logs

Your Darwin AI platform is now fully integrated with Claude Desktop! 🎉