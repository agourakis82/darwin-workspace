"""
Automatic System Optimizer for KEC Validation
AI-powered optimization of system performance, resource usage, and validation accuracy
"""

import asyncio
import logging
import time
import json
from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass, asdict
from datetime import datetime, timezone
from pathlib import Path

try:
    import numpy as np
    from sklearn.ensemble import GradientBoostingRegressor
    from sklearn.model_selection import cross_val_score
    from sklearn.metrics import mean_squared_error, r2_score
    SKLEARN_AVAILABLE = True
except ImportError:
    SKLEARN_AVAILABLE = False

logger = logging.getLogger(__name__)


@dataclass
class OptimizationTarget:
    """Optimization target configuration"""
    name: str
    metric: str  # "accuracy", "speed", "memory", "cpu"
    weight: float  # 0.0 to 1.0
    target_value: Optional[float] = None
    minimize: bool = True  # True for minimize, False for maximize


@dataclass
class OptimizationResult:
    """Result of optimization"""
    timestamp: str
    target: str
    metric: str
    before_value: float
    after_value: float
    improvement_percent: float
    parameters: Dict[str, Any]
    confidence: float
    recommendations: List[str]


@dataclass
class SystemState:
    """Current system state for optimization"""
    timestamp: str
    cpu_usage: float
    memory_usage: float
    disk_usage: float
    network_io: float
    validation_accuracy: float
    validation_speed: float
    cache_hit_rate: float
    error_rate: float
    active_connections: int


class AutoOptimizer:
    """
    Automatic system optimizer using AI/ML techniques
    
    Features:
    - Multi-objective optimization (accuracy, speed, memory, CPU)
    - Real-time parameter tuning
    - Performance prediction
    - Resource allocation optimization
    - Cache optimization
    - Load balancing
    - Adaptive algorithms
    """
    
    def __init__(
        self,
        optimization_interval: int = 300,  # 5 minutes
        enable_ml_optimization: bool = True,
        enable_parameter_tuning: bool = True,
        enable_resource_optimization: bool = True
    ):
        """
        Initialize auto optimizer
        
        Args:
            optimization_interval: Optimization interval in seconds
            enable_ml_optimization: Enable ML-based optimization
            enable_parameter_tuning: Enable parameter tuning
            enable_resource_optimization: Enable resource optimization
        """
        self.optimization_interval = optimization_interval
        self.enable_ml_optimization = enable_ml_optimization and SKLEARN_AVAILABLE
        self.enable_parameter_tuning = enable_parameter_tuning
        self.enable_resource_optimization = enable_resource_optimization
        
        # Optimization targets
        self.targets = [
            OptimizationTarget("accuracy", "validation_accuracy", 0.4, target_value=0.95, minimize=False),
            OptimizationTarget("speed", "validation_speed", 0.3, target_value=1000.0, minimize=True),  # ms
            OptimizationTarget("memory", "memory_usage", 0.2, target_value=0.8, minimize=True),
            OptimizationTarget("cpu", "cpu_usage", 0.1, target_value=0.7, minimize=True)
        ]
        
        # System state history
        self.state_history: List[SystemState] = []
        self.optimization_history: List[OptimizationResult] = []
        self.max_history_size = 1000
        
        # Current parameters
        self.current_parameters = {
            'cache_size_mb': 512,
            'validation_timeout_ms': 5000,
            'max_concurrent_validations': 10,
            'batch_size': 100,
            'compression_enabled': True,
            'ml_prediction_enabled': True,
            'parallel_processing': True,
            'memory_optimization': True
        }
        
        # ML models for prediction
        self.performance_model = None
        self.resource_model = None
        self.accuracy_model = None
        
        # Optimization state
        self.is_optimizing = False
        self.optimization_task = None
        self.last_optimization = None
        
        # Performance baselines
        self.baseline_performance = {
            'accuracy': 0.85,
            'speed': 2000.0,
            'memory': 0.6,
            'cpu': 0.5
        }
        
        logger.info("🚀 Auto Optimizer initialized")
    
    async def start(self):
        """Start optimization loop"""
        if self.optimization_task:
            return
        
        self.optimization_task = asyncio.create_task(self._optimization_loop())
        logger.info("🚀 Auto Optimizer started")
    
    async def stop(self):
        """Stop optimization loop"""
        if self.optimization_task:
            self.optimization_task.cancel()
            try:
                await self.optimization_task
            except asyncio.CancelledError:
                pass
            self.optimization_task = None
        
        logger.info("🚀 Auto Optimizer stopped")
    
    async def _optimization_loop(self):
        """Main optimization loop"""
        while True:
            try:
                await asyncio.sleep(self.optimization_interval)
                
                if self.is_optimizing:
                    continue
                
                # Collect current system state
                current_state = await self._collect_system_state()
                self.state_history.append(current_state)
                
                # Check if optimization is needed
                if await self._should_optimize(current_state):
                    await self._run_optimization(current_state)
                
                # Trim history
                self._trim_history()
                
            except asyncio.CancelledError:
                break
            except Exception as e:
                logger.error(f"Error in optimization loop: {e}")
    
    async def _collect_system_state(self) -> SystemState:
        """Collect current system state"""
        try:
            # This would integrate with system monitor
            # For now, return mock data
            return SystemState(
                timestamp=datetime.now(timezone.utc).isoformat(),
                cpu_usage=0.5,  # Mock data
                memory_usage=0.6,
                disk_usage=0.3,
                network_io=1000.0,
                validation_accuracy=0.92,
                validation_speed=1500.0,
                cache_hit_rate=0.85,
                error_rate=0.02,
                active_connections=5
            )
        except Exception as e:
            logger.error(f"Error collecting system state: {e}")
            return SystemState(
                timestamp=datetime.now(timezone.utc).isoformat(),
                cpu_usage=0.0,
                memory_usage=0.0,
                disk_usage=0.0,
                network_io=0.0,
                validation_accuracy=0.0,
                validation_speed=0.0,
                cache_hit_rate=0.0,
                error_rate=0.0,
                active_connections=0
            )
    
    async def _should_optimize(self, current_state: SystemState) -> bool:
        """Determine if optimization is needed"""
        if len(self.state_history) < 5:
            return False
        
        # Check if any target is significantly off
        for target in self.targets:
            current_value = getattr(current_state, target.metric)
            target_value = target.target_value
            
            if target_value is None:
                continue
            
            if target.minimize:
                if current_value > target_value * 1.2:  # 20% over target
                    return True
            else:
                if current_value < target_value * 0.8:  # 20% under target
                    return True
        
        # Check for performance degradation
        recent_states = self.state_history[-5:]
        if len(recent_states) >= 5:
            avg_accuracy = sum(s.validation_accuracy for s in recent_states) / len(recent_states)
            if avg_accuracy < self.baseline_performance['accuracy'] * 0.9:
                return True
        
        return False
    
    async def _run_optimization(self, current_state: SystemState):
        """Run optimization process"""
        if self.is_optimizing:
            return
        
        self.is_optimizing = True
        logger.info("🚀 Starting optimization process")
        
        try:
            # Multi-objective optimization
            optimization_results = []
            
            for target in self.targets:
                result = await self._optimize_target(target, current_state)
                if result:
                    optimization_results.append(result)
            
            # Apply best optimizations
            await self._apply_optimizations(optimization_results)
            
            # Train ML models
            if self.enable_ml_optimization:
                await self._train_ml_models()
            
            self.last_optimization = datetime.now(timezone.utc)
            
        except Exception as e:
            logger.error(f"Error in optimization: {e}")
        finally:
            self.is_optimizing = False
    
    async def _optimize_target(self, target: OptimizationTarget, current_state: SystemState) -> Optional[OptimizationResult]:
        """Optimize a specific target"""
        try:
            current_value = getattr(current_state, target.metric)
            
            # Generate parameter candidates
            candidates = await self._generate_parameter_candidates(target)
            
            best_candidate = None
            best_score = float('inf') if target.minimize else float('-inf')
            
            for candidate in candidates:
                # Predict performance with this candidate
                predicted_value = await self._predict_performance(target.metric, candidate)
                
                if predicted_value is None:
                    continue
                
                # Calculate score
                if target.minimize:
                    score = predicted_value
                else:
                    score = -predicted_value  # Maximize by minimizing negative
                
                if (target.minimize and score < best_score) or (not target.minimize and score > best_score):
                    best_score = score
                    best_candidate = candidate
            
            if best_candidate is None:
                return None
            
            # Calculate improvement
            improvement = 0.0
            if target.minimize:
                improvement = ((current_value - best_score) / current_value) * 100
            else:
                improvement = ((best_score - current_value) / current_value) * 100
            
            return OptimizationResult(
                timestamp=datetime.now(timezone.utc).isoformat(),
                target=target.name,
                metric=target.metric,
                before_value=current_value,
                after_value=best_score,
                improvement_percent=improvement,
                parameters=best_candidate,
                confidence=0.8,  # Mock confidence
                recommendations=self._generate_recommendations(target, best_candidate)
            )
            
        except Exception as e:
            logger.error(f"Error optimizing target {target.name}: {e}")
            return None
    
    async def _generate_parameter_candidates(self, target: OptimizationTarget) -> List[Dict[str, Any]]:
        """Generate parameter candidates for optimization"""
        candidates = []
        
        if target.metric == "validation_accuracy":
            candidates = [
                {**self.current_parameters, 'validation_timeout_ms': 3000},
                {**self.current_parameters, 'validation_timeout_ms': 7000},
                {**self.current_parameters, 'batch_size': 50},
                {**self.current_parameters, 'batch_size': 200},
                {**self.current_parameters, 'ml_prediction_enabled': True},
            ]
        elif target.metric == "validation_speed":
            candidates = [
                {**self.current_parameters, 'parallel_processing': True},
                {**self.current_parameters, 'batch_size': 200},
                {**self.current_parameters, 'compression_enabled': False},
                {**self.current_parameters, 'max_concurrent_validations': 20},
            ]
        elif target.metric == "memory_usage":
            candidates = [
                {**self.current_parameters, 'cache_size_mb': 256},
                {**self.current_parameters, 'cache_size_mb': 1024},
                {**self.current_parameters, 'memory_optimization': True},
                {**self.current_parameters, 'compression_enabled': True},
            ]
        elif target.metric == "cpu_usage":
            candidates = [
                {**self.current_parameters, 'max_concurrent_validations': 5},
                {**self.current_parameters, 'parallel_processing': False},
                {**self.current_parameters, 'batch_size': 50},
            ]
        
        return candidates
    
    async def _predict_performance(self, metric: str, parameters: Dict[str, Any]) -> Optional[float]:
        """Predict performance with given parameters"""
        try:
            if not self.enable_ml_optimization or len(self.state_history) < 10:
                # Use simple heuristics
                return self._heuristic_prediction(metric, parameters)
            
            # Use ML model for prediction
            if metric == "validation_accuracy" and self.accuracy_model:
                return await self._ml_prediction(self.accuracy_model, parameters)
            elif metric == "validation_speed" and self.performance_model:
                return await self._ml_prediction(self.performance_model, parameters)
            elif metric in ["memory_usage", "cpu_usage"] and self.resource_model:
                return await self._ml_prediction(self.resource_model, parameters)
            
            return self._heuristic_prediction(metric, parameters)
            
        except Exception as e:
            logger.error(f"Error predicting performance: {e}")
            return None
    
    def _heuristic_prediction(self, metric: str, parameters: Dict[str, Any]) -> float:
        """Simple heuristic-based prediction"""
        if metric == "validation_accuracy":
            # Higher timeout and smaller batch size improve accuracy
            timeout_factor = parameters.get('validation_timeout_ms', 5000) / 5000.0
            batch_factor = 100.0 / parameters.get('batch_size', 100)
            return min(0.99, 0.85 + (timeout_factor - 1) * 0.1 + (batch_factor - 1) * 0.05)
        
        elif metric == "validation_speed":
            # Parallel processing and larger batch size improve speed
            parallel_factor = 2.0 if parameters.get('parallel_processing', True) else 1.0
            batch_factor = parameters.get('batch_size', 100) / 100.0
            concurrent_factor = parameters.get('max_concurrent_validations', 10) / 10.0
            return 2000.0 / (parallel_factor * batch_factor * concurrent_factor)
        
        elif metric == "memory_usage":
            # Cache size and compression affect memory usage
            cache_factor = parameters.get('cache_size_mb', 512) / 512.0
            compression_factor = 0.8 if parameters.get('compression_enabled', True) else 1.0
            return 0.6 * cache_factor * compression_factor
        
        elif metric == "cpu_usage":
            # Concurrent validations and parallel processing affect CPU
            concurrent_factor = parameters.get('max_concurrent_validations', 10) / 10.0
            parallel_factor = 1.5 if parameters.get('parallel_processing', True) else 1.0
            return 0.5 * concurrent_factor * parallel_factor
        
        return 0.0
    
    async def _ml_prediction(self, model, parameters: Dict[str, Any]) -> float:
        """ML-based prediction"""
        try:
            # Convert parameters to feature vector
            features = [
                parameters.get('cache_size_mb', 512),
                parameters.get('validation_timeout_ms', 5000),
                parameters.get('max_concurrent_validations', 10),
                parameters.get('batch_size', 100),
                1.0 if parameters.get('compression_enabled', True) else 0.0,
                1.0 if parameters.get('ml_prediction_enabled', True) else 0.0,
                1.0 if parameters.get('parallel_processing', True) else 0.0,
                1.0 if parameters.get('memory_optimization', True) else 0.0
            ]
            
            features = np.array(features).reshape(1, -1)
            prediction = model.predict(features)[0]
            return float(prediction)
            
        except Exception as e:
            logger.error(f"Error in ML prediction: {e}")
            return self._heuristic_prediction("validation_accuracy", parameters)
    
    async def _apply_optimizations(self, results: List[OptimizationResult]):
        """Apply optimization results"""
        if not results:
            return
        
        # Sort by improvement and confidence
        results.sort(key=lambda r: r.improvement_percent * r.confidence, reverse=True)
        
        # Apply top optimizations
        applied_count = 0
        for result in results[:3]:  # Apply top 3 optimizations
            if result.improvement_percent > 5.0:  # Only apply if >5% improvement
                await self._apply_parameter_changes(result.parameters)
                self.optimization_history.append(result)
                applied_count += 1
                logger.info(f"Applied optimization: {result.target} ({result.improvement_percent:.1f}% improvement)")
        
        if applied_count > 0:
            logger.info(f"Applied {applied_count} optimizations")
    
    async def _apply_parameter_changes(self, parameters: Dict[str, Any]):
        """Apply parameter changes to system"""
        try:
            # Update current parameters
            self.current_parameters.update(parameters)
            
            # Apply changes to system components
            # This would integrate with actual system components
            
            # Example: Update cache size
            if 'cache_size_mb' in parameters:
                # Update cache manager
                pass
            
            # Example: Update validation timeout
            if 'validation_timeout_ms' in parameters:
                # Update validation services
                pass
            
            logger.debug(f"Applied parameter changes: {parameters}")
            
        except Exception as e:
            logger.error(f"Error applying parameter changes: {e}")
    
    def _generate_recommendations(self, target: OptimizationTarget, parameters: Dict[str, Any]) -> List[str]:
        """Generate optimization recommendations"""
        recommendations = []
        
        if target.metric == "validation_accuracy":
            if parameters.get('validation_timeout_ms', 5000) > 5000:
                recommendations.append("Increased validation timeout for better accuracy")
            if parameters.get('batch_size', 100) < 100:
                recommendations.append("Reduced batch size for more precise validation")
        
        elif target.metric == "validation_speed":
            if parameters.get('parallel_processing', True):
                recommendations.append("Enabled parallel processing for faster validation")
            if parameters.get('batch_size', 100) > 100:
                recommendations.append("Increased batch size for better throughput")
        
        elif target.metric == "memory_usage":
            if parameters.get('compression_enabled', True):
                recommendations.append("Enabled compression to reduce memory usage")
            if parameters.get('cache_size_mb', 512) < 512:
                recommendations.append("Reduced cache size to save memory")
        
        elif target.metric == "cpu_usage":
            if parameters.get('max_concurrent_validations', 10) < 10:
                recommendations.append("Reduced concurrent validations to lower CPU usage")
            if not parameters.get('parallel_processing', True):
                recommendations.append("Disabled parallel processing to reduce CPU load")
        
        return recommendations
    
    async def _train_ml_models(self):
        """Train ML models for prediction"""
        if not self.enable_ml_optimization or len(self.state_history) < 50:
            return
        
        try:
            # Prepare training data
            X = []
            y_accuracy = []
            y_speed = []
            y_memory = []
            y_cpu = []
            
            for state in self.state_history:
                # Features: system state
                features = [
                    state.cpu_usage,
                    state.memory_usage,
                    state.disk_usage,
                    state.network_io,
                    state.cache_hit_rate,
                    state.error_rate,
                    state.active_connections
                ]
                X.append(features)
                
                # Targets
                y_accuracy.append(state.validation_accuracy)
                y_speed.append(state.validation_speed)
                y_memory.append(state.memory_usage)
                y_cpu.append(state.cpu_usage)
            
            X = np.array(X)
            
            # Train models
            if len(X) > 20:
                self.accuracy_model = GradientBoostingRegressor(n_estimators=50, random_state=42)
                self.accuracy_model.fit(X, y_accuracy)
                
                self.performance_model = GradientBoostingRegressor(n_estimators=50, random_state=42)
                self.performance_model.fit(X, y_speed)
                
                self.resource_model = GradientBoostingRegressor(n_estimators=50, random_state=42)
                self.resource_model.fit(X, y_memory)
                
                logger.info("🚀 ML optimization models trained")
            
        except Exception as e:
            logger.error(f"Error training ML models: {e}")
    
    def _trim_history(self):
        """Trim history to max size"""
        if len(self.state_history) > self.max_history_size:
            self.state_history = self.state_history[-self.max_history_size:]
        
        if len(self.optimization_history) > self.max_history_size:
            self.optimization_history = self.optimization_history[-self.max_history_size:]
    
    def get_optimization_status(self) -> Dict[str, Any]:
        """Get current optimization status"""
        return {
            "is_optimizing": self.is_optimizing,
            "last_optimization": self.last_optimization.isoformat() if self.last_optimization else None,
            "current_parameters": self.current_parameters,
            "optimization_targets": [asdict(target) for target in self.targets],
            "recent_optimizations": len(self.optimization_history),
            "ml_models_trained": {
                "accuracy_model": self.accuracy_model is not None,
                "performance_model": self.performance_model is not None,
                "resource_model": self.resource_model is not None
            },
            "system_state_history_size": len(self.state_history)
        }
    
    def get_optimization_recommendations(self) -> List[Dict[str, Any]]:
        """Get current optimization recommendations"""
        if not self.state_history:
            return []
        
        current_state = self.state_history[-1]
        recommendations = []
        
        for target in self.targets:
            current_value = getattr(current_state, target.metric)
            target_value = target.target_value
            
            if target_value is None:
                continue
            
            if target.minimize and current_value > target_value:
                recommendations.append({
                    "target": target.name,
                    "metric": target.metric,
                    "current_value": current_value,
                    "target_value": target_value,
                    "improvement_needed": f"{(current_value - target_value) / target_value * 100:.1f}%",
                    "priority": "high" if current_value > target_value * 1.2 else "medium"
                })
            elif not target.minimize and current_value < target_value:
                recommendations.append({
                    "target": target.name,
                    "metric": target.metric,
                    "current_value": current_value,
                    "target_value": target_value,
                    "improvement_needed": f"{(target_value - current_value) / target_value * 100:.1f}%",
                    "priority": "high" if current_value < target_value * 0.8 else "medium"
                })
        
        return recommendations


# Singleton instance
_auto_optimizer: Optional[AutoOptimizer] = None


def get_auto_optimizer() -> AutoOptimizer:
    """Get or create singleton auto optimizer"""
    global _auto_optimizer
    if _auto_optimizer is None:
        _auto_optimizer = AutoOptimizer()
    return _auto_optimizer
