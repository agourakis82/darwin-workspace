"""Ollama Client - Integração Modelos Locais para DARWIN

🤖 OLLAMA CLIENT REVOLUTIONARY SYSTEM
Cliente épico para integração completa com Ollama local models:
- Qwen2.5-Coder para code generation expertise
- Llama3.1 para general intelligence
- Custom fine-tuned biomaterials models
- Custom medical/pharmacology specialists
- Local model orchestration

Technology: Ollama + Local Fine-Tuning + Custom Models + AutoGen Integration
"""

import inspect
from datetime import datetime, timezone
from threading import Lock
from typing import Any, Dict, List, Optional
from dataclasses import dataclass, field
from enum import Enum

from ..core.logging import get_logger

logger = get_logger("darwin.ollama_client")

# Importações para Ollama
try:
    import httpx
    HTTPX_AVAILABLE = True
    logger.info("🤖 HTTPx loaded - Ollama Client Ready!")
except ImportError as e:
    logger.warning(f"HTTPx não disponível: {e}")
    HTTPX_AVAILABLE = False


class OllamaModel(str, Enum):
    """Modelos disponíveis no Ollama."""
    # Base Models Installed
    QWEN_CODER = "qwen2.5-coder:7b-instruct-q4_0"
    QWEN_CODER_7B = "qwen2.5-coder:7b-instruct-q4_0"  # alias for backward compatibility
    LLAMA3_1_8B = "llama3.1:8b-instruct-q4_0"

    # Custom DARWIN Models (a serem criados)
    DARWIN_BIOMATERIALS_LOCAL = "darwin-biomaterials-local"
    DARWIN_MEDICAL_LOCAL = "darwin-medical-local"
    DARWIN_PHARMACOLOGY_LOCAL = "darwin-pharmacology-local"
    DARWIN_QUANTUM_LOCAL = "darwin-quantum-local"
    DARWIN_PHILOSOPHY_LOCAL = "darwin-philosophy-local"
    DARWIN_MATHEMATICS_LOCAL = "darwin-mathematics-local"


@dataclass
class OllamaConfig:
    """Configuração Ollama."""
    base_url: str = "http://localhost:11434"
    timeout: float = 120.0
    temperature: float = 0.7
    top_p: float = 0.9
    top_k: int = 40
    num_ctx: int = 8192  # Context window
    num_predict: int = 512
    repeat_penalty: float = 1.1
    default_model: OllamaModel = OllamaModel.LLAMA3_1_8B

    def __post_init__(self):
        # Maintain backward compatibility with previous max_tokens attribute
        self.max_tokens = self.num_predict


@dataclass
class OllamaResponse:
    """Estrutura de resposta dos modelos Ollama."""
    success: bool
    content: str
    model_used: str
    tokens_used: int
    response_time_ms: float
    timestamp: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    prompt_eval_count: int = 0
    eval_count: int = 0
    error_message: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)

    def __post_init__(self):
        # Ensure metadata always contains basic counters for downstream consumers
        if "prompt_eval_count" not in self.metadata:
            self.metadata["prompt_eval_count"] = self.prompt_eval_count
        else:
            self.prompt_eval_count = self.metadata.get("prompt_eval_count", self.prompt_eval_count)

        if "eval_count" not in self.metadata:
            self.metadata["eval_count"] = self.eval_count
        else:
            self.eval_count = self.metadata.get("eval_count", self.eval_count)


class OllamaClient:
    """
    🤖 OLLAMA CLIENT REVOLUTIONARY

    Cliente completo para Ollama local models with:
    - Qwen2.5-Coder integration para code generation
    - Llama3.1 para general intelligence
    - Custom DARWIN specialized models
    - Local model orchestration
    - Performance tracking and optimization
    """

    _instance: Optional["OllamaClient"] = None
    _instance_lock: Lock = Lock()

    def __init__(self, config: Optional[OllamaConfig] = None):
        self.config = config or OllamaConfig()
        self.base_url = self.config.base_url
        self.is_initialized = False
        self.initialized = False  # alias used by some callers/tests
        self.offline_mode = False
        self.available_models: Dict[str, Any] = {}

        # HTTP client para requests
        self.http_client: Optional[httpx.AsyncClient] = None

        # Model performance tracking
        self.model_metrics = {
            "total_requests": 0,
            "successful_responses": 0,
            "average_response_time": 0.0,
            "model_usage": {},
            "error_count": 0,
            "total_tokens_generated": 0
        }

        logger.info(f"🤖 Ollama Client created: {self.base_url}")

    @classmethod
    def get_instance(cls, config: Optional[OllamaConfig] = None) -> "OllamaClient":
        """
        Retorna (ou cria) instância singleton do cliente.
        """
        if cls._instance is None:
            with cls._instance_lock:
                if cls._instance is None:
                    cls._instance = cls(config=config)
                    logger.info("✅ Ollama Client singleton created")
        elif config and config != cls._instance.config:
            cls._instance.config = config
            cls._instance.base_url = config.base_url
            logger.info("🔁 Ollama Client singleton configuration updated")

        return cls._instance

    async def initialize(self):
        """Inicializa client Ollama."""
        if self.is_initialized:
            return

        logger.info("🤖 Inicializando Ollama Client...")

        if not HTTPX_AVAILABLE:
            raise RuntimeError("HTTPx não disponível - necessário para Ollama")

        # Setup HTTP client
        timeout_config = httpx.Timeout(
            self.config.timeout,
            connect=min(5.0, float(self.config.timeout)),
            read=self.config.timeout,
            write=self.config.timeout,
            pool=self.config.timeout
        )

        self.http_client = httpx.AsyncClient(
            base_url=self.config.base_url,
            timeout=timeout_config,
            limits=httpx.Limits(max_keepalive_connections=10)
        )

        self.base_url = self.config.base_url

        # Verificar se Ollama está rodando, mas sem falhar em ambiente offline
        status_ok = await self._check_ollama_status()
        if not status_ok:
            self.offline_mode = True
            logger.warning("⚠️ Ollama não parece estar rodando - usando modo offline com modelos padrão")

        # Descobrir modelos disponíveis (usa fallback se offline)
        await self._discover_available_models()
        await self._verify_darwin_custom_models()

        self.is_initialized = True
        self.initialized = True
        logger.info("✅ Ollama Client initialized successfully!")

    async def _check_ollama_status(self) -> bool:
        """Verifica se Ollama está rodando."""
        if not self.http_client:
            return False

        try:
            response = await self.http_client.get("/api/version")
            if response.status_code == 200:
                version_info = response.json()
                logger.info(f"✅ Ollama running: version {version_info.get('version', 'unknown')}")
                return True

            logger.warning(f"Ollama status check failed: {response.status_code}")
        except httpx.ConnectError:
            logger.warning("Ollama não está rodando. Execute: ollama serve")
        except Exception as e:
            logger.warning(f"Ollama status check error: {e}")

        return False

    async def _discover_available_models(self):
        """Descobre modelos disponíveis no Ollama."""
        try:
            response = await self.http_client.get("/api/tags")

            if response.status_code != 200:
                raise RuntimeError(f"Failed to list models: {response.status_code}")

            models_data = response.json()
            models_list = models_data.get("models", [])

            for model in models_list:
                model_name = model.get("name", "unknown")
                model_size = model.get("size", 0)
                modified = model.get("modified_at", "")

                self.available_models[model_name] = {
                    "available": True,
                    "size_gb": round(model_size / (1024**3), 2),
                    "modified": modified,
                    "type": self._classify_model_type(model_name)
                }

            logger.info(f"🔍 Discovered {len(self.available_models)} available models:")
            for name, info in self.available_models.items():
                logger.info(f"  - {name}: {info['size_gb']}GB ({info['type']})")

        except Exception as e:
            logger.error(f"Model discovery error: {e}")
            # Default models se falhar
            self.available_models = {
                OllamaModel.QWEN_CODER.value: {"available": True, "type": "code"},
                OllamaModel.LLAMA3_1_8B.value: {"available": True, "type": "general"}
            }

            for custom in [
                OllamaModel.DARWIN_BIOMATERIALS_LOCAL,
                OllamaModel.DARWIN_MEDICAL_LOCAL,
                OllamaModel.DARWIN_PHARMACOLOGY_LOCAL,
                OllamaModel.DARWIN_QUANTUM_LOCAL,
                OllamaModel.DARWIN_PHILOSOPHY_LOCAL,
                OllamaModel.DARWIN_MATHEMATICS_LOCAL
            ]:
                self.available_models.setdefault(
                    custom.value,
                    {"available": False, "type": self._classify_model_type(custom.value)}
                )

    def _classify_model_type(self, model_name: str) -> str:
        """Classifica tipo do modelo baseado no nome."""
        if "darwin-biomaterials" in model_name:
            return "biomaterials_specialist"
        elif "darwin-medical" in model_name:
            return "medical_specialist"
        elif "darwin-pharmaco" in model_name:
            return "pharmacology_specialist"
        elif "darwin-quantum" in model_name:
            return "quantum_specialist"
        elif "darwin-philosophy" in model_name:
            return "philosophy_specialist"
        elif "darwin-mathematics" in model_name:
            return "mathematics_specialist"
        elif "coder" in model_name:
            return "code_generation"
        elif "llama" in model_name:
            return "general_intelligence"
        else:
            return "unknown"

    async def _verify_darwin_custom_models(self):
        """Verifica modelos custom DARWIN."""
        darwin_models = [
            OllamaModel.DARWIN_BIOMATERIALS_LOCAL,
            OllamaModel.DARWIN_MEDICAL_LOCAL,
            OllamaModel.DARWIN_PHARMACOLOGY_LOCAL,
            OllamaModel.DARWIN_QUANTUM_LOCAL,
            OllamaModel.DARWIN_PHILOSOPHY_LOCAL,
            OllamaModel.DARWIN_MATHEMATICS_LOCAL
        ]

        for model in darwin_models:
            if model.value in self.available_models:
                logger.info(f"✅ DARWIN custom model found: {model.value}")
            else:
                logger.info(f"⏳ DARWIN custom model not yet created: {model.value}")

    async def list_models(self) -> List[str]:
        """Lista modelos disponíveis (com fallback offline)."""
        if not self.http_client:
            return list(self.available_models.keys())

        try:
            response = await self.http_client.get("/api/tags")
            if response.status_code == 200:
                data = response.json()
                models = [
                    model.get("name")
                    for model in data.get("models", [])
                    if model.get("name")
                ]
                for name in models:
                    self.available_models.setdefault(
                        name,
                        {
                            "available": True,
                            "type": self._classify_model_type(name)
                        }
                    )
                return models

            logger.warning(f"Failed to list models via API: {response.status_code}")
        except Exception as e:
            logger.warning(f"Model list retrieval failed, using cached data: {e}")

        return list(self.available_models.keys())

    async def model_exists(self, model_name: str) -> bool:
        """Verifica se um modelo existe no Ollama."""
        models = self.list_models()
        if inspect.isawaitable(models):
            models = await models
        return model_name in models

    async def generate_text(
        self,
        prompt: str,
        model: OllamaModel = OllamaModel.LLAMA3_1_8B,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
        system_prompt: Optional[str] = None,
        context: Optional[str] = None,
        stream: bool = False
    ) -> OllamaResponse:
        """
        🎯 GERAÇÃO DE TEXTO OLLAMA

        Gera texto usando modelos Ollama locais com suporte a especialistas DARWIN.
        Retorna sempre um OllamaResponse indicando sucesso ou falha (não levanta exceção).
        """
        if not self.is_initialized:
            raise RuntimeError("Ollama Client não está inicializado")

        start_time = datetime.now(timezone.utc)
        def elapsed_ms() -> float:
            return max((datetime.now(timezone.utc) - start_time).total_seconds() * 1000, 1.0)

        def elapsed_ms() -> float:
            return max((datetime.now(timezone.utc) - start_time).total_seconds() * 1000, 1.0)

        # Configurar parâmetros
        temp = temperature if temperature is not None else self.config.temperature
        tokens = max_tokens if max_tokens is not None else self.config.num_predict

        # Montar prompt com contexto se fornecido
        effective_prompt = prompt
        if context:
            effective_prompt = f"{context.strip()}\n\n{prompt}"

        payload = {
            "model": model.value,
            "prompt": effective_prompt,
            "stream": stream,
            "options": {
                "temperature": temp,
                "num_predict": tokens,
                "top_p": self.config.top_p,
                "top_k": self.config.top_k,
                "num_ctx": self.config.num_ctx,
                "repeat_penalty": self.config.repeat_penalty
            }
        }

        if system_prompt:
            payload["system"] = system_prompt

        if context:
            payload["context"] = context

        try:
            logger.info(f"🎯 Generating text with {model.value}: {len(effective_prompt)} chars")
            response = await self.http_client.post("/api/generate", json=payload)

            response_time_ms = elapsed_ms()

            if response.status_code != 200:
                error_message = f"Ollama generation failed: {response.status_code} - {response.text}"
                self._update_metrics(model.value, response_time_ms, 0, False)
                return OllamaResponse(
                    success=False,
                    content="",
                    model_used=model.value,
                    tokens_used=0,
                    response_time_ms=response_time_ms,
                    error_message=error_message
                )

            response_data = response.json()
            content = response_data.get("response", "")
            metadata = {
                "prompt_eval_count": response_data.get("prompt_eval_count", 0),
                "eval_count": response_data.get("eval_count", 0),
                "eval_duration": response_data.get("eval_duration", 0),
                "load_duration": response_data.get("load_duration", 0),
                "total_duration": response_data.get("total_duration", 0)
            }

            tokens_used = response_data.get("eval_count", 0)
            self._update_metrics(model.value, response_time_ms, tokens_used, True)

            logger.info(
                f"✅ Text generated: {len(content)} chars, {response_time_ms:.1f}ms, {tokens_used} tokens"
            )

            return OllamaResponse(
                success=True,
                content=content,
                model_used=model.value,
                tokens_used=tokens_used,
                response_time_ms=response_time_ms,
                prompt_eval_count=metadata["prompt_eval_count"],
                eval_count=metadata["eval_count"],
                metadata=metadata
            )

        except httpx.TimeoutException as e:
            response_time_ms = elapsed_ms()
            message = f"Request timeout: {e}"
            logger.warning(message)
            self._update_metrics(model.value, response_time_ms, 0, False)
            return OllamaResponse(
                success=False,
                content="",
                model_used=model.value,
                tokens_used=0,
                response_time_ms=response_time_ms,
                error_message=message
            )
        except httpx.ConnectError as e:
            response_time_ms = elapsed_ms()
            message = f"Connection error: {e}"
            logger.warning(message)
            self._update_metrics(model.value, response_time_ms, 0, False)
            return OllamaResponse(
                success=False,
                content="",
                model_used=model.value,
                tokens_used=0,
                response_time_ms=response_time_ms,
                error_message=message
            )
        except Exception as e:
            response_time_ms = elapsed_ms()
            message = f"Text generation error: {e}"
            logger.error(message)
            self._update_metrics(model.value, response_time_ms, 0, False)
            return OllamaResponse(
                success=False,
                content="",
                model_used=model.value,
                tokens_used=0,
                response_time_ms=response_time_ms,
                error_message=str(e)
            )

    async def generate_code(
        self,
        prompt: str,
        language: str = "python",
        system_prompt: Optional[str] = None
    ) -> OllamaResponse:
        """
        🔨 GERAÇÃO DE CÓDIGO COM QWEN2.5-CODER

        Usa Qwen2.5-Coder especializado para code generation.
        """
        # System prompt específico para code
        code_system = system_prompt or f"""You are an expert {language} programmer.
Generate clean, efficient, well-documented code following best practices.
Include type hints, error handling, and clear comments."""

        return await self.generate_text(
            prompt=prompt,
            model=OllamaModel.QWEN_CODER,
            system_prompt=code_system,
            temperature=0.3  # Lower temp para code generation
        )

    async def chat(
        self,
        messages: List[Dict[str, str]],
        model: OllamaModel = OllamaModel.LLAMA3_1_8B,
        temperature: Optional[float] = None
    ) -> OllamaResponse:
        """
        💬 CHAT CONVERSATION

        Chat multi-turn usando Ollama chat API.
        """
        if not self.is_initialized:
            raise RuntimeError("Ollama Client não está inicializado")

        start_time = datetime.now(timezone.utc)

        def elapsed_ms() -> float:
            return max((datetime.now(timezone.utc) - start_time).total_seconds() * 1000, 1.0)

        temp = temperature if temperature is not None else self.config.temperature

        payload = {
            "model": model.value,
            "messages": messages,
            "stream": False,
            "options": {
                "temperature": temp,
                "num_predict": self.config.num_predict,
                "top_p": self.config.top_p,
                "top_k": self.config.top_k,
                "num_ctx": self.config.num_ctx
            }
        }

        try:
            response = await self.http_client.post("/api/chat", json=payload)
            response_time_ms = elapsed_ms()

            if response.status_code != 200:
                error_message = f"Chat failed: {response.status_code}"
                self._update_metrics(model.value, response_time_ms, 0, False)
                return OllamaResponse(
                    success=False,
                    content="",
                    model_used=model.value,
                    tokens_used=0,
                    response_time_ms=response_time_ms,
                    error_message=error_message
                )

            response_data = response.json()
            message = response_data.get("message", {})
            content = message.get("content", "")
            metadata = {
                "prompt_eval_count": response_data.get("prompt_eval_count", 0),
                "eval_count": response_data.get("eval_count", 0),
                "eval_duration": response_data.get("eval_duration", 0),
                "load_duration": response_data.get("load_duration", 0),
                "total_duration": response_data.get("total_duration", 0)
            }

            tokens_used = response_data.get("eval_count", 0)
            self._update_metrics(model.value, response_time_ms, tokens_used, True)

            return OllamaResponse(
                success=True,
                content=content,
                model_used=model.value,
                tokens_used=tokens_used,
                response_time_ms=response_time_ms,
                prompt_eval_count=metadata["prompt_eval_count"],
                eval_count=metadata["eval_count"],
                metadata=metadata
            )
        except httpx.TimeoutException as e:
            response_time_ms = elapsed_ms()
            message = f"Request timeout: {e}"
            logger.warning(message)
            self._update_metrics(model.value, response_time_ms, 0, False)
            return OllamaResponse(
                success=False,
                content="",
                model_used=model.value,
                tokens_used=0,
                response_time_ms=response_time_ms,
                error_message=message
            )
        except httpx.ConnectError as e:
            response_time_ms = elapsed_ms()
            message = f"Connection error: {e}"
            logger.warning(message)
            self._update_metrics(model.value, response_time_ms, 0, False)
            return OllamaResponse(
                success=False,
                content="",
                model_used=model.value,
                tokens_used=0,
                response_time_ms=response_time_ms,
                error_message=message
            )
        except Exception as e:
            response_time_ms = elapsed_ms()
            message = f"Chat error: {e}"
            logger.error(message)
            self._update_metrics(model.value, response_time_ms, 0, False)
            return OllamaResponse(
                success=False,
                content="",
                model_used=model.value,
                tokens_used=0,
                response_time_ms=response_time_ms,
                error_message=str(e)
            )

    async def create_model(
        self,
        model_name: str,
        base_model: str,
        modelfile_content: str
    ) -> bool:
        """
        🔧 CRIA MODELO CUSTOM

        Cria novo modelo custom usando Modelfile.
        """
        try:
            logger.info(f"🔧 Creating custom model: {model_name} from {base_model}")

            payload = {
                "name": model_name,
                "modelfile": modelfile_content,
                "stream": False
            }

            response = await self.http_client.post(
                "/api/create",
                json=payload
            )

            if response.status_code != 200:
                logger.error(f"Model creation failed: {response.status_code}")
                return False

            logger.info(f"✅ Custom model created: {model_name}")

            # Atualizar lista de modelos
            await self._discover_available_models()

            return True

        except Exception as e:
            logger.error(f"Model creation error: {e}")
            return False

    async def pull_model(self, model_name: str) -> bool:
        """
        📥 DOWNLOAD DE MODELO

        Baixa modelo do Ollama registry.
        """
        try:
            logger.info(f"📥 Pulling model: {model_name}")

            payload = {
                "name": model_name,
                "stream": False
            }

            response = await self.http_client.post(
                "/api/pull",
                json=payload
            )

            if response.status_code != 200:
                logger.error(f"Model pull failed: {response.status_code}")
                return False

            logger.info(f"✅ Model pulled: {model_name}")
            await self._discover_available_models()

            return True

        except Exception as e:
            logger.error(f"Model pull error: {e}")
            return False

    async def delete_model(self, model_name: str) -> bool:
        """
        🗑️ DELETE MODELO

        Remove modelo local.
        """
        try:
            logger.info(f"🗑️ Deleting model: {model_name}")

            payload = {"name": model_name}

            response = await self.http_client.delete(
                "/api/delete",
                json=payload
            )

            if response.status_code != 200:
                logger.error(f"Model deletion failed: {response.status_code}")
                return False

            logger.info(f"✅ Model deleted: {model_name}")

            # Atualizar lista
            if model_name in self.available_models:
                del self.available_models[model_name]

            return True

        except Exception as e:
            logger.error(f"Model deletion error: {e}")
            return False

    def _update_metrics(self, model: str, response_time: float, tokens: int, success: bool):
        """Atualiza métricas de performance."""
        self.model_metrics["total_requests"] += 1

        if success:
            self.model_metrics["successful_responses"] += 1
            self.model_metrics["total_tokens_generated"] += tokens

            # Update average response time
            current_avg = self.model_metrics["average_response_time"]
            total_success = self.model_metrics["successful_responses"]
            new_avg = (current_avg * (total_success - 1) + response_time) / total_success
            self.model_metrics["average_response_time"] = new_avg
        else:
            self.model_metrics["error_count"] += 1

        # Update model usage
        if model not in self.model_metrics["model_usage"]:
            self.model_metrics["model_usage"][model] = {
                "requests": 0,
                "tokens": 0
            }
        self.model_metrics["model_usage"][model]["requests"] += 1
        if success:
            self.model_metrics["model_usage"][model]["tokens"] += tokens

    async def get_available_models(self) -> Dict[str, Any]:
        """Lista modelos disponíveis."""
        return {
            "available_models": self.available_models,
            "total_models": len(self.available_models),
            "base_models": len([m for m in self.available_models if not m.startswith("darwin-")]),
            "custom_darwin_models": len([m for m in self.available_models if m.startswith("darwin-")])
        }

    async def get_client_status(self) -> Dict[str, Any]:
        """Status completo do cliente."""
        return {
            "client_initialized": self.is_initialized,
            "base_url": self.config.base_url,
            "available_models": len(self.available_models),
            "models": list(self.available_models.keys()),
            "performance_metrics": self.model_metrics.copy(),
            "capabilities": [
                "local_model_inference",
                "qwen2.5_coder_access",
                "llama3.1_access",
                "custom_model_creation",
                "chat_conversations",
                "code_generation",
                "model_management",
                "performance_tracking"
            ]
        }

    async def shutdown(self):
        """Shutdown do client."""
        try:
            logger.info("🛑 Shutting down Ollama Client...")

            if self.http_client:
                await self.http_client.aclose()
                self.http_client = None

            self.available_models.clear()
            self.is_initialized = False
            self.initialized = False
            self.offline_mode = False

            logger.info("✅ Ollama Client shutdown complete")

        except Exception as e:
            logger.error(f"Shutdown error: {e}")


# ==================== SINGLETON INSTANCE ====================

def get_ollama_client(config: Optional[OllamaConfig] = None) -> OllamaClient:
    """
    Get or create singleton Ollama Client instance.
    """
    return OllamaClient.get_instance(config=config)


# ==================== EXPORTS ====================

__all__ = [
    "OllamaClient",
    "OllamaConfig",
    "OllamaModel",
    "OllamaResponse",
    "get_ollama_client"
]
