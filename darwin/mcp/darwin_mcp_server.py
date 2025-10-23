#!/usr/bin/env python3
"""
DARWIN MCP Server

Servidor MCP (Model Context Protocol) para integração do DARWIN com Cursor/Claude.
Este servidor permite que o Cursor salve e recupere memórias do DARWIN.
"""

import asyncio
import json
import logging
from typing import Any, Dict, List, Optional
import httpx
from datetime import datetime

# Configuração de logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("DARWIN_MCP_SERVER")

# Configurações
DARWIN_BACKEND_URL = "http://localhost:8090"
DARWIN_TOKEN = "darwin_MCP_2025_PERMANENT_TOKEN_FOR_CLAUDE"

class DarwinMCPServer:
    """Servidor MCP para DARWIN."""
    
    def __init__(self):
        self.backend_url = DARWIN_BACKEND_URL
        self.token = DARWIN_TOKEN
        self.client = httpx.AsyncClient(timeout=30.0)
    
    async def save_memory(self, title: str, content: str, domain: str, tags: List[str]) -> Dict[str, Any]:
        """
        Salva uma memória no DARWIN.
        
        Args:
            title: Título da memória
            content: Conteúdo da memória
            domain: Domínio (biomaterials, backend, etc)
            tags: Lista de tags
            
        Returns:
            Dict com resposta da API
        """
        url = f"{self.backend_url}/api/v1/mcp/save"
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.token}"
        }
        
        data = {
            "title": title,
            "content": content,
            "domain": domain,
            "tags": tags,
            "platform": "cursor_mcp"
        }
        
        try:
            response = await self.client.post(url, json=data, headers=headers)
            response.raise_for_status()
            result = response.json()
            logger.info(f"✅ Memória salva: {title} (ID: {result['id']})")
            return result
        except Exception as e:
            logger.error(f"❌ Erro ao salvar memória '{title}': {e}")
            return {"error": str(e)}
    
    async def get_memories(self, limit: int = 10) -> Dict[str, Any]:
        """
        Recupera memórias do DARWIN.
        
        Args:
            limit: Número máximo de memórias a recuperar
            
        Returns:
            Dict com lista de memórias
        """
        url = f"{self.backend_url}/api/v1/mcp/memories?limit={limit}"
        headers = {
            "Authorization": f"Bearer {self.token}"
        }
        
        try:
            response = await self.client.get(url, headers=headers)
            response.raise_for_status()
            result = response.json()
            logger.info(f"✅ Memórias recuperadas: {result['total']}")
            return result
        except Exception as e:
            logger.error(f"❌ Erro ao recuperar memórias: {e}")
            return {"error": str(e)}
    
    async def check_health(self) -> Dict[str, Any]:
        """
        Verifica a saúde do backend DARWIN.
        
        Returns:
            Dict com status de saúde
        """
        url = f"{self.backend_url}/health"
        
        try:
            response = await self.client.get(url)
            response.raise_for_status()
            result = response.json()
            logger.info(f"✅ Backend saudável: {result['status']}")
            return result
        except Exception as e:
            logger.error(f"❌ Erro ao verificar saúde: {e}")
            return {"error": str(e)}
    
    async def handle_request(self, method: str, params: Dict[str, Any]) -> Dict[str, Any]:
        """
        Manipula requisições MCP.
        
        Args:
            method: Método MCP a ser executado
            params: Parâmetros do método
            
        Returns:
            Resultado da operação
        """
        if method == "save_memory":
            return await self.save_memory(
                title=params.get("title", "Untitled"),
                content=params.get("content", ""),
                domain=params.get("domain", "general"),
                tags=params.get("tags", [])
            )
        elif method == "get_memories":
            return await self.get_memories(
                limit=params.get("limit", 10)
            )
        elif method == "check_health":
            return await self.check_health()
        else:
            return {"error": f"Unknown method: {method}"}
    
    async def run(self):
        """Executa o servidor MCP."""
        logger.info("🚀 DARWIN MCP Server iniciado")
        logger.info(f"Backend URL: {self.backend_url}")
        
        # Verificar saúde inicial
        health = await self.check_health()
        if "error" in health:
            logger.error("❌ Backend não está acessível!")
            return
        
        logger.info("✅ Servidor MCP pronto para receber requisições")
        
        # Loop principal
        while True:
            try:
                # Ler linha do stdin
                line = await asyncio.get_event_loop().run_in_executor(None, input)
                
                if not line:
                    continue
                
                # Parse JSON
                try:
                    request = json.loads(line)
                except json.JSONDecodeError:
                    logger.error(f"❌ JSON inválido: {line}")
                    continue
                
                # Processar requisição
                method = request.get("method")
                params = request.get("params", {})
                request_id = request.get("id")
                
                result = await self.handle_request(method, params)
                
                # Enviar resposta
                response = {
                    "jsonrpc": "2.0",
                    "id": request_id,
                    "result": result
                }
                
                print(json.dumps(response), flush=True)
                
            except EOFError:
                logger.info("✅ Servidor MCP finalizado")
                break
            except Exception as e:
                logger.error(f"❌ Erro no loop principal: {e}")
    
    async def close(self):
        """Fecha o cliente HTTP."""
        await self.client.aclose()

async def main():
    """Função principal."""
    server = DarwinMCPServer()
    
    try:
        await server.run()
    finally:
        await server.close()

if __name__ == "__main__":
    asyncio.run(main())



