#!/usr/bin/env python3
"""DARWIN Ollama MCP Server - Model Context Protocol for Local Models

🤖 OLLAMA MCP SERVER
Exposes DARWIN local Ollama models via MCP protocol for Claude Desktop.

Features:
- 6 specialized DARWIN models via MCP tools
- Biomaterials, Medical, Pharmacology, Quantum, Philosophy, Mathematics
- Local inference (no API costs)
- Fast responses with GPU acceleration

Tools Provided:
- darwin_ollama_biomaterials: Biomaterials & scaffolds expert
- darwin_ollama_medical: Clinical diagnosis & treatment
- darwin_ollama_pharmacology: Precision pharmacology
- darwin_ollama_quantum: Quantum mechanics & biology
- darwin_ollama_philosophy: Consciousness & epistemology
- darwin_ollama_mathematics: Spectral analysis & topology
- darwin_ollama_code: Code generation with Qwen2.5-Coder
"""

import json
import sys
import asyncio
import httpx
from typing import Any, Dict

# Ollama configuration
OLLAMA_BASE_URL = "http://localhost:11434"


class DarwinOllamaMCPServer:
    """MCP Server for DARWIN Ollama local models."""

    def __init__(self):
        self.http_client = None
        self.tools = [
            {
                "name": "darwin_ollama_biomaterials",
                "description": "Expert in biomaterials, scaffolds, and KEC metrics. Specialized in tissue engineering, biocompatibility, and scaffold design optimization. Use for questions about: scaffold properties, KEC metrics (H_spectral, k_forman, sigma, swp), porosity, mechanical properties, clinical applications.",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "query": {
                            "type": "string",
                            "description": "Question about biomaterials, scaffolds, or tissue engineering"
                        },
                        "context": {
                            "type": "string",
                            "description": "Optional: Additional context or specific application (e.g., 'bone regeneration', 'neural scaffolds')"
                        }
                    },
                    "required": ["query"]
                }
            },
            {
                "name": "darwin_ollama_medical",
                "description": "Clinical medicine expert. Specialized in diagnosis, treatment planning, evidence-based medicine, and clinical methodology. Use for: differential diagnosis, treatment protocols, clinical trials design, biostatistics, EBM questions.",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "query": {
                            "type": "string",
                            "description": "Clinical question or case presentation"
                        },
                        "patient_context": {
                            "type": "string",
                            "description": "Optional: Patient details, symptoms, test results"
                        }
                    },
                    "required": ["query"]
                }
            },
            {
                "name": "darwin_ollama_pharmacology",
                "description": "Precision pharmacology expert. Specialized in pharmacogenomics, CYP450 metabolism, drug interactions, and precision dosing. Use for: genetic polymorphisms (CYP2D6, CYP2C19), personalized dosing, drug-drug interactions, quantum pharmacology.",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "query": {
                            "type": "string",
                            "description": "Pharmacology question about drugs, interactions, or dosing"
                        },
                        "genetic_info": {
                            "type": "string",
                            "description": "Optional: Genetic information (e.g., 'CYP2D6 poor metabolizer')"
                        }
                    },
                    "required": ["query"]
                }
            },
            {
                "name": "darwin_ollama_quantum",
                "description": "Quantum mechanics and quantum biology expert. Specialized in quantum coherence, tunneling, quantum field theory, and quantum-biomaterial interactions. Use for: quantum physics questions, quantum biology mechanisms, theoretical physics.",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "query": {
                            "type": "string",
                            "description": "Question about quantum mechanics, quantum biology, or quantum materials"
                        }
                    },
                    "required": ["query"]
                }
            },
            {
                "name": "darwin_ollama_philosophy",
                "description": "Philosophy of mind and consciousness expert. Specialized in consciousness theories (IIT, Global Workspace), epistemology, philosophy of science, and bioethics. Use for: philosophical questions, consciousness studies, ethical dilemmas.",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "query": {
                            "type": "string",
                            "description": "Philosophical question about mind, consciousness, or epistemology"
                        }
                    },
                    "required": ["query"]
                }
            },
            {
                "name": "darwin_ollama_mathematics",
                "description": "Mathematics and spectral analysis expert. Specialized in KEC metrics mathematics, graph theory, topology, and spectral theory. Use for: mathematical proofs, KEC calculations, graph analysis, topological questions.",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "query": {
                            "type": "string",
                            "description": "Mathematical question about analysis, topology, or graph theory"
                        }
                    },
                    "required": ["query"]
                }
            },
            {
                "name": "darwin_ollama_code",
                "description": "Code generation expert using Qwen2.5-Coder. Specialized in Python, data analysis, scientific computing, and algorithm implementation. Use for: code generation, debugging, algorithm design, scientific programming.",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "task": {
                            "type": "string",
                            "description": "Coding task description"
                        },
                        "language": {
                            "type": "string",
                            "description": "Programming language (default: python)",
                            "default": "python"
                        }
                    },
                    "required": ["task"]
                }
            }
        ]

    async def initialize(self):
        """Initialize HTTP client."""
        self.http_client = httpx.AsyncClient(
            base_url=OLLAMA_BASE_URL,
            timeout=httpx.Timeout(60.0)
        )

    async def generate_ollama(self, model: str, prompt: str, system: str = None) -> str:
        """Generate text using Ollama model."""
        try:
            payload = {
                "model": model,
                "prompt": prompt,
                "stream": False,
                "options": {
                    "temperature": 0.7,
                    "num_predict": 512,
                    "top_p": 0.9,
                    "num_ctx": 8192
                }
            }

            if system:
                payload["system"] = system

            response = await self.http_client.post("/api/generate", json=payload)

            if response.status_code != 200:
                return f"Error: Ollama returned status {response.status_code}"

            data = response.json()
            return data.get("response", "No response generated")

        except Exception as e:
            return f"Error calling Ollama: {str(e)}"

    async def biomaterials_expert(self, query: str, context: str = None) -> str:
        """Call biomaterials specialist model."""
        prompt = query
        if context:
            prompt = f"Context: {context}\n\nQuestion: {query}"

        return await self.generate_ollama("darwin-biomaterials-local", prompt)

    async def medical_expert(self, query: str, patient_context: str = None) -> str:
        """Call medical specialist model."""
        prompt = query
        if patient_context:
            prompt = f"Patient context: {patient_context}\n\nClinical question: {query}"

        return await self.generate_ollama("darwin-medical-local", prompt)

    async def pharmacology_expert(self, query: str, genetic_info: str = None) -> str:
        """Call pharmacology specialist model."""
        prompt = query
        if genetic_info:
            prompt = f"Genetic information: {genetic_info}\n\nPharmacology question: {query}"

        return await self.generate_ollama("darwin-pharmacology-local", prompt)

    async def quantum_expert(self, query: str) -> str:
        """Call quantum mechanics specialist model."""
        return await self.generate_ollama("darwin-quantum-local", query)

    async def philosophy_expert(self, query: str) -> str:
        """Call philosophy specialist model."""
        return await self.generate_ollama("darwin-philosophy-local", query)

    async def mathematics_expert(self, query: str) -> str:
        """Call mathematics specialist model."""
        return await self.generate_ollama("darwin-mathematics-local", query)

    async def code_expert(self, task: str, language: str = "python") -> str:
        """Call code generation model."""
        system_prompt = f"You are an expert {language} programmer. Generate clean, efficient, well-documented code."
        prompt = f"Write {language} code for: {task}"

        return await self.generate_ollama(
            "qwen2.5-coder:7b-instruct-q4_0",
            prompt,
            system=system_prompt
        )

    async def call_tool(self, tool_name: str, arguments: Dict[str, Any]) -> str:
        """Route tool call to appropriate expert."""
        try:
            if tool_name == "darwin_ollama_biomaterials":
                return await self.biomaterials_expert(
                    arguments.get("query"),
                    arguments.get("context")
                )
            elif tool_name == "darwin_ollama_medical":
                return await self.medical_expert(
                    arguments.get("query"),
                    arguments.get("patient_context")
                )
            elif tool_name == "darwin_ollama_pharmacology":
                return await self.pharmacology_expert(
                    arguments.get("query"),
                    arguments.get("genetic_info")
                )
            elif tool_name == "darwin_ollama_quantum":
                return await self.quantum_expert(arguments.get("query"))
            elif tool_name == "darwin_ollama_philosophy":
                return await self.philosophy_expert(arguments.get("query"))
            elif tool_name == "darwin_ollama_mathematics":
                return await self.mathematics_expert(arguments.get("query"))
            elif tool_name == "darwin_ollama_code":
                return await self.code_expert(
                    arguments.get("task"),
                    arguments.get("language", "python")
                )
            else:
                return f"Unknown tool: {tool_name}"
        except Exception as e:
            return f"Error: {str(e)}"

    def handle_list_tools(self):
        """Handle list_tools request."""
        return {"tools": self.tools}

    async def handle_call_tool(self, tool_name: str, arguments: Dict[str, Any]):
        """Handle call_tool request."""
        result_text = await self.call_tool(tool_name, arguments)
        return {
            "content": [
                {
                    "type": "text",
                    "text": result_text
                }
            ]
        }

    async def run(self):
        """Main server loop - reads JSON-RPC from stdin."""
        await self.initialize()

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
    server = DarwinOllamaMCPServer()
    asyncio.run(server.run())
