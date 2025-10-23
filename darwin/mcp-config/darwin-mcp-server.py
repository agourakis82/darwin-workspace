#!/usr/bin/env python3
from __future__ import annotations
"""
DARWIN MCP Server - Model Context Protocol Server for Claude Desktop
Exposes DARWIN's capabilities as tools that Claude can use
"""

import json
import sys
import os
import asyncio
import httpx
from typing import Any, Dict, List

# Get config from environment variables (set by Claude Desktop config)
DARWIN_API_URL = os.getenv("DARWIN_API_URL", "http://localhost:8091")
DARWIN_API_TOKEN = os.getenv("DARWIN_API_TOKEN", "darwin_MCP_2025_PERMANENT_TOKEN_FOR_CLAUDE")


class DarwinMCPServer:
    """MCP Server for DARWIN integration with Claude Desktop."""

    def __init__(self):
        self.tools = [
            {
                "name": "darwin_search_papers",
                "description": "Search scientific papers using DARWIN Discovery Engine",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "query": {
                            "type": "string",
                            "description": "Search query for scientific papers"
                        },
                        "domain": {
                            "type": "string",
                            "description": "Scientific domain (biomaterials, neuroscience, etc.)",
                            "default": "biomaterials"
                        }
                    },
                    "required": ["query"]
                }
            },
            {
                "name": "darwin_analyze_scaffold",
                "description": "Analyze biomaterial scaffold properties using KEC metrics",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "scaffold_data": {
                            "type": "object",
                            "description": "Scaffold graph structure with nodes and edges"
                        },
                        "metric_type": {
                            "type": "string",
                            "description": "Type of metric (H_spectral, k_forman, sigma, swp)",
                            "enum": ["H_spectral", "k_forman", "sigma", "swp", "all"]
                        }
                    },
                    "required": ["scaffold_data", "metric_type"]
                }
            },
            {
                "name": "darwin_knowledge_graph_query",
                "description": "Query DARWIN Knowledge Graph for concept relationships",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "concept": {
                            "type": "string",
                            "description": "Concept to search for (e.g., 'scaffold', 'porosity')"
                        },
                        "depth": {
                            "type": "integer",
                            "description": "Search depth for relationships",
                            "default": 2
                        }
                    },
                    "required": ["concept"]
                }
            },
            {
                "name": "darwin_multi_ai_chat",
                "description": "Ask question to DARWIN Multi-AI Hub (GPT-4, Claude, Gemini, Ollama)",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "message": {
                            "type": "string",
                            "description": "Question or prompt to send to AI"
                        },
                        "provider": {
                            "type": "string",
                            "description": "AI provider (openai, anthropic, google, ollama)",
                            "enum": ["openai", "anthropic", "google", "ollama", "auto"]
                        },
                        "domain": {
                            "type": "string",
                            "description": "Scientific domain for context"
                        }
                    },
                    "required": ["message"]
                }
            },
            {
                "name": "darwin_tree_search",
                "description": "Perform tree search optimization for biomaterials",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "query": {
                            "type": "string",
                            "description": "Search objective (e.g., 'optimize porosity')"
                        },
                        "domain": {
                            "type": "string",
                            "description": "Domain for search",
                            "default": "biomaterials"
                        },
                        "max_depth": {
                            "type": "integer",
                            "description": "Maximum search depth",
                            "default": 3
                        }
                    },
                    "required": ["query"]
                }
            },
            {
                "name": "darwin_memory_search",
                "description": "Search semantic memory for past conversations across all AI platforms",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "query": {
                            "type": "string",
                            "description": "Search query to find relevant conversations"
                        },
                        "top_k": {
                            "type": "integer",
                            "description": "Number of results to return",
                            "default": 10
                        },
                        "domain": {
                            "type": "string",
                            "description": "Filter by domain (biomaterials, neuroscience, etc.)"
                        }
                    },
                    "required": ["query"]
                }
            },
            {
                "name": "darwin_memory_save",
                "description": "Save current conversation to DARWIN semantic memory",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "title": {
                            "type": "string",
                            "description": "Title of the conversation"
                        },
                        "content": {
                            "type": "string",
                            "description": "Full content of the conversation"
                        },
                        "domain": {
                            "type": "string",
                            "description": "Scientific domain",
                            "enum": ["biomaterials", "neuroscience", "quantum", "psychiatry", "philosophy", "complex_systems", "medicine", "pharmacology", "psychopharmacology", "general"],
                            "default": "general"
                        },
                        "tags": {
                            "type": "array",
                            "items": {"type": "string"},
                            "description": "Tags for categorization"
                        }
                    },
                    "required": ["title", "content"]
                }
            },
            {
                "name": "darwin_memory_list",
                "description": "List recent conversations from semantic memory",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "limit": {
                            "type": "integer",
                            "description": "Number of conversations to retrieve",
                            "default": 20
                        },
                        "domain": {
                            "type": "string",
                            "description": "Filter by domain"
                        }
                    }
                }
            }
        ]

    async def search_papers(self, query: str, domain: str = "biomaterials") -> Dict[str, Any]:
        """Search papers using Discovery Engine."""
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{DARWIN_API_URL}/api/v1/discovery/search",
                json={"query": query, "domain": domain},
                headers={"Authorization": f"Bearer {DARWIN_API_TOKEN}"},
                timeout=30.0
            )
            return response.json()

    async def analyze_scaffold(self, scaffold_data: Dict, metric_type: str) -> Dict[str, Any]:
        """Analyze scaffold using KEC metrics."""
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{DARWIN_API_URL}/api/v1/kec-metrics/analyze",
                json={"scaffold_data": scaffold_data, "metric_type": metric_type},
                headers={"Authorization": f"Bearer {DARWIN_API_TOKEN}"},
                timeout=30.0
            )
            return response.json()

    async def query_knowledge_graph(self, concept: str, depth: int = 2) -> Dict[str, Any]:
        """Query Knowledge Graph."""
        async with httpx.AsyncClient() as client:
            params: Dict[str, int] = {"depth": depth}
            response = await client.get(
                f"{DARWIN_API_URL}/api/v1/knowledge-graph/concepts/{concept}",
                params=params,
                headers={"Authorization": f"Bearer {DARWIN_API_TOKEN}"},
                timeout=30.0
            )
            return response.json()

    async def multi_ai_chat(self, message: str, provider: str = "auto", domain: str | None = None) -> Dict[str, Any]:
        """Chat with Multi-AI Hub."""
        async with httpx.AsyncClient() as client:
            payload = {"message": message}
            if provider != "auto":
                payload["provider"] = provider
            if domain:
                payload["domain"] = domain

            response = await client.post(
                f"{DARWIN_API_URL}/api/v1/multi-ai/chat",
                json=payload,
                headers={"Authorization": f"Bearer {DARWIN_API_TOKEN}"},
                timeout=60.0
            )
            return response.json()

    async def tree_search(self, query: str, domain: str = "biomaterials", max_depth: int = 3) -> Dict[str, Any]:
        """Perform tree search."""
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{DARWIN_API_URL}/api/v1/tree-search/quick-search",
                json={"query": query, "domain": domain, "max_depth": max_depth},
                headers={"Authorization": f"Bearer {DARWIN_API_TOKEN}"},
                timeout=30.0
            )
            return response.json()

    async def memory_search(self, query: str, top_k: int = 10, domain: str | None = None) -> Dict[str, Any]:
        """Search semantic memory for conversations."""
        async with httpx.AsyncClient() as client:
            params: Dict[str, str | int] = {"query": query, "top_k": top_k}
            if domain is not None:
                params["domain"] = domain

            response = await client.get(
                f"{DARWIN_API_URL}/api/v1/mcp/search",
                params=params,
                headers={"Authorization": f"Bearer {DARWIN_API_TOKEN}"},
                timeout=30.0
            )
            return response.json()

    async def memory_save(self, title: str, content: str, domain: str = "general", tags: List[str] | None = None) -> Dict[str, Any]:
        """Save conversation to semantic memory."""
        async with httpx.AsyncClient() as client:
            payload = {
                "title": title,
                "content": content,
                "domain": domain,
                "tags": tags or [],
                "platform": "claude-desktop"
            }

            response = await client.post(
                f"{DARWIN_API_URL}/api/v1/mcp/save",
                json=payload,
                headers={"Authorization": f"Bearer {DARWIN_API_TOKEN}"},
                timeout=30.0
            )
            return response.json()

    async def memory_list(self, limit: int = 20, domain: str | None = None) -> Dict[str, Any]:
        """List recent conversations from semantic memory."""
        async with httpx.AsyncClient() as client:
            params: Dict[str, str | int] = {"limit": limit}
            if domain is not None:
                params["domain"] = domain

            response = await client.get(
                f"{DARWIN_API_URL}/api/v1/mcp/conversations",
                params=params,
                headers={"Authorization": f"Bearer {DARWIN_API_TOKEN}"},
                timeout=30.0
            )
            return response.json()

    async def call_tool(self, tool_name: str, arguments: Dict[str, Any]) -> Dict[str, Any]:
        """Route tool call to appropriate handler."""
        try:
            if tool_name == "darwin_search_papers":
                return await self.search_papers(**arguments)
            elif tool_name == "darwin_analyze_scaffold":
                return await self.analyze_scaffold(**arguments)
            elif tool_name == "darwin_knowledge_graph_query":
                return await self.query_knowledge_graph(**arguments)
            elif tool_name == "darwin_multi_ai_chat":
                return await self.multi_ai_chat(**arguments)
            elif tool_name == "darwin_tree_search":
                return await self.tree_search(**arguments)
            elif tool_name == "darwin_memory_search":
                return await self.memory_search(**arguments)
            elif tool_name == "darwin_memory_save":
                return await self.memory_save(**arguments)
            elif tool_name == "darwin_memory_list":
                return await self.memory_list(**arguments)
            else:
                return {"error": f"Unknown tool: {tool_name}"}
        except Exception as e:
            return {"error": str(e)}

    def handle_list_tools(self):
        """Handle list_tools request."""
        return {
            "tools": self.tools
        }

    async def handle_call_tool(self, tool_name: str, arguments: Dict[str, Any]):
        """Handle call_tool request."""
        result = await self.call_tool(tool_name, arguments)
        return {
            "content": [
                {
                    "type": "text",
                    "text": json.dumps(result, indent=2)
                }
            ]
        }

    async def run(self):
        """Main server loop - reads JSON-RPC messages from stdin."""
        while True:
            try:
                line = sys.stdin.readline()
                if not line:
                    break

                request = json.loads(line)
                method = request.get("method")
                params = request.get("params", {})
                request_id = request.get("id")

                if method == "tools/list":
                    response = self.handle_list_tools()
                elif method == "tools/call":
                    tool_name = params.get("name")
                    arguments = params.get("arguments", {})
                    response = await self.handle_call_tool(tool_name, arguments)
                else:
                    response = {"error": f"Unknown method: {method}"}

                # Send JSON-RPC response
                output = {
                    "jsonrpc": "2.0",
                    "id": request_id,
                    "result": response
                }
                print(json.dumps(output), flush=True)

            except Exception as e:
                error_response = {
                    "jsonrpc": "2.0",
                    "id": request_id if 'request_id' in locals() else None,
                    "error": {
                        "code": -32603,
                        "message": str(e)
                    }
                }
                print(json.dumps(error_response), flush=True)


if __name__ == "__main__":
    server = DarwinMCPServer()
    asyncio.run(server.run())
