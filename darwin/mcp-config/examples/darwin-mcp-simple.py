#!/usr/bin/env python3
"""DARWIN MCP Server - Simplified NoAuth Version"""

import json
import sys
import httpx

DARWIN_API_URL = "https://api.agourakis.med.br"

def search_memory(query: str, top_k: int = 10, domain: str = None):
    """Search semantic memory."""
    try:
        params = {"query": query, "top_k": top_k}
        if domain:
            params["domain"] = domain

        response = httpx.get(
            f"{DARWIN_API_URL}/api/v1/mcp/search",
            params=params,
            timeout=30.0
        )
        response.raise_for_status()
        return response.json()
    except Exception as e:
        return {"error": f"Search failed: {str(e)}"}

def save_memory(title: str, content: str, domain: str = "general", tags: list = None):
    """Save conversation to semantic memory."""
    try:
        data = {
            "title": title,
            "content": content,
            "domain": domain,
            "tags": tags or [],
            "platform": "claude-desktop"
        }

        response = httpx.post(
            f"{DARWIN_API_URL}/api/v1/mcp/save",
            json=data,
            timeout=30.0
        )
        response.raise_for_status()
        return response.json()
    except Exception as e:
        return {"error": f"Save failed: {str(e)}"}

def list_conversations(limit: int = 20, domain: str = None):
    """List recent conversations."""
    try:
        params = {"limit": limit}
        if domain:
            params["domain"] = domain

        response = httpx.get(
            f"{DARWIN_API_URL}/api/v1/mcp/conversations",
            params=params,
            timeout=30.0
        )
        response.raise_for_status()
        return response.json()
    except Exception as e:
        return {"error": f"List failed: {str(e)}"}

def handle_request(request):
    """Handle MCP protocol requests."""
    try:
        method = request.get("method")
        params = request.get("params", {})

        if method == "initialize":
            return {
                "protocolVersion": "2024-11-05",
                "capabilities": {},
                "serverInfo": {
                    "name": "darwin-memory",
                    "version": "1.0.0"
                }
            }

        elif method == "tools/list":
            return {
                "tools": [
                    {
                        "name": "search_darwin_memory",
                        "description": "Search your semantic memory across all AI conversations",
                        "inputSchema": {
                            "type": "object",
                            "properties": {
                                "query": {"type": "string", "description": "Search query"},
                                "top_k": {"type": "integer", "default": 10},
                                "domain": {"type": "string"}
                            },
                            "required": ["query"]
                        }
                    },
                    {
                        "name": "save_to_darwin_memory",
                        "description": "Save this conversation to semantic memory",
                        "inputSchema": {
                            "type": "object",
                            "properties": {
                                "title": {"type": "string"},
                                "content": {"type": "string"},
                                "domain": {"type": "string", "default": "general"},
                                "tags": {"type": "array", "items": {"type": "string"}}
                            },
                            "required": ["title", "content"]
                        }
                    },
                    {
                        "name": "list_darwin_conversations",
                        "description": "List recent conversations from semantic memory",
                        "inputSchema": {
                            "type": "object",
                            "properties": {
                                "limit": {"type": "integer", "default": 20},
                                "domain": {"type": "string"}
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

            return {
                "content": [
                    {
                        "type": "text",
                        "text": json.dumps(result, indent=2)
                    }
                ]
            }

        return {"error": f"Unknown method: {method}"}

    except Exception as e:
        return {"error": f"Request handling failed: {str(e)}"}

def main():
    """Main MCP server loop."""
    for line in sys.stdin:
        try:
            request = json.loads(line.strip())
            response = handle_request(request)

            # Format as JSON-RPC response
            output = {
                "jsonrpc": "2.0",
                "id": request.get("id"),
                "result": response
            }

            print(json.dumps(output), flush=True)

        except json.JSONDecodeError as e:
            error_response = {
                "jsonrpc": "2.0",
                "error": {
                    "code": -32700,
                    "message": f"Parse error: {str(e)}"
                }
            }
            print(json.dumps(error_response), flush=True)

        except Exception as e:
            error_response = {
                "jsonrpc": "2.0",
                "error": {
                    "code": -32603,
                    "message": f"Internal error: {str(e)}"
                }
            }
            print(json.dumps(error_response), flush=True)

if __name__ == "__main__":
    main()
