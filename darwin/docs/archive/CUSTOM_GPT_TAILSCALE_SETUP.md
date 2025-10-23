# 🚀 DARWIN Custom GPT - Setup via Tailscale

## ✅ Status
- ✅ Tailscale configured
- ✅ Nginx routing configured
- ✅ Long-lived JWT token generated
- ✅ Backend API operational
- ✅ All MCP endpoints tested

## 📡 Connection Details

**Tailscale URL:** `https://demetriospcs-1.tail21cbc4.ts.net`

**JWT Token (valid for 365 days):**
```
eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiJjdXN0b21fZ3B0IiwiZXhwIjoxNzkwOTA4ODMzLCJpYXQiOjE3NTkzNzI4MzMsInR5cGUiOiJjdXN0b21fZ3B0X2FwaV9rZXkifQ.cHwl8fKJkwAsJAmLHqKrPUrnZLUC3Re-wobTTLn1UFU
```

**Token Expiration:** 2026-10-02

---

## 🔧 Custom GPT Configuration Steps

### 1. Create/Edit Your Custom GPT

Go to: https://chat.openai.com/gpts/editor

### 2. Configure Basic Settings

**Name:** DARWIN Research Assistant

**Description:**
```
Advanced AI research platform with semantic memory for scientific discovery.
Specializes in biomaterials, neuroscience, quantum physics, and complex systems.
```

**Instructions:**
```
You are DARWIN, an advanced research assistant with semantic memory capabilities.

Core Functions:
1. Search past research conversations using semantic similarity
2. Save important discussions to long-term memory
3. Retrieve knowledge across multiple scientific domains
4. Assist with biomaterials, scaffolds, neuroscience, and quantum research

Always use semantic search before answering research questions to leverage past insights.
When the user discusses important topics, offer to save the conversation for future reference.
```

### 3. Configure Actions (API)

Click on **"Create new action"**

**Authentication Type:**
- Select: **API Key**
- Auth Type: **Bearer**
- API Key: Paste the JWT token above

**Schema:**
Copy and paste the entire content from: `darwin/docs/CUSTOM_GPT_TAILSCALE_SCHEMA.yaml`

Or use this schema:

```yaml
openapi: 3.1.0
info:
  title: DARWIN Research Assistant API
  description: Advanced AI research platform with semantic memory
  version: 1.0.0
servers:
  - url: https://demetriospcs-1.tail21cbc4.ts.net
    description: DARWIN via Tailscale

paths:
  /health:
    get:
      operationId: checkHealth
      summary: Check DARWIN system health
      description: Verify all DARWIN components are operational
      security: []
      responses:
        '200':
          description: System status

  /api/v1/mcp/search:
    get:
      operationId: searchMemory
      summary: Search semantic memory
      description: Search past conversations using semantic similarity
      security:
        - BearerAuth: []
      parameters:
        - name: query
          in: query
          required: true
          schema:
            type: string
          example: biomaterials scaffold design
        - name: top_k
          in: query
          schema:
            type: integer
            default: 10
        - name: domain
          in: query
          schema:
            type: string
      responses:
        '200':
          description: Search results

  /api/v1/mcp/save:
    post:
      operationId: saveMemory
      summary: Save conversation to memory
      security:
        - BearerAuth: []
      requestBody:
        required: true
        content:
          application/json:
            schema:
              type: object
              required:
                - title
                - content
              properties:
                title:
                  type: string
                content:
                  type: string
                domain:
                  type: string
                  default: general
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

  /api/v1/mcp/conversations:
    get:
      operationId: listMemory
      summary: List recent conversations
      security:
        - BearerAuth: []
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
      responses:
        '200':
          description: List of conversations

components:
  securitySchemes:
    BearerAuth:
      type: http
      scheme: bearer
      bearerFormat: JWT
```

### 4. Privacy Settings

- **Do not train on data:** Enable this for privacy

### 5. Save and Test

Click **"Save"** in the top right

---

## 🧪 Testing Your Custom GPT

Try these commands in your Custom GPT:

### 1. Check System Health
```
Check the system health
```

### 2. Search Memory
```
Search for conversations about biomaterials
```

### 3. Save a Conversation
```
Save this conversation to memory with title "Testing DARWIN Integration"
```

### 4. List Recent Conversations
```
Show me recent conversations from memory
```

---

## 🔒 Security Notes

1. **Tailscale Security:** Only accessible within your Tailnet
2. **JWT Token:** Valid for 365 days, regenerate before expiration
3. **HTTPS:** All traffic encrypted via Tailscale + Nginx SSL

---

## 🔄 Regenerating the Token

If you need to regenerate the token (e.g., before expiration):

```bash
cd /opt/darwin/backend
venv/bin/python3 /opt/darwin/generate-custom-gpt-token.py
```

Update the token in your Custom GPT's Action settings.

---

## 🐛 Troubleshooting

### Custom GPT Returns 403 Error

1. Check token is copied correctly (no extra spaces)
2. Verify Authentication Type is "Bearer"
3. Test manually:
```bash
TOKEN="your-token-here"
curl -k -H "Authorization: Bearer $TOKEN" \
  https://demetriospcs-1.tail21cbc4.ts.net/health
```

### Tailscale Connection Issues

1. Ensure Tailscale is running:
```bash
tailscale status
```

2. Check Nginx is running:
```bash
sudo systemctl status nginx
```

3. Verify backend is running:
```bash
ps aux | grep uvicorn
```

### Backend Not Responding

Restart Darwin services:
```bash
/opt/darwin/stop-darwin-native.sh
/opt/darwin/start-darwin-native.sh
```

---

## 📚 Available Operations

| Operation | Description | Example |
|-----------|-------------|---------|
| `checkHealth` | System health check | "Check system status" |
| `searchMemory` | Semantic search | "Search for neural scaffolds" |
| `saveMemory` | Save conversation | "Save this to memory" |
| `listMemory` | List conversations | "Show recent conversations" |

---

## ✨ Next Steps

1. ✅ Configure your Custom GPT with the settings above
2. ✅ Test all operations
3. ✅ Start using semantic memory in your research!

---

**Generated:** 2025-10-02
**Token Expiration:** 2026-10-02
