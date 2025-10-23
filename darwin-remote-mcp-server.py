#!/usr/bin/env python3
"""
DARWIN Remote MCP Server for ChatGPT Connectors and Deep Research

This implements the OpenAI MCP specification for remote servers that work with:
- ChatGPT Connectors
- Deep Research (ChatGPT and API)
- Requires tools: search and fetch

Based on: https://platform.openai.com/docs/mcp
"""

import os
import sys
import json
import asyncio
import aiohttp
import logging
from typing import Any, Dict, List, Optional
from datetime import datetime
from fastapi import FastAPI, HTTPException
from fastapi.responses import StreamingResponse
import uvicorn

# MCP SDK
try:
    from mcp.server import Server
    from mcp.server.stdio import stdio_server
    from mcp.types import Tool, TextContent, CallToolRequest
except ImportError:
    print("ERROR: MCP SDK not installed. Install with: pip install mcp", file=sys.stderr)
    sys.exit(1)

# Configuration
DARWIN_API_URL = os.getenv("DARWIN_API_URL", "https://gpt.agourakis.med.br")
DARWIN_API_TOKEN = os.getenv("DARWIN_API_TOKEN", "darwin-gpt-2024-secure-key")
SERVER_HOST = os.getenv("MCP_SERVER_HOST", "0.0.0.0")
SERVER_PORT = int(os.getenv("MCP_SERVER_PORT", "8093"))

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
        """
        Search tool implementation
        Returns: List of search results with id, title, url
        """
        query = arguments.get("query", "")
        if not query:
            return [TextContent(type="text", text=json.dumps({"results": []}))]
        
        try:
            session = await self.get_session()
            
            # Search DARWIN semantic memory
            payload = {
                "query": query,
                "top_k": 10,  # Get up to 10 results for ChatGPT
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
        """
        Fetch tool implementation
        Returns: Document with id, title, text, url, metadata
        """
        doc_id = arguments.get("id", "")
        if not doc_id:
            return [TextContent(
                type="text",
                text=json.dumps({"error": "Missing document ID"})
            )]
        
        try:
            session = await self.get_session()
            
            # For DARWIN, we'll search for the specific document
            # In a real implementation, you'd have a direct fetch endpoint
            search_payload = {
                "query": doc_id,  # Search by ID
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
    
    async def run_sse_server(self):
        """Run SSE (Server-Sent Events) server for ChatGPT integration"""
        app = FastAPI()
        
        @app.get("/health")
        async def health_check():
            """Health check endpoint"""
            return {
                "status": "healthy",
                "service": "DARWIN Remote MCP Server",
                "version": "1.0.0",
                "timestamp": datetime.now().isoformat()
            }
        
        @app.get("/sse/")
        async def sse_endpoint():
            """SSE endpoint for MCP server - Simplified for ChatGPT compatibility"""
            async def event_stream():
                try:
                    # Simplified SSE implementation for ChatGPT MCP protocol
                    yield f"data: {json.dumps({'status': 'connected', 'service': 'DARWIN Remote MCP Server'})}\n\n"
                    
                    # Keep connection alive with heartbeat
                    import asyncio
                    while True:
                        await asyncio.sleep(30)
                        yield f"data: {json.dumps({'type': 'heartbeat', 'timestamp': datetime.now().isoformat()})}\n\n"
                        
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
                    "X-Accel-Buffering": "no"  # Disable nginx buffering
                }
            )
        
        # CORS middleware
        from fastapi.middleware.cors import CORSMiddleware
        app.add_middleware(
            CORSMiddleware,
            allow_origins=["*"],
            allow_credentials=True,
            allow_methods=["*"],
            allow_headers=["*"],
        )
        
        logger.info(f"Starting DARWIN Remote MCP Server on {SERVER_HOST}:{SERVER_PORT}")
        logger.info(f"SSE endpoint: http://{SERVER_HOST}:{SERVER_PORT}/sse/")
        logger.info(f"Health check: http://{SERVER_HOST}:{SERVER_PORT}/health")
        
        config = uvicorn.Config(
            app,
            host=SERVER_HOST,
            port=SERVER_PORT,
            log_level="info"
        )
        server_uvicorn = uvicorn.Server(config)
        await server_uvicorn.serve()
    
    async def close(self):
        """Cleanup resources"""
        if self.session:
            await self.session.close()

async def main():
    """Main entry point"""
    server = DarwinRemoteMCPServer()
    
    try:
        await server.run_sse_server()
    except KeyboardInterrupt:
        logger.info("Shutting down server...")
    except Exception as e:
        logger.error(f"Server error: {e}")
    finally:
        await server.close()

if __name__ == "__main__":
    print("🚀 Starting DARWIN Remote MCP Server for ChatGPT")
    print(f"📡 API URL: {DARWIN_API_URL}")
    print(f"🌐 Server: http://{SERVER_HOST}:{SERVER_PORT}")
    print("=" * 60)
    
    asyncio.run(main())
