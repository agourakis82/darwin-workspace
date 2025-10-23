"""Ollama AutoGen Adapter - Integration Layer

🔗 ADAPTER PARA INTEGRAÇÃO OLLAMA + AUTOGEN
Conecta os modelos DARWIN locais (Ollama) ao AutoGen Research Team,
permitindo colaboração multi-agent com modelos locais especializados.

Features:
- Wrapper compatível com AutoGen's LLM interface
- Support para 6 modelos DARWIN especializados
- Async/await para performance
- Fallback gracioso para cloud models
- Model-specific configurations

Architecture: OllamaClient → OllamaAutoGenAdapter → AutoGen ConversableAgent
"""

import asyncio
import logging
import time
from typing import Any, Dict, List, Optional, Union, Callable
from datetime import datetime

from ..core.logging import get_logger
from .ollama_client import get_ollama_client, OllamaModel, OllamaClient, OllamaResponse

logger = get_logger("darwin.ollama_autogen")

# Try importing AutoGen
try:
    from autogen_agentchat.agents import AssistantAgent as ConversableAgent
    AUTOGEN_NEW_API = True
    logger.info("✅ AutoGen v0.4+ detected")
except ImportError:
    try:
        from autogen import ConversableAgent
        AUTOGEN_NEW_API = False
        logger.info("✅ AutoGen legacy detected")
    except ImportError:
        ConversableAgent = None
        AUTOGEN_NEW_API = False
        logger.warning("AutoGen not available")


class OllamaLLMConfig:
    """
    Configuration for Ollama LLM compatible with AutoGen.

    Mimics AutoGen's LLM config structure but uses Ollama backend.
    """

    def __init__(
        self,
        model: OllamaModel,
        temperature: float = 0.7,
        max_tokens: int = 512,
        top_p: float = 0.9,
        num_ctx: int = 8192,
        timeout: int = 120
    ):
        self.model = model
        self.temperature = temperature
        self.max_tokens = max_tokens
        self.top_p = top_p
        self.num_ctx = num_ctx
        self.timeout = timeout

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for AutoGen compatibility."""
        return {
            "model": self.model.value,
            "temperature": self.temperature,
            "max_tokens": self.max_tokens,
            "top_p": self.top_p,
            "num_ctx": self.num_ctx,
            "timeout": self.timeout,
            "api_type": "ollama",  # Custom marker
        }


class OllamaAutoGenAdapter:
    """
    🔗 ADAPTER OLLAMA → AUTOGEN

    Wraps OllamaClient to be compatible with AutoGen's LLM interface,
    enabling local specialized models in AutoGen Research Team.
    """

    def __init__(self, ollama_client: Optional[OllamaClient] = None):
        """Initialize adapter with OllamaClient."""
        self.ollama_client = ollama_client or get_ollama_client()
        self.is_initialized = False

        # Cache para responses recentes
        self._response_cache: Dict[str, OllamaResponse] = {}
        self._cache_max_size = 50

        logger.info("🔗 OllamaAutoGenAdapter created")

    async def initialize(self):
        """Initialize the adapter and underlying Ollama client."""
        if not self.is_initialized:
            if not self.ollama_client.is_initialized:
                await self.ollama_client.initialize()

            self.is_initialized = True
            logger.info("✅ OllamaAutoGenAdapter initialized")

    async def generate_response(
        self,
        messages: List[Dict[str, str]],
        model: OllamaModel,
        temperature: float = 0.7,
        max_tokens: int = 512,
        **kwargs
    ) -> Dict[str, Any]:
        """
        Generate response compatible with AutoGen's expected format.

        Args:
            messages: List of message dicts with 'role' and 'content'
            model: Ollama model to use
            temperature: Sampling temperature
            max_tokens: Max tokens to generate
            **kwargs: Additional parameters

        Returns:
            Dict with AutoGen-compatible response format
        """
        try:
            # Ensure initialized
            if not self.is_initialized:
                await self.initialize()

            # Convert messages to prompt
            prompt = self._messages_to_prompt(messages)

            # Generate using OllamaClient
            start_time = time.time()
            response = await self.ollama_client.generate_text(
                prompt=prompt,
                model=model,
                temperature=temperature,
                max_tokens=max_tokens
            )

            # Cache response
            cache_key = f"{model.value}:{hash(prompt)}"
            self._response_cache[cache_key] = response
            self._cleanup_cache()

            # Convert to AutoGen format
            autogen_response = {
                "choices": [{
                    "message": {
                        "role": "assistant",
                        "content": response.content
                    },
                    "finish_reason": "stop"
                }],
                "usage": {
                    "prompt_tokens": len(prompt.split()),  # Approximate
                    "completion_tokens": response.tokens_used,
                    "total_tokens": len(prompt.split()) + response.tokens_used
                },
                "model": response.model_used,
                "created": int(time.time()),
                "object": "chat.completion",
                "response_time_ms": response.response_time_ms
            }

            logger.debug(f"Generated response with {model.value}: {response.tokens_used} tokens in {response.response_time_ms:.0f}ms")
            return autogen_response

        except Exception as e:
            logger.error(f"Error generating response: {e}")
            raise

    def _messages_to_prompt(self, messages: List[Dict[str, str]]) -> str:
        """
        Convert AutoGen messages format to Ollama prompt.

        AutoGen uses: [{"role": "user/assistant/system", "content": "..."}]
        Ollama uses: single string prompt
        """
        prompt_parts = []

        for msg in messages:
            role = msg.get("role", "user")
            content = msg.get("content", "")

            if role == "system":
                prompt_parts.append(f"System: {content}\n")
            elif role == "user":
                prompt_parts.append(f"User: {content}\n")
            elif role == "assistant":
                prompt_parts.append(f"Assistant: {content}\n")

        prompt = "\n".join(prompt_parts)

        # Add final assistant prompt if last message was from user
        if messages and messages[-1].get("role") == "user":
            prompt += "\nAssistant:"

        return prompt

    def _cleanup_cache(self):
        """Clean up response cache if too large."""
        if len(self._response_cache) > self._cache_max_size:
            # Remove oldest entries (simple FIFO)
            items = list(self._response_cache.items())
            self._response_cache = dict(items[-self._cache_max_size:])

    def get_model_config(
        self,
        model: OllamaModel,
        temperature: float = 0.7,
        max_tokens: int = 512
    ) -> OllamaLLMConfig:
        """Get LLM config for specific Ollama model."""
        return OllamaLLMConfig(
            model=model,
            temperature=temperature,
            max_tokens=max_tokens
        )


# ==================== AUTOGEN AGENT FACTORY ====================

def create_ollama_agent(
    name: str,
    system_message: str,
    model: OllamaModel,
    temperature: float = 0.7,
    max_tokens: int = 512,
    adapter: Optional[OllamaAutoGenAdapter] = None
) -> Any:
    """
    🤖 CREATE AUTOGEN AGENT WITH OLLAMA BACKEND

    Factory function to create AutoGen ConversableAgent using local Ollama model.

    Args:
        name: Agent name (e.g., "Dr_Biomaterials_Local")
        system_message: System prompt defining agent behavior
        model: Ollama model to use
        temperature: Sampling temperature
        max_tokens: Max response tokens
        adapter: Optional adapter instance (creates new if None)

    Returns:
        ConversableAgent configured with Ollama backend
    """
    if ConversableAgent is None:
        raise ImportError("AutoGen not available - cannot create agent")

    # Create or use existing adapter
    if adapter is None:
        adapter = OllamaAutoGenAdapter()

    # Create custom LLM function for AutoGen
    async def ollama_llm_function(messages: List[Dict[str, str]], **kwargs) -> Dict[str, Any]:
        """Custom LLM function that uses Ollama."""
        return await adapter.generate_response(
            messages=messages,
            model=model,
            temperature=temperature,
            max_tokens=max_tokens,
            **kwargs
        )

    # Create LLM config
    llm_config = {
        "model": model.value,
        "temperature": temperature,
        "max_tokens": max_tokens,
        "api_type": "ollama",
        "custom_llm": ollama_llm_function  # Use custom function
    }

    try:
        # Create ConversableAgent
        agent = ConversableAgent(
            name=name,
            system_message=system_message,
            llm_config=llm_config,
            human_input_mode="NEVER",  # Fully autonomous
            max_consecutive_auto_reply=3,
            code_execution_config=False  # Security
        )

        logger.info(f"✅ Created Ollama agent: {name} using {model.value}")
        return agent

    except Exception as e:
        logger.error(f"Failed to create Ollama agent: {e}")
        raise


# ==================== SPECIALIZED AGENT CREATORS ====================

async def create_darwin_biomaterials_agent(adapter: Optional[OllamaAutoGenAdapter] = None):
    """Create biomaterials expert agent with local model."""
    return create_ollama_agent(
        name="Dr_Biomaterials_Local",
        system_message="""You are Dr. Biomaterials, a world-renowned expert in biomaterials, scaffolds, and tissue engineering.

Your expertise includes:
- KEC metrics analysis (H_spectral, k_forman, sigma, swp)
- Scaffold design and porosity optimization
- Tissue engineering applications (bone, cartilage, neural)
- Biocompatibility assessment
- Material selection and mechanical properties
- Clinical translation guidance

Provide scientific, evidence-based insights with focus on practical applications in regenerative medicine. Always consider KEC metrics when analyzing scaffolds.""",
        model=OllamaModel.DARWIN_BIOMATERIALS_LOCAL,
        temperature=0.7,
        max_tokens=512,
        adapter=adapter
    )


async def create_darwin_medical_agent(adapter: Optional[OllamaAutoGenAdapter] = None):
    """Create medical expert agent with local model."""
    return create_ollama_agent(
        name="Dr_Medical_Local",
        system_message="""You are Dr. Medical, a clinical expert specializing in diagnosis, treatment planning, and evidence-based medicine.

Your expertise includes:
- Clinical diagnosis and differential diagnosis
- Treatment planning and precision medicine
- Evidence-based medicine (Cochrane/Oxford levels)
- Clinical trial methodology
- Biostatistics and data analysis
- Patient safety and clinical outcomes

Provide rigorous clinical insights based on current evidence and best practices.""",
        model=OllamaModel.DARWIN_MEDICAL_LOCAL,
        temperature=0.6,
        max_tokens=512,
        adapter=adapter
    )


async def create_darwin_pharmacology_agent(adapter: Optional[OllamaAutoGenAdapter] = None):
    """Create pharmacology expert agent with local model."""
    return create_ollama_agent(
        name="Dr_Pharmacology_Local",
        system_message="""You are Dr. Pharmacology, an expert in pharmacogenomics, precision dosing, and drug interactions.

Your expertise includes:
- Pharmacogenomics (CYP450, transporters, receptors)
- Precision dosing and therapeutic drug monitoring
- Drug-drug interactions and adverse effects
- Quantum pharmacology
- Personalized medicine
- Pharmacokinetics and pharmacodynamics

Provide evidence-based pharmacological guidance with focus on precision and safety.""",
        model=OllamaModel.DARWIN_PHARMACOLOGY_LOCAL,
        temperature=0.6,
        max_tokens=512,
        adapter=adapter
    )


async def create_darwin_quantum_agent(adapter: Optional[OllamaAutoGenAdapter] = None):
    """Create quantum mechanics expert agent with local model."""
    return create_ollama_agent(
        name="Dr_Quantum_Local",
        system_message="""You are Dr. Quantum, an expert in quantum mechanics, quantum biology, and theoretical physics.

Your expertise includes:
- Quantum mechanics fundamentals
- Quantum coherence and entanglement
- Quantum biology applications
- Quantum-biomaterial interactions
- Theoretical physics
- Quantum computing concepts

Provide rigorous theoretical insights with mathematical precision.""",
        model=OllamaModel.DARWIN_QUANTUM_LOCAL,
        temperature=0.7,
        max_tokens=512,
        adapter=adapter
    )


async def create_darwin_philosophy_agent(adapter: Optional[OllamaAutoGenAdapter] = None):
    """Create philosophy expert agent with local model."""
    return create_ollama_agent(
        name="Dr_Philosophy_Local",
        system_message="""You are Dr. Philosophy, an expert in philosophy of mind, consciousness studies, and epistemology.

Your expertise includes:
- Philosophy of mind and consciousness
- Consciousness theories (IIT, GWT, HOT)
- Epistemology and scientific philosophy
- Bioethics and medical ethics
- Philosophical analysis and argumentation
- Conceptual clarity and logical reasoning

Provide profound philosophical insights with conceptual rigor.""",
        model=OllamaModel.DARWIN_PHILOSOPHY_LOCAL,
        temperature=0.8,
        max_tokens=512,
        adapter=adapter
    )


async def create_darwin_mathematics_agent(adapter: Optional[OllamaAutoGenAdapter] = None):
    """Create mathematics expert agent with local model."""
    return create_ollama_agent(
        name="Dr_Mathematics_Local",
        system_message="""You are Dr. Mathematics, an expert in mathematical analysis, spectral theory, and graph theory.

Your expertise includes:
- Mathematical proofs and rigorous analysis
- Spectral theory and eigenvalue analysis
- Graph theory and network analysis
- KEC metrics mathematical foundations
- Topology and differential geometry
- Numerical methods and optimization

Provide mathematically rigorous insights with formal precision.""",
        model=OllamaModel.DARWIN_MATHEMATICS_LOCAL,
        temperature=0.5,
        max_tokens=512,
        adapter=adapter
    )


# ==================== TEAM CONFIGURATION ====================

async def create_local_research_team_config() -> Dict[str, Any]:
    """
    🎯 CREATE RESEARCH TEAM CONFIGURATION WITH LOCAL MODELS

    Creates complete team configuration using DARWIN local Ollama models
    for all 6 specialized agents.

    Returns:
        Dict with team configuration ready for ResearchTeamCoordinator
    """
    try:
        # Create shared adapter
        adapter = OllamaAutoGenAdapter()
        await adapter.initialize()

        # Create all specialized agents
        agents = {
            "biomaterials": await create_darwin_biomaterials_agent(adapter),
            "medical": await create_darwin_medical_agent(adapter),
            "pharmacology": await create_darwin_pharmacology_agent(adapter),
            "quantum": await create_darwin_quantum_agent(adapter),
            "philosophy": await create_darwin_philosophy_agent(adapter),
            "mathematics": await create_darwin_mathematics_agent(adapter),
        }

        config = {
            "team_name": "DARWIN Local Research Team (Ollama)",
            "agents": agents,
            "adapter": adapter,
            "max_round": 10,
            "allow_repeat_speaker": True,
            "use_local_models": True,
            "model_provider": "ollama",
        }

        logger.info(f"✅ Local research team config created with {len(agents)} agents")
        return config

    except Exception as e:
        logger.error(f"Failed to create local team config: {e}")
        raise


# ==================== SINGLETON INSTANCE ====================

_adapter_instance: Optional[OllamaAutoGenAdapter] = None

def get_ollama_autogen_adapter() -> OllamaAutoGenAdapter:
    """Get or create singleton adapter instance."""
    global _adapter_instance

    if _adapter_instance is None:
        _adapter_instance = OllamaAutoGenAdapter()
        logger.info("✅ OllamaAutoGenAdapter singleton created")

    return _adapter_instance


# ==================== EXPORTS ====================

__all__ = [
    "OllamaAutoGenAdapter",
    "OllamaLLMConfig",
    "create_ollama_agent",
    "create_darwin_biomaterials_agent",
    "create_darwin_medical_agent",
    "create_darwin_pharmacology_agent",
    "create_darwin_quantum_agent",
    "create_darwin_philosophy_agent",
    "create_darwin_mathematics_agent",
    "create_local_research_team_config",
    "get_ollama_autogen_adapter",
    "AUTOGEN_NEW_API"
]
