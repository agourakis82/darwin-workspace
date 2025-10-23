#!/usr/bin/env python3
"""
DARWIN MCP Connector - Advanced Model Context Protocol Server
Provides comprehensive access to DARWIN's capabilities via MCP

Based on OpenAI's Model Context Protocol specifications:
https://platform.openai.com/docs/mcp
"""

import os
import sys
import json
import asyncio
import aiohttp
import logging
from typing import Any, Dict, List, Optional, Sequence
from datetime import datetime

# MCP SDK
try:
    from mcp.server import Server
    from mcp.server.stdio import stdio_server
    from mcp.types import (
        Tool, 
        TextContent, 
        ImageContent, 
        EmbeddedResource,
        Resource,
        CallToolRequest,
        ListResourcesRequest,
        ReadResourceRequest
    )
except ImportError:
    print("ERROR: MCP SDK not installed. Install with: pip install mcp", file=sys.stderr)
    sys.exit(1)

# Configuration
DARWIN_API_URL = os.getenv("DARWIN_API_URL", "https://gpt.agourakis.med.br")
DARWIN_API_TOKEN = os.getenv("DARWIN_API_TOKEN", "darwin-gpt-2024-secure-key")
CHROMA_HOST = os.getenv("CHROMA_HOST", "localhost")
CHROMA_PORT = int(os.getenv("CHROMA_PORT", "8000"))
OLLAMA_URL = os.getenv("OLLAMA_URL", "http://localhost:11434")

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("darwin-mcp")

# Initialize MCP Server
server = Server("darwin-connector")

class DarwinConnector:
    """Advanced DARWIN MCP Connector"""
    
    def __init__(self):
        self.api_url = DARWIN_API_URL
        self.api_token = DARWIN_API_TOKEN
        self.session = None
        
    async def get_session(self):
        """Get aiohttp session"""
        if self.session is None:
            headers = {
                "Authorization": f"Bearer {self.api_token}",
                "Content-Type": "application/json"
            }
            self.session = aiohttp.ClientSession(headers=headers)
        return self.session
    
    async def close_session(self):
        """Close aiohttp session"""
        if self.session:
            await self.session.close()
            self.session = None

# Global connector instance
darwin = DarwinConnector()

@server.list_tools()
async def list_tools() -> List[Tool]:
    """List all available DARWIN tools"""
    return [
        # Memory Operations
        Tool(
            name="darwin_save_memory",
            description="Save information to DARWIN's semantic memory system. Use this to store research notes, facts, observations, or any information you want to recall later.",
            inputSchema={
                "type": "object",
                "properties": {
                    "content": {
                        "type": "string",
                        "description": "The information to save (research notes, facts, observations, etc.)"
                    },
                    "title": {
                        "type": "string", 
                        "description": "A descriptive title for this memory"
                    },
                    "domain": {
                        "type": "string",
                        "enum": ["general", "biomaterials", "chemistry", "medicine", "pharmacology", 
                                "mathematics", "physics", "quantum", "philosophy", "infrastructure",
                                "neuroscience", "psychiatry", "internal_medicine", "discovery"],
                        "description": "Knowledge domain for better categorization",
                        "default": "general"
                    },
                    "tags": {
                        "type": "array",
                        "items": {"type": "string"},
                        "description": "Tags for enhanced searchability (e.g., ['research', 'important', 'KEC'])"
                    },
                    "platform": {
                        "type": "string",
                        "description": "Source platform identifier",
                        "default": "mcp-client"
                    }
                },
                "required": ["content", "title"]
            }
        ),
        
        Tool(
            name="darwin_search_memory",
            description="Search DARWIN's semantic memory for relevant information. Use this to find previously saved notes, research, or facts.",
            inputSchema={
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "Natural language search query to find relevant memories"
                    },
                    "top_k": {
                        "type": "integer",
                        "description": "Number of results to return",
                        "default": 5,
                        "minimum": 1,
                        "maximum": 20
                    },
                    "domain": {
                        "type": "string",
                        "enum": ["general", "biomaterials", "chemistry", "medicine", "pharmacology", 
                                "mathematics", "physics", "quantum", "philosophy", "infrastructure",
                                "neuroscience", "psychiatry", "internal_medicine", "discovery"],
                        "description": "Filter results by specific domain (optional)"
                    },
                    "tags": {
                        "type": "array",
                        "items": {"type": "string"},
                        "description": "Filter results that contain at least one of these tags (optional)"
                    }
                },
                "required": ["query"]
            }
        ),

        # System Information
        Tool(
            name="darwin_system_health",
            description="Check DARWIN system health, status, and available capabilities",
            inputSchema={
                "type": "object",
                "properties": {},
                "required": []
            }
        ),

        # Research & Analysis Tools
        Tool(
            name="darwin_research_biomaterials",
            description="Use DARWIN's biomaterials research capabilities for scaffold analysis, KEC metrics, and tissue engineering insights",
            inputSchema={
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "Research question about biomaterials, scaffolds, KEC analysis, or tissue engineering"
                    },
                    "analysis_type": {
                        "type": "string",
                        "enum": ["kec", "scaffold", "biocompatibility", "literature", "general"],
                        "description": "Type of analysis to perform",
                        "default": "general"
                    }
                },
                "required": ["query"]
            }
        ),

        Tool(
            name="darwin_analyze_kec",
            description="Analyze biomaterial scaffolds using KEC (Curvature, Entropy, Coherence) metrics for scientific validation",
            inputSchema={
                "type": "object",
                "properties": {
                    "scaffold_data": {
                        "type": "string",
                        "description": "Scaffold data or identifier for KEC analysis"
                    },
                    "include_quantum": {
                        "type": "boolean",
                        "description": "Include quantum metrics in analysis",
                        "default": False
                    },
                    "random_seed": {
                        "type": "integer", 
                        "description": "Random seed for reproducible results (optional)"
                    }
                },
                "required": ["scaffold_data"]
            }
        ),

        Tool(
            name="darwin_query_ai",
            description="Query DARWIN's AI models for specialized responses in various scientific domains",
            inputSchema={
                "type": "object",
                "properties": {
                    "prompt": {
                        "type": "string",
                        "description": "Question or prompt for AI analysis"
                    },
                    "domain": {
                        "type": "string",
                        "enum": ["biomaterials", "chemistry", "medicine", "physics", "general"],
                        "description": "Domain expertise to focus the response",
                        "default": "general"
                    },
                    "model": {
                        "type": "string",
                        "description": "Specific AI model to use (optional, will auto-select if not specified)"
                    }
                },
                "required": ["prompt"]
            }
        ),

        # Discovery & Innovation
        Tool(
            name="darwin_discovery_search",
            description="Use DARWIN's discovery engine to find novel research directions, hypothesis generation, and knowledge connections",
            inputSchema={
                "type": "object",
                "properties": {
                    "topic": {
                        "type": "string",
                        "description": "Research topic for discovery analysis"
                    },
                    "focus_area": {
                        "type": "string",
                        "enum": ["hypothesis", "experiments", "connections", "literature", "novel"],
                        "description": "Focus area for discovery search",
                        "default": "connections"
                    }
                },
                "required": ["topic"]
            }
        ),

        # Memory Management
        Tool(
            name="darwin_memory_stats",
            description="Get statistics about stored memories, domains, and usage patterns",
            inputSchema={
                "type": "object",
                "properties": {
                    "domain": {
                        "type": "string",
                        "enum": ["general", "biomaterials", "chemistry", "medicine", "pharmacology", 
                                "mathematics", "physics", "quantum", "philosophy", "infrastructure"],
                        "description": "Get stats for specific domain (optional, returns all if not specified)"
                    }
                },
                "required": []
            }
        )
    ]

@server.call_tool()
async def call_tool(name: str, arguments: Dict[str, Any]) -> List[TextContent]:
    """Handle tool calls to DARWIN system"""
    
    try:
        if name == "darwin_save_memory":
            return await save_memory(arguments)
        elif name == "darwin_search_memory":
            return await search_memory(arguments)
        elif name == "darwin_system_health":
            return await system_health()
        elif name == "darwin_research_biomaterials":
            return await research_biomaterials(arguments)
        elif name == "darwin_analyze_kec":
            return await analyze_kec(arguments)
        elif name == "darwin_query_ai":
            return await query_ai(arguments)
        elif name == "darwin_discovery_search":
            return await discovery_search(arguments)
        elif name == "darwin_memory_stats":
            return await memory_stats(arguments)
        else:
            return [TextContent(type="text", text=f"❌ Unknown tool: {name}")]
            
    except Exception as e:
        logger.error(f"Error executing {name}: {e}")
        return [TextContent(type="text", text=f"❌ Error executing {name}: {str(e)}")]

async def make_request(endpoint: str, method: str = "GET", data: Optional[Dict] = None) -> Dict[str, Any]:
    """Make HTTP request to DARWIN API"""
    session = await darwin.get_session()
    url = f"{darwin.api_url}/api/v1{endpoint}"
    
    try:
        if method == "GET":
            async with session.get(url) as response:
                return await response.json()
        elif method == "POST":
            async with session.post(url, json=data) as response:
                if response.status == 200:
                    return await response.json()
                else:
                    error_text = await response.text()
                    raise Exception(f"HTTP {response.status}: {error_text}")
    except aiohttp.ClientError as e:
        raise Exception(f"Connection error: {e}")

async def save_memory(args: Dict[str, Any]) -> List[TextContent]:
    """Save information to semantic memory"""
    try:
        payload = {
            "content": args["content"],
            "title": args["title"],
            "domain": args.get("domain", "general"),
            "platform": args.get("platform", "mcp-client"),
            "tags": args.get("tags", [])
        }
        
        result = await make_request("/memory/save", "POST", payload)
        
        conv_id = result.get("conversation_id", "unknown")
        return [TextContent(
            type="text",
            text=f"✅ **Memory Saved Successfully**\n\n"
                 f"**ID**: {conv_id}\n"
                 f"**Title**: {args['title']}\n"
                 f"**Domain**: {args.get('domain', 'general')}\n"
                 f"**Tags**: {', '.join(args.get('tags', []))}\n\n"
                 f"*You can search for this information later using darwin_search_memory.*"
        )]
    except Exception as e:
        return [TextContent(type="text", text=f"❌ Failed to save memory: {str(e)}")]

async def search_memory(args: Dict[str, Any]) -> List[TextContent]:
    """Search semantic memory"""
    try:
        payload = {
            "query": args["query"],
            "top_k": args.get("top_k", 5)
        }
        
        if "domain" in args:
            payload["domain"] = args["domain"]
        if "tags" in args:
            payload["tags"] = args["tags"]
        
        result = await make_request("/memory/search", "POST", payload)
        
        total = result.get("total_results", 0)
        results = result.get("results", [])
        
        if total == 0:
            return [TextContent(
                type="text",
                text=f"🔍 **No results found** for: `{args['query']}`\n\n"
                     f"*Try different keywords or save new information first.*"
            )]
        
        # Format results beautifully
        output = f"🔍 **Found {total} result(s)** for: `{args['query']}`\n\n"
        
        for i, r in enumerate(results[:10], 1):  # Limit to 10 results
            score = r.get("score", 0)
            title = r.get("title", "Untitled")
            content = r.get("content", "")
            domain = r.get("domain", "general")
            tags = r.get("tags", [])
            created = r.get("created_at", "")
            
            # Truncate long content
            if len(content) > 400:
                content = content[:400] + "..."
            
            output += f"**{i}. {title}**\n"
            output += f"   *Domain*: `{domain}` | *Score*: `{score:.3f}`\n"
            if tags:
                output += f"   *Tags*: `{', '.join(tags)}`\n"
            if created:
                output += f"   *Created*: `{created[:10]}`\n"
            output += f"   **Content**: {content}\n\n"
        
        return [TextContent(type="text", text=output)]
        
    except Exception as e:
        return [TextContent(type="text", text=f"❌ Search failed: {str(e)}")]

async def system_health() -> List[TextContent]:
    """Check system health and capabilities"""
    try:
        result = await make_request("/health")
        
        status = result.get("status", "unknown")
        version = result.get("version", "unknown")
        uptime = result.get("uptime_seconds", 0)
        components = result.get("components", {})
        
        output = f"🟢 **DARWIN System Health**\n\n"
        output += f"**Status**: {status}\n"
        output += f"**Version**: {version}\n" 
        output += f"**Uptime**: {uptime:.0f} seconds\n\n"
        
        output += "**Components**:\n"
        for comp, state in components.items():
            emoji = "✅" if state == "operational" else "❌"
            output += f"  {emoji} {comp}: {state}\n"
        
        # Add available capabilities
        output += f"\n**Available Tools**:\n"
        output += f"  🔍 Memory search and storage\n"
        output += f"  🧬 Biomaterials research\n"
        output += f"  📊 KEC analysis\n"
        output += f"  🤖 AI querying\n"
        output += f"  💡 Discovery engine\n"
        
        return [TextContent(type="text", text=output)]
        
    except Exception as e:
        return [TextContent(
            type="text", 
            text=f"❌ Cannot connect to DARWIN API at {darwin.api_url}\n\n"
                 f"**Error**: {str(e)}\n\n"
                 f"*Make sure the DARWIN system is running and accessible.*"
        )]

async def research_biomaterials(args: Dict[str, Any]) -> List[TextContent]:
    """Biomaterials research capabilities"""
    try:
        query = args["query"]
        analysis_type = args.get("analysis_type", "general")
        
        # First, search for related memories
        search_result = await make_request("/memory/search", "POST", {
            "query": query,
            "domain": "biomaterials",
            "top_k": 5
        })
        
        output = f"🧬 **DARWIN Biomaterials Research**\n\n"
        output += f"**Query**: {query}\n"
        output += f"**Analysis Type**: {analysis_type}\n\n"
        
        # Add found memories
        if search_result.get("total_results", 0) > 0:
            output += "**Related Memories Found**:\n"
            for i, result in enumerate(search_result["results"][:3], 1):
                output += f"{i}. {result['title']} (Score: {result.get('score', 0):.3f})\n"
        
        # For now, provide general guidance based on analysis type
        if analysis_type == "kec":
            output += f"\n**KEC Analysis Guidance**:\n"
            output += f"- H_spectral: Spectral entropy measure\n"
            output += f"- Forman curvature: Graph connectivity metric\n"
            output += f"- Ollivier-Ricci: Discrete curvature approximation\n"
        elif analysis_type == "scaffold":
            output += f"\n**Scaffold Analysis**:\n"
            output += f"- Consider porosity, pore size, biocompatibility\n"
            output += f"- Analyze mechanical properties and degradation\n"
            output += f"- Evaluate cell attachment and proliferation\n"
        
        return [TextContent(type="text", text=output)]
        
    except Exception as e:
        return [TextContent(type="text", text=f"❌ Biomaterials research failed: {str(e)}")]

async def analyze_kec(args: Dict[str, Any]) -> List[TextContent]:
    """KEC analysis for biomaterial scaffolds"""
    try:
        scaffold_data = args["scaffold_data"]
        include_quantum = args.get("include_quantum", False)
        random_seed = args.get("random_seed")
        
        # This would integrate with the actual KEC analysis endpoint
        # For now, provide placeholder response
        output = f"📊 **KEC Analysis Results**\n\n"
        output += f"**Scaffold Data**: {scaffold_data[:100]}...\n"
        output += f"**Include Quantum**: {include_quantum}\n"
        
        if random_seed:
            output += f"**Random Seed**: {random_seed}\n"
        
        output += f"\n**Metrics**:\n"
        output += f"- H_spectral: Spectral entropy (von Neumann)\n"
        output += f"- k_forman: Forman curvature\n"
        output += f"- k_ollivier: Ollivier-Ricci curvature\n"
        output += f"- sigma: Coherence metric\n"
        output += f"- phi: Small-world propensity\n"
        
        return [TextContent(type="text", text=output)]
        
    except Exception as e:
        return [TextContent(type="text", text=f"❌ KEC analysis failed: {str(e)}")]

async def query_ai(args: Dict[str, Any]) -> List[TextContent]:
    """Query DARWIN AI models"""
    try:
        prompt = args["prompt"]
        domain = args.get("domain", "general")
        model = args.get("model")
        
        # This would integrate with the AI query endpoint
        output = f"🤖 **DARWIN AI Response**\n\n"
        output += f"**Domain**: {domain}\n"
        if model:
            output += f"**Model**: {model}\n"
        output += f"**Query**: {prompt}\n\n"
        output += f"*AI analysis would be performed here based on the {domain} domain expertise.*"
        
        return [TextContent(type="text", text=output)]
        
    except Exception as e:
        return [TextContent(type="text", text=f"❌ AI query failed: {str(e)}")]

async def discovery_search(args: Dict[str, Any]) -> List[TextContent]:
    """Discovery and innovation search"""
    try:
        topic = args["topic"]
        focus_area = args.get("focus_area", "connections")
        
        output = f"💡 **DARWIN Discovery Search**\n\n"
        output += f"**Topic**: {topic}\n"
        output += f"**Focus Area**: {focus_area}\n\n"
        
        # Search for related memories across domains
        search_result = await make_request("/memory/search", "POST", {
            "query": topic,
            "top_k": 10
        })
        
        if search_result.get("total_results", 0) > 0:
            output += "**Related Discoveries**:\n"
            for result in search_result["results"][:5]:
                output += f"- [{result['domain']}] {result['title']}\n"
        
        return [TextContent(type="text", text=output)]
        
    except Exception as e:
        return [TextContent(type="text", text=f"❌ Discovery search failed: {str(e)}")]

async def memory_stats(args: Dict[str, Any]) -> List[TextContent]:
    """Get memory statistics"""
    try:
        domain = args.get("domain")
        
        output = f"📈 **DARWIN Memory Statistics**\n\n"
        
        if domain:
            output += f"**Domain**: {domain}\n\n"
            # Search for domain-specific stats
            search_result = await make_request("/memory/search", "POST", {
                "query": "*",
                "domain": domain,
                "top_k": 1
            })
            total = search_result.get("total_results", 0)
            output += f"**Total memories in {domain}**: {total}\n"
        else:
            output += "**Overall Statistics**:\n"
            # This would need an actual stats endpoint
            output += "Memory statistics would be displayed here.\n"
        
        return [TextContent(type="text", text=output)]
        
    except Exception as e:
        return [TextContent(type="text", text=f"❌ Memory stats failed: {str(e)}")]

async def cleanup():
    """Cleanup resources"""
    await darwin.close_session()

async def main():
    """Run MCP server"""
    try:
        async with stdio_server() as (read_stream, write_stream):
            await server.run(read_stream, write_stream, server.create_initialization_options())
    finally:
        await cleanup()

if __name__ == "__main__":
    logger.info(f"Starting DARWIN MCP Connector")
    logger.info(f"API URL: {DARWIN_API_URL}")
    asyncio.run(main())
