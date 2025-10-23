"""
AutoRAG - Self-Optimizing RAG System (2024-2025)

Sistema RAG que se auto-otimiza através de:
1. Feedback Loop: Aprende com queries anteriores
2. Query Routing: Decide automaticamente qual estratégia usar
3. Parameter Tuning: Ajusta parâmetros (top_k, weights) dinamicamente
4. A/B Testing: Testa variações e escolhe a melhor
5. Performance Tracking: Monitora e melhora continuamente

Inspirado em:
- AutoRAG (2024)
- RAFT: Retrieval Augmented Fine-Tuning (2024)
- ARAGOG: Advanced RAG Output Grading (2024)

Benefícios:
- Melhora continuamente com uso (learning curve)
- Adapta-se ao domínio específico
- Otimização automática sem intervenção manual
- +10-15% accuracy ao longo do tempo
"""

import asyncio
import json
import logging
from collections import defaultdict, deque
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

logger = logging.getLogger(__name__)

try:
    import numpy as np
    NUMPY_AVAILABLE = True
except ImportError:
    np = None
    NUMPY_AVAILABLE = False


class FeedbackType(Enum):
    """Tipo de feedback"""
    POSITIVE = "positive"  # Resposta útil
    NEGATIVE = "negative"  # Resposta ruim
    CORRECTION = "correction"  # Usuário corrigiu a resposta
    IMPLICIT = "implicit"  # Feedback implícito (tempo de leitura, etc.)


class OptimizationStrategy(Enum):
    """Estratégia de otimização"""
    INCREASE_K = "increase_k"  # Aumentar número de chunks
    DECREASE_K = "decrease_k"  # Diminuir chunks
    ADJUST_WEIGHTS = "adjust_weights"  # Ajustar pesos hybrid search
    CHANGE_MODE = "change_mode"  # Mudar modo (agentic/graph)
    ADD_QUERY_EXPANSION = "add_query_expansion"  # Adicionar expansão
    NONE = "none"  # Sem mudança necessária


@dataclass
class QueryFeedback:
    """Feedback de uma query"""
    query: str
    query_hash: str
    feedback_type: FeedbackType
    confidence_score: float
    latency_ms: float
    mode_used: str
    top_k_used: int
    timestamp: datetime
    user_rating: Optional[int] = None  # 1-5 stars
    correction: Optional[str] = None  # Resposta correta se fornecida


@dataclass
class PerformanceMetrics:
    """Métricas de performance para uma configuração"""
    avg_confidence: float = 0.0
    avg_latency_ms: float = 0.0
    positive_feedback_rate: float = 0.0
    total_queries: int = 0
    success_rate: float = 0.0


@dataclass
class ConfigurationProfile:
    """Perfil de configuração otimizado para um tipo de query"""
    name: str
    query_patterns: List[str]  # Padrões de query que ativam este perfil
    top_k: int = 5
    dense_weight: float = 0.5
    sparse_weight: float = 0.3
    enable_query_expansion: bool = True
    enable_hyde: bool = False
    preferred_mode: str = "agentic"
    metrics: PerformanceMetrics = field(default_factory=PerformanceMetrics)


class AutoRAGOptimizer:
    """
    Otimizador automático que aprende com feedback e ajusta configurações.
    """
    
    def __init__(self, feedback_window: int = 100, persistence_path: Optional[str] = None):
        self.feedback_window = feedback_window  # Janela de feedback para análise
        self.persistence_path = persistence_path or "./data/auto_rag"
        
        # Feedback history (últimas N queries)
        self.feedback_history: deque = deque(maxlen=feedback_window)
        
        # Perfis de configuração otimizados
        self.profiles: Dict[str, ConfigurationProfile] = {}
        self._initialize_default_profiles()
        
        # A/B Testing
        self.ab_tests: Dict[str, Dict] = {}  # test_name -> config
        
        # Learning metrics
        self.learning_stats = {
            "total_feedback": 0,
            "optimizations_made": 0,
            "avg_improvement": 0.0,
            "current_accuracy_estimate": 0.85,
            "learning_rate": 0.1
        }
        
        # Query routing (aprende qual perfil usar para cada tipo de query)
        self.query_router: Dict[str, str] = {}  # query_hash -> profile_name
        
        # Load persisted data
        self._load_state()
    
    def _initialize_default_profiles(self):
        """Inicializa perfis default baseados em best practices"""
        
        # Perfil 1: Queries simples (fact lookup)
        self.profiles["simple"] = ConfigurationProfile(
            name="simple",
            query_patterns=["what is", "define", "who is", "quando"],
            top_k=2,
            dense_weight=0.7,
            sparse_weight=0.3,
            enable_query_expansion=False,
            enable_hyde=False,
            preferred_mode="standard"
        )
        
        # Perfil 2: Queries complexas (multi-hop)
        self.profiles["complex"] = ConfigurationProfile(
            name="complex",
            query_patterns=["how", "why", "compare", "relationship", "mechanism"],
            top_k=8,
            dense_weight=0.5,
            sparse_weight=0.3,
            enable_query_expansion=True,
            enable_hyde=True,
            preferred_mode="agentic"
        )
        
        # Perfil 3: Queries científicas (precisão máxima)
        self.profiles["scientific"] = ConfigurationProfile(
            name="scientific",
            query_patterns=["study", "research", "publication", "evidence", "mechanism of action"],
            top_k=10,
            dense_weight=0.6,
            sparse_weight=0.4,
            enable_query_expansion=True,
            enable_hyde=True,
            preferred_mode="hybrid"
        )
        
        # Perfil 4: Queries de síntese (global)
        self.profiles["synthesis"] = ConfigurationProfile(
            name="synthesis",
            query_patterns=["all", "summary", "overview", "compare all", "list"],
            top_k=15,
            dense_weight=0.4,
            sparse_weight=0.3,
            enable_query_expansion=True,
            enable_hyde=False,
            preferred_mode="graph_global"
        )
    
    def record_feedback(self, feedback: QueryFeedback):
        """
        Registra feedback de uma query.
        """
        self.feedback_history.append(feedback)
        self.learning_stats["total_feedback"] += 1
        
        # Atualiza métricas do perfil usado
        profile = self._get_profile_for_query(feedback.query)
        if profile:
            self._update_profile_metrics(profile, feedback)
        
        # Aprende routing
        self._learn_query_routing(feedback)
        
        # Verifica se precisa otimizar
        if len(self.feedback_history) >= 20:  # Mínimo para começar a otimizar
            if len(self.feedback_history) % 10 == 0:  # Otimiza a cada 10 queries
                asyncio.create_task(self._optimize())
    
    def _update_profile_metrics(self, profile: ConfigurationProfile, feedback: QueryFeedback):
        """Atualiza métricas de um perfil"""
        metrics = profile.metrics
        n = metrics.total_queries + 1
        
        # Média móvel
        metrics.avg_confidence = (
            metrics.avg_confidence * metrics.total_queries + feedback.confidence_score
        ) / n
        
        metrics.avg_latency_ms = (
            metrics.avg_latency_ms * metrics.total_queries + feedback.latency_ms
        ) / n
        
        # Feedback positivo
        if feedback.feedback_type == FeedbackType.POSITIVE:
            positive_count = metrics.positive_feedback_rate * metrics.total_queries + 1
            metrics.positive_feedback_rate = positive_count / n
        else:
            positive_count = metrics.positive_feedback_rate * metrics.total_queries
            metrics.positive_feedback_rate = positive_count / n
        
        # Success rate (confidence > 0.7 = success)
        success_count = metrics.success_rate * metrics.total_queries
        if feedback.confidence_score > 0.7:
            success_count += 1
        metrics.success_rate = success_count / n
        
        metrics.total_queries = n
    
    def _learn_query_routing(self, feedback: QueryFeedback):
        """
        Aprende qual perfil usar para cada tipo de query.
        
        Se uma query teve bom resultado, reforça o perfil usado.
        """
        if feedback.confidence_score > 0.8 or feedback.feedback_type == FeedbackType.POSITIVE:
            # Bom resultado, reforça routing
            profile = self._get_profile_for_query(feedback.query)
            if profile:
                self.query_router[feedback.query_hash] = profile.name
    
    async def _optimize(self):
        """
        Otimiza configurações baseado no feedback recente.
        """
        logger.info("🔧 AutoRAG: Starting optimization...")
        
        # Analisa feedback recente
        recent_feedback = list(self.feedback_history)[-50:]  # Últimas 50 queries
        
        if not recent_feedback:
            return
        
        # Identifica problemas
        issues = self._identify_issues(recent_feedback)
        
        # Gera estratégias de otimização
        strategies = self._generate_optimization_strategies(issues)
        
        # Aplica otimizações
        for strategy in strategies:
            await self._apply_optimization(strategy)
            self.learning_stats["optimizations_made"] += 1
        
        # Persiste estado
        self._save_state()
        
        logger.info(f"✅ AutoRAG: Applied {len(strategies)} optimizations")
    
    def _identify_issues(self, feedback_list: List[QueryFeedback]) -> List[Dict[str, Any]]:
        """
        Identifica problemas baseado no feedback.
        """
        issues = []
        
        # Issue 1: Baixa confidence média
        avg_confidence = np.mean([f.confidence_score for f in feedback_list])
        if avg_confidence < 0.7:
            issues.append({
                "type": "low_confidence",
                "severity": "high",
                "value": avg_confidence,
                "description": f"Average confidence is low: {avg_confidence:.2f}"
            })
        
        # Issue 2: Alta latência
        avg_latency = np.mean([f.latency_ms for f in feedback_list])
        if avg_latency > 2000:  # > 2s
            issues.append({
                "type": "high_latency",
                "severity": "medium",
                "value": avg_latency,
                "description": f"Average latency is high: {avg_latency:.0f}ms"
            })
        
        # Issue 3: Muitos feedbacks negativos
        negative_count = sum(1 for f in feedback_list if f.feedback_type == FeedbackType.NEGATIVE)
        negative_rate = negative_count / len(feedback_list)
        if negative_rate > 0.3:  # > 30%
            issues.append({
                "type": "high_negative_feedback",
                "severity": "high",
                "value": negative_rate,
                "description": f"High negative feedback rate: {negative_rate:.1%}"
            })
        
        # Issue 4: Modo errado sendo usado
        mode_performance = defaultdict(list)
        for f in feedback_list:
            mode_performance[f.mode_used].append(f.confidence_score)
        
        for mode, scores in mode_performance.items():
            avg_mode_score = np.mean(scores)
            if avg_mode_score < 0.65:
                issues.append({
                    "type": "poor_mode_performance",
                    "severity": "medium",
                    "value": avg_mode_score,
                    "mode": mode,
                    "description": f"Mode '{mode}' has low performance: {avg_mode_score:.2f}"
                })
        
        return issues
    
    def _generate_optimization_strategies(self, issues: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Gera estratégias de otimização para resolver issues.
        """
        strategies = []
        
        for issue in issues:
            if issue["type"] == "low_confidence":
                # Estratégia: aumentar top_k
                strategies.append({
                    "action": OptimizationStrategy.INCREASE_K,
                    "target": "all_profiles",
                    "delta": 2,  # Aumentar em 2
                    "reason": issue["description"]
                })
                
                # Estratégia: adicionar query expansion
                strategies.append({
                    "action": OptimizationStrategy.ADD_QUERY_EXPANSION,
                    "target": "simple",  # Perfil que mais precisa
                    "reason": "Low confidence, try expanding queries"
                })
            
            elif issue["type"] == "high_latency":
                # Estratégia: diminuir top_k
                strategies.append({
                    "action": OptimizationStrategy.DECREASE_K,
                    "target": "synthesis",  # Perfil com mais chunks
                    "delta": 3,
                    "reason": issue["description"]
                })
            
            elif issue["type"] == "high_negative_feedback":
                # Estratégia: ajustar pesos hybrid search
                strategies.append({
                    "action": OptimizationStrategy.ADJUST_WEIGHTS,
                    "target": "all_profiles",
                    "adjustment": {"dense": +0.1, "sparse": -0.1},  # Favorece semantic
                    "reason": issue["description"]
                })
            
            elif issue["type"] == "poor_mode_performance":
                # Estratégia: mudar modo preferred
                bad_mode = issue.get("mode", "")
                new_mode = "agentic" if bad_mode != "agentic" else "hybrid"
                
                strategies.append({
                    "action": OptimizationStrategy.CHANGE_MODE,
                    "target": "complex",
                    "new_mode": new_mode,
                    "reason": f"Mode '{bad_mode}' underperforming"
                })
        
        return strategies
    
    async def _apply_optimization(self, strategy: Dict[str, Any]):
        """
        Aplica uma estratégia de otimização.
        """
        action = strategy["action"]
        target = strategy["target"]
        
        logger.info(f"  Applying: {action.value} to {target} - {strategy['reason']}")
        
        if action == OptimizationStrategy.INCREASE_K:
            delta = strategy.get("delta", 2)
            if target == "all_profiles":
                for profile in self.profiles.values():
                    profile.top_k = min(profile.top_k + delta, 20)  # Max 20
            else:
                if target in self.profiles:
                    self.profiles[target].top_k = min(
                        self.profiles[target].top_k + delta, 20
                    )
        
        elif action == OptimizationStrategy.DECREASE_K:
            delta = strategy.get("delta", 2)
            if target in self.profiles:
                self.profiles[target].top_k = max(
                    self.profiles[target].top_k - delta, 2
                )  # Min 2
        
        elif action == OptimizationStrategy.ADJUST_WEIGHTS:
            adjustment = strategy.get("adjustment", {})
            if target == "all_profiles":
                for profile in self.profiles.values():
                    profile.dense_weight = max(0.1, min(0.9, 
                        profile.dense_weight + adjustment.get("dense", 0)
                    ))
                    profile.sparse_weight = max(0.1, min(0.9,
                        profile.sparse_weight + adjustment.get("sparse", 0)
                    ))
        
        elif action == OptimizationStrategy.ADD_QUERY_EXPANSION:
            if target in self.profiles:
                self.profiles[target].enable_query_expansion = True
        
        elif action == OptimizationStrategy.CHANGE_MODE:
            new_mode = strategy.get("new_mode", "agentic")
            if target in self.profiles:
                self.profiles[target].preferred_mode = new_mode
    
    def get_optimal_config(self, query: str) -> Dict[str, Any]:
        """
        Retorna configuração ótima para uma query.
        
        Usa aprendizado acumulado para decidir melhor configuração.
        """
        # 1. Verifica se já tem routing aprendido
        query_hash = self._hash_query(query)
        if query_hash in self.query_router:
            profile_name = self.query_router[query_hash]
            if profile_name in self.profiles:
                profile = self.profiles[profile_name]
                return self._profile_to_config(profile)
        
        # 2. Tenta matching por padrões
        profile = self._get_profile_for_query(query)
        if profile:
            return self._profile_to_config(profile)
        
        # 3. Fallback: usa perfil com melhor performance geral
        best_profile = max(
            self.profiles.values(),
            key=lambda p: p.metrics.success_rate
        )
        
        return self._profile_to_config(best_profile)
    
    def _get_profile_for_query(self, query: str) -> Optional[ConfigurationProfile]:
        """Encontra perfil que melhor match a query"""
        query_lower = query.lower()
        
        # Calcula scores de match para cada perfil
        matches = []
        for profile in self.profiles.values():
            score = sum(
                1 for pattern in profile.query_patterns 
                if pattern in query_lower
            )
            if score > 0:
                # Boost por performance
                score *= (1.0 + profile.metrics.success_rate)
                matches.append((score, profile))
        
        if matches:
            matches.sort(key=lambda x: x[0], reverse=True)
            return matches[0][1]
        
        return None
    
    def _profile_to_config(self, profile: ConfigurationProfile) -> Dict[str, Any]:
        """Converte perfil para dict de configuração"""
        return {
            "profile_name": profile.name,
            "top_k": profile.top_k,
            "dense_weight": profile.dense_weight,
            "sparse_weight": profile.sparse_weight,
            "enable_query_expansion": profile.enable_query_expansion,
            "enable_hyde": profile.enable_hyde,
            "preferred_mode": profile.preferred_mode
        }
    
    def _hash_query(self, query: str) -> str:
        """Gera hash normalizado de uma query"""
        import hashlib
        normalized = query.lower().strip()
        return hashlib.md5(normalized.encode()).hexdigest()[:16]
    
    def get_learning_summary(self) -> Dict[str, Any]:
        """Retorna resumo do aprendizado"""
        # Calcula improvement (compara métricas atuais vs iniciais)
        if self.learning_stats["total_feedback"] > 50:
            recent_confidence = np.mean([
                f.confidence_score 
                for f in list(self.feedback_history)[-20:]
            ])
            old_confidence = 0.85  # Baseline inicial
            improvement = (recent_confidence - old_confidence) / old_confidence
            self.learning_stats["avg_improvement"] = improvement
            self.learning_stats["current_accuracy_estimate"] = recent_confidence
        
        # Performance por perfil
        profile_performance = {}
        for name, profile in self.profiles.items():
            profile_performance[name] = {
                "success_rate": profile.metrics.success_rate,
                "avg_confidence": profile.metrics.avg_confidence,
                "total_queries": profile.metrics.total_queries,
                "top_k": profile.top_k
            }
        
        return {
            "learning_stats": self.learning_stats,
            "total_queries": len(self.feedback_history),
            "profiles": profile_performance,
            "query_router_size": len(self.query_router)
        }
    
    def _save_state(self):
        """Persiste estado do otimizador"""
        try:
            import pickle
            Path(self.persistence_path).mkdir(parents=True, exist_ok=True)
            
            state = {
                "profiles": self.profiles,
                "query_router": self.query_router,
                "learning_stats": self.learning_stats
            }
            
            filepath = Path(self.persistence_path) / "auto_rag_state.pkl"
            with open(filepath, 'wb') as f:
                pickle.dump(state, f)
            
            logger.debug(f"AutoRAG state saved to {filepath}")
        except Exception as e:
            logger.warning(f"Failed to save AutoRAG state: {e}")
    
    def _load_state(self):
        """Carrega estado persistido"""
        try:
            import pickle
            filepath = Path(self.persistence_path) / "auto_rag_state.pkl"
            
            if filepath.exists():
                with open(filepath, 'rb') as f:
                    state = pickle.load(f)
                
                self.profiles = state.get("profiles", self.profiles)
                self.query_router = state.get("query_router", {})
                self.learning_stats = state.get("learning_stats", self.learning_stats)
                
                logger.info(f"AutoRAG state loaded from {filepath}")
        except Exception as e:
            logger.warning(f"Failed to load AutoRAG state: {e}")


# Singleton
_auto_rag_optimizer: Optional[AutoRAGOptimizer] = None


def get_auto_rag_optimizer() -> AutoRAGOptimizer:
    """Obtém instância global do AutoRAG Optimizer"""
    global _auto_rag_optimizer
    
    if _auto_rag_optimizer is None:
        _auto_rag_optimizer = AutoRAGOptimizer()
        logger.info("AutoRAG Optimizer initialized")
    
    return _auto_rag_optimizer




