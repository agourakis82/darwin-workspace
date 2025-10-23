"""
Neuro-Symbolic Architecture - Data Models
Pydantic models for C2C, AHN, and CALM components
"""

from typing import Dict, List, Optional, Any, Union, Tuple
from pydantic import BaseModel, Field
from datetime import datetime, timezone
from enum import Enum
import torch


class SpecialistType(str, Enum):
    """Types of cognitive specialists"""
    NEURAL = "neural"
    SYMBOLIC = "symbolic"
    HYBRID = "hybrid"


class RoutingStrategy(str, Enum):
    """Routing strategies for query processing"""
    NEURAL_ONLY = "neural_only"
    SYMBOLIC_ONLY = "symbolic_only"
    HYBRID_ONLY = "hybrid_only"
    ADAPTIVE = "adaptive"
    PARALLEL = "parallel"


class IntegrationStrategy(str, Enum):
    """Strategies for integrating specialist responses"""
    WEIGHTED_AVERAGE = "weighted_average"
    CONSENSUS = "consensus"
    HIERARCHICAL = "hierarchical"
    ATTENTION_BASED = "attention_based"


class MemoryType(str, Enum):
    """Types of memory in AHN"""
    WORKING = "working"
    CONSOLIDATION = "consolidation"
    LONG_TERM = "long_term"


class CorrectionType(str, Enum):
    """Types of corrections in CALM"""
    CONSISTENCY = "consistency"
    CONFIDENCE = "confidence"
    FACTUAL = "factual"
    LOGICAL = "logical"


class CoherentResponse(BaseModel):
    """Coherent response from Global Workspace"""
    content: str = Field(..., description="Integrated response content")
    confidence: float = Field(..., ge=0.0, le=1.0, description="Overall confidence")
    specialists_consulted: List[SpecialistType] = Field(..., description="Specialists that contributed")
    integration_strategy: IntegrationStrategy = Field(..., description="Strategy used for integration")
    attention_weights: Dict[SpecialistType, float] = Field(default_factory=dict, description="Attention weights")
    reasoning_trace: List[str] = Field(default_factory=list, description="Reasoning steps")
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class RoutingDecision(BaseModel):
    """Decision about which specialists to activate"""
    active_specialists: List[SpecialistType] = Field(..., description="Specialists to activate")
    routing_strategy: RoutingStrategy = Field(..., description="Routing strategy used")
    confidence: float = Field(..., ge=0.0, le=1.0, description="Confidence in routing decision")
    reasoning: str = Field(..., description="Reasoning for routing decision")
    estimated_cost: float = Field(0.0, description="Estimated computational cost")


class KVCache(BaseModel):
    """Key-Value cache representation"""
    keys: List[List[float]] = Field(..., description="Attention keys")
    values: List[List[float]] = Field(..., description="Attention values")
    attention_weights: Optional[List[List[float]]] = Field(None, description="Attention weights")
    layer_id: int = Field(..., description="Transformer layer ID")
    head_id: Optional[int] = Field(None, description="Attention head ID")


class LatentBridge(BaseModel):
    """Bridge between model latent spaces"""
    source_model: str = Field(..., description="Source model identifier")
    target_model: str = Field(..., description="Target model identifier")
    projection_matrix: Optional[List[List[float]]] = Field(None, description="Projection matrix")
    bridge_type: str = Field("learned", description="Type of bridge (identity, learned, etc.)")
    confidence: float = Field(1.0, ge=0.0, le=1.0, description="Bridge confidence")


class MemoryChunk(BaseModel):
    """Memory chunk in AHN"""
    id: str = Field(..., description="Unique chunk identifier")
    content: str = Field(..., description="Memory content")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Memory metadata")
    importance: float = Field(0.5, ge=0.0, le=1.0, description="Memory importance")
    access_count: int = Field(0, description="Number of times accessed")
    last_accessed: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class CompressedConcept(BaseModel):
    """Compressed concept in AHN"""
    id: str = Field(..., description="Concept identifier")
    latent_representation: List[float] = Field(..., description="Compressed latent representation")
    key_patterns: List[str] = Field(default_factory=list, description="Key patterns extracted")
    original_length: int = Field(..., description="Original content length")
    compressed_length: int = Field(..., description="Compressed representation length")
    compression_ratio: float = Field(..., description="Compression ratio")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Concept metadata")
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class Memory(BaseModel):
    """Memory item for retrieval"""
    id: str = Field(..., description="Memory identifier")
    content: str = Field(..., description="Memory content")
    type: MemoryType = Field(..., description="Memory type")
    relevance_score: float = Field(..., ge=0.0, le=1.0, description="Relevance to query")
    confidence: float = Field(..., ge=0.0, le=1.0, description="Memory confidence")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Memory metadata")
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class CALMOutput(BaseModel):
    """Output from CALM reflective loop"""
    content: str = Field(..., description="Generated content")
    confidence: float = Field(..., ge=0.0, le=1.0, description="Output confidence")
    corrections_applied: int = Field(0, description="Number of corrections applied")
    evaluation_scores: Dict[str, float] = Field(default_factory=dict, description="Evaluation scores")
    correction_history: List[Dict[str, Any]] = Field(default_factory=list, description="Correction history")
    warning: Optional[str] = Field(None, description="Warning message if any")
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class ErrorAnalysis(BaseModel):
    """Analysis of errors for correction"""
    error_type: CorrectionType = Field(..., description="Type of error detected")
    error_description: str = Field(..., description="Description of the error")
    input_context: str = Field(..., description="Input context where error occurred")
    model_output: str = Field(..., description="Model output with error")
    expected_output: Optional[str] = Field(None, description="Expected correct output")
    confidence: float = Field(..., ge=0.0, le=1.0, description="Confidence in error detection")
    correction_strategy: str = Field(..., description="Strategy for correction")


class CorrectionRecord(BaseModel):
    """Record of a correction applied"""
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    error_type: CorrectionType = Field(..., description="Type of error corrected")
    correction_applied: Dict[str, Any] = Field(..., description="Correction details")
    improvement_score: float = Field(..., ge=0.0, le=1.0, description="Improvement achieved")
    adapter_updated: bool = Field(False, description="Whether adapter was updated")


class NeuroSymbolicResponse(BaseModel):
    """Response from neuro-symbolic system"""
    content: str = Field(..., description="Final response content")
    confidence: float = Field(..., ge=0.0, le=1.0, description="Overall confidence")
    context_used: List[Memory] = Field(default_factory=list, description="Context memories used")
    specialists_consulted: List[SpecialistType] = Field(..., description="Specialists consulted")
    corrections_applied: int = Field(0, description="Number of CALM corrections applied")
    processing_time_seconds: float = Field(..., description="Total processing time")
    c2c_transfers: int = Field(0, description="Number of C2C transfers")
    ahn_retrievals: int = Field(0, description="Number of AHN retrievals")
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class NeuroSymbolicConfig(BaseModel):
    """Configuration for neuro-symbolic system"""
    working_memory_size: int = Field(4096, description="Working memory size in tokens")
    compression_ratio: float = Field(0.1, description="AHN compression ratio")
    retrieval_k: int = Field(5, description="Number of memories to retrieve")
    lora_rank: int = Field(8, description="LoRA adapter rank for CALM")
    max_correction_rounds: int = Field(3, description="Maximum CALM correction rounds")
    confidence_threshold: float = Field(0.9, description="Confidence threshold for stopping")
    c2c_enabled: bool = Field(True, description="Enable C2C communication")
    ahn_enabled: bool = Field(True, description="Enable AHN memory")
    calm_enabled: bool = Field(True, description="Enable CALM correction")


class MemoryStats(BaseModel):
    """Statistics about AHN memory usage"""
    working_memory_usage: float = Field(..., description="Working memory usage ratio")
    long_term_memory_size: int = Field(..., description="Number of long-term memories")
    compression_efficiency: float = Field(..., description="Compression efficiency")
    retrieval_success_rate: float = Field(..., description="Retrieval success rate")
    consolidation_frequency: int = Field(..., description="Consolidation frequency")
    total_memories: int = Field(..., description="Total number of memories")


class ConsolidationReport(BaseModel):
    """Report from memory consolidation"""
    memories_processed: int = Field(..., description="Number of memories processed")
    patterns_extracted: int = Field(..., description="Number of patterns extracted")
    memories_consolidated: int = Field(..., description="Number of memories consolidated")
    compression_achieved: float = Field(..., description="Compression ratio achieved")
    processing_time_seconds: float = Field(..., description="Processing time")
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class SpecialistResponse(BaseModel):
    """Response from a cognitive specialist"""
    specialist_type: SpecialistType = Field(..., description="Type of specialist")
    content: str = Field(..., description="Specialist response content")
    confidence: float = Field(..., ge=0.0, le=1.0, description="Specialist confidence")
    processing_time_seconds: float = Field(..., description="Processing time")
    resources_used: Dict[str, Any] = Field(default_factory=dict, description="Resources used")
    reasoning_steps: List[str] = Field(default_factory=list, description="Reasoning steps")
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
