"""
Commercial AI Provider - Prioriza modelos comerciais poderosos

Strategy: Claude → GPT-4 → Gemini → Ollama (fallback offline)

Substitui modelos locais fracos por modelos comerciais de alta qualidade
para análise científica e geração de respostas superiores.
"""

import os
from typing import Optional, Dict, Any, List
from enum import Enum
import logging

try:
    import httpx
    HTTP_AVAILABLE = True
except ImportError:
    httpx = None
    HTTP_AVAILABLE = False

logger = logging.getLogger(__name__)


class AIModel(str, Enum):
    """Modelos disponíveis"""
    # Anthropic Claude
    CLAUDE_OPUS = "claude-3-opus-20240229"
    CLAUDE_SONNET = "claude-3-5-sonnet-20241022"
    CLAUDE_HAIKU = "claude-3-5-haiku-20241022"

    # OpenAI GPT
    GPT4_TURBO = "gpt-4-turbo-preview"
    GPT4 = "gpt-4"
    GPT35_TURBO = "gpt-3.5-turbo"

    # Google Gemini
    GEMINI_PRO = "gemini-1.5-pro"
    GEMINI_FLASH = "gemini-2.5-flash"

    # Ollama (local fallback)
    LLAMA31_70B = "llama3.1:70b-instruct-q4_0"
    LLAMA31_8B = "llama3.1:8b-instruct-q4_0"


class CommercialAIProvider:
    """
    Provider inteligente que prioriza modelos comerciais poderosos

    Ordem de prioridade:
    1. Claude 3.5 Sonnet (melhor para análise científica)
    2. GPT-4 Turbo (fallback rápido)
    3. Gemini 1.5 Pro (fallback secundário)
    4. Ollama local (apenas quando todos falharem)
    """

    def __init__(self):
        # Configuração de API keys
        self.anthropic_key = os.getenv("ANTHROPIC_API_KEY")
        self.openai_key = os.getenv("OPENAI_API_KEY")
        self.google_key = os.getenv("GOOGLE_API_KEY")

        # URLs
        self.anthropic_url = "https://api.anthropic.com/v1/messages"
        self.openai_url = "https://api.openai.com/v1/chat/completions"
        self.ollama_url = os.getenv("OLLAMA_URL", "https://ollama.agourakis.med.br")

        # HTTP client
        if HTTP_AVAILABLE:
            self.client = httpx.AsyncClient(timeout=120.0)  # Modelos comerciais podem ser lentos
        else:
            self.client = None

        # Tracking
        self.usage_stats = {
            "claude": 0,
            "gpt4": 0,
            "gemini": 0,
            "ollama": 0
        }

        logger.info(f"CommercialAIProvider initialized - Claude: {bool(self.anthropic_key)}, "
                   f"OpenAI: {bool(self.openai_key)}, Google: {bool(self.google_key)}")

    async def generate(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: int = 2048,
        prefer_model: Optional[AIModel] = None,
        **kwargs
    ) -> Dict[str, Any]:
        """
        Gera texto usando modelo comercial (com fallback)

        Args:
            prompt: Prompt do usuário
            system_prompt: System prompt (opcional)
            temperature: Criatividade (0-2)
            max_tokens: Máximo de tokens
            prefer_model: Modelo preferido (None = auto)

        Returns:
            {
                "text": str,
                "model": str,
                "provider": str,
                "tokens_used": int,
                "cost_usd": float
            }
        """
        # Se modelo específico foi solicitado
        if prefer_model:
            return await self._generate_with_model(
                prefer_model, prompt, system_prompt, temperature, max_tokens
            )

        # Estratégia padrão: Claude → GPT-4 → Gemini → Ollama

        # 1. Tenta Claude (melhor para análise científica)
        if self.anthropic_key:
            try:
                result = await self._generate_claude(
                    prompt, system_prompt, temperature, max_tokens
                )
                self.usage_stats["claude"] += 1
                return result
            except Exception as e:
                logger.warning(f"Claude failed, trying GPT-4: {e}")

        # 2. Tenta GPT-4 (fallback rápido)
        if self.openai_key:
            try:
                result = await self._generate_openai(
                    prompt, system_prompt, temperature, max_tokens, model="gpt-4-turbo-preview"
                )
                self.usage_stats["gpt4"] += 1
                return result
            except Exception as e:
                logger.warning(f"GPT-4 failed, trying Gemini: {e}")

        # 3. Tenta Gemini (fallback secundário)
        if self.google_key:
            try:
                result = await self._generate_gemini(
                    prompt, system_prompt, temperature, max_tokens
                )
                self.usage_stats["gemini"] += 1
                return result
            except Exception as e:
                logger.warning(f"Gemini failed, falling back to Ollama: {e}")

        # 4. Último recurso: Ollama local
        try:
            result = await self._generate_ollama(
                prompt, system_prompt, temperature, max_tokens
            )
            self.usage_stats["ollama"] += 1
            return result
        except Exception as e:
            logger.error(f"All providers failed: {e}")
            raise RuntimeError("All AI providers failed")

    async def _generate_claude(
        self,
        prompt: str,
        system_prompt: Optional[str],
        temperature: float,
        max_tokens: int
    ) -> Dict[str, Any]:
        """Gera com Claude (Anthropic)"""
        if not self.client:
            raise RuntimeError("HTTP client not available")

        headers = {
            "x-api-key": self.anthropic_key,
            "anthropic-version": "2023-06-01",
            "content-type": "application/json"
        }

        payload = {
            "model": AIModel.CLAUDE_SONNET.value,
            "max_tokens": max_tokens,
            "temperature": temperature,
            "messages": [
                {"role": "user", "content": prompt}
            ]
        }

        if system_prompt:
            payload["system"] = system_prompt

        response = await self.client.post(
            self.anthropic_url,
            headers=headers,
            json=payload
        )
        response.raise_for_status()

        data = response.json()
        text = data["content"][0]["text"]
        tokens_used = data["usage"]["input_tokens"] + data["usage"]["output_tokens"]

        # Custo Claude Sonnet: $3/1M input, $15/1M output
        cost = (data["usage"]["input_tokens"] / 1_000_000 * 3.0 +
                data["usage"]["output_tokens"] / 1_000_000 * 15.0)

        return {
            "text": text,
            "model": AIModel.CLAUDE_SONNET.value,
            "provider": "anthropic",
            "tokens_used": tokens_used,
            "cost_usd": cost
        }

    async def _generate_openai(
        self,
        prompt: str,
        system_prompt: Optional[str],
        temperature: float,
        max_tokens: int,
        model: str = "gpt-4-turbo-preview"
    ) -> Dict[str, Any]:
        """Gera com GPT-4 (OpenAI)"""
        if not self.client:
            raise RuntimeError("HTTP client not available")

        headers = {
            "Authorization": f"Bearer {self.openai_key}",
            "Content-Type": "application/json"
        }

        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})

        payload = {
            "model": model,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens
        }

        response = await self.client.post(
            self.openai_url,
            headers=headers,
            json=payload
        )
        response.raise_for_status()

        data = response.json()
        text = data["choices"][0]["message"]["content"]
        tokens_used = data["usage"]["total_tokens"]

        # Custo GPT-4 Turbo: $10/1M input, $30/1M output
        cost = (data["usage"]["prompt_tokens"] / 1_000_000 * 10.0 +
                data["usage"]["completion_tokens"] / 1_000_000 * 30.0)

        return {
            "text": text,
            "model": model,
            "provider": "openai",
            "tokens_used": tokens_used,
            "cost_usd": cost
        }

    async def _generate_gemini(
        self,
        prompt: str,
        system_prompt: Optional[str],
        temperature: float,
        max_tokens: int
    ) -> Dict[str, Any]:
        """Gera com Gemini (Google Vertex AI)"""
        from ..config.runtime_flags import vertex_ai_enabled

        if not vertex_ai_enabled():
            raise RuntimeError("Gemini / Vertex AI disabled. Set ENABLE_VERTEX_AI=true to enable.")

        try:
            from google.cloud import aiplatform
            from vertexai.preview.generative_models import GenerativeModel

            project = os.getenv("GCP_PROJECT_ID", "pcs-helio")
            location = os.getenv("GCP_REGION", "us-central1")

            aiplatform.init(project=project, location=location)

            model = GenerativeModel(AIModel.GEMINI_PRO.value)

            full_prompt = prompt
            if system_prompt:
                full_prompt = f"{system_prompt}\n\n{prompt}"

            response = model.generate_content(
                full_prompt,
                generation_config={
                    "temperature": temperature,
                    "max_output_tokens": max_tokens,
                }
            )

            text = response.text
            tokens_used = response.usage_metadata.total_token_count if hasattr(response, 'usage_metadata') else 0

            # Custo Gemini Pro: $0.5/1M input, $1.5/1M output
            cost = tokens_used / 1_000_000 * 1.0  # Estimativa média

            return {
                "text": text,
                "model": AIModel.GEMINI_PRO.value,
                "provider": "google_vertex",
                "tokens_used": tokens_used,
                "cost_usd": cost
            }

        except Exception as e:
            logger.error(f"Gemini error: {e}")
            raise

    async def _generate_ollama(
        self,
        prompt: str,
        system_prompt: Optional[str],
        temperature: float,
        max_tokens: int
    ) -> Dict[str, Any]:
        """Gera com Ollama local (fallback)"""
        if not self.client:
            raise RuntimeError("HTTP client not available")

        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})

        payload = {
            "model": AIModel.LLAMA31_70B.value,
            "messages": messages,
            "stream": False,
            "options": {
                "temperature": temperature,
                "num_predict": max_tokens
            }
        }

        response = await self.client.post(
            f"{self.ollama_url}/api/chat",
            json=payload,
            timeout=180.0  # Ollama pode ser lento
        )
        response.raise_for_status()

        data = response.json()
        text = data["message"]["content"]

        return {
            "text": text,
            "model": AIModel.LLAMA31_70B.value,
            "provider": "ollama",
            "tokens_used": 0,  # Ollama não reporta tokens
            "cost_usd": 0.0  # Local = grátis
        }

    async def _generate_with_model(
        self,
        model: AIModel,
        prompt: str,
        system_prompt: Optional[str],
        temperature: float,
        max_tokens: int
    ) -> Dict[str, Any]:
        """Gera com modelo específico"""
        if model in [AIModel.CLAUDE_OPUS, AIModel.CLAUDE_SONNET, AIModel.CLAUDE_HAIKU]:
            return await self._generate_claude(prompt, system_prompt, temperature, max_tokens)
        elif model in [AIModel.GPT4, AIModel.GPT4_TURBO, AIModel.GPT35_TURBO]:
            return await self._generate_openai(prompt, system_prompt, temperature, max_tokens, model.value)
        elif model in [AIModel.GEMINI_PRO, AIModel.GEMINI_FLASH]:
            return await self._generate_gemini(prompt, system_prompt, temperature, max_tokens)
        else:  # Ollama models
            return await self._generate_ollama(prompt, system_prompt, temperature, max_tokens)

    def get_stats(self) -> Dict[str, Any]:
        """Retorna estatísticas de uso"""
        total = sum(self.usage_stats.values())
        return {
            "total_requests": total,
            "by_provider": self.usage_stats.copy(),
            "available_providers": {
                "claude": bool(self.anthropic_key),
                "openai": bool(self.openai_key),
                "gemini": bool(self.google_key),
                "ollama": True  # Sempre disponível local
            }
        }

    async def close(self):
        """Fecha cliente HTTP"""
        if self.client:
            await self.client.aclose()


# Singleton global
_commercial_ai_provider: Optional[CommercialAIProvider] = None


def get_commercial_ai_provider() -> CommercialAIProvider:
    """Obtém instância singleton do provider comercial"""
    global _commercial_ai_provider

    if _commercial_ai_provider is None:
        _commercial_ai_provider = CommercialAIProvider()

    return _commercial_ai_provider
