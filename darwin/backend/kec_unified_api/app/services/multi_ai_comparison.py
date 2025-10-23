"""
DARWIN Multi-AI Comparison Service
Comparação de respostas entre Anthropic, OpenAI e Google
"""

import asyncio
import json
import logging
import os
import time
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional
from uuid import uuid4

from ..models.multi_ai_models import AIProvider, AIModel

logger = logging.getLogger(__name__)


class AIProviderClient:
    """Cliente base para provedores de AI."""

    def __init__(self, provider: AIProvider, api_key: Optional[str] = None):
        self.provider = provider
        self.api_key = api_key
        self.enabled = bool(api_key)

    async def generate(
        self,
        prompt: str,
        model: str,
        temperature: float = 0.7,
        max_tokens: int = 1024,
        system_prompt: Optional[str] = None
    ) -> Dict[str, Any]:
        """Gera resposta (implementado por subclasses)."""
        raise NotImplementedError


class AnthropicClient(AIProviderClient):
    """Cliente para Anthropic (Claude)."""

    def __init__(self, api_key: Optional[str] = None):
        super().__init__(AIProvider.CLAUDE, api_key or os.getenv("ANTHROPIC_API_KEY"))

    async def generate(
        self,
        prompt: str,
        model: str = "claude-3-5-sonnet-20241022",
        temperature: float = 0.7,
        max_tokens: int = 1024,
        system_prompt: Optional[str] = None
    ) -> Dict[str, Any]:
        """Gera resposta usando Claude."""
        if not self.enabled:
            return {
                "error": "Anthropic API key not configured",
                "content": None,
                "tokens": 0,
                "cost": 0.0
            }

        try:
            import anthropic

            client = anthropic.Anthropic(api_key=self.api_key)

            start_time = time.time()

            messages = [{"role": "user", "content": prompt}]

            kwargs = {
                "model": model,
                "max_tokens": max_tokens,
                "temperature": temperature,
                "messages": messages
            }

            if system_prompt:
                kwargs["system"] = system_prompt

            response = client.messages.create(**kwargs)

            latency_ms = (time.time() - start_time) * 1000

            # Calculate cost (approximate)
            input_tokens = response.usage.input_tokens
            output_tokens = response.usage.output_tokens
            total_tokens = input_tokens + output_tokens

            # Claude 3.5 Sonnet pricing (aproximado)
            cost_per_1k_input = 0.003
            cost_per_1k_output = 0.015
            cost = (input_tokens / 1000 * cost_per_1k_input) + (output_tokens / 1000 * cost_per_1k_output)

            return {
                "content": response.content[0].text,
                "tokens": total_tokens,
                "cost": cost,
                "latency_ms": latency_ms,
                "model": model,
                "metadata": {
                    "input_tokens": input_tokens,
                    "output_tokens": output_tokens,
                    "stop_reason": response.stop_reason
                }
            }

        except Exception as e:
            logger.error(f"Anthropic API error: {e}")
            return {
                "error": str(e),
                "content": None,
                "tokens": 0,
                "cost": 0.0
            }


class OpenAIClient(AIProviderClient):
    """Cliente para OpenAI (GPT)."""

    def __init__(self, api_key: Optional[str] = None):
        super().__init__(AIProvider.CHATGPT, api_key or os.getenv("OPENAI_API_KEY"))

    async def generate(
        self,
        prompt: str,
        model: str = "gpt-4-turbo-preview",
        temperature: float = 0.7,
        max_tokens: int = 1024,
        system_prompt: Optional[str] = None
    ) -> Dict[str, Any]:
        """Gera resposta usando GPT."""
        if not self.enabled:
            return {
                "error": "OpenAI API key not configured",
                "content": None,
                "tokens": 0,
                "cost": 0.0
            }

        try:
            import openai

            client = openai.OpenAI(api_key=self.api_key)

            start_time = time.time()

            messages = []
            if system_prompt:
                messages.append({"role": "system", "content": system_prompt})
            messages.append({"role": "user", "content": prompt})

            response = client.chat.completions.create(
                model=model,
                messages=messages,
                temperature=temperature,
                max_tokens=max_tokens
            )

            latency_ms = (time.time() - start_time) * 1000

            # Calculate cost (approximate)
            total_tokens = response.usage.total_tokens
            prompt_tokens = response.usage.prompt_tokens
            completion_tokens = response.usage.completion_tokens

            # GPT-4 Turbo pricing (aproximado)
            cost_per_1k_input = 0.01
            cost_per_1k_output = 0.03
            cost = (prompt_tokens / 1000 * cost_per_1k_input) + (completion_tokens / 1000 * cost_per_1k_output)

            return {
                "content": response.choices[0].message.content,
                "tokens": total_tokens,
                "cost": cost,
                "latency_ms": latency_ms,
                "model": model,
                "metadata": {
                    "prompt_tokens": prompt_tokens,
                    "completion_tokens": completion_tokens,
                    "finish_reason": response.choices[0].finish_reason
                }
            }

        except Exception as e:
            logger.error(f"OpenAI API error: {e}")
            return {
                "error": str(e),
                "content": None,
                "tokens": 0,
                "cost": 0.0
            }


class GoogleClient(AIProviderClient):
    """Cliente para Google (Gemini)."""

    def __init__(self, api_key: Optional[str] = None):
        super().__init__(AIProvider.GEMINI, api_key or os.getenv("GOOGLE_API_KEY"))
        # Gemini doesn't strictly require API key for some models
        if not self.api_key:
            self.enabled = False

    async def generate(
        self,
        prompt: str,
        model: str = "gemini-1.5-pro",
        temperature: float = 0.7,
        max_tokens: int = 1024,
        system_prompt: Optional[str] = None
    ) -> Dict[str, Any]:
        """Gera resposta usando Gemini."""
        if not self.enabled:
            return {
                "error": "Google API key not configured",
                "content": None,
                "tokens": 0,
                "cost": 0.0
            }

        try:
            import google.generativeai as genai

            genai.configure(api_key=self.api_key)

            start_time = time.time()

            model_instance = genai.GenerativeModel(model)

            # Combine system prompt with user prompt if provided
            full_prompt = prompt
            if system_prompt:
                full_prompt = f"{system_prompt}\n\n{prompt}"

            response = model_instance.generate_content(
                full_prompt,
                generation_config={
                    "temperature": temperature,
                    "max_output_tokens": max_tokens,
                }
            )

            latency_ms = (time.time() - start_time) * 1000

            # Calculate cost (approximate)
            # Gemini 1.5 Pro pricing (aproximado)
            cost_per_1k = 0.00035  # Very cheap
            estimated_tokens = len(prompt.split()) + len(response.text.split())
            cost = estimated_tokens / 1000 * cost_per_1k

            return {
                "content": response.text,
                "tokens": estimated_tokens,  # Estimated
                "cost": cost,
                "latency_ms": latency_ms,
                "model": model,
                "metadata": {
                    "finish_reason": response.candidates[0].finish_reason.name if response.candidates else "unknown"
                }
            }

        except Exception as e:
            logger.error(f"Google API error: {e}")
            return {
                "error": str(e),
                "content": None,
                "tokens": 0,
                "cost": 0.0
            }


class OllamaClient:
    """Cliente para Ollama (LLMs locais)."""

    def __init__(self):
        # Ollama doesn't need API key - it's local
        self.provider = "ollama"  # String instead of enum
        self.api_key = "local"
        self.enabled = True  # Always enabled if Ollama is running
        self.base_url = os.getenv("OLLAMA_URL", "http://localhost:11434")

    async def generate(
        self,
        prompt: str,
        model: str = "llama3",
        temperature: float = 0.7,
        max_tokens: int = 1024,
        system_prompt: Optional[str] = None
    ) -> Dict[str, Any]:
        """Gera resposta usando Ollama."""
        try:
            import httpx

            start_time = time.time()

            # Prepare messages
            messages = []
            if system_prompt:
                messages.append({"role": "system", "content": system_prompt})
            messages.append({"role": "user", "content": prompt})

            async with httpx.AsyncClient(timeout=60.0) as client:
                response = await client.post(
                    f"{self.base_url}/api/chat",
                    json={
                        "model": model,
                        "messages": messages,
                        "options": {
                            "temperature": temperature,
                            "num_predict": max_tokens
                        }
                    }
                )
                response.raise_for_status()
                data = response.json()

            latency_ms = (time.time() - start_time) * 1000

            # Ollama is free (local)
            cost = 0.0

            # Extract response
            content = data.get("message", {}).get("content", "")
            estimated_tokens = len(content.split()) + len(prompt.split())

            return {
                "content": content,
                "tokens": estimated_tokens,
                "cost": cost,
                "latency_ms": latency_ms,
                "model": model,
                "metadata": {
                    "local": True,
                    "ollama_model": model,
                    "done": data.get("done", False)
                }
            }

        except Exception as e:
            logger.error(f"Ollama API error: {e}")
            return {
                "error": str(e),
                "content": None,
                "tokens": 0,
                "cost": 0.0
            }


class MultiAIComparisonService:
    """Serviço para comparar respostas entre múltiplos provedores."""

    def __init__(self):
        # Initialize clients
        self.anthropic = AnthropicClient()
        self.openai = OpenAIClient()
        self.google = GoogleClient()
        self.ollama = OllamaClient()

        self.clients = {
            AIProvider.CLAUDE: self.anthropic,
            AIProvider.CHATGPT: self.openai,
            AIProvider.GEMINI: self.google,
            "ollama": self.ollama  # String key for ollama
        }

        # Stats
        self.total_requests = 0
        self.requests_by_provider: Dict[str, int] = {}
        self.total_tokens = 0
        self.total_cost = 0.0
        self.debates_history: List[Dict[str, Any]] = []
        storage_dir = Path(__file__).resolve().parents[2] / "storage"
        storage_dir.mkdir(parents=True, exist_ok=True)
        self.history_path = storage_dir / "multi_ai_debates.json"
        self._load_history()

        logger.info("🤖 MultiAIComparisonService initialized")

    async def compare(
        self,
        prompt: str,
        providers: Optional[List[AIProvider]] = None,
        temperature: float = 0.7,
        max_tokens: int = 1024,
        system_prompt: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Compara respostas de múltiplos provedores em paralelo.
        """
        # Default to all available providers
        if providers is None:
            providers = [p for p in AIProvider if self.clients[p].enabled]

        if not providers:
            return {
                "error": "No AI providers configured",
                "responses": [],
                "comparison": {}
            }

        # Execute in parallel
        tasks = []
        for provider in providers:
            client = self.clients[provider]
            model = self._get_default_model(provider)
            task = client.generate(prompt, model, temperature, max_tokens, system_prompt)
            tasks.append((provider, task))

        results = await asyncio.gather(*[t[1] for t in tasks], return_exceptions=True)

        # Process results
        responses = []
        total_cost = 0.0
        total_latency = 0.0

        for (provider, _), result in zip(tasks, results):
            if isinstance(result, Exception):
                logger.error(f"Provider {provider.value} failed: {result}")
                continue

            if result.get("content"):
                responses.append({
                    "provider": provider.value,
                    "model": result["model"],
                    "content": result["content"],
                    "tokens": result.get("tokens", 0),
                    "cost_usd": result.get("cost", 0.0),
                    "latency_ms": result.get("latency_ms", 0.0),
                    "metadata": result.get("metadata", {})
                })

                total_cost += result.get("cost", 0.0)
                total_latency += result.get("latency_ms", 0.0)

                # Update stats
                self.requests_by_provider[provider.value] = self.requests_by_provider.get(provider.value, 0) + 1
                self.total_tokens += result.get("tokens", 0)

        self.total_requests += 1
        self.total_cost += total_cost

        # Determine winner (longest response as simple heuristic)
        winner = None
        if responses:
            winner = max(responses, key=lambda r: len(r["content"]))["provider"]

        return {
            "prompt": prompt,
            "responses": responses,
            "comparison": {
                "total_cost_usd": total_cost,
                "total_latency_ms": total_latency,
                "avg_latency_ms": total_latency / len(responses) if responses else 0,
                "winner": winner,
                "num_providers": len(responses)
            }
        }

    def _get_default_model(self, provider) -> str:
        """Retorna modelo padrão para cada provedor."""
        defaults = {
            "claude": "claude-3-5-sonnet-20241022",
            "chatgpt": "gpt-4-turbo-preview",
            "gemini": "gemini-1.5-pro",
            "ollama": "llama3",
        }
        if hasattr(provider, "value"):
            key = provider.value
        else:
            key = str(provider)
        key = key.lower().split(".")[-1]
        return defaults.get(key, defaults.get("ollama", ""))

    def _provider_identifier(self, provider) -> str:
        return provider.value if hasattr(provider, "value") else str(provider)

    def _resolve_provider(self, identifier: str):
        normalized = identifier.lower().split(".")[-1]
        for key in self.clients.keys():
            key_id = self._provider_identifier(key).lower().split(".")[-1]
            if key_id == normalized:
                return key
        raise KeyError(f"Provider {identifier} not recognised")

    async def debate(
        self,
        topic: str,
        rounds: int = 2,
        providers: Optional[List] = None,
        temperature: float = 0.8,
        continue_from: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """Cria (ou continua) um debate entre múltiplos LLMs sobre um tema."""
        rounds = max(rounds, 1)

        if continue_from:
            debate_id = continue_from.get("id")
            debate_history = list(continue_from.get("debate_history", []))
            base_round = max((entry.get("round", 0) for entry in debate_history), default=0)
            participants_identifiers = continue_from.get("participants", [])
            providers_list = [self._resolve_provider(identifier) for identifier in participants_identifiers]
            latest_responses = {
                entry.get("provider"): entry.get("content", "")
                for entry in debate_history
                if entry.get("provider")
            }
            created_at = continue_from.get("created_at", datetime.utcnow().isoformat())
            new_entry = False
        else:
            debate_history: List[Dict[str, Any]] = []
            base_round = 0
            raw_providers = providers or [p for p in self.clients.keys() if self.clients[p].enabled]
            providers_list = [self._resolve_provider(self._provider_identifier(p)) for p in raw_providers]
            latest_responses = {}
            debate_id = f"deb_{uuid4().hex[:10]}"
            created_at = datetime.utcnow().isoformat()
            new_entry = True

        if len(providers_list) < 2:
            return {
                "error": "Need at least 2 providers for a debate",
                "debate_history": debate_history,
                "total_exchanges": len(debate_history),
            }

        participant_labels = [self._provider_identifier(p) for p in providers_list]
        logger.info("🎭 Debate topic=%s | participants=%s", topic, participant_labels)

        # Initial round only for new debates
        if new_entry:
            initial_prompt = (
                f"You are participating in a multi-AI debate. Topic: {topic}\n\n"
                "Provide your initial position on this topic (2-3 paragraphs)."
            )
            tasks = []
            for provider in providers_list:
                client = self.clients[provider]
                model = self._get_default_model(provider)
                tasks.append(client.generate(initial_prompt, model, temperature, 800))

            results = await asyncio.gather(*tasks, return_exceptions=True)

            for provider, result in zip(providers_list, results):
                provider_id = self._provider_identifier(provider)
                if isinstance(result, Exception) or not result.get("content"):
                    logger.error("Provider %s failed in initial round: %s", provider_id, result)
                    continue

                content = result["content"]
                latest_responses[provider_id] = content
                debate_history.append(
                    {
                        "round": 1,
                        "provider": provider_id,
                        "model": result.get("model"),
                        "content": content,
                        "type": "initial_position",
                        "timestamp": datetime.utcnow().isoformat(),
                    }
                )

            base_round = 1

        additional_rounds = rounds if continue_from else max(0, rounds - 1)
        for step in range(additional_rounds):
            round_number = base_round + step + 1

            context_lines = [f"Debate Topic: {topic}", "", "Previous responses from other AIs:"]
            for provider_id, response in latest_responses.items():
                context_lines.append(f"--- {provider_id.upper()} ---")
                context_lines.append(response)
                context_lines.append("")
            context = "\n".join(context_lines)

            round_tasks = []
            for provider in providers_list:
                client = self.clients[provider]
                model = self._get_default_model(provider)
                round_prompt = (
                    f"{context}\nNow, respond to the other AIs' positions. "
                    "You can agree, disagree, or add new insights (2-3 paragraphs)."
                )
                round_tasks.append(client.generate(round_prompt, model, temperature, 800))

            round_results = await asyncio.gather(*round_tasks, return_exceptions=True)

            for provider, result in zip(providers_list, round_results):
                provider_id = self._provider_identifier(provider)
                if isinstance(result, Exception) or not result.get("content"):
                    logger.error("Provider %s failed in round %s: %s", provider_id, round_number, result)
                    continue

                content = result["content"]
                latest_responses[provider_id] = content
                debate_history.append(
                    {
                        "round": round_number,
                        "provider": provider_id,
                        "model": result.get("model"),
                        "content": content,
                        "type": "response",
                        "timestamp": datetime.utcnow().isoformat(),
                    }
                )

        updated_entry = {
            "id": debate_id,
            "topic": topic,
            "rounds": base_round + additional_rounds,
            "participants": participant_labels,
            "debate_history": debate_history,
            "total_exchanges": len(debate_history),
            "created_at": created_at,
            "temperature": temperature,
        }

        if new_entry:
            self.debates_history.append(updated_entry)
        else:
            for idx, entry in enumerate(self.debates_history):
                if entry.get("id") == debate_id:
                    self.debates_history[idx] = updated_entry
                    break

        await self._save_history()
        return updated_entry

    def get_stats(self) -> Dict[str, Any]:
        """Retorna estatísticas de uso."""
        available_providers = []
        for p in self.clients.keys():
            if self.clients[p].enabled:
                if hasattr(p, 'value'):
                    available_providers.append(p.value)
                else:
                    available_providers.append(str(p))

        providers_status = {}
        for p in self.clients.keys():
            key = p.value if hasattr(p, 'value') else str(p)
            providers_status[key] = {
                "enabled": self.clients[p].enabled,
                "api_key_configured": bool(self.clients[p].api_key)
            }

        return {
            "total_requests": self.total_requests,
            "requests_by_provider": self.requests_by_provider,
            "total_tokens": self.total_tokens,
            "total_cost_usd": self.total_cost,
            "available_providers": available_providers,
            "providers_status": providers_status
        }

    def _load_history(self):
        if self.history_path.exists():
            try:
                with self.history_path.open("r", encoding="utf-8") as f:
                    self.debates_history = json.load(f)
            except Exception as exc:
                logger.warning("Could not load debate history: %s", exc)
                self.debates_history = []

    async def _save_history(self):
        try:
            data = self.debates_history[-200:]  # keep last 200 debates
            serialized = json.dumps(data, indent=2, ensure_ascii=False)
            await asyncio.to_thread(
                self.history_path.write_text,
                serialized,
                encoding="utf-8",
            )
        except Exception as exc:
            logger.warning("Failed to persist debate history: %s", exc)


# Global singleton
_multi_ai_service: Optional[MultiAIComparisonService] = None


def get_multi_ai_service() -> MultiAIComparisonService:
    """Retorna instância singleton do MultiAIComparisonService."""
    global _multi_ai_service
    if _multi_ai_service is None:
        _multi_ai_service = MultiAIComparisonService()
    return _multi_ai_service
