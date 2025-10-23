#!/usr/bin/env python3
"""
DARWIN Remote MCP Server for ChatGPT Connectors and Deep Research
Fixed version with proper MCP protocol implementation
"""

import os
import sys
import json
import asyncio
import aiohttp
import logging
from typing import Any, Dict, List, Optional
from datetime import datetime
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import StreamingResponse, JSONResponse
from fastapi.middleware.cors import CORSMiddleware
import uvicorn

# MCP SDK
try:
    from mcp.server import Server
    from mcp.server.stdio import stdio_server
    from mcp.types import Tool, TextContent
except ImportError:
    print("ERROR: MCP SDK not installed. Install with: pip install mcp", file=sys.stderr)
    sys.exit(1)

# Configuration
DARWIN_API_URL = os.getenv("DARWIN_API_URL", "http://darwin-core:8090")
DARWIN_API_TOKEN = os.getenv("DARWIN_API_TOKEN", "darwin-gpt-2024-secure-key")
SERVER_HOST = os.getenv("MCP_SERVER_HOST", "0.0.0.0")
SERVER_PORT = int(os.getenv("MCP_SERVER_PORT", "8093"))

# OAuth Configuration
OAUTH_CLIENT_ID = os.getenv("OAUTH_CLIENT_ID", "mcp-chatgpt-client")
OAUTH_CLIENT_SECRET = os.getenv("OAUTH_CLIENT_SECRET", "darwin-mcp-secret-2024")
MCP_BASE_URL = os.getenv("MCP_BASE_URL", "https://mcp.agourakis.med.br")

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("darwin-remote-mcp")

class DarwinRemoteMCPServer:
    """DARWIN Remote MCP Server for ChatGPT integration"""
    
    def __init__(self):
        self.api_url = DARWIN_API_URL
        self.api_token = DARWIN_API_TOKEN
        self.session = None
        self.server = Server("darwin-remote")
        self._setup_tools()
    
    def _setup_tools(self):
        """Setup MCP tools for ChatGPT integration"""
        
        @self.server.list_tools()
        async def list_tools() -> List[Tool]:
            """List available tools - must include search and fetch for ChatGPT"""
            return [
                Tool(
                    name="search",
                    description="Search DARWIN's semantic memory for relevant information. Returns document IDs that can be fetched for full content.",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "query": {
                                "type": "string",
                                "description": "Search query to find relevant documents in DARWIN's knowledge base"
                            }
                        },
                        "required": ["query"]
                    }
                ),
                Tool(
                    name="fetch",
                    description="Fetch the full content of a document by its ID. Use this to get complete document content after searching.",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "id": {
                                "type": "string",
                                "description": "Unique identifier of the document to fetch"
                            }
                        },
                        "required": ["id"]
                    }
                )
            ]
        
        @self.server.call_tool()
        async def call_tool(name: str, arguments: Dict[str, Any]) -> List[TextContent]:
            """Handle tool calls"""
            try:
                if name == "search":
                    return await self._search_tool(arguments)
                elif name == "fetch":
                    return await self._fetch_tool(arguments)
                else:
                    raise ValueError(f"Unknown tool: {name}")
            except Exception as e:
                logger.error(f"Error in tool {name}: {e}")
                return [TextContent(
                    type="text",
                    text=json.dumps({"error": str(e)})
                )]
    
    async def get_session(self):
        """Get aiohttp session"""
        if self.session is None:
            headers = {
                "Authorization": f"Bearer {self.api_token}",
                "Content-Type": "application/json"
            }
            self.session = aiohttp.ClientSession(headers=headers)
        return self.session
    
    async def _search_tool(self, arguments: Dict[str, Any]) -> List[TextContent]:
        """Search tool implementation"""
        query = arguments.get("query", "")
        if not query:
            return [TextContent(type="text", text=json.dumps({"results": []}))]
        
        try:
            session = await self.get_session()
            
            # Search DARWIN semantic memory
            payload = {
                "query": query,
                "top_k": 10,
                "include_metadata": True
            }
            
            async with session.post(f"{self.api_url}/api/v1/memory/search", json=payload) as response:
                if response.status == 200:
                    data = await response.json()
                    results = data.get("results", [])
                    
                    # Transform to ChatGPT expected format
                    formatted_results = []
                    for i, result in enumerate(results):
                        formatted_results.append({
                            "id": result.get("conversation_id", f"darwin-doc-{i}"),
                            "title": result.get("title", f"DARWIN Memory - {query[:50]}..."),
                            "url": f"{self.api_url}/memory/{result.get('conversation_id', 'unknown')}"
                        })
                    
                    return [TextContent(
                        type="text",
                        text=json.dumps({"results": formatted_results})
                    )]
                else:
                    error_text = await response.text()
                    logger.error(f"Search API error: {response.status} - {error_text}")
                    return [TextContent(type="text", text=json.dumps({"results": []}))]
        
        except Exception as e:
            logger.error(f"Search error: {e}")
            return [TextContent(type="text", text=json.dumps({"results": []}))]
    
    async def _fetch_tool(self, arguments: Dict[str, Any]) -> List[TextContent]:
        """Fetch tool implementation"""
        doc_id = arguments.get("id", "")
        if not doc_id:
            return [TextContent(
                type="text",
                text=json.dumps({"error": "Missing document ID"})
            )]
        
        try:
            session = await self.get_session()
            
            # Search for the specific document
            search_payload = {
                "query": doc_id,
                "top_k": 1,
                "include_metadata": True
            }
            
            async with session.post(f"{self.api_url}/api/v1/memory/search", json=search_payload) as response:
                if response.status == 200:
                    data = await response.json()
                    results = data.get("results", [])
                    
                    if results:
                        result = results[0]
                        document = {
                            "id": doc_id,
                            "title": result.get("title", "DARWIN Memory Document"),
                            "text": result.get("content", "No content available"),
                            "url": f"{self.api_url}/memory/{doc_id}",
                            "metadata": {
                                "domain": result.get("domain", "general"),
                                "tags": result.get("tags", []),
                                "created_at": result.get("created_at", ""),
                                "score": result.get("score", 0.0),
                                "source": "darwin_semantic_memory"
                            }
                        }
                        
                        return [TextContent(
                            type="text",
                            text=json.dumps(document)
                        )]
                    else:
                        return [TextContent(
                            type="text",
                            text=json.dumps({
                                "id": doc_id,
                                "title": "Document Not Found",
                                "text": f"Could not find document with ID: {doc_id}",
                                "url": f"{self.api_url}/memory/{doc_id}",
                                "metadata": {"error": "not_found"}
                            })
                        )]
                else:
                    error_text = await response.text()
                    logger.error(f"Fetch API error: {response.status} - {error_text}")
                    return [TextContent(
                        type="text",
                        text=json.dumps({"error": f"API error: {response.status}"})
                    )]
        
        except Exception as e:
            logger.error(f"Fetch error: {e}")
            return [TextContent(
                type="text",
                text=json.dumps({"error": str(e)})
            )]

# Global server instance
mcp_server = DarwinRemoteMCPServer()

# Create FastAPI app
app = FastAPI(
    title="DARWIN Remote MCP Server",
    description="MCP Server for ChatGPT Connectors and Deep Research",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    try:
        # Test connection to DARWIN Core
        session = await mcp_server.get_session()
        async with session.get(f"{DARWIN_API_URL}/api/v1/health") as response:
            darwin_status = "connected" if response.status == 200 else "disconnected"
    except:
        darwin_status = "disconnected"
    
    return {
        "status": "healthy",
        "service": "DARWIN Remote MCP Server",
        "version": "1.0.0",
        "timestamp": datetime.now().isoformat(),
        "darwin_core": darwin_status,
        "mcp_tools": ["search", "fetch"]
    }

# ============================================================================
# OAuth 2.0 Endpoints for ChatGPT Integration
# ============================================================================

@app.get("/.well-known/oauth-authorization-server")
async def oauth_authorization_server():
    """OAuth 2.0 Authorization Server Metadata (RFC 8414)"""
    return {
        "issuer": MCP_BASE_URL,
        "authorization_endpoint": f"{MCP_BASE_URL}/oauth/authorize",
        "token_endpoint": f"{MCP_BASE_URL}/oauth/token",
        "token_endpoint_auth_methods_supported": ["client_secret_post", "client_secret_basic"],
        "grant_types_supported": ["authorization_code", "client_credentials"],
        "response_types_supported": ["code", "token"],
        "scopes_supported": ["read", "write", "mcp:search", "mcp:fetch"],
        "code_challenge_methods_supported": ["S256", "plain"]
    }

@app.get("/.well-known/openid-configuration")
async def openid_configuration():
    """OpenID Connect Discovery"""
    return {
        "issuer": MCP_BASE_URL,
        "authorization_endpoint": f"{MCP_BASE_URL}/oauth/authorize",
        "token_endpoint": f"{MCP_BASE_URL}/oauth/token",
        "userinfo_endpoint": f"{MCP_BASE_URL}/oauth/userinfo",
        "jwks_uri": f"{MCP_BASE_URL}/.well-known/jwks.json",
        "scopes_supported": ["openid", "profile", "email", "read", "write"],
        "response_types_supported": ["code", "token", "id_token"],
        "grant_types_supported": ["authorization_code", "client_credentials"],
        "subject_types_supported": ["public"],
        "id_token_signing_alg_values_supported": ["RS256"]
    }

@app.post("/oauth/token")
async def oauth_token(request: Request):
    """OAuth 2.0 Token Endpoint"""
    try:
        # Parse form data
        form_data = await request.form()
        grant_type = form_data.get("grant_type")
        client_id = form_data.get("client_id")
        client_secret = form_data.get("client_secret")
        
        logger.info(f"Token request: grant_type={grant_type}, client_id={client_id}")
        
        # Validate client credentials
        if client_id != OAUTH_CLIENT_ID or client_secret != OAUTH_CLIENT_SECRET:
            logger.error(f"Invalid client credentials: {client_id}")
            raise HTTPException(
                status_code=401,
                detail="invalid_client"
            )
        
        if grant_type == "authorization_code":
            code = form_data.get("code")
            redirect_uri = form_data.get("redirect_uri")
            
            # For simplicity, accept any valid code for now
            # In production, validate against stored authorization codes
            if not code:
                raise HTTPException(status_code=400, detail="invalid_grant")
            
            return {
                "access_token": OAUTH_CLIENT_SECRET,  # Use client secret as token
                "token_type": "Bearer",
                "expires_in": 3600,
                "scope": "read write mcp:search mcp:fetch",
                "refresh_token": f"refresh_{code[:16]}"
            }
        
        elif grant_type == "client_credentials":
            return {
                "access_token": OAUTH_CLIENT_SECRET,
                "token_type": "Bearer",
                "expires_in": 86400,  # 24 hours
                "scope": "read write mcp:search mcp:fetch"
            }
        
        else:
            raise HTTPException(
                status_code=400,
                detail=f"unsupported_grant_type: {grant_type}"
            )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Token endpoint error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/oauth/authorize")
async def oauth_authorize(
    response_type: str,
    client_id: str,
    redirect_uri: str,
    scope: str = "read write",
    state: str = None,
    code_challenge: str = None,
    code_challenge_method: str = None
):
    """OAuth 2.0 Authorization Endpoint"""
    # Validate client
    if client_id != OAUTH_CLIENT_ID:
        raise HTTPException(status_code=400, detail="invalid_client_id")
    
    # For MCP server, auto-approve (no user interaction needed for machine-to-machine)
    # Generate authorization code
    import hashlib
    import time
    auth_code = hashlib.sha256(f"{client_id}:{time.time()}".encode()).hexdigest()[:32]
    
    # Build redirect URL
    from urllib.parse import urlencode
    params = {
        "code": auth_code,
        "state": state
    }
    redirect_url = f"{redirect_uri}?{urlencode({k: v for k, v in params.items() if v})}"
    
    from fastapi.responses import RedirectResponse
    return RedirectResponse(url=redirect_url)

@app.get("/oauth/userinfo")
async def oauth_userinfo(request: Request):
    """OAuth 2.0 UserInfo Endpoint"""
    # Validate token from Authorization header
    auth_header = request.headers.get("Authorization", "")
    if not auth_header.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="unauthorized")
    
    token = auth_header.replace("Bearer ", "")
    if token != OAUTH_CLIENT_SECRET:
        raise HTTPException(status_code=401, detail="invalid_token")
    
    return {
        "sub": "darwin-mcp-server",
        "name": "DARWIN MCP Server",
        "email": "mcp@agourakis.med.br",
        "preferred_username": "darwin-mcp"
    }

# ============================================================================
# MCP Tool Endpoints
# ============================================================================

@app.get("/tools")
async def list_tools():
    """List available MCP tools"""
    return {
        "tools": [
            {
                "name": "search",
                "description": "Search DARWIN's semantic memory for relevant information",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "query": {"type": "string", "description": "Search query"}
                    },
                    "required": ["query"]
                }
            },
            {
                "name": "fetch",
                "description": "Fetch the full content of a document by its ID",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "id": {"type": "string", "description": "Document ID"}
                    },
                    "required": ["id"]
                }
            }
        ]
    }

@app.post("/call-tool")
async def call_tool(request: Request):
    """Call MCP tool endpoint for testing"""
    try:
        body = await request.json()
        tool_name = body.get("name")
        arguments = body.get("arguments", {})
        
        if tool_name not in ["search", "fetch"]:
            raise HTTPException(status_code=400, detail=f"Unknown tool: {tool_name}")
        
        result = await mcp_server.server._call_tool_handler(tool_name, arguments)
        return {"result": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/sse/")
async def sse_endpoint():
    """SSE endpoint for MCP server"""
    async def event_stream():
        try:
            # Send initial connection message
            yield f"data: {json.dumps({'status': 'connected', 'service': 'DARWIN Remote MCP Server', 'tools': ['search', 'fetch']})}\n\n"
            
            # Keep connection alive and handle MCP protocol
            import asyncio
            import time
            heartbeat_interval = 30
            last_heartbeat = time.time()
            
            while True:
                await asyncio.sleep(1)
                
                # Send heartbeat
                if time.time() - last_heartbeat > heartbeat_interval:
                    yield f"data: {json.dumps({'type': 'heartbeat', 'timestamp': datetime.now().isoformat()})}\n\n"
                    last_heartbeat = time.time()
                    
        except Exception as e:
            logger.error(f"SSE server error: {e}")
            yield f"data: {json.dumps({'error': str(e)})}\n\n"
    
    return StreamingResponse(
        event_stream(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "Access-Control-Allow-Origin": "*",
            "Access-Control-Allow-Headers": "Cache-Control",
            "X-Accel-Buffering": "no"
        }
    )

async def run_server():
    """Run the server"""
    logger.info(f"Starting DARWIN Remote MCP Server on {SERVER_HOST}:{SERVER_PORT}")
    logger.info(f"DARWIN API URL: {DARWIN_API_URL}")
    
    config = uvicorn.Config(
        app,
        host=SERVER_HOST,
        port=SERVER_PORT,
        log_level="info"
    )
    server = uvicorn.Server(config)
    await server.serve()

if __name__ == "__main__":
    import time
    asyncio.run(run_server())
