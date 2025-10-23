"""
Cache-to-Cache Communication Bus
Enable direct latent space communication between models
"""

import logging
import numpy as np
from typing import Dict, List, Optional, Any, Tuple
from datetime import datetime, timezone

from .models import KVCache, LatentBridge

logger = logging.getLogger(__name__)


class KVCacheFusion:
    """
    Fuse KV caches from multiple sources using attention mechanism.
    """
    
    def __init__(self, fusion_strategy: str = "attention"):
        self.strategy = fusion_strategy
        self.fusion_history = []
        
        logger.info(f"🔄 KV-Cache Fusion initialized with strategy: {fusion_strategy}")
    
    def fuse(
        self,
        cache_a: Dict[str, Any],
        cache_b: Dict[str, Any],
        weights: Optional[Tuple[float, float]] = None
    ) -> Dict[str, Any]:
        """
        Fuse two KV caches into one unified cache.
        
        Args:
            cache_a: First KV cache
            cache_b: Second KV cache
            weights: Optional weights for fusion (weight_a, weight_b)
            
        Returns:
            Fused KV cache
        """
        if self.strategy == "concatenate":
            return self._concatenate(cache_a, cache_b)
        elif self.strategy == "attention":
            return self._attention_fusion(cache_a, cache_b)
        elif self.strategy == "weighted":
            return self._weighted_fusion(cache_a, cache_b, weights)
        else:
            logger.warning(f"Unknown fusion strategy: {self.strategy}, using concatenate")
            return self._concatenate(cache_a, cache_b)
    
    def _concatenate(self, cache_a: Dict[str, Any], cache_b: Dict[str, Any]) -> Dict[str, Any]:
        """Simple concatenation fusion"""
        try:
            # Extract keys and values
            keys_a = cache_a.get("keys", [])
            values_a = cache_a.get("values", [])
            keys_b = cache_b.get("keys", [])
            values_b = cache_b.get("values", [])
            
            # Convert to numpy arrays for easier manipulation
            if isinstance(keys_a, list):
                keys_a = np.array(keys_a)
            if isinstance(values_a, list):
                values_a = np.array(values_a)
            if isinstance(keys_b, list):
                keys_b = np.array(keys_b)
            if isinstance(values_b, list):
                values_b = np.array(values_b)
            
            # Concatenate along sequence dimension
            fused_keys = np.concatenate([keys_a, keys_b], axis=1) if len(keys_a.shape) > 1 else np.concatenate([keys_a, keys_b])
            fused_values = np.concatenate([values_a, values_b], axis=1) if len(values_a.shape) > 1 else np.concatenate([values_a, values_b])
            
            return {
                "keys": fused_keys.tolist(),
                "values": fused_values.tolist(),
                "fusion_strategy": "concatenate",
                "fused_at": datetime.now(timezone.utc).isoformat()
            }
            
        except Exception as e:
            logger.error(f"❌ Concatenation fusion failed: {e}")
            return cache_a  # Fallback to first cache
    
    def _attention_fusion(self, cache_a: Dict[str, Any], cache_b: Dict[str, Any]) -> Dict[str, Any]:
        """
        Use attention mechanism to intelligently fuse caches.
        
        Idea: Attend over both caches and select most relevant information.
        """
        try:
            # Extract keys and values
            keys_a = np.array(cache_a.get("keys", []))
            values_a = np.array(cache_a.get("values", []))
            keys_b = np.array(cache_b.get("keys", []))
            values_b = np.array(cache_b.get("values", []))
            
            if len(keys_a) == 0 or len(keys_b) == 0:
                return cache_a if len(keys_a) > 0 else cache_b
            
            # Simple attention mechanism
            # Calculate attention scores based on key similarity
            attention_scores = self._calculate_attention_scores(keys_a, keys_b)
            
            # Apply attention to values
            attended_values_a = values_a * attention_scores[:len(values_a)]
            attended_values_b = values_b * attention_scores[len(values_a):]
            
            # Combine attended values
            fused_values = np.concatenate([attended_values_a, attended_values_b])
            fused_keys = np.concatenate([keys_a, keys_b])
            
            return {
                "keys": fused_keys.tolist(),
                "values": fused_values.tolist(),
                "attention_weights": attention_scores.tolist(),
                "fusion_strategy": "attention",
                "fused_at": datetime.now(timezone.utc).isoformat()
            }
            
        except Exception as e:
            logger.error(f"❌ Attention fusion failed: {e}")
            return self._concatenate(cache_a, cache_b)  # Fallback
    
    def _weighted_fusion(self, cache_a: Dict[str, Any], cache_b: Dict[str, Any], weights: Optional[Tuple[float, float]]) -> Dict[str, Any]:
        """Weighted average fusion"""
        try:
            if weights is None:
                weights = (0.5, 0.5)  # Equal weights
            
            weight_a, weight_b = weights
            
            # Extract keys and values
            keys_a = np.array(cache_a.get("keys", []))
            values_a = np.array(cache_a.get("values", []))
            keys_b = np.array(cache_b.get("keys", []))
            values_b = np.array(cache_b.get("values", []))
            
            if len(keys_a) == 0:
                return cache_b
            if len(keys_b) == 0:
                return cache_a
            
            # Ensure same dimensions for weighted average
            min_len = min(len(keys_a), len(keys_b))
            keys_a = keys_a[:min_len]
            values_a = values_a[:min_len]
            keys_b = keys_b[:min_len]
            values_b = values_b[:min_len]
            
            # Weighted average
            fused_keys = weight_a * keys_a + weight_b * keys_b
            fused_values = weight_a * values_a + weight_b * values_b
            
            return {
                "keys": fused_keys.tolist(),
                "values": fused_values.tolist(),
                "weights": {"cache_a": weight_a, "cache_b": weight_b},
                "fusion_strategy": "weighted",
                "fused_at": datetime.now(timezone.utc).isoformat()
            }
            
        except Exception as e:
            logger.error(f"❌ Weighted fusion failed: {e}")
            return self._concatenate(cache_a, cache_b)  # Fallback
    
    def _calculate_attention_scores(self, keys_a: np.ndarray, keys_b: np.ndarray) -> np.ndarray:
        """Calculate attention scores for cache fusion"""
        try:
            # Simple cosine similarity-based attention
            all_keys = np.concatenate([keys_a, keys_b])
            
            # Calculate pairwise similarities
            similarities = np.dot(all_keys, all_keys.T)
            norms = np.linalg.norm(all_keys, axis=1, keepdims=True)
            similarities = similarities / (norms * norms.T + 1e-8)
            
            # Use diagonal as attention scores (self-similarity)
            attention_scores = np.diag(similarities)
            
            # Normalize to [0, 1]
            attention_scores = (attention_scores - attention_scores.min()) / (attention_scores.max() - attention_scores.min() + 1e-8)
            
            return attention_scores
            
        except Exception as e:
            logger.warning(f"⚠️ Attention score calculation failed: {e}")
            # Return uniform attention
            total_len = len(keys_a) + len(keys_b)
            return np.ones(total_len) / total_len


class LatentBridge:
    """Bridge between model latent spaces"""
    
    def __init__(self, source_model: str, target_model: str, projection_matrix: Optional[np.ndarray] = None):
        self.source_model = source_model
        self.target_model = target_model
        self.projection_matrix = projection_matrix
        self.bridge_type = "learned" if projection_matrix is not None else "identity"
        self.confidence = 1.0
        
        logger.info(f"🌉 Latent bridge created: {source_model} -> {target_model} ({self.bridge_type})")
    
    def project(self, cache: Dict[str, Any]) -> Dict[str, Any]:
        """
        Project cache from source to target space.
        
        Args:
            cache: Source cache
            
        Returns:
            Projected cache in target space
        """
        try:
            if self.bridge_type == "identity":
                # No projection needed
                return cache
            
            # Apply projection matrix
            keys = np.array(cache.get("keys", []))
            values = np.array(cache.get("values", []))
            
            if len(keys) == 0:
                return cache
            
            # Project keys and values
            projected_keys = np.dot(keys, self.projection_matrix) if self.projection_matrix is not None else keys
            projected_values = np.dot(values, self.projection_matrix) if self.projection_matrix is not None else values
            
            return {
                "keys": projected_keys.tolist(),
                "values": projected_values.tolist(),
                "projected_from": self.source_model,
                "projected_to": self.target_model,
                "projected_at": datetime.now(timezone.utc).isoformat()
            }
            
        except Exception as e:
            logger.error(f"❌ Projection failed: {e}")
            return cache  # Return original cache on failure


class C2CommunicationBus:
    """
    Enable direct latent space communication between models.
    
    Instead of: Model A → text → Model B
    Use: Model A → KV-cache → Model B (direct)
    
    Advantages:
    - Faster (no tokenization overhead)
    - Richer (preserves semantic structure)
    - More efficient (smaller bandwidth)
    """
    
    def __init__(self, models: Optional[Dict[str, Any]] = None):
        """
        Initialize C2C Communication Bus.
        
        Args:
            models: Dictionary of available models
        """
        self.models = models or {}
        self.cache_fusion = KVCacheFusion()
        self.latent_bridges: Dict[str, LatentBridge] = {}
        self.transfer_history = []
        
        logger.info("🚌 C2C Communication Bus initialized")
    
    async def transfer_context(
        self,
        source_model: str,
        target_model: str,
        context: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Transfer context from source model to target model via latent space.
        
        Steps:
        1. Extract KV cache from source model
        2. Project to common latent space (if models differ)
        3. Inject into target model's cache
        
        Args:
            source_model: Source model identifier
            target_model: Target model identifier
            context: Context to transfer (KV cache)
            
        Returns:
            Fused cache for target model
        """
        try:
            logger.info(f"🔄 C2C transfer: {source_model} -> {target_model}")
            
            # Get bridge (or create if first time)
            bridge = self._get_or_create_bridge(source_model, target_model)
            
            # Project source cache to target space
            projected_cache = bridge.project(context)
            
            # Get target model's existing cache
            target_cache = self._get_model_cache(target_model)
            
            # Fuse with target model's existing cache
            fused_cache = self.cache_fusion.fuse(target_cache, projected_cache)
            
            # Inject into target model
            self._set_model_cache(target_model, fused_cache)
            
            # Record transfer
            transfer_record = {
                "source": source_model,
                "target": target_model,
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "cache_size": len(context.get("keys", [])),
                "bridge_type": bridge.bridge_type
            }
            self.transfer_history.append(transfer_record)
            
            logger.info(f"✅ C2C transfer completed: {len(context.get('keys', []))} keys transferred")
            return fused_cache
            
        except Exception as e:
            logger.error(f"❌ C2C transfer failed: {e}")
            return context  # Return original context on failure
    
    def _get_or_create_bridge(self, source: str, target: str) -> LatentBridge:
        """
        Create projection layer between model latent spaces.
        
        If models have same architecture: identity mapping
        If different: learn projection with small adapter
        """
        key = f"{source}->{target}"
        
        if key not in self.latent_bridges:
            src_model = self.models.get(source)
            tgt_model = self.models.get(target)
            
            if src_model and tgt_model:
                # Check if models have compatible architectures
                if self._are_models_compatible(src_model, tgt_model):
                    self.latent_bridges[key] = LatentBridge(source, target)
                else:
                    # Create learned projection
                    projection_matrix = self._create_projection_matrix(src_model, tgt_model)
                    self.latent_bridges[key] = LatentBridge(source, target, projection_matrix)
            else:
                # Default to identity bridge
                self.latent_bridges[key] = LatentBridge(source, target)
        
        return self.latent_bridges[key]
    
    def _are_models_compatible(self, model_a: Any, model_b: Any) -> bool:
        """Check if two models have compatible architectures"""
        try:
            # Simple compatibility check based on model attributes
            if hasattr(model_a, 'hidden_size') and hasattr(model_b, 'hidden_size'):
                return model_a.hidden_size == model_b.hidden_size
            
            if hasattr(model_a, 'embed_dim') and hasattr(model_b, 'embed_dim'):
                return model_a.embed_dim == model_b.embed_dim
            
            # Default to compatible if we can't determine
            return True
            
        except Exception:
            return True
    
    def _create_projection_matrix(self, source_model: Any, target_model: Any) -> np.ndarray:
        """Create projection matrix between model latent spaces"""
        try:
            # Get dimensions
            src_dim = getattr(source_model, 'hidden_size', 768)
            tgt_dim = getattr(target_model, 'hidden_size', 768)
            
            if src_dim == tgt_dim:
                # Identity matrix
                return np.eye(src_dim)
            else:
                # Random projection matrix (in practice, would be learned)
                return np.random.randn(src_dim, tgt_dim) * 0.1
                
        except Exception as e:
            logger.warning(f"⚠️ Failed to create projection matrix: {e}")
            # Return identity matrix as fallback
            return np.eye(768)
    
    def _get_model_cache(self, model_id: str) -> Dict[str, Any]:
        """Get current cache from model"""
        model = self.models.get(model_id)
        if model and hasattr(model, 'get_cache'):
            return model.get_cache()
        else:
            # Return empty cache
            return {"keys": [], "values": []}
    
    def _set_model_cache(self, model_id: str, cache: Dict[str, Any]):
        """Set cache in model"""
        model = self.models.get(model_id)
        if model and hasattr(model, 'set_cache'):
            model.set_cache(cache)
        else:
            # Store in models dict
            if model_id not in self.models:
                self.models[model_id] = {}
            self.models[model_id]['cache'] = cache
    
    def get_transfer_stats(self) -> Dict[str, Any]:
        """Get C2C transfer statistics"""
        if not self.transfer_history:
            return {"total_transfers": 0}
        
        # Calculate statistics
        total_transfers = len(self.transfer_history)
        unique_pairs = len(set(f"{t['source']}->{t['target']}" for t in self.transfer_history))
        
        # Count by bridge type
        bridge_types = {}
        for transfer in self.transfer_history:
            bridge_type = transfer.get('bridge_type', 'unknown')
            bridge_types[bridge_type] = bridge_types.get(bridge_type, 0) + 1
        
        # Calculate average cache size
        avg_cache_size = sum(t.get('cache_size', 0) for t in self.transfer_history) / total_transfers
        
        return {
            "total_transfers": total_transfers,
            "unique_model_pairs": unique_pairs,
            "bridge_types": bridge_types,
            "average_cache_size": avg_cache_size,
            "active_bridges": len(self.latent_bridges),
            "fusion_strategy": self.cache_fusion.strategy
        }
    
    def clear_history(self):
        """Clear transfer history"""
        self.transfer_history = []
        logger.info("🧹 C2C transfer history cleared")
    
    def get_bridge_info(self) -> List[Dict[str, Any]]:
        """Get information about all bridges"""
        bridge_info = []
        for key, bridge in self.latent_bridges.items():
            bridge_info.append({
                "key": key,
                "source": bridge.source_model,
                "target": bridge.target_model,
                "type": bridge.bridge_type,
                "confidence": bridge.confidence
            })
        return bridge_info
