"""
Neuro-Symbolic Integration
Master class integrating all neuro-symbolic components
"""

import logging
import asyncio
from typing import Dict, List, Optional, Any
from datetime import datetime, timezone

from .models import (
    NeuroSymbolicResponse, NeuroSymbolicConfig, SpecialistType,
    Memory, MemoryStats, ConsolidationReport
)
from .global_workspace import GlobalWorkspace, NeuralSpecialist, SymbolicSpecialist, HybridSpecialist
from .c2c_bus import C2CommunicationBus
from .ahn_memory import ArtificialHippocampusNetwork
from .calm_loop import CALMReflectiveLoop

logger = logging.getLogger(__name__)


class NeuroSymbolicIntegration:
    """
    Master class integrating all neuro-symbolic components.
    
    Components:
    - Global Workspace (coordination)
    - C2C Communication Bus (model communication)
    - AHN Memory (long-term context)
    - CALM Loop (self-correction)
    """
    
    def __init__(
        self,
        models: Optional[Dict[str, Any]] = None,
        symbolic_kb: Optional[Any] = None,
        config: Optional[NeuroSymbolicConfig] = None
    ):
        """
        Initialize Neuro-Symbolic Integration.
        
        Args:
            models: Dictionary of available models
            symbolic_kb: Symbolic knowledge base
            config: Neuro-Symbolic configuration
        """
        self.config = config or NeuroSymbolicConfig()
        self.models = models or {}
        
        # Initialize components
        self._initialize_components(symbolic_kb)
        
        # Statistics
        self.stats = {
            "queries_processed": 0,
            "c2c_transfers": 0,
            "ahn_retrievals": 0,
            "calm_corrections": 0,
            "processing_times": []
        }
        
        logger.info("🧠 Neuro-Symbolic Integration initialized")
    
    def _initialize_components(self, symbolic_kb: Optional[Any]):
        """Initialize all neuro-symbolic components"""
        # Initialize specialists
        neural_specialist = NeuralSpecialist(self.models.get("neural"))
        symbolic_specialist = SymbolicSpecialist(symbolic_kb)
        hybrid_specialist = HybridSpecialist(neural_specialist, symbolic_specialist)
        
        # Initialize Global Workspace
        self.global_workspace = GlobalWorkspace(
            neural_specialist=neural_specialist,
            symbolic_specialist=symbolic_specialist,
            hybrid_specialist=hybrid_specialist
        )
        
        # Initialize C2C Communication Bus
        self.c2c_bus = C2CommunicationBus(self.models)
        
        # Initialize AHN Memory
        self.ahn_memory = ArtificialHippocampusNetwork(
            working_memory_size=self.config.working_memory_size,
            compression_ratio=self.config.compression_ratio,
            retrieval_k=self.config.retrieval_k
        )
        
        # Initialize CALM Loop
        self.calm_loop = CALMReflectiveLoop(
            base_model=self.models.get("main"),
            adapter_rank=self.config.lora_rank
        )
        
        logger.info("✅ All neuro-symbolic components initialized")
    
    async def process_complex_query(
        self,
        query: str,
        domain: str = "general"
    ) -> NeuroSymbolicResponse:
        """
        Process query using full neuro-symbolic pipeline.
        
        Workflow:
        1. Retrieve relevant memories from AHN
        2. Route to specialists via Global Workspace
        3. Enable C2C communication between specialists
        4. Apply CALM self-correction
        5. Store results in AHN
        
        Args:
            query: Input query
            domain: Domain context
            
        Returns:
            NeuroSymbolicResponse with integrated result
        """
        start_time = datetime.now()
        
        try:
            logger.info(f"🧠 Processing complex query: {query[:100]}...")
            
            # 1. Retrieve context from AHN
            context_memories = []
            if self.config.ahn_enabled:
                context_memories = await self.ahn_memory.retrieve(query)
                self.stats["ahn_retrievals"] += 1
            
            # 2. Process via Global Workspace
            workspace_response = await self.global_workspace.process_query(
                query=query,
                domain=domain
            )
            
            # 3. Enable C2C communication if enabled
            if self.config.c2c_enabled:
                await self._enable_c2c_communication(workspace_response)
                self.stats["c2c_transfers"] += 1
            
            # 4. Apply self-correction via CALM
            corrected_response = workspace_response
            if self.config.calm_enabled:
                calm_output = await self.calm_loop.generate_with_correction(
                    query=query,
                    max_correction_rounds=self.config.max_correction_rounds
                )
                
                # Use CALM output if confidence is higher
                if calm_output.confidence > workspace_response.confidence:
                    corrected_response = workspace_response
                    corrected_response.content = calm_output.content
                    corrected_response.confidence = calm_output.confidence
                    self.stats["calm_corrections"] += calm_output.corrections_applied
            
            # 5. Store in AHN for future retrieval
            if self.config.ahn_enabled:
                await self.ahn_memory.store(
                    content=corrected_response.content,
                    metadata={
                        "query": query,
                        "domain": domain,
                        "confidence": corrected_response.confidence,
                        "specialists": [s.value for s in corrected_response.specialists_consulted],
                        "timestamp": datetime.now(timezone.utc)
                    }
                )
            
            # Calculate processing time
            processing_time = (datetime.now() - start_time).total_seconds()
            self.stats["processing_times"].append(processing_time)
            self.stats["queries_processed"] += 1
            
            # Create final response
            response = NeuroSymbolicResponse(
                content=corrected_response.content,
                confidence=corrected_response.confidence,
                context_used=context_memories,
                specialists_consulted=corrected_response.specialists_consulted,
                corrections_applied=calm_output.corrections_applied if self.config.calm_enabled else 0,
                processing_time_seconds=processing_time,
                c2c_transfers=1 if self.config.c2c_enabled else 0,
                ahn_retrievals=len(context_memories),
                timestamp=datetime.now(timezone.utc)
            )
            
            logger.info(f"✅ Complex query processed: {processing_time:.2f}s, confidence: {response.confidence:.3f}")
            return response
            
        except Exception as e:
            logger.error(f"❌ Complex query processing failed: {e}")
            
            # Return error response
            processing_time = (datetime.now() - start_time).total_seconds()
            return NeuroSymbolicResponse(
                content=f"Error processing query: {str(e)}",
                confidence=0.0,
                context_used=[],
                specialists_consulted=[],
                corrections_applied=0,
                processing_time_seconds=processing_time,
                c2c_transfers=0,
                ahn_retrievals=0,
                timestamp=datetime.now(timezone.utc)
            )
    
    async def _enable_c2c_communication(self, workspace_response):
        """Enable C2C communication between specialists"""
        try:
            # Simulate C2C communication
            # In practice, this would transfer KV caches between models
            
            # Create mock KV cache
            mock_cache = {
                "keys": [[0.1, 0.2, 0.3] for _ in range(10)],
                "values": [[0.4, 0.5, 0.6] for _ in range(10)],
                "layer_id": 0
            }
            
            # Transfer between specialists
            for specialist_type in workspace_response.specialists_consulted:
                if specialist_type != SpecialistType.HYBRID:
                    # Transfer to hybrid specialist
                    await self.c2c_bus.transfer_context(
                        source_model=f"{specialist_type.value}_model",
                        target_model="hybrid_model",
                        context=mock_cache
                    )
            
            logger.debug("🔄 C2C communication enabled between specialists")
            
        except Exception as e:
            logger.warning(f"⚠️ C2C communication failed: {e}")
    
    async def get_memory_stats(self) -> MemoryStats:
        """Get statistics about AHN memory usage"""
        if not self.config.ahn_enabled:
            return MemoryStats(
                working_memory_usage=0.0,
                long_term_memory_size=0,
                compression_efficiency=0.0,
                retrieval_success_rate=0.0,
                consolidation_frequency=0,
                total_memories=0
            )
        
        ahn_stats = self.ahn_memory.get_memory_stats()
        
        return MemoryStats(
            working_memory_usage=ahn_stats["working_memory_usage"],
            long_term_memory_size=ahn_stats["long_term_memory_size"],
            compression_efficiency=ahn_stats["compression_efficiency"],
            retrieval_success_rate=ahn_stats["retrieval_success_rate"],
            consolidation_frequency=ahn_stats["consolidation_frequency"],
            total_memories=ahn_stats["total_memories"]
        )
    
    async def trigger_consolidation(self) -> ConsolidationReport:
        """Manually trigger memory consolidation"""
        if not self.config.ahn_enabled:
            return ConsolidationReport(
                memories_processed=0,
                patterns_extracted=0,
                memories_consolidated=0,
                compression_achieved=0.0,
                processing_time_seconds=0.0
            )
        
        start_time = datetime.now()
        
        try:
            # Trigger periodic consolidation
            await self.ahn_memory.consolidate_periodic()
            
            processing_time = (datetime.now() - start_time).total_seconds()
            
            # Get updated stats
            ahn_stats = self.ahn_memory.get_memory_stats()
            
            return ConsolidationReport(
                memories_processed=ahn_stats["total_memories"],
                patterns_extracted=ahn_stats.get("pattern_index_size", 0),
                memories_consolidated=ahn_stats["consolidation_frequency"],
                compression_achieved=ahn_stats["compression_efficiency"],
                processing_time_seconds=processing_time
            )
            
        except Exception as e:
            logger.error(f"❌ Consolidation failed: {e}")
            processing_time = (datetime.now() - start_time).total_seconds()
            
            return ConsolidationReport(
                memories_processed=0,
                patterns_extracted=0,
                memories_consolidated=0,
                compression_achieved=0.0,
                processing_time_seconds=processing_time
            )
    
    def get_correction_history(self) -> List[Dict[str, Any]]:
        """Get history of CALM self-corrections"""
        if not self.config.calm_enabled:
            return []
        
        return [
            {
                "timestamp": correction.timestamp.isoformat(),
                "error_type": correction.error_type.value,
                "improvement_score": correction.improvement_score,
                "adapter_updated": correction.adapter_updated
            }
            for correction in self.calm_loop.correction_history
        ]
    
    def get_system_stats(self) -> Dict[str, Any]:
        """Get comprehensive system statistics"""
        # Calculate average processing time
        avg_processing_time = 0.0
        if self.stats["processing_times"]:
            avg_processing_time = sum(self.stats["processing_times"]) / len(self.stats["processing_times"])
        
        return {
            "queries_processed": self.stats["queries_processed"],
            "average_processing_time": avg_processing_time,
            "c2c_transfers": self.stats["c2c_transfers"],
            "ahn_retrievals": self.stats["ahn_retrievals"],
            "calm_corrections": self.stats["calm_corrections"],
            "config": {
                "c2c_enabled": self.config.c2c_enabled,
                "ahn_enabled": self.config.ahn_enabled,
                "calm_enabled": self.config.calm_enabled,
                "working_memory_size": self.config.working_memory_size,
                "compression_ratio": self.config.compression_ratio,
                "lora_rank": self.config.lora_rank
            },
            "component_stats": {
                "global_workspace": self.global_workspace.get_workspace_stats(),
                "c2c_bus": self.c2c_bus.get_transfer_stats(),
                "calm_loop": self.calm_loop.get_correction_stats()
            }
        }
    
    async def route_to_specialist(
        self,
        query: str,
        preferred_specialist: Optional[SpecialistType] = None
    ) -> Dict[str, Any]:
        """
        Route query to specific specialist.
        
        Args:
            query: Input query
            preferred_specialist: Preferred specialist type
            
        Returns:
            Specialist response
        """
        try:
            if preferred_specialist:
                # Route to specific specialist
                specialist = self.global_workspace.specialists[preferred_specialist]
                response = await specialist.process(query, [])
                
                return {
                    "specialist_type": preferred_specialist.value,
                    "content": response.content,
                    "confidence": response.confidence,
                    "processing_time_seconds": response.processing_time_seconds,
                    "reasoning_steps": response.reasoning_steps
                }
            else:
                # Use Global Workspace routing
                workspace_response = await self.global_workspace.process_query(query)
                
                return {
                    "specialist_type": "global_workspace",
                    "content": workspace_response.content,
                    "confidence": workspace_response.confidence,
                    "specialists_consulted": [s.value for s in workspace_response.specialists_consulted],
                    "integration_strategy": workspace_response.integration_strategy.value
                }
                
        except Exception as e:
            logger.error(f"❌ Specialist routing failed: {e}")
            return {
                "specialist_type": "error",
                "content": f"Routing failed: {str(e)}",
                "confidence": 0.0,
                "error": str(e)
            }
    
    def update_config(self, new_config: NeuroSymbolicConfig):
        """Update neuro-symbolic configuration"""
        self.config = new_config
        
        # Reinitialize components with new config
        self._initialize_components(None)
        
        logger.info("⚙️ Neuro-Symbolic configuration updated")
    
    async def health_check(self) -> Dict[str, Any]:
        """Perform health check on all components"""
        health_status = {
            "overall_status": "healthy",
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "components": {}
        }
        
        # Check Global Workspace
        try:
            workspace_stats = self.global_workspace.get_workspace_stats()
            health_status["components"]["global_workspace"] = "operational"
        except Exception as e:
            health_status["components"]["global_workspace"] = f"error: {str(e)}"
            health_status["overall_status"] = "degraded"
        
        # Check C2C Bus
        try:
            c2c_stats = self.c2c_bus.get_transfer_stats()
            health_status["components"]["c2c_bus"] = "operational"
        except Exception as e:
            health_status["components"]["c2c_bus"] = f"error: {str(e)}"
            health_status["overall_status"] = "degraded"
        
        # Check AHN Memory
        try:
            if self.config.ahn_enabled:
                ahn_stats = self.ahn_memory.get_memory_stats()
                health_status["components"]["ahn_memory"] = "operational"
            else:
                health_status["components"]["ahn_memory"] = "disabled"
        except Exception as e:
            health_status["components"]["ahn_memory"] = f"error: {str(e)}"
            health_status["overall_status"] = "degraded"
        
        # Check CALM Loop
        try:
            if self.config.calm_enabled:
                calm_stats = self.calm_loop.get_correction_stats()
                health_status["components"]["calm_loop"] = "operational"
            else:
                health_status["components"]["calm_loop"] = "disabled"
        except Exception as e:
            health_status["components"]["calm_loop"] = f"error: {str(e)}"
            health_status["overall_status"] = "degraded"
        
        return health_status
