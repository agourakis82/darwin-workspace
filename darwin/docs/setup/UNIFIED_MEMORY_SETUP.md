# 🧠 DARWIN Unified Memory - Setup Guide

**Memória conversacional unificada** across Claude Desktop, Claude Code, and ChatGPT

---

## 🎯 Overview

DARWIN Unified Memory allows you to:
- **Save conversations** from any AI platform (ChatGPT, Claude, Gemini)
- **Search semantically** across all your AI interactions
- **Access context** from previous sessions
- **Cross-platform memory** - ask Claude about ChatGPT conversations

### Architecture

```
┌─────────────────┐
│  Claude Desktop │──┐
└─────────────────┘  │
                     │
┌─────────────────┐  │     ┌──────────────────┐
│   Claude Code   │──┼────▶│  DARWIN Backend  │
└─────────────────┘  │     │  (Cloud Run)     │
                     │     └──────────────────┘
┌─────────────────┐  │              │
│    ChatGPT      │──┘              │
└─────────────────┘                 ▼
                           ┌──────────────────┐
                           │  ChromaDB        │
                           │  (Vector Store)  │
                           └──────────────────┘
```

---

## 🚀 Quick Start

### 1. Claude Desktop Setup

**Config File:** `~/.config/claude/claude_desktop_config.json`

```json
{
  "mcpServers": {
    "darwin-memory": {
      "command": "node",
      "args": [
        "/home/agourakis82/workspace/kec-biomaterials-scaffolds/darwin/config/mcp/mcp-server.js"
      ],
      "env": {
        "DARWIN_API_URL": "https://darwin-backend-k33uefpruq-uc.a.run.app",
        "DARWIN_API_TOKEN": "darwin_MCP_2025_PERMANENT_TOKEN_FOR_CLAUDE",
        "DEBUG": "false"
      }
    }
  }
}
```

**Restart Claude Desktop** after updating config.

---

### 2. Claude Code (Current Context)

Already integrated! Use these endpoints directly:

```bash
# Search conversations
curl "https://darwin-backend-k33uefpruq-uc.a.run.app/api/v1/mcp/search?query=biomaterials&top_k=5" \
  -H "Authorization: Bearer darwin_MCP_2025_PERMANENT_TOKEN_FOR_CLAUDE"

# Save conversation
curl -X POST "https://darwin-backend-k33uefpruq-uc.a.run.app/api/v1/mcp/save" \
  -H "Authorization: Bearer darwin_MCP_2025_PERMANENT_TOKEN_FOR_CLAUDE" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "GNN Analysis Discussion",
    "content": "Discussed implementing Graph Neural Networks for scaffold prediction...",
    "domain": "biomaterials",
    "platform": "claude-code",
    "tags": ["GNN", "scaffolds", "ML"]
  }'

# List recent conversations
curl "https://darwin-backend-k33uefpruq-uc.a.run.app/api/v1/mcp/conversations?limit=10" \
  -H "Authorization: Bearer darwin_MCP_2025_PERMANENT_TOKEN_FOR_CLAUDE"
```

---

### 3. ChatGPT Custom GPT

**Already configured!** Access via:
- `https://api.agourakis.med.br/api/v1/mcp/...` (if Cloudflare Tunnel active)
- `https://darwin-backend-k33uefpruq-uc.a.run.app/api/v1/mcp/...` (Cloud Run)

**Usage in ChatGPT:**
```
"Search my previous conversations about MCTS optimization"
"Save this conversation about biomaterials"
"What did I discuss with Claude about GNN last week?"
```

---

## 📡 API Endpoints

### Base URL
```
https://darwin-backend-k33uefpruq-uc.a.run.app/api/v1/mcp
```

### Authentication
```
Header: Authorization: Bearer darwin_MCP_2025_PERMANENT_TOKEN_FOR_CLAUDE
```

---

### GET /search

Search across all saved conversations

**Parameters:**
- `query` (required): Search query
- `top_k` (optional, default=5): Number of results
- `domain` (optional): Filter by domain (biomaterials, code_generation, etc.)

**Example:**
```bash
curl "https://darwin-backend-k33uefpruq-uc.a.run.app/api/v1/mcp/search?query=scaffold%20porosity&top_k=3" \
  -H "Authorization: Bearer darwin_MCP_2025_PERMANENT_TOKEN_FOR_CLAUDE"
```

**Response:**
```json
{
  "results": [
    {
      "id": "conv_claude_20251004_abc123",
      "title": "Scaffold Optimization Discussion",
      "content": "Discussed optimal porosity ranges for bone scaffolds...",
      "platform": "claude",
      "domain": "biomaterials",
      "created_at": "2025-10-04T10:30:00",
      "tags": ["scaffolds", "porosity", "optimization"],
      "score": 0.92
    }
  ],
  "query": "scaffold porosity",
  "total_results": 3
}
```

---

### POST /save

Save current conversation

**Body:**
```json
{
  "title": "Your conversation title",
  "content": "Full conversation text...",
  "domain": "biomaterials",
  "platform": "claude-code",
  "tags": ["tag1", "tag2"]
}
```

**Response:**
```json
{
  "status": "success",
  "conversation_id": "conv_claude-code_20251004_123456_abc",
  "message": "Conversation saved to semantic memory",
  "saved_at": "2025-10-04T12:00:00"
}
```

---

### GET /conversations

List recent conversations

**Parameters:**
- `limit` (optional, default=10): Number of conversations
- `domain` (optional): Filter by domain

**Example:**
```bash
curl "https://darwin-backend-k33uefpruq-uc.a.run.app/api/v1/mcp/conversations?limit=5&domain=biomaterials" \
  -H "Authorization: Bearer darwin_MCP_2025_PERMANENT_TOKEN_FOR_CLAUDE"
```

**Response:**
```json
{
  "conversations": [
    {
      "id": "conv_123",
      "title": "MCTS Analysis",
      "platform": "claude-code",
      "domain": "biomaterials",
      "created_at": "2025-10-04T10:00:00",
      "tags": ["MCTS", "optimization"]
    }
  ],
  "total": 5
}
```

---

### GET /health

Health check (no auth required)

```bash
curl "https://darwin-backend-k33uefpruq-uc.a.run.app/api/v1/mcp/health"
```

**Response:**
```json
{
  "status": "healthy",
  "service": "DARWIN MCP Bridge",
  "version": "1.0.0",
  "timestamp": "2025-10-04T12:00:00"
}
```

---

## 🔧 Troubleshooting

### MCP Not Working in Claude Desktop

**Symptoms:** Tools don't appear, errors in logs

**Solution:**
1. Check config file location: `~/.config/claude/claude_desktop_config.json`
2. Verify Node.js is installed: `node --version`
3. Test MCP server manually:
   ```bash
   cd /home/agourakis82/workspace/kec-biomaterials-scaffolds/darwin/config/mcp
   node mcp-server.js
   ```
4. Check Claude Desktop logs:
   ```bash
   tail -f ~/.config/claude/logs/mcp-*.log
   ```

---

### Backend Returns 404

**Symptoms:** `{"detail":"Not Found"}` on MCP endpoints

**Cause:** Backend needs redeployment with MCP enabled

**Solution:**
```bash
cd /home/agourakis82/workspace/kec-biomaterials-scaffolds/darwin
./deploy-to-gcp.sh  # Redeploy with latest code
```

---

### ChromaDB Connection Errors

**Symptoms:** "Semantic memory error" in responses

**Check:**
1. ChromaDB service running:
   ```bash
   docker ps | grep chroma
   ```
2. Port accessible:
   ```bash
   curl http://localhost:8000/api/v1/heartbeat
   ```

**Fix:**
```bash
cd /home/agourakis82/workspace/kec-biomaterials-scaffolds/darwin
docker-compose up -d chroma
```

---

## 💡 Usage Examples

### Example 1: Cross-Platform Research

**In ChatGPT:**
```
"I'm researching scaffold porosity optimization. Save this conversation."
```

**In Claude Desktop (later):**
```
"Search my conversations about scaffold porosity"
```

**Result:** Finds ChatGPT conversation seamlessly!

---

### Example 2: Code Context Preservation

**In Claude Code:**
Save after implementing GNN:
```bash
curl -X POST .../mcp/save \
  -d '{
    "title": "GNN Implementation Complete",
    "content": "Implemented 3-layer GCN with R²=0.78...",
    "domain": "code_generation",
    "tags": ["GNN", "PyTorch", "scaffolds"]
  }'
```

**In ChatGPT (next day):**
```
"What GNN architecture did I implement yesterday?"
```

**Result:** ChatGPT retrieves Claude Code implementation details!

---

### Example 3: Literature Review

**In Claude Desktop:**
```
"Search all my conversations about knowledge graphs"
```

**Returns:**
- Discussions from ChatGPT about Neo4j
- Claude Code implementation notes
- Gemini literature summaries

---

## 🔐 Security

### API Token

**Token:** `darwin_MCP_2025_PERMANENT_TOKEN_FOR_CLAUDE`

**Storage:**
- Environment variables (recommended)
- Config files (protect with 600 permissions)
- Never commit to git

**Rotation:**
Update in:
1. Claude Desktop config
2. ChatGPT Custom GPT settings
3. Environment variables

---

## 📊 Supported Domains

```python
class Domain(str, Enum):
    BIOMATERIALS = "biomaterials"
    NEUROSCIENCE = "neuroscience"
    CODE_GENERATION = "code_generation"
    RESEARCH = "research"
    PHILOSOPHY = "philosophy"
    QUANTUM = "quantum"
    GENERAL = "general"
```

Use these when saving/searching for better filtering.

---

## 🚀 Advanced Features

### Semantic Search

Searches use **vector embeddings** (sentence-transformers) for intelligent matching:

Query: "bone tissue engineering"
Matches:
- "osteoconductive scaffolds"
- "hydroxyapatite coatings"
- "MSC differentiation"

(Even if exact words differ!)

---

### Multi-Platform Tagging

Save conversations with platform tags for filtering:

```json
{
  "platform": "chatgpt",
  "tags": ["literature-review", "biomaterials", "Q1-2025"]
}
```

Later search:
```
/conversations?domain=biomaterials&platform=chatgpt
```

---

## 📚 Next Steps

1. **Test MCP in Claude Desktop** after config update
2. **Save this conversation** to test the system
3. **Try cross-platform search** between ChatGPT and Claude
4. **Build knowledge over time** - every conversation becomes searchable context

---

**Setup Date:** 2025-10-04
**Last Updated:** 2025-10-04
**Status:** ✅ Ready (after backend redeploy)
