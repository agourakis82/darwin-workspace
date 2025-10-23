"""
Global Workspace Theory Module
Central coordination module inspired by Global Workspace Theory
"""

import asyncio
import logging
from typing import Dict, List, Optional, Any
from datetime import datetime, timezone

from .models import (
    CoherentResponse, RoutingDecision, SpecialistType, RoutingStrategy,
    IntegrationStrategy, SpecialistResponse
)

logger = logging.getLogger(__name__)


class BaseSpecialist:
    """Base class for cognitive specialists"""
    
    def __init__(self, specialist_type: SpecialistType):
        self.specialist_type = specialist_type
        self.processing_count = 0
        self.total_processing_time = 0.0
    
    async def process(self, query: str, context: List[str]) -> SpecialistResponse:
        """Process a query with given context"""
        raise NotImplementedError
    
    def get_stats(self) -> Dict[str, Any]:
        """Get specialist statistics"""
        avg_time = self.total_processing_time / max(self.processing_count, 1)
        return {
            "type": self.specialist_type,
            "processing_count": self.processing_count,
            "total_processing_time": self.total_processing_time,
            "average_processing_time": avg_time
        }


class NeuralSpecialist(BaseSpecialist):
    """Neural specialist for pattern recognition and learning"""
    
    def __init__(self, model=None):
        super().__init__(SpecialistType.NEURAL)
        self.model = model
        self.pattern_cache = {}
    
    async def process(self, query: str, context: List[str]) -> SpecialistResponse:
        """Process query using neural pattern recognition"""
        start_time = datetime.now()
        
        # Simulate neural processing
        await asyncio.sleep(0.1)  # Simulate processing time
        
        # Pattern recognition logic
        patterns = self._recognize_patterns(query, context)
        
        # Generate neural response
        response_content = self._generate_neural_response(query, patterns)
        confidence = self._calculate_neural_confidence(patterns)
        
        # Update stats
        self.processing_count += 1
        processing_time = (datetime.now() - start_time).total_seconds()
        self.total_processing_time += processing_time
        
        return SpecialistResponse(
            specialist_type=self.specialist_type,
            content=response_content,
            confidence=confidence,
            processing_time_seconds=processing_time,
            reasoning_steps=[
                f"Recognized {len(patterns)} patterns",
                "Applied neural network processing",
                "Generated pattern-based response"
            ]
        )
    
    def _recognize_patterns(self, query: str, context: List[str]) -> List[str]:
        """Recognize patterns in query and context"""
        patterns = []
        query_lower = query.lower()
        
        # Simple pattern recognition
        if "correlation" in query_lower:
            patterns.append("statistical_correlation")
        if "causal" in query_lower:
            patterns.append("causal_relationship")
        if "network" in query_lower:
            patterns.append("network_analysis")
        if "machine learning" in query_lower:
            patterns.append("ml_pattern")
        if "biomaterials" in query_lower:
            patterns.append("biomaterials_domain")
        
        # Context patterns
        for ctx in context:
            if "experiment" in ctx.lower():
                patterns.append("experimental_context")
            if "hypothesis" in ctx.lower():
                patterns.append("hypothesis_context")
        
        return patterns
    
    def _generate_neural_response(self, query: str, patterns: List[str]) -> str:
        """Generate response based on recognized patterns"""
        if not patterns:
            return f"Neural analysis of '{query}': No clear patterns detected. Consider additional context."
        
        response_parts = [f"Neural analysis of '{query}':"]
        response_parts.append(f"Recognized patterns: {', '.join(patterns)}")
        
        if "statistical_correlation" in patterns:
            response_parts.append("Statistical correlation analysis suggests examining variable relationships.")
        if "causal_relationship" in patterns:
            response_parts.append("Causal analysis indicates investigating temporal and mechanistic relationships.")
        if "network_analysis" in patterns:
            response_parts.append("Network analysis reveals complex system interactions.")
        if "biomaterials_domain" in patterns:
            response_parts.append("Biomaterials domain knowledge suggests considering material properties and cellular interactions.")
        
        return " ".join(response_parts)
    
    def _calculate_neural_confidence(self, patterns: List[str]) -> float:
        """Calculate confidence based on pattern recognition"""
        if not patterns:
            return 0.3
        
        # Higher confidence with more patterns
        base_confidence = 0.6
        pattern_bonus = min(0.3, len(patterns) * 0.1)
        
        return min(1.0, base_confidence + pattern_bonus)


class SymbolicSpecialist(BaseSpecialist):
    """Symbolic specialist for logical reasoning and knowledge representation"""
    
    def __init__(self, knowledge_base=None):
        super().__init__(SpecialistType.SYMBOLIC)
        self.knowledge_base = knowledge_base or {}
        self.logical_rules = self._initialize_logical_rules()
    
    async def process(self, query: str, context: List[str]) -> SpecialistResponse:
        """Process query using symbolic reasoning"""
        start_time = datetime.now()
        
        # Simulate symbolic processing
        await asyncio.sleep(0.15)  # Simulate processing time
        
        # Logical reasoning
        reasoning_steps = self._perform_logical_reasoning(query, context)
        
        # Generate symbolic response
        response_content = self._generate_symbolic_response(query, reasoning_steps)
        confidence = self._calculate_symbolic_confidence(reasoning_steps)
        
        # Update stats
        self.processing_count += 1
        processing_time = (datetime.now() - start_time).total_seconds()
        self.total_processing_time += processing_time
        
        return SpecialistResponse(
            specialist_type=self.specialist_type,
            content=response_content,
            confidence=confidence,
            processing_time_seconds=processing_time,
            reasoning_steps=reasoning_steps
        )
    
    def _initialize_logical_rules(self) -> Dict[str, List[str]]:
        """Initialize logical reasoning rules"""
        return {
            "if_then": [
                "If A causes B, then B cannot cause A",
                "If A correlates with B, then B correlates with A",
                "If A is necessary for B, then B implies A"
            ],
            "logical_operators": [
                "AND: Both conditions must be true",
                "OR: At least one condition must be true",
                "NOT: Condition must be false",
                "IMPLIES: If premise is true, conclusion must be true"
            ],
            "scientific_principles": [
                "Correlation does not imply causation",
                "Statistical significance requires appropriate sample size",
                "Reproducibility is essential for scientific validity"
            ]
        }
    
    def _perform_logical_reasoning(self, query: str, context: List[str]) -> List[str]:
        """Perform logical reasoning on query"""
        reasoning_steps = []
        query_lower = query.lower()
        
        # Check for logical operators
        if "if" in query_lower and "then" in query_lower:
            reasoning_steps.append("Identified conditional statement")
            reasoning_steps.append("Applied if-then logical rule")
        
        if "and" in query_lower:
            reasoning_steps.append("Identified conjunction (AND)")
            reasoning_steps.append("Both conditions must be satisfied")
        
        if "or" in query_lower:
            reasoning_steps.append("Identified disjunction (OR)")
            reasoning_steps.append("At least one condition must be satisfied")
        
        # Check for scientific principles
        if "correlation" in query_lower and "causation" in query_lower:
            reasoning_steps.append("Applied principle: correlation ≠ causation")
        
        if "statistical" in query_lower:
            reasoning_steps.append("Applied statistical reasoning principles")
        
        # Context-based reasoning
        for ctx in context:
            if "hypothesis" in ctx.lower():
                reasoning_steps.append("Applied hypothesis testing logic")
            if "experiment" in ctx.lower():
                reasoning_steps.append("Applied experimental design principles")
        
        return reasoning_steps
    
    def _generate_symbolic_response(self, query: str, reasoning_steps: List[str]) -> str:
        """Generate response based on symbolic reasoning"""
        if not reasoning_steps:
            return f"Symbolic analysis of '{query}': No clear logical structure detected."
        
        response_parts = [f"Symbolic analysis of '{query}':"]
        response_parts.append("Logical reasoning steps:")
        
        for step in reasoning_steps:
            response_parts.append(f"- {step}")
        
        # Add logical conclusion
        if "conditional" in " ".join(reasoning_steps):
            response_parts.append("Conclusion: Conditional logic applied successfully.")
        elif "statistical" in " ".join(reasoning_steps):
            response_parts.append("Conclusion: Statistical principles applied.")
        else:
            response_parts.append("Conclusion: Logical analysis completed.")
        
        return " ".join(response_parts)
    
    def _calculate_symbolic_confidence(self, reasoning_steps: List[str]) -> float:
        """Calculate confidence based on logical reasoning"""
        if not reasoning_steps:
            return 0.4
        
        # Higher confidence with more reasoning steps
        base_confidence = 0.7
        reasoning_bonus = min(0.2, len(reasoning_steps) * 0.05)
        
        return min(1.0, base_confidence + reasoning_bonus)


class HybridSpecialist(BaseSpecialist):
    """Hybrid specialist combining neural and symbolic approaches"""
    
    def __init__(self, neural_specialist: NeuralSpecialist, symbolic_specialist: SymbolicSpecialist):
        super().__init__(SpecialistType.HYBRID)
        self.neural = neural_specialist
        self.symbolic = symbolic_specialist
    
    async def process(self, query: str, context: List[str]) -> SpecialistResponse:
        """Process query using hybrid approach"""
        start_time = datetime.now()
        
        # Get responses from both specialists
        neural_response = await self.neural.process(query, context)
        symbolic_response = await self.symbolic.process(query, context)
        
        # Integrate responses
        integrated_content = self._integrate_responses(neural_response, symbolic_response)
        integrated_confidence = self._integrate_confidence(neural_response, symbolic_response)
        
        # Update stats
        self.processing_count += 1
        processing_time = (datetime.now() - start_time).total_seconds()
        self.total_processing_time += processing_time
        
        return SpecialistResponse(
            specialist_type=self.specialist_type,
            content=integrated_content,
            confidence=integrated_confidence,
            processing_time_seconds=processing_time,
            reasoning_steps=[
                "Applied neural pattern recognition",
                "Applied symbolic logical reasoning",
                "Integrated neural and symbolic insights"
            ]
        )
    
    def _integrate_responses(self, neural: SpecialistResponse, symbolic: SpecialistResponse) -> str:
        """Integrate neural and symbolic responses"""
        return f"Hybrid Analysis:\n\nNeural Insights: {neural.content}\n\nSymbolic Analysis: {symbolic.content}\n\nIntegrated Conclusion: The combination of pattern recognition and logical reasoning provides a comprehensive understanding of the query."
    
    def _integrate_confidence(self, neural: SpecialistResponse, symbolic: SpecialistResponse) -> float:
        """Integrate confidence scores"""
        # Weighted average with slight bias toward symbolic for hybrid
        return (neural.confidence * 0.4 + symbolic.confidence * 0.6)


class GlobalWorkspace:
    """
    Central coordination module inspired by Global Workspace Theory.
    
    Aggregates outputs from neural, symbolic, and hybrid specialists
    to provide coherent, integrated responses.
    """
    
    def __init__(
        self,
        neural_specialist: Optional[NeuralSpecialist] = None,
        symbolic_specialist: Optional[SymbolicSpecialist] = None,
        hybrid_specialist: Optional[HybridSpecialist] = None
    ):
        """
        Initialize Global Workspace with specialists.
        
        Args:
            neural_specialist: Neural pattern recognition specialist
            symbolic_specialist: Symbolic reasoning specialist
            hybrid_specialist: Hybrid integration specialist
        """
        # Initialize specialists
        self.neural = neural_specialist or NeuralSpecialist()
        self.symbolic = symbolic_specialist or SymbolicSpecialist()
        self.hybrid = hybrid_specialist or HybridSpecialist(self.neural, self.symbolic)
        
        self.specialists = {
            SpecialistType.NEURAL: self.neural,
            SpecialistType.SYMBOLIC: self.symbolic,
            SpecialistType.HYBRID: self.hybrid
        }
        
        self.context_buffer = []  # Unified context
        self.attention_weights = {  # Which specialist to listen to
            SpecialistType.NEURAL: 0.3,
            SpecialistType.SYMBOLIC: 0.3,
            SpecialistType.HYBRID: 0.4
        }
        
        # Routing and integration strategies
        self.routing_strategies = {
            "logic": [SpecialistType.SYMBOLIC],
            "math": [SpecialistType.SYMBOLIC],
            "pattern": [SpecialistType.NEURAL],
            "recognition": [SpecialistType.NEURAL],
            "complex": [SpecialistType.HYBRID],
            "reasoning": [SpecialistType.HYBRID],
            "analysis": [SpecialistType.NEURAL, SpecialistType.SYMBOLIC]
        }
        
        logger.info("🌐 Global Workspace initialized with cognitive specialists")
    
    async def process_query(
        self,
        query: str,
        domain: str = "general"
    ) -> CoherentResponse:
        """
        Route query to appropriate specialists and aggregate responses.
        
        Workflow:
        1. Determine which specialists are relevant
        2. Broadcast query to relevant specialists
        3. Collect responses
        4. Integrate responses in workspace
        5. Generate coherent output
        
        Args:
            query: Input query
            domain: Domain context
            
        Returns:
            CoherentResponse with integrated output
        """
        logger.info(f"🌐 Processing query in Global Workspace: {query[:100]}...")
        
        # 1. Determine routing
        routing = self._determine_routing(query, domain)
        
        # 2. Broadcast to specialists
        responses = await asyncio.gather(*[
            self.specialists[spec].process(query, self.context_buffer)
            for spec in routing.active_specialists
        ])
        
        # 3. Integrate in workspace
        integrated = self._integrate_responses(
            responses,
            routing.integration_strategy
        )
        
        # 4. Update context buffer
        self._update_context(query, integrated)
        
        logger.info(f"✅ Global Workspace processing complete: {len(responses)} specialists consulted")
        return integrated
    
    def _determine_routing(self, query: str, domain: str) -> RoutingDecision:
        """
        Decide which specialists to activate based on query.
        
        Rules:
        - Logic/math queries → symbolic specialist
        - Pattern recognition → neural specialist
        - Complex reasoning → all specialists (hybrid)
        
        Args:
            query: Input query
            domain: Domain context
            
        Returns:
            RoutingDecision with specialist selection
        """
        query_lower = query.lower()
        domain_lower = domain.lower()
        
        # Determine routing strategy
        if any(keyword in query_lower for keyword in ["logic", "mathematical", "proof", "theorem"]):
            strategy = RoutingStrategy.SYMBOLIC_ONLY
            active_specialists = [SpecialistType.SYMBOLIC]
            reasoning = "Query contains logical/mathematical content"
            
        elif any(keyword in query_lower for keyword in ["pattern", "recognize", "classify", "similar"]):
            strategy = RoutingStrategy.NEURAL_ONLY
            active_specialists = [SpecialistType.NEURAL]
            reasoning = "Query requires pattern recognition"
            
        elif any(keyword in query_lower for keyword in ["analyze", "complex", "comprehensive", "integrate"]):
            strategy = RoutingStrategy.PARALLEL
            active_specialists = [SpecialistType.NEURAL, SpecialistType.SYMBOLIC, SpecialistType.HYBRID]
            reasoning = "Query requires comprehensive analysis"
            
        else:
            # Default to hybrid for general queries
            strategy = RoutingStrategy.HYBRID_ONLY
            active_specialists = [SpecialistType.HYBRID]
            reasoning = "General query, using hybrid approach"
        
        # Adjust based on domain
        if domain_lower in ["biomaterials", "physics", "chemistry"]:
            # Scientific domains benefit from both neural and symbolic
            if strategy == RoutingStrategy.SYMBOLIC_ONLY:
                active_specialists.append(SpecialistType.NEURAL)
                strategy = RoutingStrategy.ADAPTIVE
                reasoning += " (added neural for scientific domain)"
        
        # Calculate confidence in routing decision
        confidence = 0.8 if len(active_specialists) == 1 else 0.7
        
        return RoutingDecision(
            active_specialists=active_specialists,
            routing_strategy=strategy,
            confidence=confidence,
            reasoning=reasoning,
            estimated_cost=len(active_specialists) * 10.0
        )
    
    def _integrate_responses(
        self,
        responses: List[SpecialistResponse],
        strategy: IntegrationStrategy
    ) -> CoherentResponse:
        """
        Integrate specialist responses using specified strategy.
        
        Args:
            responses: List of specialist responses
            strategy: Integration strategy to use
            
        Returns:
            CoherentResponse with integrated content
        """
        if not responses:
            return CoherentResponse(
                content="No specialist responses available",
                confidence=0.0,
                specialists_consulted=[],
                integration_strategy=strategy,
                reasoning_trace=["No responses to integrate"]
            )
        
        if len(responses) == 1:
            # Single response, no integration needed
            response = responses[0]
            return CoherentResponse(
                content=response.content,
                confidence=response.confidence,
                specialists_consulted=[response.specialist_type],
                integration_strategy=strategy,
                attention_weights={response.specialist_type: 1.0},
                reasoning_trace=response.reasoning_steps
            )
        
        # Multiple responses, apply integration strategy
        if strategy == IntegrationStrategy.WEIGHTED_AVERAGE:
            return self._weighted_average_integration(responses)
        elif strategy == IntegrationStrategy.CONSENSUS:
            return self._consensus_integration(responses)
        elif strategy == IntegrationStrategy.HIERARCHICAL:
            return self._hierarchical_integration(responses)
        elif strategy == IntegrationStrategy.ATTENTION_BASED:
            return self._attention_based_integration(responses)
        else:
            # Default to weighted average
            return self._weighted_average_integration(responses)
    
    def _weighted_average_integration(self, responses: List[SpecialistResponse]) -> CoherentResponse:
        """Integrate responses using weighted average"""
        total_confidence = sum(r.confidence for r in responses)
        weighted_content_parts = []
        attention_weights = {}
        
        for response in responses:
            weight = response.confidence / total_confidence
            attention_weights[response.specialist_type] = weight
            
            content_part = f"[{response.specialist_type.value.upper()}] {response.content}"
            weighted_content_parts.append(content_part)
        
        integrated_content = "\n\n".join(weighted_content_parts)
        integrated_content += f"\n\n[INTEGRATED] Weighted average confidence: {total_confidence / len(responses):.3f}"
        
        return CoherentResponse(
            content=integrated_content,
            confidence=total_confidence / len(responses),
            specialists_consulted=[r.specialist_type for r in responses],
            integration_strategy=IntegrationStrategy.WEIGHTED_AVERAGE,
            attention_weights=attention_weights,
            reasoning_trace=["Applied weighted average integration"]
        )
    
    def _consensus_integration(self, responses: List[SpecialistResponse]) -> CoherentResponse:
        """Integrate responses using consensus approach"""
        # Find common themes
        all_content = " ".join(r.content for r in responses)
        common_themes = self._extract_common_themes(responses)
        
        consensus_content = f"Consensus Analysis:\n\nCommon themes identified: {', '.join(common_themes)}\n\n"
        
        for response in responses:
            consensus_content += f"[{response.specialist_type.value.upper()}] {response.content}\n\n"
        
        consensus_content += f"[CONSENSUS] Agreement level: {len(common_themes) / max(len(responses), 1):.2f}"
        
        return CoherentResponse(
            content=consensus_content,
            confidence=sum(r.confidence for r in responses) / len(responses),
            specialists_consulted=[r.specialist_type for r in responses],
            integration_strategy=IntegrationStrategy.CONSENSUS,
            reasoning_trace=["Applied consensus integration", f"Found {len(common_themes)} common themes"]
        )
    
    def _hierarchical_integration(self, responses: List[SpecialistResponse]) -> CoherentResponse:
        """Integrate responses using hierarchical approach"""
        # Sort by confidence (highest first)
        sorted_responses = sorted(responses, key=lambda r: r.confidence, reverse=True)
        
        primary = sorted_responses[0]
        secondary = sorted_responses[1:] if len(sorted_responses) > 1 else []
        
        hierarchical_content = f"[PRIMARY - {primary.specialist_type.value.upper()}] {primary.content}\n\n"
        
        for response in secondary:
            hierarchical_content += f"[SUPPORTING - {response.specialist_type.value.upper()}] {response.content}\n\n"
        
        hierarchical_content += f"[HIERARCHICAL] Primary confidence: {primary.confidence:.3f}"
        
        return CoherentResponse(
            content=hierarchical_content,
            confidence=primary.confidence,
            specialists_consulted=[r.specialist_type for r in responses],
            integration_strategy=IntegrationStrategy.HIERARCHICAL,
            attention_weights={primary.specialist_type: 1.0},
            reasoning_trace=["Applied hierarchical integration", f"Primary: {primary.specialist_type.value}"]
        )
    
    def _attention_based_integration(self, responses: List[SpecialistResponse]) -> CoherentResponse:
        """Integrate responses using attention mechanism"""
        # Calculate attention weights based on confidence and processing time
        total_weight = 0
        attention_weights = {}
        
        for response in responses:
            # Weight based on confidence and inverse processing time
            weight = response.confidence * (1.0 / max(response.processing_time_seconds, 0.1))
            attention_weights[response.specialist_type] = weight
            total_weight += weight
        
        # Normalize weights
        for spec_type in attention_weights:
            attention_weights[spec_type] /= total_weight
        
        # Generate attention-based content
        attention_content = "Attention-Based Integration:\n\n"
        
        for response in responses:
            weight = attention_weights[response.specialist_type]
            attention_content += f"[ATTENTION: {weight:.2f} - {response.specialist_type.value.upper()}] {response.content}\n\n"
        
        attention_content += f"[ATTENTION] Total attention distributed across {len(responses)} specialists"
        
        return CoherentResponse(
            content=attention_content,
            confidence=sum(r.confidence * attention_weights[r.specialist_type] for r in responses),
            specialists_consulted=[r.specialist_type for r in responses],
            integration_strategy=IntegrationStrategy.ATTENTION_BASED,
            attention_weights=attention_weights,
            reasoning_trace=["Applied attention-based integration"]
        )
    
    def _extract_common_themes(self, responses: List[SpecialistResponse]) -> List[str]:
        """Extract common themes from responses"""
        # Simple theme extraction based on keywords
        all_words = []
        for response in responses:
            words = response.content.lower().split()
            all_words.extend(words)
        
        # Count word frequencies
        word_counts = {}
        for word in all_words:
            if len(word) > 3:  # Skip short words
                word_counts[word] = word_counts.get(word, 0) + 1
        
        # Find common words (appearing in multiple responses)
        common_themes = []
        for word, count in word_counts.items():
            if count > 1:  # Appears in multiple responses
                common_themes.append(word)
        
        return common_themes[:5]  # Return top 5 common themes
    
    def _update_context(self, query: str, response: CoherentResponse):
        """Update context buffer with new information"""
        context_entry = {
            "query": query,
            "response": response.content,
            "confidence": response.confidence,
            "specialists": response.specialists_consulted,
            "timestamp": datetime.now(timezone.utc)
        }
        
        self.context_buffer.append(context_entry)
        
        # Keep only recent context (last 10 entries)
        if len(self.context_buffer) > 10:
            self.context_buffer = self.context_buffer[-10:]
    
    def get_workspace_stats(self) -> Dict[str, Any]:
        """Get Global Workspace statistics"""
        return {
            "specialists": {
                spec_type: specialist.get_stats()
                for spec_type, specialist in self.specialists.items()
            },
            "context_buffer_size": len(self.context_buffer),
            "attention_weights": self.attention_weights,
            "routing_strategies": list(self.routing_strategies.keys())
        }
