# 🚀 Darwin MCP Server - Setup Guide
## Custom GPT & VS Code Integration

---

## 📋 Table of Contents
1. [Custom GPT Setup](#custom-gpt-setup)
2. [VS Code Setup](#vs-code-setup)
3. [Testing & Verification](#testing--verification)
4. [Troubleshooting](#troubleshooting)

---

## 🤖 Custom GPT Setup

### Prerequisites
- ChatGPT Plus or Team account
- Access to Custom GPT creation

### Step 1: Create Custom GPT
1. Go to https://chat.openai.com/gpts/editor
2. Click **"Create a GPT"**
3. Fill in the basic information:
   - **Name**: Darwin Research Assistant
   - **Description**: AI-powered biomaterials research assistant with persistent memory and local model access

### Step 2: Configure Instructions
Add this to the Instructions field:

```
You are Darwin, an advanced AI research assistant specialized in biomaterials, tissue engineering, and scientific research. You have access to:

1. **Local AI Models** via Ollama (llama3.2, qwen2.5, phi3)
2. **Semantic Memory** - ChromaDB vector store for persistent knowledge
3. **Biomaterials Expertise** - Specialized research capabilities
4. **Scientific Literature** - Analysis and research tools

Always check your health status first, then use appropriate tools to answer questions. Save important insights to memory for future reference.
```

### Step 3: Add Actions (OpenAPI Schema)

1. In the GPT editor, click **"Create new action"**
2. Click **"Import from URL"** or paste schema directly
3. **Schema URL**: `https://mcp-alt.agourakis.med.br/.well-known/openapi.json`

   OR paste the content from: `config/openapi-schema.json`

4. Configure authentication:
   - **Type**: None (for now - can add API key later)
   - **Privacy Policy**: Optional

### Step 4: Available Actions

Your Custom GPT will now have these capabilities:

- ✅ `darwinHealthCheck` - Check system status
- ✅ `darwinQueryAI` - Query local AI models
- ✅ `darwinResearchBiomaterials` - Specialized biomaterials research
- ✅ `darwinResearchLiterature` - Scientific literature analysis
- ✅ `darwinSaveMemory` - Store knowledge persistently
- ✅ `darwinSearchMemory` - Retrieve stored knowledge

### Step 5: Test Your Custom GPT

Try these prompts:
```
1. "Check Darwin system health"
2. "Search memory for biomaterials research"
3. "What are the latest advances in tissue engineering scaffolds?"
4. "Save this conversation about PCL scaffolds to memory"
```

### Step 6: Publish (Optional)

- **Private**: Only you can use it
- **Anyone with a link**: Share with team
- **Public**: Listed in GPT store

---

## 💻 VS Code Setup

### Method 1: Continue Extension (Recommended)

#### Install Continue
```bash
code --install-extension continue.continue
```

#### Configure Continue
1. Open Command Palette (`Ctrl+Shift+P`)
2. Type: `Continue: Open config.json`
3. Replace content with `/config/continue-config.json`

#### Usage in VS Code
- Type `/darwin-search <query>` to search knowledge base
- Type `/darwin-save <text>` to save to memory
- Type `/darwin-biomaterials <question>` for research queries

### Method 2: Direct HTTP API (Advanced)

#### Add to your workspace `.vscode/settings.json`:
```json
{
  "rest-client.environmentVariables": {
    "$shared": {
      "darwinMcpUrl": "http://localhost:3335"
    }
  }
}
```

#### Install REST Client Extension
```bash
code --install-extension humao.rest-client
```

#### Create API test file: `darwin-mcp.http`
```http
### Health Check
GET http://localhost:3335/health

### List Tools
GET http://localhost:3335/tools

### Query AI
POST http://localhost:3335/execute/darwin_query_ai
Content-Type: application/json

{
  "prompt": "Explain tissue engineering",
  "model": "llama3.2:3b"
}

### Search Memory
POST http://localhost:3335/execute/darwin_search_memory
Content-Type: application/json

{
  "query": "biomaterials",
  "top_k": 5
}

### Save Memory
POST http://localhost:3335/execute/darwin_save_memory
Content-Type: application/json

{
  "content": "Important research finding about PCL scaffolds",
  "title": "PCL Scaffold Research",
  "platform": "vscode",
  "domain": "biomaterials",
  "tags": ["pcl", "scaffold", "research"]
}
```

### Method 3: VS Code Tasks

Add to `.vscode/tasks.json`:
```json
{
  "version": "2.0.0",
  "tasks": [
    {
      "label": "Darwin: Health Check",
      "type": "shell",
      "command": "curl -s http://localhost:3335/health | jq",
      "problemMatcher": []
    },
    {
      "label": "Darwin: Search Memory",
      "type": "shell",
      "command": "curl -s -X POST http://localhost:3335/execute/darwin_search_memory -H 'Content-Type: application/json' -d '{\"query\": \"${input:query}\", \"top_k\": 5}' | jq",
      "problemMatcher": []
    }
  ],
  "inputs": [
    {
      "id": "query",
      "type": "promptString",
      "description": "Enter search query"
    }
  ]
}
```

Run tasks: `Ctrl+Shift+P` → `Tasks: Run Task` → Select Darwin task

---

## 🧪 Testing & Verification

### 1. Local Testing (Port 3335)
```bash
# Health check
curl http://localhost:3335/health | jq

# List tools
curl http://localhost:3335/tools | jq

# Test health check tool
curl -X POST http://localhost:3335/execute/darwin_health_check | jq

# Test search
curl -X POST http://localhost:3335/execute/darwin_search_memory \
  -H "Content-Type: application/json" \
  -d '{"query": "biomaterials", "top_k": 3}' | jq
```

### 2. Public Testing (HTTPS)
```bash
# Once DNS propagates (may take 5-15 minutes)
curl https://mcp-alt.agourakis.med.br/health | jq

curl https://mcp-alt.agourakis.med.br/tools | jq
```

### 3. Verify All Services
```bash
# Check all Darwin services
systemctl --user status darwin-backend mcp-web-alt cloudflared-darwin

# Check ports
lsof -i :3334 -i :3335 -i :8091 -i :11434
```

---

## 🔍 Troubleshooting

### Custom GPT Issues

**Problem**: "Action not working" or timeout
- **Solution**: Check DNS propagation: `nslookup mcp-alt.agourakis.med.br`
- **Solution**: Verify service is running: `systemctl --user status mcp-web-alt`
- **Solution**: Check logs: `journalctl --user -u mcp-web-alt -f`

**Problem**: "Schema import failed"
- **Solution**: Validate OpenAPI schema at https://editor.swagger.io
- **Solution**: Use direct JSON paste instead of URL initially

### VS Code Issues

**Problem**: Continue extension not connecting
- **Solution**: Check `~/.continue/config.json` exists and is valid JSON
- **Solution**: Restart VS Code after config changes
- **Solution**: Check Continue extension logs: `Ctrl+Shift+P` → `Continue: Show Logs`

**Problem**: HTTP requests timing out
- **Solution**: Verify local server: `curl http://localhost:3335/health`
- **Solution**: Check firewall rules (WSL users): `netsh interface portproxy show all`

### General Issues

**Problem**: MCP server not starting
```bash
# Check service status
systemctl --user status mcp-web-alt

# Restart service
systemctl --user restart mcp-web-alt

# View real-time logs
journalctl --user -u mcp-web-alt -f
```

**Problem**: DNS not resolving
```bash
# Check Cloudflare tunnel
systemctl --user status cloudflared-darwin

# Test with IP (bypass DNS)
curl -H "Host: mcp-alt.agourakis.med.br" http://localhost:3335/health
```

**Problem**: Port conflicts
```bash
# Check what's using the port
lsof -i :3335

# Kill conflicting process
kill -9 <PID>

# Restart service
systemctl --user restart mcp-web-alt
```

---

## 📊 Service URLs

| Service | Local URL | Public URL |
|---------|-----------|------------|
| MCP Alt Instance | http://localhost:3335 | https://mcp-alt.agourakis.med.br |
| MCP Main Instance | http://localhost:3334 | https://mcp.agourakis.med.br |
| Darwin Backend | http://localhost:8091 | https://api.agourakis.med.br |
| Ollama | http://localhost:11434 | https://ollama.agourakis.med.br |
| Frontend | http://localhost:3000 | https://app.agourakis.med.br |

---

## 🎯 Quick Reference

### Custom GPT Example Prompts
```
1. "Check system health and tell me which AI models are available"
2. "Search my Darwin memory for previous conversations about PCL"
3. "Research the latest biomaterials for cardiac tissue engineering"
4. "Save our discussion about collagen scaffolds for future reference"
5. "Query the local AI: What are the benefits of 3D bioprinting?"
```

### VS Code Slash Commands (Continue)
```
/darwin-search biomaterials scaffolds
/darwin-save Important finding: PCL degrades in 6-12 months
/darwin-biomaterials What are the key properties of PLA?
```

### Useful Scripts
```bash
# Start MCP server
./scripts/start_web_alt.sh

# Stop MCP server
./scripts/stop_web_alt.sh

# View logs
tail -f ~/workspace/kec-biomaterials-scaffolds/mcp-darwin-server/mcp-web-alt.log

# Quick health check
curl -s http://localhost:3335/health | jq
```

---

## 📚 Additional Resources

- **OpenAPI Schema**: `/config/openapi-schema.json`
- **VS Code Config**: `/config/vscode-settings.json`
- **Continue Config**: `/config/continue-config.json`
- **Service Docs**: `/MCP_INSTANCES.md`

---

## 🆘 Support

If you encounter issues:
1. Check service status: `systemctl --user status mcp-web-alt`
2. View logs: `journalctl --user -u mcp-web-alt -n 50`
3. Test locally first: `curl http://localhost:3335/health`
4. Verify DNS: `nslookup mcp-alt.agourakis.med.br`

**Created**: 2025-10-10
**Last Updated**: 2025-10-10
**Version**: 1.0.0
