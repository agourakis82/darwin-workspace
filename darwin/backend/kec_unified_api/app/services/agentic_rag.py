"""
Agentic RAG - RAG com Agentes Autônomos (2025)

Implementa RAG Agentic onde um agente de IA:
- Decide iterativamente quando buscar mais informações
- Avalia qualidade das respostas parciais
- Refina estratégia de busca dinamicamente
- Valida contexto antes de gerar resposta final

Inspirado em:
- ReAct (Yao et al., 2023)
- Reflexion (Shinn et al., 2023)
- Agentic RAG (2024-2025 State of the Art)
"""

import asyncio
import logging
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional, Tuple

logger = logging.getLogger(__name__)

from .vertex_ai_client import VertexAIClient, get_vertex_client
from ..models.rag_models import UnifiedRAGRequest, UnifiedRAGResponse, SearchMethod


class AgentAction(Enum):
    """Ações que o agente pode tomar"""
    SEARCH = "search"  # Buscar mais documentos
    REFINE_QUERY = "refine_query"  # Refinar query de busca
    VERIFY = "verify"  # Verificar se informação é suficiente
    GENERATE = "generate"  # Gerar resposta final
    STOP = "stop"  # Parar (resposta completa)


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
    information_sufficiency: float = 0.0  # 0-1
    confidence_score: float = 0.0  # 0-1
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


class AgenticRAGAgent:
    """
    Agente autônomo para RAG iterativo com decisões inteligentes.
    
    O agente:
    1. Analisa a query original
    2. Decide como buscar informação
    3. Avalia se informação é suficiente
    4. Refina busca se necessário
    5. Valida antes de gerar resposta
    """
    
    def __init__(
        self,
        vertex_client: VertexAIClient,
        retriever: Any,  # HybridRetriever ou similar
        config: Optional[AgenticRAGConfig] = None
    ):
        self.vertex_client = vertex_client
        self.retriever = retriever
        self.config = config or AgenticRAGConfig()
        
        self.stats = {
            "total_queries": 0,
            "avg_iterations": 0.0,
            "avg_docs_retrieved": 0.0,
            "success_rate": 0.0
        }
    
    async def run(self, query: str) -> AgentState:
        """
        Executa o agente para responder uma query.
        
        Loop principal:
        1. THINK: Analisa situação atual
        2. DECIDE: Escolhe próxima ação
        3. ACT: Executa ação
        4. OBSERVE: Avalia resultado
        5. Repete até satisfeito ou max_iterations
        """
        # Inicializa estado
        state = AgentState(
            original_query=query,
            current_query=query,
            max_iterations=self.config.max_iterations
        )
        
        logger.info(f"🤖 Agentic RAG started for: {query[:100]}...")
        
        # Loop principal do agente
        while state.iteration < state.max_iterations and state.needs_more_info:
            state.iteration += 1
            
            if self.config.verbose:
                logger.info(f"📍 Iteration {state.iteration}/{state.max_iterations}")
            
            # 1. THINK: O que sei? O que falta?
            thought = await self._think(state)
            state.thoughts.append(thought)
            
            if self.config.verbose:
                logger.info(f"💭 Thought: {thought[:150]}...")
            
            # 2. DECIDE: Qual ação tomar?
            action, reasoning = await self._decide_action(state)
            state.actions_taken.append((action, reasoning))
            
            if self.config.verbose:
                logger.info(f"🎯 Action: {action.value} - {reasoning[:100]}...")
            
            # 3. ACT: Executa ação
            observation = await self._execute_action(action, state)
            
            # 4. OBSERVE & UPDATE: Avalia resultado
            await self._update_state(state, observation)
            
            # Registra trace para debug
            state.reasoning_trace.append({
                "iteration": state.iteration,
                "thought": thought,
                "action": action.value,
                "action_reasoning": reasoning,
                "observation": observation.get("summary", ""),
                "sufficiency": state.information_sufficiency,
                "confidence": state.confidence_score
            })
            
            # Verifica se deve parar
            if action == AgentAction.STOP or state.information_sufficiency >= 0.9:
                state.needs_more_info = False
                break
        
        # Gera resposta final se ainda não gerou
        if not state.final_answer:
            state.final_answer = await self._generate_final_answer(state)
        
        # Atualiza stats
        self._update_stats(state)
        
        logger.info(f"✅ Agentic RAG completed in {state.iteration} iterations")
        return state
    
    async def _think(self, state: AgentState) -> str:
        """
        THINK: Analisa situação atual e formula pensamento.
        """
        prompt = f"""
        You are an autonomous research agent analyzing a query.
        
        Original query: {state.original_query}
        Current iteration: {state.iteration}/{state.max_iterations}
        Documents gathered so far: {len(state.gathered_documents)}
        Previous searches: {', '.join(state.search_history[-3:])}
        
        Analyze the current situation:
        1. What information do I have?
        2. What critical information is still missing?
        3. Is the gathered information sufficient to answer the original query comprehensively?
        
        Provide a brief analysis (2-3 sentences):
        """
        
        thought = await self.vertex_client.generate_text(prompt, max_tokens=100)
        return thought.strip()
    
    async def _decide_action(self, state: AgentState) -> Tuple[AgentAction, str]:
        """
        DECIDE: Decide próxima ação baseada no estado atual.
        """
        # Se já tem muitos documentos e alta sufficiency, gera resposta
        if state.information_sufficiency >= 0.85 and len(state.gathered_documents) >= 3:
            return AgentAction.GENERATE, "Have sufficient information, will generate answer"
        
        # Se está na última iteração, força geração
        if state.iteration >= state.max_iterations:
            return AgentAction.GENERATE, "Max iterations reached, generating best possible answer"
        
        # Se tem poucos documentos, busca mais
        if len(state.gathered_documents) < 2:
            return AgentAction.SEARCH, "Need more documents for comprehensive answer"
        
        # Pede ao LLM para decidir
        prompt = f"""
        You are an autonomous agent deciding the next action.
        
        Current situation:
        - Query: {state.current_query}
        - Documents: {len(state.gathered_documents)}
        - Information sufficiency: {state.information_sufficiency:.2f}/1.0
        - Last thought: {state.thoughts[-1] if state.thoughts else 'N/A'}
        
        Choose the best next action:
        - SEARCH: If you need more documents
        - REFINE_QUERY: If the search query needs to be more specific
        - VERIFY: If you want to check information sufficiency
        - GENERATE: If you have enough information to answer
        
        Respond with:
        ACTION: [action]
        REASON: [one sentence explaining why]
        """
        
        response = await self.vertex_client.generate_text(prompt, max_tokens=50)
        
        # Parse response
        action_str = "SEARCH"  # Default
        reasoning = "Gathering more information"
        
        for line in response.split('\n'):
            if line.startswith('ACTION:'):
                action_str = line.split('ACTION:')[1].strip().upper()
            elif line.startswith('REASON:'):
                reasoning = line.split('REASON:')[1].strip()
        
        # Map to enum
        action_map = {
            "SEARCH": AgentAction.SEARCH,
            "REFINE": AgentAction.REFINE_QUERY,
            "REFINE_QUERY": AgentAction.REFINE_QUERY,
            "VERIFY": AgentAction.VERIFY,
            "GENERATE": AgentAction.GENERATE
        }
        
        action = action_map.get(action_str, AgentAction.SEARCH)
        
        return action, reasoning
    
    async def _execute_action(self, action: AgentAction, state: AgentState) -> Dict[str, Any]:
        """
        ACT: Executa a ação escolhida.
        """
        if action == AgentAction.SEARCH:
            return await self._action_search(state)
        
        elif action == AgentAction.REFINE_QUERY:
            return await self._action_refine_query(state)
        
        elif action == AgentAction.VERIFY:
            return await self._action_verify(state)
        
        elif action == AgentAction.GENERATE:
            return await self._action_generate(state)
        
        else:
            return {"summary": "No action taken"}
    
    async def _action_search(self, state: AgentState) -> Dict[str, Any]:
        """Executa busca por documentos"""
        try:
            # Busca documentos usando retriever
            docs = await self.retriever.hybrid_search(
                state.current_query,
                top_k=self.config.max_docs_per_search
            )
            
            # Adiciona à memória (evita duplicatas)
            existing_ids = {d["doc_id"] for d in state.gathered_documents}
            new_docs = [d for d in docs if d["doc_id"] not in existing_ids]
            
            state.gathered_documents.extend(new_docs)
            state.search_history.append(state.current_query)
            
            return {
                "action": "search",
                "docs_found": len(new_docs),
                "total_docs": len(state.gathered_documents),
                "summary": f"Retrieved {len(new_docs)} new documents (total: {len(state.gathered_documents)})"
            }
        except Exception as e:
            logger.error(f"Search action failed: {e}")
            return {
                "action": "search",
                "error": str(e),
                "summary": "Search failed"
            }
    
    async def _action_refine_query(self, state: AgentState) -> Dict[str, Any]:
        """Refina a query de busca"""
        prompt = f"""
        Original query: {state.original_query}
        Current query: {state.current_query}
        Previous searches: {', '.join(state.search_history[-3:])}
        
        The current search results are insufficient. Generate a refined, more specific search query
        that targets missing information.
        
        Refined query:
        """
        
        refined_query = await self.vertex_client.generate_text(prompt, max_tokens=30)
        refined_query = refined_query.strip()
        
        state.current_query = refined_query
        
        return {
            "action": "refine_query",
            "new_query": refined_query,
            "summary": f"Refined query to: {refined_query}"
        }
    
    async def _action_verify(self, state: AgentState) -> Dict[str, Any]:
        """Verifica suficiência da informação"""
        if not state.gathered_documents:
            return {
                "action": "verify",
                "sufficient": False,
                "score": 0.0,
                "summary": "No documents gathered yet"
            }
        
        # Prepara contexto dos documentos
        doc_summaries = []
        for i, doc in enumerate(state.gathered_documents[:5], 1):
            doc_summaries.append(f"{i}. {doc['content'][:200]}...")
        
        context = "\n".join(doc_summaries)
        
        prompt = f"""
        Original query: {state.original_query}
        
        Gathered information:
        {context}
        
        Evaluate if this information is sufficient to provide a comprehensive answer.
        
        Rate from 0.0 (insufficient) to 1.0 (fully sufficient).
        Provide only the number:
        """
        
        try:
            response = await self.vertex_client.generate_text(prompt, max_tokens=10)
            score = float(response.strip())
            score = max(0.0, min(1.0, score))
        except:
            score = 0.5  # Default uncertain
        
        sufficient = score >= self.config.min_confidence
        
        return {
            "action": "verify",
            "sufficient": sufficient,
            "score": score,
            "summary": f"Information sufficiency: {score:.2f} ({'sufficient' if sufficient else 'need more'})"
        }
    
    async def _action_generate(self, state: AgentState) -> Dict[str, Any]:
        """Gera resposta final"""
        answer = await self._generate_final_answer(state)
        state.final_answer = answer
        state.needs_more_info = False
        
        return {
            "action": "generate",
            "answer_length": len(answer),
            "summary": "Generated final answer"
        }
    
    async def _update_state(self, state: AgentState, observation: Dict[str, Any]) -> None:
        """Atualiza estado baseado na observação"""
        # Atualiza sufficiency se verificou
        if observation.get("action") == "verify":
            state.information_sufficiency = observation.get("score", state.information_sufficiency)
        
        # Estima sufficiency baseado em documentos
        elif observation.get("action") == "search":
            # Heurística simples: mais docs = mais sufficiency
            doc_count = len(state.gathered_documents)
            state.information_sufficiency = min(doc_count / 5.0, 1.0)
        
        # Atualiza confidence
        state.confidence_score = state.information_sufficiency * 0.8  # Conservador
    
    async def _generate_final_answer(self, state: AgentState) -> str:
        """Gera resposta final baseada em todos os documentos coletados"""
        if not state.gathered_documents:
            return "I don't have enough information to answer this question comprehensively."
        
        # Prepara contexto completo
        context_parts = []
        for i, doc in enumerate(state.gathered_documents[:10], 1):
            context_parts.append(f"[{i}] {doc['content'][:400]}")
        
        context = "\n\n".join(context_parts)
        
        prompt = f"""
        You are DARWIN, a scientific research assistant.
        
        Original question: {state.original_query}
        
        After {state.iteration} iterations of research, I gathered the following information:
        
        {context}
        
        Provide a comprehensive, well-structured answer:
        - Use information from the documents
        - Cite sources as [1], [2], etc.
        - If information is incomplete, acknowledge it
        
        Answer:
        """
        
        answer = await self.vertex_client.generate_text(prompt, max_tokens=300)
        return answer.strip()
    
    def _update_stats(self, state: AgentState) -> None:
        """Atualiza estatísticas"""
        self.stats["total_queries"] += 1
        
        # Média móvel
        n = self.stats["total_queries"]
        self.stats["avg_iterations"] = (
            self.stats["avg_iterations"] * (n - 1) + state.iteration
        ) / n
        
        self.stats["avg_docs_retrieved"] = (
            self.stats["avg_docs_retrieved"] * (n - 1) + len(state.gathered_documents)
        ) / n
        
        # Success se gerou resposta
        success = 1.0 if state.final_answer else 0.0
        self.stats["success_rate"] = (
            self.stats["success_rate"] * (n - 1) + success
        ) / n


class AgenticRAGEngine:
    """
    Engine RAG Agentic completo.
    Wrapper que integra AgenticRAGAgent com RAG++ 2025.
    """
    
    def __init__(self, rag_engine_2025: Any, config: Optional[AgenticRAGConfig] = None):
        self.rag_engine = rag_engine_2025
        self.config = config or AgenticRAGConfig()
        self.agent: Optional[AgenticRAGAgent] = None
    
    async def initialize(self):
        """Inicializa agente"""
        vertex_client = get_vertex_client()
        if not vertex_client:
            raise RuntimeError("Vertex AI client unavailable for Agentic RAG")
        
        self.agent = AgenticRAGAgent(
            vertex_client=vertex_client,
            retriever=self.rag_engine.retriever,
            config=self.config
        )
        
        logger.info("🤖 Agentic RAG Engine initialized")
    
    async def unified_query(self, request: UnifiedRAGRequest) -> UnifiedRAGResponse:
        """Query unificado com agente autônomo"""
        if not self.agent:
            await self.initialize()
        
        start_time = datetime.now()
        
        # Executa agente
        state = await self.agent.run(request.query)
        
        # Prepara response
        sources = []
        if request.include_sources:
            for doc in state.gathered_documents:
                sources.append({
                    "doc_id": doc["doc_id"],
                    "title": doc["metadata"].get("title", ""),
                    "score": doc.get("score", 0.0),
                    "content_preview": doc["content"][:200]
                })
        
        elapsed_ms = (datetime.now() - start_time).total_seconds() * 1000
        
        return UnifiedRAGResponse(
            query=request.query,
            method=SearchMethod.ITERATIVE,  # Agentic é iterativo
            domain=request.domain,
            answer=state.final_answer or "Unable to generate answer",
            confidence_score=state.confidence_score,
            sources=sources,
            reasoning_trace=state.reasoning_trace,
            performance_metrics={
                "total_time_ms": elapsed_ms,
                "iterations": state.iteration,
                "documents_retrieved": len(state.gathered_documents),
                "searches_performed": len(state.search_history),
                "information_sufficiency": state.information_sufficiency,
                "agentic_mode": True
            },
            timestamp=datetime.now()
        )
    
    async def get_health_status(self) -> Dict[str, Any]:
        """Status de saúde"""
        return {
            "healthy": True,
            "mode": "agentic",
            "version": "2025_agentic_v1",
            "stats": self.agent.stats if self.agent else {},
            "config": {
                "max_iterations": self.config.max_iterations,
                "min_confidence": self.config.min_confidence
            }
        }


# Singleton
_agentic_rag_engine: Optional[AgenticRAGEngine] = None


async def get_agentic_rag_engine(rag_engine_2025: Any) -> AgenticRAGEngine:
    """Obtém instância global do Agentic RAG"""
    global _agentic_rag_engine
    
    if _agentic_rag_engine is None:
        _agentic_rag_engine = AgenticRAGEngine(rag_engine_2025)
        await _agentic_rag_engine.initialize()
    
    return _agentic_rag_engine




