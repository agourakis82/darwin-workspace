"""Hybrid AI Provider - local-first with optional Vertex AI fallback."""

import os
from typing import Optional, Dict, Any, List
from enum import Enum

import httpx
import structlog

from ..config.runtime_flags import vertex_ai_enabled

logger = structlog.get_logger()


class AIProviderStrategy(str, Enum):
    """AI Provider selection strategy"""
    OLLAMA_ONLY = "ollama_only"
    VERTEX_ONLY = "vertex_only"
    OLLAMA_FIRST = "ollama_first"  # Try Ollama, fallback to Vertex
    VERTEX_FIRST = "vertex_first"  # Try Vertex, fallback to Ollama


class HybridAIProvider:
    """
    Intelligent AI provider that routes requests between:
    - Ollama (local via Cloudflare Tunnel) - FREE
    - Vertex AI (GCP) - PAID but scalable
    """

    def __init__(self):
        # Configuration
        self.strategy = AIProviderStrategy(
            os.getenv("AI_PROVIDER_STRATEGY", "ollama_first")
        )

        # Ollama config
        self.ollama_enabled = os.getenv("OLLAMA_ENABLED", "true").lower() == "true"
        self.ollama_url = os.getenv("OLLAMA_URL", "https://ollama.agourakis.med.br")

        # Vertex AI config
        self.vertex_enabled = os.getenv("VERTEX_AI_ENABLED", "false").lower() == "true"
        if not vertex_ai_enabled():
            self.vertex_enabled = False
        self.vertex_project = os.getenv("VERTEX_AI_PROJECT", "pcs-helio")
        self.vertex_location = os.getenv("VERTEX_AI_LOCATION", "us-central1")
        self.vertex_model = os.getenv("VERTEX_AI_MODEL", "gemini-2.5-flash")

        # Initialize clients
        self.http_client = httpx.AsyncClient(timeout=60.0)
        self.vertex_client = None

        if self.vertex_enabled:
            try:
                from google.cloud import aiplatform
                aiplatform.init(
                    project=self.vertex_project,
                    location=self.vertex_location
                )
                self.vertex_client = aiplatform
                logger.info("vertex_ai_initialized",
                           project=self.vertex_project,
                           model=self.vertex_model)
            except Exception as e:
                logger.warning("vertex_ai_init_failed", error=str(e))
                self.vertex_enabled = False
        else:
            logger.info("vertex_ai_disabled_local_mode", strategy=str(self.strategy))

        if self.strategy in {AIProviderStrategy.VERTEX_FIRST, AIProviderStrategy.VERTEX_ONLY} and not self.vertex_enabled:
            logger.info("vertex_strategy_downgraded", original_strategy=self.strategy.value)
            self.strategy = AIProviderStrategy.OLLAMA_ONLY

    async def check_ollama_health(self) -> bool:
        """Check if Ollama is available"""
        try:
            response = await self.http_client.get(f"{self.ollama_url}/api/tags")
            return response.status_code == 200
        except:
            return False

    async def check_vertex_health(self) -> bool:
        """Check if Vertex AI is available"""
        return self.vertex_enabled and self.vertex_client is not None

    async def generate(
        self,
        prompt: str,
        model: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: int = 2048,
        **kwargs
    ) -> Dict[str, Any]:
        """
        Generate text using hybrid AI strategy

        Returns:
            {
                "text": str,
                "provider": "ollama" | "vertex",
                "model": str,
                "usage": {...}
            }
        """

        # Determine which provider to try first
        if self.strategy == AIProviderStrategy.OLLAMA_ONLY:
            return await self._generate_ollama(prompt, model, temperature, max_tokens, **kwargs)

        elif self.strategy == AIProviderStrategy.VERTEX_ONLY:
            if not self.vertex_enabled:
                logger.warning("vertex_only_strategy_disabled_vertex", prompt_length=len(prompt))
                return await self._generate_ollama(prompt, model, temperature, max_tokens, **kwargs)
            return await self._generate_vertex(prompt, model, temperature, max_tokens, **kwargs)

        elif self.strategy == AIProviderStrategy.OLLAMA_FIRST:
            try:
                return await self._generate_ollama(prompt, model, temperature, max_tokens, **kwargs)
            except Exception as e:
                logger.warning("ollama_failed_fallback_vertex", error=str(e))
                return await self._generate_vertex(prompt, model, temperature, max_tokens, **kwargs)

        elif self.strategy == AIProviderStrategy.VERTEX_FIRST:
            try:
                return await self._generate_vertex(prompt, model, temperature, max_tokens, **kwargs)
            except Exception as e:
                logger.warning("vertex_failed_fallback_ollama", error=str(e))
                return await self._generate_ollama(prompt, model, temperature, max_tokens, **kwargs)

    async def _generate_ollama(
        self,
        prompt: str,
        model: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: int = 2048,
        **kwargs
    ) -> Dict[str, Any]:
        """Generate using Ollama"""

        if not self.ollama_enabled:
            raise RuntimeError("Ollama is not enabled")

        model = model or "llama3.1:8b-instruct-q4_0"  # Default model

        payload = {
            "model": model,
            "messages": [
                {"role": "user", "content": prompt}
            ],
            "stream": False,
            "options": {
                "temperature": temperature,
                "num_predict": max_tokens
            }
        }

        response = await self.http_client.post(
            f"{self.ollama_url}/api/chat",
            json=payload
        )
        response.raise_for_status()

        result = response.json()

        return {
            "text": result.get("message", {}).get("content", ""),
            "provider": "ollama",
            "model": model,
            "usage": {
                "prompt_tokens": result.get("prompt_eval_count", 0),
                "completion_tokens": result.get("eval_count", 0),
                "total_tokens": result.get("prompt_eval_count", 0) + result.get("eval_count", 0)
            }
        }

    async def _generate_vertex(
        self,
        prompt: str,
        model: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: int = 2048,
        **kwargs
    ) -> Dict[str, Any]:
        """Generate using Vertex AI"""

        if not self.vertex_enabled or not self.vertex_client:
            raise RuntimeError(
                "Vertex AI is disabled. Set ENABLE_VERTEX_AI=true if you want to use GCP."
            )

        from vertexai.generative_models import GenerativeModel

        model_name = model or self.vertex_model
        vertex_model = GenerativeModel(model_name)

        generation_config = {
            "temperature": temperature,
            "max_output_tokens": max_tokens,
        }

        response = vertex_model.generate_content(
            prompt,
            generation_config=generation_config
        )

        return {
            "text": response.text,
            "provider": "vertex",
            "model": model_name,
            "usage": {
                "prompt_tokens": response.usage_metadata.prompt_token_count,
                "completion_tokens": response.usage_metadata.candidates_token_count,
                "total_tokens": response.usage_metadata.total_token_count
            }
        }

    async def get_status(self) -> Dict[str, Any]:
        """Get status of all AI providers"""

        ollama_healthy = await self.check_ollama_health() if self.ollama_enabled else False
        vertex_healthy = await self.check_vertex_health()

        return {
            "strategy": self.strategy.value,
            "ollama": {
                "enabled": self.ollama_enabled,
                "url": self.ollama_url,
                "healthy": ollama_healthy
            },
            "vertex": {
                "enabled": self.vertex_enabled,
                "project": self.vertex_project,
                "location": self.vertex_location,
                "model": self.vertex_model,
                "healthy": vertex_healthy
            }
        }


# Global instance
_hybrid_provider: Optional[HybridAIProvider] = None


def get_hybrid_ai_provider() -> HybridAIProvider:
    """Get or create singleton hybrid AI provider"""
    global _hybrid_provider
    if _hybrid_provider is None:
        _hybrid_provider = HybridAIProvider()
    return _hybrid_provider
