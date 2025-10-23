"""
Agentic RAG Local - Agentes Autônomos com Ollama (2025)

Adaptação do Agentic RAG para uso 100% local:
- Ollama para LLM inference
- Sem dependências de cloud (Vertex AI)
- ReAct loop com Self-RAG verification

O agente:
1. THINK → Analisa query e decide próxima ação
2. DECIDE → Escolhe: SEARCH | REFINE_QUERY | VERIFY | GENERATE | STOP
3. ACT → Executa ação escolhida
4. OBSERVE → Avalia resultado e continua ou para
"""

import asyncio
import logging
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional, Tuple

logger = logging.getLogger(__name__)


class AgentAction(Enum):
    """Ações que o agente pode tomar"""
    SEARCH = "search"
    REFINE_QUERY = "refine_query"
    VERIFY = "verify"
    GENERATE = "generate"
    STOP = "stop"


@dataclass
class AgentState:
    """Estado do agente durante execução"""
    original_query: str
    current_query: str
    iteration: int = 0
    max_iterations: int = 5
    
    # Memória de trabalho
    gathered_documents: List[Dict[str, Any]] = field(default_factory=list)
    search_history: List[str] = field(default_factory=list)
    thoughts: List[str] = field(default_factory=list)
    actions_taken: List[Tuple[AgentAction, str]] = field(default_factory=list)
    
    # Avaliação
    information_sufficiency: float = 0.0
    confidence_score: float = 0.0
    needs_more_info: bool = True
    
    # Resultado
    final_answer: Optional[str] = None
    reasoning_trace: List[Dict[str, Any]] = field(default_factory=list)


@dataclass
class AgenticRAGConfig:
    """Configuração do Agentic RAG"""
    max_iterations: int = 5
    min_confidence: float = 0.7
    max_docs_per_search: int = 5
    enable_query_refinement: bool = True
    enable_verification: bool = True
    verbose: bool = True


class AgenticRAGAgentLocal:
    """
    Agente autônomo para RAG iterativo com Ollama Local.
    """
    
    def __init__(
        self,
        ollama_client: Any,  # OllamaClient
        retriever: Any,  # Retriever (Qdrant, HybridSearch, etc.)
        config: Optional[AgenticRAGConfig] = None
    ):
        self.ollama_client = ollama_client
        self.retriever = retriever
        self.config = config or AgenticRAGConfig()
        
        self.stats = {
            "total_queries": 0,
            "avg_iterations": 0.0,
            "avg_docs_retrieved": 0.0,
            "success_rate": 0.0
        }
        
        logger.info("🤖 Agentic RAG Local initialized (autonomous decision-making)")
    
    async def _think(self, state: AgentState) -> Tuple[AgentAction, str]:
        """
        THINK: Agente analisa estado e decide próxima ação.
        """
        # Build context
        context = f"""You are an autonomous RAG agent. Your goal: answer this query with high confidence.

Original Query: {state.original_query}
Current Query: {state.current_query}
Iteration: {state.iteration + 1}/{state.max_iterations}

Documents gathered so far: {len(state.gathered_documents)}
Previous searches: {', '.join(state.search_history[-3:]) if state.search_history else 'None'}
Information sufficiency: {state.information_sufficiency:.2f}
Confidence: {state.confidence_score:.2f}

Available actions:
- SEARCH: Search for more documents
- REFINE_QUERY: Refine the search query
- VERIFY: Verify if information is sufficient
- GENERATE: Generate final answer
- STOP: Stop (answer ready)

Think step-by-step and decide the BEST action.

Thought:"""

        try:
            response = await self.ollama_client.generate(
                prompt=context,
                max_tokens=300,
                temperature=0.7
            )
            
            thought = response.strip()
            
            # Parse action from thought
            action = self._parse_action(thought, state)
            
            state.thoughts.append(thought)
            
            return action, thought
            
        except Exception as e:
            logger.error(f"Think failed: {e}")
            # Fallback: decide based on state
            if len(state.gathered_documents) == 0:
                return AgentAction.SEARCH, "No documents yet, searching..."
            elif state.information_sufficiency < 0.5:
                return AgentAction.SEARCH, "Information insufficient, searching more..."
            else:
                return AgentAction.GENERATE, "Information sufficient, generating answer..."
    
    def _parse_action(self, thought: str, state: AgentState) -> AgentAction:
        """Parse action from agent's thought"""
        thought_lower = thought.lower()
        
        # Priority rules
        if "search" in thought_lower or "find" in thought_lower or "look for" in thought_lower:
            return AgentAction.SEARCH
        elif "refine" in thought_lower or "rephrase" in thought_lower:
            return AgentAction.REFINE_QUERY
        elif "verify" in thought_lower or "check" in thought_lower:
            return AgentAction.VERIFY
        elif "generate" in thought_lower or "answer" in thought_lower or "respond" in thought_lower:
            return AgentAction.GENERATE
        elif "stop" in thought_lower or "done" in thought_lower or "sufficient" in thought_lower:
            return AgentAction.STOP
        
        # Heuristic fallback
        if len(state.gathered_documents) == 0:
            return AgentAction.SEARCH
        elif state.iteration >= state.max_iterations - 1:
            return AgentAction.GENERATE
        else:
            return AgentAction.VERIFY
    
    async def _act(
        self,
        action: AgentAction,
        state: AgentState
    ) -> Any:
        """
        ACT: Execute chosen action.
        """
        if action == AgentAction.SEARCH:
            return await self._search(state)
        
        elif action == AgentAction.REFINE_QUERY:
            return await self._refine_query(state)
        
        elif action == AgentAction.VERIFY:
            return await self._verify_information(state)
        
        elif action == AgentAction.GENERATE:
            return await self._generate_answer(state)
        
        elif action == AgentAction.STOP:
            return None
        
        return None
    
    async def _search(self, state: AgentState) -> List[Dict[str, Any]]:
        """Search for documents"""
        try:
            results = await self.retriever.search(
                query=state.current_query,
                top_k=self.config.max_docs_per_search
            )
            
            # Add to gathered documents
            for result in results:
                if result not in state.gathered_documents:
                    state.gathered_documents.append(result)
            
            state.search_history.append(state.current_query)
            
            logger.debug(f"Search returned {len(results)} documents")
            return results
            
        except Exception as e:
            logger.error(f"Search failed: {e}")
            return []
    
    async def _refine_query(self, state: AgentState) -> str:
        """Refine search query"""
        prompt = f"""Refine this search query to find more relevant information.

Original query: {state.original_query}
Current query: {state.current_query}
Documents found so far: {len(state.gathered_documents)}
Previous searches: {', '.join(state.search_history)}

What information is still missing?
Generate a REFINED search query (one line only):"""

        try:
            refined = await self.ollama_client.generate(
                prompt=prompt,
                max_tokens=100,
                temperature=0.5
            )
            
            refined_query = refined.strip().split('\n')[0].strip()
            state.current_query = refined_query
            
            logger.debug(f"Refined query: {refined_query}")
            return refined_query
            
        except Exception as e:
            logger.error(f"Query refinement failed: {e}")
            return state.current_query
    
    async def _verify_information(self, state: AgentState) -> Dict[str, float]:
        """Verify if information is sufficient"""
        if not state.gathered_documents:
            state.information_sufficiency = 0.0
            state.confidence_score = 0.0
            state.needs_more_info = True
            return {"sufficiency": 0.0, "confidence": 0.0}
        
        # Build context summary
        docs_summary = "\n\n".join([
            f"Doc {i+1}: {doc.get('content', '')[:200]}..."
            for i, doc in enumerate(state.gathered_documents[:3])
        ])
        
        prompt = f"""Evaluate if these documents provide enough information to answer the query.

Query: {state.original_query}

Documents:
{docs_summary}

Rate on scale 0-1:
1. Information Sufficiency (0=none, 1=complete):
2. Confidence in answer (0=low, 1=high):

Format:
Sufficiency: 0.X
Confidence: 0.Y"""

        try:
            response = await self.ollama_client.generate(
                prompt=prompt,
                max_tokens=200,
                temperature=0.3
            )
            
            # Parse scores
            import re
            sufficiency_match = re.search(r'sufficiency:\s*([0-9.]+)', response, re.IGNORECASE)
            confidence_match = re.search(r'confidence:\s*([0-9.]+)', response, re.IGNORECASE)
            
            sufficiency = float(sufficiency_match.group(1)) if sufficiency_match else 0.5
            confidence = float(confidence_match.group(1)) if confidence_match else 0.5
            
            state.information_sufficiency = sufficiency
            state.confidence_score = confidence
            state.needs_more_info = sufficiency < self.config.min_confidence
            
            logger.debug(f"Verification: sufficiency={sufficiency:.2f}, confidence={confidence:.2f}")
            return {"sufficiency": sufficiency, "confidence": confidence}
            
        except Exception as e:
            logger.error(f"Verification failed: {e}")
            state.information_sufficiency = 0.5
            state.confidence_score = 0.5
            return {"sufficiency": 0.5, "confidence": 0.5}
    
    async def _generate_answer(self, state: AgentState) -> str:
        """Generate final answer"""
        if not state.gathered_documents:
            return "I don't have enough information to answer this question."
        
        # Build context
        context = "\n\n".join([
            f"[Source {i+1}]\n{doc.get('content', '')}"
            for i, doc in enumerate(state.gathered_documents[:5])
        ])
        
        prompt = f"""Answer the query using ONLY the information from these sources.

Query: {state.original_query}

Sources:
{context}

Instructions:
- Synthesize information from sources
- Cite sources ([Source N])
- Be concise but complete
- If information is partial, say so

Answer:"""

        try:
            answer = await self.ollama_client.generate(
                prompt=prompt,
                max_tokens=800,
                temperature=0.4
            )
            
            state.final_answer = answer.strip()
            logger.debug("Generated final answer")
            return state.final_answer
            
        except Exception as e:
            logger.error(f"Generation failed: {e}")
            return "Failed to generate answer."
    
    async def query(
        self,
        query: str,
        max_iterations: Optional[int] = None
    ) -> Dict[str, Any]:
        """
        Main agentic RAG query loop: THINK → DECIDE → ACT → OBSERVE
        """
        # Initialize state
        state = AgentState(
            original_query=query,
            current_query=query,
            max_iterations=max_iterations or self.config.max_iterations
        )
        
        start_time = datetime.now()
        
        # Agentic loop
        while state.iteration < state.max_iterations:
            state.iteration += 1
            
            # THINK: Decide next action
            action, thought = await self._think(state)
            
            state.actions_taken.append((action, thought))
            
            if self.config.verbose:
                logger.info(f"[Iter {state.iteration}] Action: {action.value}")
            
            # STOP condition
            if action == AgentAction.STOP:
                if state.final_answer is None:
                    state.final_answer = await self._generate_answer(state)
                break
            
            # ACT: Execute action
            await self._act(action, state)
            
            # OBSERVE: Check if done
            if action == AgentAction.GENERATE:
                break
            
            # Auto-stop if confidence high
            if state.information_sufficiency >= self.config.min_confidence:
                if state.final_answer is None:
                    state.final_answer = await self._generate_answer(state)
                break
        
        # Final answer if not generated
        if state.final_answer is None:
            state.final_answer = await self._generate_answer(state)
        
        # Stats
        duration = (datetime.now() - start_time).total_seconds()
        
        self.stats["total_queries"] += 1
        self.stats["avg_iterations"] = (
            (self.stats["avg_iterations"] * (self.stats["total_queries"] - 1) + state.iteration)
            / self.stats["total_queries"]
        )
        self.stats["avg_docs_retrieved"] = (
            (self.stats["avg_docs_retrieved"] * (self.stats["total_queries"] - 1) + len(state.gathered_documents))
            / self.stats["total_queries"]
        )
        
        return {
            "answer": state.final_answer,
            "confidence": state.confidence_score,
            "sources": state.gathered_documents,
            "iterations": state.iteration,
            "reasoning_trace": [
                {"iteration": i+1, "action": action.value, "thought": thought}
                for i, (action, thought) in enumerate(state.actions_taken)
            ],
            "duration_seconds": duration,
            "success": state.confidence_score >= self.config.min_confidence
        }
    
    def get_stats(self) -> Dict[str, Any]:
        """Get agent statistics"""
        return self.stats.copy()



