# DARWIN MCP for Claude Desktop - Auto Setup Script
# Run this in PowerShell as Administrator

Write-Host "🚀 DARWIN MCP - Claude Desktop Setup" -ForegroundColor Cyan
Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" -ForegroundColor Cyan
Write-Host ""

# Get current username
$username = $env:USERNAME
$appDataPath = "$env:APPDATA\Claude"
$configPath = "$appDataPath\claude_desktop_config.json"
$mcpServerPath = "$env:USERPROFILE\darwin-mcp-server.py"

Write-Host "📂 Configuração:" -ForegroundColor Yellow
Write-Host "  Usuário: $username"
Write-Host "  Config: $configPath"
Write-Host "  MCP Server: $mcpServerPath"
Write-Host ""

# Step 1: Check Python
Write-Host "1️⃣ Verificando Python..." -ForegroundColor Green
$pythonCmd = $null
foreach ($cmd in @("python", "python3", "py")) {
    try {
        $version = & $cmd --version 2>&1
        if ($version -match "Python") {
            $pythonCmd = $cmd
            Write-Host "  ✅ Python encontrado: $version" -ForegroundColor Green
            break
        }
    } catch {}
}

if (-not $pythonCmd) {
    Write-Host "  ❌ Python não encontrado!" -ForegroundColor Red
    Write-Host "  📥 Baixe em: https://www.python.org/downloads/" -ForegroundColor Yellow
    Write-Host "  ⚠️  Marque 'Add Python to PATH' durante instalação" -ForegroundColor Yellow
    exit 1
}

# Step 2: Install httpx
Write-Host ""
Write-Host "2️⃣ Instalando httpx..." -ForegroundColor Green
try {
    & pip install httpx | Out-Null
    Write-Host "  ✅ httpx instalado" -ForegroundColor Green
} catch {
    Write-Host "  ⚠️  Erro ao instalar httpx: $_" -ForegroundColor Yellow
}

# Step 3: Copy MCP Server
Write-Host ""
Write-Host "3️⃣ Copiando MCP Server..." -ForegroundColor Green

# Try to find the file in WSL
$wslPath = "\\wsl$\Ubuntu\home\agourakis82\workspace\kec-biomaterials-scaffolds\darwin\mcp-config\darwin-mcp-server.py"
$mcpServerContent = @'
#!/usr/bin/env python3
"""DARWIN MCP Server for Claude Desktop - Semantic Memory Access"""

import json
import sys
import os

try:
    import httpx
except ImportError:
    print(json.dumps({"error": "httpx not installed. Run: pip install httpx"}), flush=True)
    sys.exit(1)

DARWIN_API_URL = os.getenv("DARWIN_API_URL", "https://api.agourakis.med.br")
DARWIN_API_TOKEN = os.getenv("DARWIN_API_TOKEN", "")

def search_memory(query: str, top_k: int = 10, domain: str = None):
    """Search semantic memory."""
    url = f"{DARWIN_API_URL}/api/v1/mcp/search"
    params = {"query": query, "top_k": top_k}
    if domain:
        params["domain"] = domain

    headers = {"Authorization": f"Bearer {DARWIN_API_TOKEN}"}

    try:
        response = httpx.get(url, params=params, headers=headers, timeout=30.0)
        response.raise_for_status()
        return response.json()
    except Exception as e:
        return {"error": str(e)}

def save_memory(title: str, content: str, domain: str = "general", tags: list = None, platform: str = "claude-desktop"):
    """Save conversation to semantic memory."""
    url = f"{DARWIN_API_URL}/api/v1/mcp/save"
    headers = {
        "Authorization": f"Bearer {DARWIN_API_TOKEN}",
        "Content-Type": "application/json"
    }

    data = {
        "title": title,
        "content": content,
        "domain": domain,
        "tags": tags or [],
        "platform": platform
    }

    try:
        response = httpx.post(url, json=data, headers=headers, timeout=30.0)
        response.raise_for_status()
        return response.json()
    except Exception as e:
        return {"error": str(e)}

def list_conversations(limit: int = 20, domain: str = None):
    """List recent conversations."""
    url = f"{DARWIN_API_URL}/api/v1/mcp/conversations"
    params = {"limit": limit}
    if domain:
        params["domain"] = domain

    headers = {"Authorization": f"Bearer {DARWIN_API_TOKEN}"}

    try:
        response = httpx.get(url, params=params, headers=headers, timeout=30.0)
        response.raise_for_status()
        return response.json()
    except Exception as e:
        return {"error": str(e)}

# MCP Protocol Implementation
def handle_mcp_request(request):
    """Handle MCP protocol requests."""
    method = request.get("method")
    params = request.get("params", {})

    if method == "tools/list":
        return {
            "tools": [
                {
                    "name": "search_darwin_memory",
                    "description": "Search your semantic memory across all AI conversations (Claude, ChatGPT, Gemini, etc.)",
                    "inputSchema": {
                        "type": "object",
                        "properties": {
                            "query": {"type": "string", "description": "Search query"},
                            "top_k": {"type": "integer", "default": 10, "description": "Number of results"},
                            "domain": {"type": "string", "description": "Filter by domain (biomaterials, neuroscience, etc.)"}
                        },
                        "required": ["query"]
                    }
                },
                {
                    "name": "save_to_darwin_memory",
                    "description": "Save this conversation to your semantic memory for future retrieval",
                    "inputSchema": {
                        "type": "object",
                        "properties": {
                            "title": {"type": "string", "description": "Conversation title"},
                            "content": {"type": "string", "description": "Conversation content/summary"},
                            "domain": {"type": "string", "default": "general", "description": "Scientific domain"},
                            "tags": {"type": "array", "items": {"type": "string"}, "description": "Tags for categorization"}
                        },
                        "required": ["title", "content"]
                    }
                },
                {
                    "name": "list_darwin_conversations",
                    "description": "List recent conversations from your semantic memory",
                    "inputSchema": {
                        "type": "object",
                        "properties": {
                            "limit": {"type": "integer", "default": 20, "description": "Number of conversations"},
                            "domain": {"type": "string", "description": "Filter by domain"}
                        }
                    }
                }
            ]
        }

    elif method == "tools/call":
        tool_name = params.get("name")
        tool_args = params.get("arguments", {})

        if tool_name == "search_darwin_memory":
            result = search_memory(**tool_args)
        elif tool_name == "save_to_darwin_memory":
            result = save_memory(**tool_args)
        elif tool_name == "list_darwin_conversations":
            result = list_conversations(**tool_args)
        else:
            result = {"error": f"Unknown tool: {tool_name}"}

        return {"content": [{"type": "text", "text": json.dumps(result, indent=2)}]}

    return {"error": "Unknown method"}

def main():
    """Main MCP server loop."""
    for line in sys.stdin:
        try:
            request = json.loads(line)
            response = handle_mcp_request(request)
            print(json.dumps(response), flush=True)
        except Exception as e:
            error_response = {"error": str(e)}
            print(json.dumps(error_response), flush=True)

if __name__ == "__main__":
    main()
'@

if (Test-Path $wslPath) {
    Write-Host "  📋 Copiando do WSL..." -ForegroundColor Cyan
    Copy-Item -Path $wslPath -Destination $mcpServerPath -Force
} else {
    Write-Host "  📝 Criando arquivo direto..." -ForegroundColor Cyan
    $mcpServerContent | Out-File -FilePath $mcpServerPath -Encoding UTF8
}

Write-Host "  ✅ MCP Server criado: $mcpServerPath" -ForegroundColor Green

# Step 4: Create Claude Desktop config
Write-Host ""
Write-Host "4️⃣ Configurando Claude Desktop..." -ForegroundColor Green

# Create directory if doesn't exist
if (-not (Test-Path $appDataPath)) {
    New-Item -ItemType Directory -Path $appDataPath -Force | Out-Null
    Write-Host "  📁 Diretório criado: $appDataPath" -ForegroundColor Cyan
}

# Prepare config
$config = @{
    mcpServers = @{
        "darwin-memory" = @{
            command = $pythonCmd
            args = @($mcpServerPath)
            env = @{
                DARWIN_API_URL = "https://api.agourakis.med.br"
                DARWIN_API_TOKEN = "darwin_1OVPfWvs-ZYn9x1L5HIyaRKcA7-v9uPhwnnr6Sj2VU4"
            }
        }
    }
}

# Check if config exists
if (Test-Path $configPath) {
    Write-Host "  ⚠️  Config já existe" -ForegroundColor Yellow
    Write-Host "  📋 Fazendo backup..." -ForegroundColor Cyan
    Copy-Item -Path $configPath -Destination "$configPath.backup" -Force
    Write-Host "  ✅ Backup: $configPath.backup" -ForegroundColor Green

    # Merge with existing config
    try {
        $existingConfig = Get-Content $configPath -Raw | ConvertFrom-Json
        if (-not $existingConfig.mcpServers) {
            $existingConfig | Add-Member -MemberType NoteProperty -Name mcpServers -Value @{} -Force
        }
        $existingConfig.mcpServers | Add-Member -MemberType NoteProperty -Name "darwin-memory" -Value $config.mcpServers."darwin-memory" -Force
        $existingConfig | ConvertTo-Json -Depth 10 | Out-File -FilePath $configPath -Encoding UTF8
        Write-Host "  ✅ Config atualizado (merged)" -ForegroundColor Green
    } catch {
        Write-Host "  ⚠️  Erro ao fazer merge, usando config novo" -ForegroundColor Yellow
        $config | ConvertTo-Json -Depth 10 | Out-File -FilePath $configPath -Encoding UTF8
    }
} else {
    $config | ConvertTo-Json -Depth 10 | Out-File -FilePath $configPath -Encoding UTF8
    Write-Host "  ✅ Config criado: $configPath" -ForegroundColor Green
}

# Step 5: Test
Write-Host ""
Write-Host "5️⃣ Testando conexão..." -ForegroundColor Green
try {
    $response = Invoke-WebRequest -Uri "https://api.agourakis.med.br/health" -UseBasicParsing
    if ($response.StatusCode -eq 200) {
        Write-Host "  ✅ DARWIN backend acessível!" -ForegroundColor Green
    }
} catch {
    Write-Host "  ⚠️  Não conseguiu conectar ao DARWIN: $_" -ForegroundColor Yellow
    Write-Host "  💡 Verifique se o backend está rodando" -ForegroundColor Cyan
}

# Done
Write-Host ""
Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" -ForegroundColor Cyan
Write-Host "🎉 Setup Completo!" -ForegroundColor Green
Write-Host ""
Write-Host "📋 Próximos passos:" -ForegroundColor Yellow
Write-Host "  1. Reinicie o Claude Desktop completamente" -ForegroundColor White
Write-Host "  2. Abra uma nova conversa" -ForegroundColor White
Write-Host "  3. Teste: 'List my DARWIN conversations'" -ForegroundColor White
Write-Host ""
Write-Host "🔧 Ferramentas disponíveis:" -ForegroundColor Yellow
Write-Host "  • search_darwin_memory" -ForegroundColor Cyan
Write-Host "  • save_to_darwin_memory" -ForegroundColor Cyan
Write-Host "  • list_darwin_conversations" -ForegroundColor Cyan
Write-Host ""
Write-Host "📖 Documentação:" -ForegroundColor Yellow
Write-Host "  darwin/docs/CLAUDE_DESKTOP_QUICK_SETUP.md" -ForegroundColor White
Write-Host ""
Write-Host "Pressione qualquer tecla para sair..." -ForegroundColor Gray
$null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")
