"""
Multi-Agent Orchestrator - Ensemble de LLMs para geração de hipóteses

Orquestra múltiplos modelos (GPT-4, Claude, Gemini 2.5 Pro, o3, Ollama local)
em debate socrático para gerar hipóteses genuinamente novas e romper fronteiras de conhecimento.

Estratégia:
- Generalist (GPT-4): conexões amplas, síntese
- Specialist (Claude): análise profunda, rigor
- Medical Expert (Gemini 2.5 Pro): expertise médica/biomaterials via Google AI Studio
- Contrarian (o3): devil's advocate, busca falhas
- Local Models (Ollama): diversidade, exploração não-convencional
    - llama3, mistral, deepseek-coder, etc.
"""

import asyncio
import os
import json
import logging
from typing import Any, Dict, List, Optional
from uuid import UUID

from ....core.logging import get_logger
from ..core.models import Hypothesis, ResearchQuestion

logger = get_logger("darwin.discovery.agents")


# Importações condicionais
try:
    import openai
    OPENAI_AVAILABLE = True
except ImportError:
    OPENAI_AVAILABLE = False
    logger.warning("OpenAI não disponível")

try:
    import anthropic
    ANTHROPIC_AVAILABLE = True
except ImportError:
    ANTHROPIC_AVAILABLE = False
    logger.warning("Anthropic não disponível")

try:
    import httpx
    HTTPX_AVAILABLE = True
except ImportError:
    HTTPX_AVAILABLE = False
    logger.warning("httpx não disponível para Ollama")

try:
    import google.generativeai as genai
    GOOGLE_GENAI_AVAILABLE = True
except ImportError:
    GOOGLE_GENAI_AVAILABLE = False
    logger.warning("Google Generative AI não disponível (instalar: google-generativeai)")


class AgentRole:
    """Papéis dos agentes no ensemble."""
    GENERALIST = "generalist"      # Broad connections
    SPECIALIST = "specialist"       # Deep analysis
    MEDICAL_EXPERT = "medical_expert"  # Med-Gemini/Gemini medical expertise
    CONTRARIAN = "contrarian"       # Devil's advocate
    EXPLORER_1 = "explorer_1"       # Local model 1
    EXPLORER_2 = "explorer_2"       # Local model 2


class MultiAgentOrchestrator:
    """
    Orquestra múltiplos LLMs em debate socrático para descoberta científica.

    Agents:
    - GPT-4 (Generalist): síntese, conexões amplas
    - Claude (Specialist): análise rigorosa, profundidade
    - Gemini 2.5 Pro (Medical Expert): expertise médica, biomaterials
    - o3 (Contrarian): crítica, busca falhas, perspectiva ortogonal
    - Ollama Local 1 (Explorer): llama3, exploração não-convencional
    - Ollama Local 2 (Explorer): mistral/deepseek, diversidade máxima
    """

    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """
        Initialize multi-agent ensemble.

        Config:
            openai_api_key: OpenAI API key
            anthropic_api_key: Anthropic API key
            google_api_key: Google AI Studio API key for Gemini
            ollama_host: Ollama host (default: http://localhost:11434)
            ollama_models: List of local models (default: ["llama3", "mistral"])
            enable_gpt4: bool (default: True)
            enable_claude: bool (default: True)
            enable_gemini: bool (default: True, via Google AI Studio)
            enable_o3: bool (default: False, expensive)
            enable_ollama: bool (default: True)
        """
        self.config = config or {}

        # API keys from env or config
        self.openai_key = self.config.get("openai_api_key") or os.getenv("OPENAI_API_KEY")
        self.anthropic_key = self.config.get("anthropic_api_key") or os.getenv("ANTHROPIC_API_KEY")
        self.google_api_key = self.config.get("google_api_key") or os.getenv("GOOGLE_API_KEY")
        self.ollama_host = self.config.get("ollama_host", "http://localhost:11434")
        self.ollama_models = self.config.get("ollama_models", ["llama3", "mistral"])

        # Feature flags
        self.enable_gpt4 = self.config.get("enable_gpt4", True) and OPENAI_AVAILABLE and self.openai_key
        self.enable_claude = self.config.get("enable_claude", True) and ANTHROPIC_AVAILABLE and self.anthropic_key
        self.enable_gemini = self.config.get("enable_gemini", True) and GOOGLE_GENAI_AVAILABLE and self.google_api_key
        self.enable_o3 = self.config.get("enable_o3", False) and OPENAI_AVAILABLE and self.openai_key
        self.enable_ollama = self.config.get("enable_ollama", True) and HTTPX_AVAILABLE

        # Initialize clients
        self.openai_client = None
        self.anthropic_client = None
        self.gemini_model = None
        self.ollama_client = None

        if self.enable_gpt4 or self.enable_o3:
            self.openai_client = openai.AsyncOpenAI(api_key=self.openai_key)

        if self.enable_claude:
            self.anthropic_client = anthropic.AsyncAnthropic(api_key=self.anthropic_key)

        if self.enable_gemini:
            try:
                genai.configure(api_key=self.google_api_key)
                # Use Gemini 2.5 Pro (latest model with medical expertise)
                self.gemini_model = genai.GenerativeModel("gemini-2.5-pro")
                logger.info("🌟 Gemini 2.5 Pro initialized via Google AI Studio")
            except Exception as e:
                logger.error(f"Failed to initialize Gemini: {e}")
                self.enable_gemini = False

        if self.enable_ollama:
            self.ollama_client = httpx.AsyncClient(base_url=self.ollama_host, timeout=120.0)

        # Active agents
        self.agents = self._initialize_agents()

        logger.info(
            f"🤖 MultiAgentOrchestrator initialized | "
            f"agents={len(self.agents)} | "
            f"gpt4={self.enable_gpt4} | "
            f"claude={self.enable_claude} | "
            f"gemini={self.enable_gemini} | "
            f"o3={self.enable_o3} | "
            f"ollama={self.enable_ollama} ({len(self.ollama_models)} models)"
        )

    def _initialize_agents(self) -> Dict[str, Dict[str, Any]]:
        """Initialize active agent configurations."""
        agents = {}

        if self.enable_gpt4:
            agents[AgentRole.GENERALIST] = {
                "name": "GPT-4 Generalist",
                "model": "gpt-4-turbo-preview",
                "role": "Synthesize broad connections, generate diverse hypotheses",
                "temperature": 0.9,
                "client": self.openai_client,
            }

        if self.enable_claude:
            agents[AgentRole.SPECIALIST] = {
                "name": "Claude Specialist",
                "model": "claude-3-haiku-20240307",  # Using Haiku (more accessible, cost-effective)
                "role": "Deep rigorous analysis, formal reasoning",
                "temperature": 0.7,
                "client": self.anthropic_client,
            }

        if self.enable_gemini:
            agents[AgentRole.MEDICAL_EXPERT] = {
                "name": "Gemini 2.5 Pro Medical Expert",
                "model": "gemini-2.5-pro",
                "role": "Medical/biomaterials expertise, biocompatibility analysis, clinical insights",
                "temperature": 0.7,
                "client": self.gemini_model,
            }

        if self.enable_o3:
            agents[AgentRole.CONTRARIAN] = {
                "name": "o3 Contrarian",
                "model": "o3-mini",
                "role": "Devil's advocate, find flaws, alternative perspectives",
                "temperature": 0.8,
                "client": self.openai_client,
            }

        if self.enable_ollama and len(self.ollama_models) >= 1:
            agents[AgentRole.EXPLORER_1] = {
                "name": f"Ollama {self.ollama_models[0]}",
                "model": self.ollama_models[0],
                "role": "Explore unconventional ideas, maximize diversity",
                "temperature": 1.0,
                "client": self.ollama_client,
            }

        if self.enable_ollama and len(self.ollama_models) >= 2:
            agents[AgentRole.EXPLORER_2] = {
                "name": f"Ollama {self.ollama_models[1]}",
                "model": self.ollama_models[1],
                "role": "Alternative exploration path, creative combinations",
                "temperature": 1.0,
                "client": self.ollama_client,
            }

        return agents

    async def generate_hypotheses(
        self,
        question: ResearchQuestion,
        n: int,
        context: Optional[Dict[str, Any]] = None,
    ) -> List[Hypothesis]:
        """
        Generate N hypotheses via multi-agent ensemble.

        Strategy:
        1. Each agent generates n/num_agents hypotheses independently
        2. Agents debate/refine in second round (optional)
        3. Contrarian critiques and suggests improvements
        4. Return diverse set of hypotheses

        Args:
            question: Research question
            n: Total number of hypotheses to generate
            context: Additional context (previous generations, etc.)

        Returns:
            List of generated hypotheses
        """
        if not self.agents:
            raise RuntimeError("No agents available. Check API keys and configuration.")

        logger.info(f"🧠 Generating {n} hypotheses | agents={len(self.agents)}")

        # Distribute generation across agents
        hypotheses_per_agent = max(1, n // len(self.agents))

        # Generate in parallel
        tasks = []
        for role, agent_config in self.agents.items():
            task = self._agent_generate(
                agent_config=agent_config,
                role=role,
                question=question,
                n=hypotheses_per_agent,
                context=context,
            )
            tasks.append(task)

        results = await asyncio.gather(*tasks, return_exceptions=True)

        # Flatten and handle errors
        all_hypotheses = []
        for result in results:
            if isinstance(result, Exception):
                logger.error(f"Agent generation failed: {result}")
            else:
                all_hypotheses.extend(result)

        logger.info(f"✅ Generated {len(all_hypotheses)} hypotheses from {len(self.agents)} agents")
        return all_hypotheses[:n]

    async def _agent_generate(
        self,
        agent_config: Dict[str, Any],
        role: str,
        question: ResearchQuestion,
        n: int,
        context: Optional[Dict[str, Any]],
    ) -> List[Hypothesis]:
        """Single agent generates hypotheses."""
        logger.debug(f"  {agent_config['name']} generating {n} hypotheses")

        # Build prompt based on role
        prompt = self._build_generation_prompt(question, role, agent_config, context)

        # Call appropriate API
        if "gpt" in agent_config["model"] or agent_config["model"].startswith("o"):
            hypotheses = await self._generate_openai(agent_config, prompt, n, question)
        elif "claude" in agent_config["model"]:
            hypotheses = await self._generate_anthropic(agent_config, prompt, n, question)
        elif "gemini" in agent_config["model"] or role == AgentRole.MEDICAL_EXPERT:
            hypotheses = await self._generate_gemini(agent_config, prompt, n, question)
        else:
            # Ollama
            hypotheses = await self._generate_ollama(agent_config, prompt, n, question)

        # Tag with agent info
        for hyp in hypotheses:
            hyp.generated_by = agent_config["name"]
            hyp.generation_method = f"llm_{role}"

        return hypotheses

    def _build_generation_prompt(
        self,
        question: ResearchQuestion,
        role: str,
        agent_config: Dict[str, Any],
        context: Optional[Dict[str, Any]],
    ) -> str:
        """Build role-specific prompt for hypothesis generation."""
        n_hypotheses = (context or {}).get('n', 10)
        base_prompt = f"""You are a {agent_config['role']} in a scientific discovery system.

Research Question:
Domain: {question.domain.value}
Objective: {question.objective}
Constraints: {', '.join(question.constraints)}
Metrics to optimize: {', '.join(question.metrics)}

Your task: Generate {n_hypotheses} novel, testable hypotheses.

Guidelines:
- Be specific and actionable (parameters, ranges, methods)
- Maximize novelty and surprise (avoid obvious combinations)
- Respect constraints strictly
- Output JSON array of hypotheses with fields:
  * description: brief summary
  * parameters: dict of key-value params
  * rationale: one-line reasoning

"""

        # Role-specific additions
        if role == AgentRole.CONTRARIAN:
            base_prompt += "\nFocus on: Find gaps in conventional wisdom, challenge assumptions, propose orthogonal approaches.\n"
        elif role == AgentRole.SPECIALIST:
            base_prompt += "\nFocus on: Deep rigor, formal precision, theoretical grounding.\n"
        elif role == AgentRole.MEDICAL_EXPERT:
            base_prompt += "\nFocus on: Medical/clinical expertise, biocompatibility, regulatory considerations, safety profiles, clinical translatability.\n"
        elif role in [AgentRole.EXPLORER_1, AgentRole.EXPLORER_2]:
            base_prompt += "\nFocus on: Maximum creativity, unconventional combinations, high-risk high-reward ideas.\n"

        # Add previous best if available
        if context and context.get("previous_best"):
            prev = context["previous_best"][0]
            base_prompt += f"\nPrevious best hypothesis (score={prev.aggregate_score:.2f}):\n{prev.description}\n\nGo beyond this!\n"

        base_prompt += "\nOutput only valid JSON array, no markdown, no explanations:\n"
        return base_prompt

    async def _generate_openai(
        self,
        agent_config: Dict[str, Any],
        prompt: str,
        n: int,
        question: ResearchQuestion,
    ) -> List[Hypothesis]:
        """Generate via OpenAI (GPT-4 or o3)."""
        try:
            response = await agent_config["client"].chat.completions.create(
                model=agent_config["model"],
                messages=[{"role": "user", "content": prompt}],
                temperature=agent_config["temperature"],
                max_tokens=4000,
                response_format={"type": "json_object"} if "gpt" in agent_config["model"] else None,
            )

            content = response.choices[0].message.content
            data = json.loads(content)

            # Parse hypotheses
            hypotheses = []
            hyp_list = data.get("hypotheses", []) if isinstance(data, dict) else data
            for item in hyp_list[:n]:
                hyp = Hypothesis(
                    question_id=question.id,
                    description=item.get("description", ""),
                    parameters=item.get("parameters", {}),
                    rationale=item.get("rationale"),
                    generated_by=agent_config["name"],
                    generation_method="llm_gemini",
                )
                hypotheses.append(hyp)

            return hypotheses

        except Exception as e:
            logger.error(f"OpenAI generation failed: {e}")
            return []

    async def _generate_anthropic(
        self,
        agent_config: Dict[str, Any],
        prompt: str,
        n: int,
        question: ResearchQuestion,
    ) -> List[Hypothesis]:
        """Generate via Anthropic (Claude)."""
        try:
            response = await agent_config["client"].messages.create(
                model=agent_config["model"],
                max_tokens=4000,
                temperature=agent_config["temperature"],
                messages=[{"role": "user", "content": prompt}],
            )

            content = response.content[0].text
            # Extract JSON (Claude sometimes wraps in markdown)
            if "```json" in content:
                content = content.split("```json")[1].split("```")[0]
            elif "```" in content:
                content = content.split("```")[1].split("```")[0]

            data = json.loads(content)

            # Parse hypotheses
            hypotheses = []
            hyp_list = data.get("hypotheses", []) if isinstance(data, dict) else data
            for item in hyp_list[:n]:
                hyp = Hypothesis(
                    question_id=question.id,
                    description=item.get("description", ""),
                    parameters=item.get("parameters", {}),
                    rationale=item.get("rationale"),
                    generated_by=agent_config["name"],
                    generation_method="llm_gemini",
                )
                hypotheses.append(hyp)

            return hypotheses

        except Exception as e:
            logger.error(f"Anthropic generation failed: {e}")
            return []

    async def _generate_gemini(
        self,
        agent_config: Dict[str, Any],
        prompt: str,
        n: int,
        question: ResearchQuestion,
    ) -> List[Hypothesis]:
        """Generate via Google AI Studio (Gemini 2.5 Pro)."""
        try:
            # Gemini is synchronous, run in thread pool
            import asyncio
            loop = asyncio.get_event_loop()

            def _generate_sync():
                model = agent_config["client"]
                response = model.generate_content(
                    prompt,
                    generation_config={
                        "temperature": agent_config["temperature"],
                        "max_output_tokens": 8000,  # Increase for detailed hypotheses
                        "response_mime_type": "application/json",  # Force JSON output
                    }
                )
                # Check if response was truncated
                finish_reason = response.candidates[0].finish_reason
                if finish_reason != 1:  # 1 = STOP (normal completion)
                    logger.warning(f"Gemini response truncated (finish_reason={finish_reason})")
                return response.text

            content = await loop.run_in_executor(None, _generate_sync)

            # Extract JSON - handle markdown code blocks
            json_content = content
            if "```json" in content:
                json_content = content.split("```json")[1].split("```")[0].strip()
            elif "```" in content:
                json_content = content.split("```")[1].split("```")[0].strip()

            # Try to find JSON array in response
            if not json_content.strip().startswith('[') and not json_content.strip().startswith('{'):
                # Look for JSON array or object in text
                import re
                json_match = re.search(r'[\[\{].*[\]\}]', json_content, re.DOTALL)
                if json_match:
                    json_content = json_match.group(0)

            data = json.loads(json_content)

            # Parse hypotheses
            hypotheses = []
            hyp_list = data.get("hypotheses", []) if isinstance(data, dict) else data
            for item in hyp_list[:n]:
                hyp = Hypothesis(
                    question_id=question.id,
                    description=item.get("description", ""),
                    parameters=item.get("parameters", {}),
                    rationale=item.get("rationale"),
                    generated_by=agent_config["name"],
                    generation_method="llm_gemini",
                )
                hypotheses.append(hyp)

            return hypotheses

        except json.JSONDecodeError as e:
            logger.error(f"Gemini JSON parse failed: {e}")
            if 'content' in locals():
                # Save full content to file for debugging
                import tempfile
                with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.json', prefix='gemini_error_') as f:
                    f.write(content)
                    logger.error(f"Full response saved to: {f.name}")
                logger.error(f"Response length: {len(content)} chars")
            return []
        except Exception as e:
            logger.error(f"Gemini generation failed: {e}")
            return []

    async def _generate_ollama(
        self,
        agent_config: Dict[str, Any],
        prompt: str,
        n: int,
        question: ResearchQuestion,
    ) -> List[Hypothesis]:
        """Generate via Ollama local model."""
        try:
            response = await agent_config["client"].post(
                "/api/generate",
                json={
                    "model": agent_config["model"],
                    "prompt": prompt,
                    "stream": False,
                    "options": {
                        "temperature": agent_config["temperature"],
                        "num_predict": 4000,
                    }
                }
            )
            response.raise_for_status()

            content = response.json()["response"]

            # Extract JSON
            if "```json" in content:
                content = content.split("```json")[1].split("```")[0]
            elif "```" in content:
                content = content.split("```")[1].split("```")[0]

            data = json.loads(content)

            # Parse hypotheses
            hypotheses = []
            hyp_list = data.get("hypotheses", []) if isinstance(data, dict) else data
            for item in hyp_list[:n]:
                hyp = Hypothesis(
                    question_id=question.id,
                    description=item.get("description", ""),
                    parameters=item.get("parameters", {}),
                    rationale=item.get("rationale"),
                    generated_by=agent_config["name"],
                    generation_method="llm_gemini",
                )
                hypotheses.append(hyp)

            return hypotheses

        except Exception as e:
            logger.error(f"Ollama generation failed: {e}")
            return []

    def get_model_info(self) -> List[Dict[str, str]]:
        """Get info about active models (for AI-Use Statement)."""
        return [
            {
                "name": config["name"],
                "model": config["model"],
                "role": config["role"],
                "provider": "OpenAI" if "gpt" in config["model"] or config["model"].startswith("o")
                            else "Anthropic" if "claude" in config["model"]
                            else "Google Vertex AI" if "gemini" in config["model"]
                            else "Ollama",
            }
            for config in self.agents.values()
        ]