# Darwin MCP Web Deployment Guide

## 🌐 Overview

This guide explains how to expose your Darwin MCP server over the web at `api.agourakis.med.br` and `darwin.agourakis.med.br` using Cloudflare Tunnels.

## 🎯 Architecture

```
Internet → Cloudflare → Your WAN IP → Local Services
├── api.agourakis.med.br → localhost:3333 (Darwin MCP Server)
└── darwin.agourakis.med.br → localhost:3001 (Darwin Frontend)
```

## 🚀 Quick Setup

### Step 1: Install Cloudflare Tunnel

```bash
# Download and install cloudflared
curl -L --output cloudflared.deb https://github.com/cloudflare/cloudflared/releases/latest/download/cloudflared-linux-amd64.deb
sudo dpkg -i cloudflared.deb

# Authenticate with Cloudflare
cloudflared tunnel login
```

### Step 2: Create Tunnel

```bash
# Create a new tunnel
cloudflared tunnel create darwin-mcp-tunnel

# Copy the credentials file to a secure location
sudo mkdir -p ~/.cloudflared
sudo cp ~/.cloudflared/*.json ~/.cloudflared/cert.json
```

### Step 3: Configure DNS

Add these DNS records in your Cloudflare dashboard:

```
Type: CNAME
Name: api
Content: darwin-mcp-tunnel.cfargotunnel.com

Type: CNAME
Name: darwin
Content: darwin-mcp-tunnel.cfargotunnel.com
```

### Step 4: Deploy Services

```bash
# Start the web-exposed Darwin stack
docker compose -f docker-compose.web-exposed.yml up -d

# Verify services are running
docker ps
curl http://localhost:3333/health
```

### Step 5: Start Tunnel

```bash
# Option 1: Using Docker (recommended)
docker compose -f docker-compose.web-exposed.yml up -d cloudflared

# Option 2: Using local cloudflared
cloudflared tunnel --config cloudflare-tunnel.yml run darwin-mcp-tunnel
```

## 🧪 Testing

### Test Local Access
```bash
# Test MCP server locally
curl http://localhost:3333/health
curl http://localhost:3333/tools

# Test specific Darwin function
curl -X POST http://localhost:3333/execute/darwin_health_check \
  -H "Content-Type: application/json" \
  -d '{}'
```

### Test Web Access
```bash
# Test via public domains
curl https://api.agourakis.med.br/health
curl https://api.agourakis.med.br/tools

# Test Darwin function over web
curl -X POST https://api.agourakis.med.br/execute/darwin_health_check \
  -H "Content-Type: application/json" \
  -d '{}'
```

## 🔧 Claude Desktop Web Configuration

Update your Claude Desktop config to use the web endpoint:

### For Web Access (Remote MCP)
```json
{
  "mcpServers": {
    "darwin-ai-web": {
      "command": "curl",
      "args": [
        "-X", "POST",
        "https://api.agourakis.med.br/execute/{{toolName}}",
        "-H", "Content-Type: application/json",
        "-d", "{{arguments}}"
      ]
    }
  }
}
```

### For Local Access (Keep existing)
```json
{
  "mcpServers": {
    "darwin-ai-local": {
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

## 🔒 Security Considerations

### HTTPS/TLS
- Cloudflare provides automatic HTTPS termination
- All traffic between Cloudflare and clients is encrypted
- Local tunnel connection is also encrypted

### Access Control
```bash
# Optional: Add IP restrictions in Cloudflare
# Go to: Security → WAF → Custom Rules
# Create rule to allow only specific IPs
```

### API Rate Limiting
```bash
# Configure rate limiting in Cloudflare dashboard
# Go to: Security → Rate Limiting
# Set limits for /execute/* endpoints
```

## 📊 Monitoring

### Health Checks
```bash
# Monitor service health
watch -n 5 'curl -s https://api.agourakis.med.br/health | jq'

# Check tunnel status
cloudflared tunnel info darwin-mcp-tunnel
```

### Logs
```bash
# View MCP server logs
docker logs -f darwin-mcp-web

# View tunnel logs
docker logs -f darwin-cloudflared

# View Cloudflare dashboard for analytics
```

## 🛠️ Troubleshooting

### Common Issues

**1. Tunnel Connection Failed**
```bash
# Check tunnel status
cloudflared tunnel info darwin-mcp-tunnel

# Restart tunnel
docker restart darwin-cloudflared
```

**2. DNS Not Resolving**
```bash
# Check DNS propagation
nslookup api.agourakis.med.br
nslookup darwin.agourakis.med.br

# Clear DNS cache
sudo systemctl flush-dns
```

**3. Service Not Responding**
```bash
# Check local services
curl http://localhost:3333/health
docker ps

# Check port binding
netstat -tlnp | grep 3333
```

**4. CORS Issues**
The MCP web server includes CORS headers for `*` origin. If you need more restrictive CORS:

```typescript
// Edit src/web-server.ts
this.app.use(cors({
  origin: ['https://claude.ai', 'https://api.agourakis.med.br'],
  methods: ['GET', 'POST', 'OPTIONS'],
  allowedHeaders: ['Content-Type', 'Authorization'],
}));
```

## 🔄 Updates and Maintenance

### Updating MCP Server
```bash
# 1. Make changes to src/web-server.ts
# 2. Rebuild
npm run build

# 3. Restart container
docker compose -f docker-compose.web-exposed.yml restart darwin-mcp-web
```

### Tunnel Maintenance
```bash
# Update tunnel configuration
cloudflared tunnel ingress validate

# Apply new configuration
docker restart darwin-cloudflared
```

## 🎯 Usage Examples

### Via Web API
```bash
# Health check
curl https://api.agourakis.med.br/health

# List available tools
curl https://api.agourakis.med.br/tools

# Execute Darwin AI query
curl -X POST https://api.agourakis.med.br/execute/darwin_query_ai \
  -H "Content-Type: application/json" \
  -d '{"prompt": "Explain biomaterials scaffold design", "model": "llama3.2:3b"}'

# Execute biomaterials research
curl -X POST https://api.agourakis.med.br/execute/darwin_research_biomaterials \
  -H "Content-Type: application/json" \
  -d '{"query": "PLA scaffolds for tissue engineering"}'
```

### From External Applications
```python
import requests

# Python example
def query_darwin(prompt, model="llama3.2:3b"):
    response = requests.post(
        "https://api.agourakis.med.br/execute/darwin_query_ai",
        json={"prompt": prompt, "model": model}
    )
    return response.json()

result = query_darwin("What are the mechanical properties of PEEK?")
print(result)
```

## 🌟 Benefits

✅ **Global Access**: Use Darwin AI from anywhere with internet
✅ **HTTPS Security**: Automatic SSL/TLS via Cloudflare
✅ **High Availability**: Cloudflare's global network
✅ **Simple Setup**: No complex firewall/port forwarding
✅ **Cost Effective**: Free Cloudflare tunnel service
✅ **Monitoring**: Built-in analytics and logging

Your Darwin AI platform is now accessible worldwide! 🎉