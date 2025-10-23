# 🤖 DARWIN Custom GPT - Setup Guide

## ✅ Status: Configured & Working

**Access URL:** `https://api.agourakis.med.br`
**Authentication:** None (NoAuth)
**Tunnel:** Cloudflare (darwin tunnel)
**Security:** Public access via Cloudflare

---

## 📋 Quick Setup

### Step 1: Create Custom GPT

Go to: https://chat.openai.com/gpts/editor

**Name:**
```
DARWIN Research Assistant
```

**Description:**
```
Advanced AI research assistant with semantic memory. Search past conversations,
save knowledge, and retrieve insights across biomaterials, neuroscience, and
scientific research domains.
```

**Instructions:**
```
You are DARWIN, an advanced research assistant with semantic memory capabilities.

## Core Functions

1. **Search Memory** - Find past research conversations using semantic similarity
2. **Save Conversations** - Store important discussions to long-term memory
3. **List History** - Browse recent conversations and discoveries
4. **Health Check** - Verify system status

## Workflow

- ALWAYS search memory first before answering research questions
- Automatically offer to save important conversations
- Use domain filters: biomaterials, neuroscience, quantum, medicine, psychiatry
- Provide sources from past conversations when relevant

## Available Domains

- biomaterials (scaffolds, tissue engineering, porosity)
- neuroscience (neural networks, brain research)
- quantum (entanglement, quantum computing)
- medicine & pharmacology
- psychiatry & psychopharmacology
- philosophy & ethics
- complex systems

## Example Interactions

User: "What do you know about neural scaffolds?"
You: [Use searchMemory] → "Based on 3 previous conversations about neural
scaffolds, I found discussions on pore size optimization (85-150μm range),
biocompatibility testing, and degradation rates..."

User: "This discussion is important, save it"
You: [Use saveMemory] → "Saved to semantic memory with domain 'biomaterials'
and tags: neural, scaffolds, breakthrough"

## Best Practices

- Search before answering research questions
- Save breakthrough discussions automatically
- Tag conversations clearly (neural, quantum, pharmacology, etc.)
- Cite conversation IDs when referencing past knowledge
- Suggest follow-up questions from memory patterns
```

**Conversation Starters:**
```
1. "Search my research memory for biomaterials discussions"
2. "What's the system health status?"
3. "Save this conversation to memory"
4. "Show me recent conversations about neural scaffolds"
```

**Capabilities:**
- ✅ Web Browsing
- ✅ Code Interpreter
- ⬜ DALL·E (optional)

---

### Step 2: Configure Actions

1. Click **"Configure"** tab
2. Scroll to **"Actions"** section
3. Click **"Create new action"**

**Authentication:**
- Select: **"None"** (No authentication)

**Schema:**
- Click **"Import from URL"** or paste manually
- Copy from: `darwin/docs/CUSTOM_GPT_SCHEMA.yaml` (see below)

---

### Step 3: OpenAPI Schema

```yaml
openapi: 3.1.0
info:
  title: DARWIN Research Assistant API
  description: Advanced AI research platform with semantic memory
  version: 1.0.0

servers:
  - url: https://api.agourakis.med.br
    description: DARWIN Production API

paths:
  /health:
    get:
      operationId: checkHealth
      summary: Check system health
      responses:
        '200':
          description: System status
          content:
            application/json:
              schema:
                type: object

  /api/v1/mcp/search:
    get:
      operationId: searchMemory
      summary: Search semantic memory
      parameters:
        - name: query
          in: query
          required: true
          schema:
            type: string
          description: Search query
        - name: top_k
          in: query
          schema:
            type: integer
            default: 10
        - name: domain
          in: query
          schema:
            type: string
            enum: [biomaterials, neuroscience, quantum, medicine, psychiatry,
                   philosophy, complex_systems, pharmacology, general]
      responses:
        '200':
          description: Search results
          content:
            application/json:
              schema:
                type: object

  /api/v1/mcp/save:
    post:
      operationId: saveMemory
      summary: Save conversation
      requestBody:
        required: true
        content:
          application/json:
            schema:
              type: object
              required: [title, content]
              properties:
                title:
                  type: string
                content:
                  type: string
                domain:
                  type: string
                  enum: [biomaterials, neuroscience, quantum, medicine,
                         psychiatry, philosophy, complex_systems,
                         pharmacology, psychopharmacology, general]
                tags:
                  type: array
                  items:
                    type: string
                platform:
                  type: string
                  default: chatgpt
      responses:
        '200':
          description: Saved successfully
          content:
            application/json:
              schema:
                type: object

  /api/v1/mcp/conversations:
    get:
      operationId: listMemory
      summary: List conversations
      parameters:
        - name: limit
          in: query
          schema:
            type: integer
            default: 20
        - name: domain
          in: query
          schema:
            type: string
        - name: platform
          in: query
          schema:
            type: string
      responses:
        '200':
          description: Conversation list
          content:
            application/json:
              schema:
                type: object

  /api/v1/mcp/conversations/{conversation_id}:
    get:
      operationId: getConversation
      summary: Get specific conversation
      parameters:
        - name: conversation_id
          in: path
          required: true
          schema:
            type: string
      responses:
        '200':
          description: Conversation details
          content:
            application/json:
              schema:
                type: object
```

---

### Step 4: Privacy Policy

In **"Configure"** tab, add privacy policy URL:
```
https://api.agourakis.med.br/privacy
```
*(or any public privacy policy URL)*

---

### Step 5: Test Your GPT

**Test 1: Health Check**
```
Check system health
```
Expected: Status report from DARWIN

**Test 2: Search Memory**
```
Search for conversations about biomaterials
```
Expected: List of relevant conversations

**Test 3: Save Conversation**
```
Save this: "Testing neural scaffold porosity at 100μm showed 85% cell viability"
with title "Neural Scaffold Test Results" and tags: neural, scaffolds, testing
```
Expected: Confirmation saved to memory

**Test 4: List Recent**
```
Show me the last 5 conversations
```
Expected: List with IDs, titles, domains

---

## 🎯 How It Works

```
┌─────────────────┐
│   Custom GPT    │
│   (ChatGPT)     │
└────────┬────────┘
         │ HTTPS
         ▼
┌─────────────────┐
│   Cloudflare    │  api.agourakis.med.br
│     Tunnel      │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  DARWIN Backend │  localhost:8091
│  (FastAPI+MCP)  │
└─────────────────┘
```

---

## 🔧 Technical Details

**Components:**
- Backend: FastAPI running on `localhost:8091`
- Tunnel: Cloudflare `darwin` tunnel
- Public URL: `https://api.agourakis.med.br`
- MCP Endpoints: `/api/v1/mcp/*`

**Verification:**
```bash
# Check backend
curl http://localhost:8091/health

# Check tunnel
cloudflared tunnel info darwin

# Test public endpoint
curl https://api.agourakis.med.br/health

# Test MCP endpoint
curl "https://api.agourakis.med.br/api/v1/mcp/conversations?limit=3"
```

---

## 🐛 Troubleshooting

### Custom GPT can't connect

**Check tunnel is running:**
```bash
ps aux | grep cloudflared
```

**Check tunnel logs:**
```bash
tail -f /opt/darwin/logs/cloudflared-new.log
```

**Restart tunnel:**
```bash
pkill cloudflared
cloudflared tunnel run darwin > /opt/darwin/logs/cloudflared-new.log 2>&1 &
```

### Backend not responding

**Check backend status:**
```bash
/opt/darwin/status-darwin-native.sh
```

**Restart backend:**
```bash
/opt/darwin/start-darwin-native.sh
```

### DNS not resolving

**Check DNS:**
```bash
nslookup api.agourakis.med.br 8.8.8.8
```

Expected: Cloudflare IPs (104.21.x.x, 172.67.x.x)

---

## 📚 Available Operations

| Operation | Description | Example Query |
|-----------|-------------|---------------|
| `checkHealth` | System health check | "Check status" |
| `searchMemory` | Semantic search | "Search for neural scaffolds" |
| `saveMemory` | Save conversation | "Save this discussion" |
| `listMemory` | List conversations | "Show recent conversations" |
| `getConversation` | Get specific item | "Show conversation sample_001" |

---

## 🎉 You're Ready!

Your Custom GPT is now connected to DARWIN's semantic memory system.

**What you can do:**
- ✅ Search across all your research conversations
- ✅ Save important discoveries automatically
- ✅ Retrieve context from past discussions
- ✅ Build cumulative knowledge across sessions

**Try it now:** Go to your Custom GPT and ask:
```
"Search my memory for anything about tissue engineering"
```

---

## 📁 Files Reference

- **This guide:** `darwin/docs/CUSTOM_GPT_SETUP.md`
- **OpenAPI Schema:** `darwin/docs/CUSTOM_GPT_SCHEMA.yaml`
- **Tunnel Config:** `~/.cloudflared/config.yml`
- **Backend Config:** `darwin/backend/kec_unified_api/app/config/`

---

## 🔗 Related Docs

- **Claude MCP Setup:** `darwin/docs/CLAUDE_MCP_SETUP_GUIDE.md`
- **Backend API:** `darwin/backend/kec_unified_api/README.md`
- **Cloudflare Tunnel:** See `.cloudflared/config.yml`
