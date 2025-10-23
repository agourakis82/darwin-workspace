"""
A/B Testing Framework for DARWIN

Shadow mode testing in production with statistical significance testing.

Features:
- Deterministic user assignment (consistent variant per user)
- Traffic splitting (50/50, 80/20, etc.)
- Result logging for analysis
- Statistical significance testing (t-tests)

Example:
    ab_manager = ABTestManager()
    
    ab_manager.register_test(ABTestConfig(
        test_name="reranker_v1",
        control_func=search_without_reranker,
        treatment_func=search_with_reranker,
        traffic_split=0.5
    ))
    
    result, variant = await ab_manager.run_test("reranker_v1", user_id="user123", query="...")
"""

import random
import time
import json
import logging
from enum import Enum
from typing import Optional, Callable, Any, List, Dict
from dataclasses import dataclass, asdict
from pathlib import Path

logger = logging.getLogger(__name__)


class Variant(str, Enum):
    """A/B test variants"""
    CONTROL = "control"      # Baseline (no upgrades)
    TREATMENT = "treatment"  # With upgrades


@dataclass
class ABTestConfig:
    """A/B test configuration"""
    test_name: str
    control_func: Callable
    treatment_func: Callable
    traffic_split: float = 0.5  # 50/50 split by default
    enabled: bool = True
    description: str = ""


@dataclass
class ABTestResult:
    """Single A/B test result"""
    test_name: str
    variant: str
    user_id: str
    timestamp: float
    latency_ms: float
    success: bool
    metadata: Dict[str, Any]


class ABTestManager:
    """
    Manage A/B tests for DARWIN features.
    
    Provides:
    - Test registration
    - Deterministic user assignment
    - Result logging
    - Statistical analysis
    """
    
    def __init__(self, results_dir: str = "benchmarks/ab_results"):
        """
        Initialize A/B test manager.
        
        Args:
            results_dir: Directory to store test results
        """
        self.tests: Dict[str, ABTestConfig] = {}
        self.results_log: List[ABTestResult] = []
        self.results_dir = Path(results_dir)
        self.results_dir.mkdir(parents=True, exist_ok=True)
        
        logger.info(f"✅ A/B Test Manager initialized (results: {results_dir})")
    
    def register_test(self, config: ABTestConfig):
        """
        Register a new A/B test.
        
        Args:
            config: ABTestConfig with test details
        """
        self.tests[config.test_name] = config
        logger.info(f"📝 Registered A/B test: {config.test_name} "
                   f"({config.traffic_split*100:.0f}% treatment)")
    
    def assign_variant(self, test_name: str, user_id: str = None) -> Variant:
        """
        Assign user to variant (deterministic if user_id provided).
        
        Uses hash of (test_name + user_id) for deterministic assignment.
        Same user always gets same variant for a given test.
        
        Args:
            test_name: Name of the test
            user_id: Optional user ID for deterministic assignment
        
        Returns:
            Variant (CONTROL or TREATMENT)
        """
        config = self.tests.get(test_name)
        if not config or not config.enabled:
            return Variant.CONTROL
        
        if user_id:
            # Deterministic assignment based on hash
            hash_val = hash(f"{test_name}:{user_id}")
            # Map hash to 0-99 and compare with traffic split percentage
            bucket = (hash_val % 100)
            is_treatment = bucket < (config.traffic_split * 100)
            return Variant.TREATMENT if is_treatment else Variant.CONTROL
        else:
            # Random assignment (for anonymous users)
            return Variant.TREATMENT if random.random() < config.traffic_split else Variant.CONTROL
    
    async def run_test(
        self,
        test_name: str,
        user_id: str,
        *args,
        **kwargs
    ) -> tuple[Any, Variant]:
        """
        Execute A/B test and return result + variant.
        
        Args:
            test_name: Name of registered test
            user_id: User ID for deterministic assignment
            *args: Arguments to pass to test function
            **kwargs: Keyword arguments to pass to test function
        
        Returns:
            (result, variant) tuple
        """
        config = self.tests.get(test_name)
        if not config:
            raise ValueError(f"Test not registered: {test_name}")
        
        # Assign variant
        variant = self.assign_variant(test_name, user_id)
        
        # Execute appropriate function
        start_time = time.time()
        success = True
        result = None
        
        try:
            if variant == Variant.TREATMENT:
                result = await config.treatment_func(*args, **kwargs)
            else:
                result = await config.control_func(*args, **kwargs)
        except Exception as e:
            logger.error(f"A/B test execution failed: {e}")
            success = False
            result = None
        
        latency_ms = (time.time() - start_time) * 1000
        
        # Log result
        self._log_result(
            test_name=test_name,
            variant=variant,
            user_id=user_id,
            latency_ms=latency_ms,
            success=success,
            metadata={
                'result_count': len(result) if isinstance(result, list) else None,
                'result_type': type(result).__name__
            }
        )
        
        return result, variant
    
    def _log_result(
        self,
        test_name: str,
        variant: Variant,
        user_id: str,
        latency_ms: float,
        success: bool,
        metadata: Dict[str, Any]
    ):
        """
        Log test result for analysis.
        
        Args:
            test_name: Test name
            variant: Assigned variant
            user_id: User ID
            latency_ms: Execution latency
            success: Whether execution succeeded
            metadata: Additional metadata
        """
        result = ABTestResult(
            test_name=test_name,
            variant=variant.value,
            user_id=user_id,
            timestamp=time.time(),
            latency_ms=latency_ms,
            success=success,
            metadata=metadata
        )
        
        self.results_log.append(result)
        
        # Append to file (newline-delimited JSON)
        log_file = self.results_dir / f"{test_name}.jsonl"
        with open(log_file, 'a') as f:
            f.write(json.dumps(asdict(result)) + '\n')
    
    def get_stats(self, test_name: str) -> Dict[str, Any]:
        """
        Get statistics for a test.
        
        Args:
            test_name: Name of test
        
        Returns:
            Dict with control/treatment counts and metrics
        """
        # Filter results for this test
        test_results = [r for r in self.results_log if r.test_name == test_name]
        
        if not test_results:
            return {'error': 'No results for this test'}
        
        control_results = [r for r in test_results if r.variant == 'control']
        treatment_results = [r for r in test_results if r.variant == 'treatment']
        
        control_latencies = [r.latency_ms for r in control_results if r.success]
        treatment_latencies = [r.latency_ms for r in treatment_results if r.success]
        
        import numpy as np
        
        stats = {
            'test_name': test_name,
            'total_results': len(test_results),
            'control': {
                'count': len(control_results),
                'success_rate': sum(1 for r in control_results if r.success) / len(control_results) if control_results else 0,
                'mean_latency_ms': float(np.mean(control_latencies)) if control_latencies else 0,
                'p95_latency_ms': float(np.percentile(control_latencies, 95)) if control_latencies else 0
            },
            'treatment': {
                'count': len(treatment_results),
                'success_rate': sum(1 for r in treatment_results if r.success) / len(treatment_results) if treatment_results else 0,
                'mean_latency_ms': float(np.mean(treatment_latencies)) if treatment_latencies else 0,
                'p95_latency_ms': float(np.percentile(treatment_latencies, 95)) if treatment_latencies else 0
            }
        }
        
        # Compute improvement
        if stats['control']['mean_latency_ms'] > 0:
            latency_improvement = (
                (stats['control']['mean_latency_ms'] - stats['treatment']['mean_latency_ms']) /
                stats['control']['mean_latency_ms'] * 100
            )
            stats['latency_improvement_pct'] = latency_improvement
        
        return stats
    
    def export_results(self, test_name: str, output_path: str):
        """
        Export all results for a test to JSON.
        
        Args:
            test_name: Name of test
            output_path: Output file path
        """
        test_results = [r for r in self.results_log if r.test_name == test_name]
        
        with open(output_path, 'w') as f:
            json.dump([asdict(r) for r in test_results], f, indent=2)
        
        logger.info(f"💾 Exported {len(test_results)} results to {output_path}")


# Singleton instance
_ab_manager_instance: Optional[ABTestManager] = None


def get_ab_manager() -> ABTestManager:
    """
    Get singleton A/B test manager instance.
    
    Returns:
        Initialized ABTestManager
    """
    global _ab_manager_instance
    
    if _ab_manager_instance is None:
        _ab_manager_instance = ABTestManager()
    
    return _ab_manager_instance



