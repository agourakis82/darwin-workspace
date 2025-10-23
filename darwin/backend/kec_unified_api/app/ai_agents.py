"""
DARWIN AI Agents - Multi-Agent Research Team with AutoGen
Implements sophisticated multi-agent research collaboration using Microsoft AutoGen
"""

import asyncio
import logging
import os
from typing import Any, Dict, List, Optional
from datetime import datetime
from pydantic import BaseModel, Field

logger = logging.getLogger(__name__)

# Try to import AutoGen
try:
    import autogen
    from autogen import AssistantAgent, UserProxyAgent, GroupChat, GroupChatManager
    AUTOGEN_AVAILABLE = True
    logger.info("✅ AutoGen successfully imported")
except ImportError as e:
    AUTOGEN_AVAILABLE = False
    logger.warning(f"AutoGen not available: {e}")
    # Create dummy classes
    class AssistantAgent: pass
    class UserProxyAgent: pass
    class GroupChat: pass
    class GroupChatManager: pass


# Pydantic models for API
class CollaborativeResearchRequest(BaseModel):
    """Request for collaborative research."""
    research_question: str = Field(..., description="Research question to investigate")
    domain: str = Field(default="biomaterials", description="Scientific domain")
    max_rounds: int = Field(default=15, description="Maximum conversation rounds")


class CollaborativeResearchResponse(BaseModel):
    """Response from collaborative research."""
    session_id: str
    status: str
    research_question: str
    domain: str
    findings: Dict[str, Any]
    metadata: Dict[str, Any]


class CrossDomainRequest(BaseModel):
    """Request for cross-domain analysis."""
    topic: str = Field(..., description="Topic to analyze across domains")
    domains: List[str] = Field(default=["biomaterials", "quantum_mechanics"], description="Domains to explore")


class CrossDomainResponse(BaseModel):
    """Response from cross-domain analysis."""
    topic: str
    domains: List[str]
    insights: List[Dict[str, Any]]
    connections: List[Dict[str, Any]]


class AgentSpecialization(BaseModel):
    """Agent specialization info."""
    name: str
    domain: str
    description: str
    capabilities: List[str]


class TeamStatusResponse(BaseModel):
    """Research team status."""
    available: bool
    initialized: bool
    agents_count: int
    active_sessions: int
    total_sessions: int


class ResearchInsight(BaseModel):
    """Research insight from agent."""
    agent: str
    insight: str
    confidence: float
    timestamp: str


class BiomaterialsAnalysisRequest(BaseModel):
    """Request for biomaterials analysis."""
    material: str = Field(..., description="Material to analyze")
    properties: List[str] = Field(default=[], description="Properties to focus on")
    context: Optional[str] = Field(None, description="Additional context")


class ResearchTeam:
    """
    Multi-Agent Research Team using AutoGen.

    Agents:
    - Research Coordinator: Orchestrates the research process
    - Literature Reviewer: Searches and analyzes papers
    - Hypothesis Generator: Creates novel research hypotheses
    - Experimental Designer: Designs experiments
    - Data Analyst: Analyzes results
    - Critical Reviewer: Provides critical feedback
    """

    def __init__(self):
        """Initialize the research team."""
        self.agents: Dict[str, Any] = {}
        self.group_chat: Optional[GroupChat] = None
        self.manager: Optional[GroupChatManager] = None
        self.is_initialized = False

        # Configuration
        self.llm_config = {
            "model": "gpt-4-turbo",
            "api_key": os.getenv("OPENAI_API_KEY"),
            "temperature": 0.7,
            "timeout": 120,
        }

        # Research session tracking
        self.current_session: Optional[Dict[str, Any]] = None
        self.research_history: List[Dict[str, Any]] = []

    async def initialize(self) -> bool:
        """Initialize all agents and group chat."""
        if not AUTOGEN_AVAILABLE:
            logger.error("Cannot initialize - AutoGen not available")
            return False

        if not self.llm_config.get("api_key"):
            logger.error("Cannot initialize - OpenAI API key not set")
            return False

        try:
            logger.info("🤖 Initializing AI Agents Research Team...")

            # Research Coordinator
            self.agents["coordinator"] = AssistantAgent(
                name="ResearchCoordinator",
                system_message="""You are a Research Coordinator leading a scientific research team.
                Your role is to:
                - Define research objectives clearly
                - Coordinate between team members
                - Ensure research quality and rigor
                - Synthesize findings into actionable insights
                - Guide the team towards novel discoveries

                Be strategic, organized, and focused on breakthrough research.""",
                llm_config=self.llm_config,
            )

            # Literature Reviewer
            self.agents["literature_reviewer"] = AssistantAgent(
                name="LiteratureReviewer",
                system_message="""You are an expert Literature Reviewer with deep knowledge of scientific papers.
                Your role is to:
                - Search for relevant papers and research
                - Summarize key findings from literature
                - Identify gaps in current knowledge
                - Highlight contradictions or debates in the field
                - Suggest connections to related work

                Be thorough, accurate, and cite sources properly.""",
                llm_config=self.llm_config,
            )

            # Hypothesis Generator
            self.agents["hypothesis_generator"] = AssistantAgent(
                name="HypothesisGenerator",
                system_message="""You are a creative Hypothesis Generator specializing in novel scientific ideas.
                Your role is to:
                - Generate bold, testable hypotheses
                - Combine insights from different domains
                - Challenge conventional thinking
                - Propose mechanisms and explanations
                - Prioritize novelty and potential impact

                Be innovative, rigorous, and think outside the box.""",
                llm_config=self.llm_config,
            )

            # Experimental Designer
            self.agents["experimental_designer"] = AssistantAgent(
                name="ExperimentalDesigner",
                system_message="""You are an expert Experimental Designer with extensive lab experience.
                Your role is to:
                - Design rigorous experiments to test hypotheses
                - Specify materials, methods, and protocols
                - Define controls and variables
                - Anticipate potential confounds
                - Ensure experiments are feasible and ethical

                Be practical, detailed, and methodologically sound.""",
                llm_config=self.llm_config,
            )

            # Data Analyst
            self.agents["data_analyst"] = AssistantAgent(
                name="DataAnalyst",
                system_message="""You are a Data Analyst expert in statistical analysis and interpretation.
                Your role is to:
                - Propose appropriate statistical methods
                - Interpret experimental results
                - Identify patterns and trends
                - Assess significance and effect sizes
                - Visualize data effectively

                Be quantitative, precise, and statistically rigorous.""",
                llm_config=self.llm_config,
            )

            # Critical Reviewer
            self.agents["critic"] = AssistantAgent(
                name="CriticalReviewer",
                system_message="""You are a Critical Reviewer who ensures research quality.
                Your role is to:
                - Identify flaws in reasoning or methodology
                - Challenge assumptions and conclusions
                - Suggest improvements and alternatives
                - Ensure reproducibility and rigor
                - Play devil's advocate constructively

                Be skeptical, thorough, and constructive.""",
                llm_config=self.llm_config,
            )

            # User Proxy (represents the human researcher)
            self.agents["user_proxy"] = UserProxyAgent(
                name="HumanResearcher",
                system_message="A human researcher coordinating with AI agents.",
                human_input_mode="NEVER",  # Fully automated
                max_consecutive_auto_reply=10,
                code_execution_config=False,  # Disable code execution for safety
            )

            # Create group chat
            agent_list = [
                self.agents["coordinator"],
                self.agents["literature_reviewer"],
                self.agents["hypothesis_generator"],
                self.agents["experimental_designer"],
                self.agents["data_analyst"],
                self.agents["critic"],
                self.agents["user_proxy"],
            ]

            self.group_chat = GroupChat(
                agents=agent_list,
                messages=[],
                max_round=20,  # Maximum conversation rounds
            )

            self.manager = GroupChatManager(
                groupchat=self.group_chat,
                llm_config=self.llm_config,
            )

            self.is_initialized = True
            logger.info("✅ AI Agents Research Team initialized successfully")
            logger.info(f"   Active agents: {len(self.agents)}")

            return True

        except Exception as e:
            logger.error(f"Failed to initialize AI Agents: {e}")
            self.is_initialized = False
            return False

    async def conduct_research(
        self,
        research_question: str,
        domain: str = "biomaterials",
        max_rounds: int = 15,
    ) -> Dict[str, Any]:
        """
        Conduct research using the multi-agent team.

        Args:
            research_question: The research question to investigate
            domain: Scientific domain (biomaterials, neuroscience, etc.)
            max_rounds: Maximum conversation rounds

        Returns:
            Dictionary with research findings
        """
        if not self.is_initialized:
            logger.error("Research team not initialized")
            return {"error": "Research team not initialized"}

        # Start new research session
        session_id = f"research_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        self.current_session = {
            "session_id": session_id,
            "research_question": research_question,
            "domain": domain,
            "start_time": datetime.now(),
            "status": "in_progress",
        }

        try:
            logger.info(f"🔬 Starting research session: {session_id}")
            logger.info(f"   Question: {research_question}")
            logger.info(f"   Domain: {domain}")

            # Construct initial message
            initial_message = f"""
            Research Domain: {domain}
            Research Question: {research_question}

            Team, please conduct a thorough research investigation:
            1. Literature Reviewer: Survey relevant literature and identify knowledge gaps
            2. Hypothesis Generator: Propose novel testable hypotheses
            3. Experimental Designer: Design experiments to test the hypotheses
            4. Data Analyst: Suggest appropriate analytical approaches
            5. Critical Reviewer: Provide critical feedback throughout
            6. Research Coordinator: Synthesize findings and provide final recommendations

            Let's begin!
            """

            # Initiate group chat
            result = await asyncio.to_thread(
                self.agents["user_proxy"].initiate_chat,
                self.manager,
                message=initial_message,
                max_turns=max_rounds,
            )

            # Extract conversation
            conversation = self.group_chat.messages if self.group_chat else []

            # Analyze results
            findings = self._analyze_conversation(conversation)

            # Update session
            self.current_session.update({
                "status": "completed",
                "end_time": datetime.now(),
                "conversation_rounds": len(conversation),
                "findings": findings,
            })

            self.research_history.append(self.current_session)

            logger.info(f"✅ Research session completed: {session_id}")
            logger.info(f"   Conversation rounds: {len(conversation)}")

            return {
                "session_id": session_id,
                "status": "completed",
                "research_question": research_question,
                "domain": domain,
                "conversation": conversation,
                "findings": findings,
                "metadata": {
                    "start_time": self.current_session["start_time"].isoformat(),
                    "end_time": self.current_session["end_time"].isoformat(),
                    "duration_seconds": (
                        self.current_session["end_time"] -
                        self.current_session["start_time"]
                    ).total_seconds(),
                    "conversation_rounds": len(conversation),
                }
            }

        except Exception as e:
            logger.error(f"Research session failed: {e}")

            if self.current_session:
                self.current_session["status"] = "failed"
                self.current_session["error"] = str(e)

            return {
                "session_id": session_id,
                "status": "failed",
                "error": str(e),
            }

    def _analyze_conversation(self, conversation: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Analyze conversation to extract key findings."""
        findings = {
            "hypotheses": [],
            "experiments": [],
            "insights": [],
            "recommendations": [],
        }

        # Simple keyword-based extraction (can be enhanced with NLP)
        for message in conversation:
            content = message.get("content", "").lower()

            if "hypothesis" in content or "propose" in content:
                findings["hypotheses"].append(message["content"])

            if "experiment" in content or "protocol" in content:
                findings["experiments"].append(message["content"])

            if "insight" in content or "finding" in content:
                findings["insights"].append(message["content"])

            if "recommend" in content or "conclude" in content:
                findings["recommendations"].append(message["content"])

        return findings

    async def shutdown(self):
        """Shutdown the research team."""
        logger.info("Shutting down AI Agents Research Team")
        self.agents = {}
        self.group_chat = None
        self.manager = None
        self.is_initialized = False


# Global research team instance
_research_team_instance: Optional[ResearchTeam] = None


async def initialize_research_team() -> Optional[ResearchTeam]:
    """
    Initialize AI Agents Research Team.

    Returns:
        ResearchTeam instance or None if initialization fails
    """
    global _research_team_instance

    if _research_team_instance is None:
        _research_team_instance = ResearchTeam()
        success = await _research_team_instance.initialize()

        if not success:
            logger.warning("AI Agents Research Team initialization failed - running without agents")
            _research_team_instance = None
            return None

    return _research_team_instance


async def shutdown_research_team():
    """Shutdown AI Agents Research Team."""
    global _research_team_instance

    if _research_team_instance:
        await _research_team_instance.shutdown()
        _research_team_instance = None


def get_research_team() -> Optional[ResearchTeam]:
    """Get current research team instance."""
    return _research_team_instance


def is_research_team_available() -> bool:
    """Check if research team is available and initialized."""
    return _research_team_instance is not None and _research_team_instance.is_initialized
