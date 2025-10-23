"""
Base Executor with Input Validation and Security
"""

import re
import logging
from typing import Dict, Any
from datetime import datetime, timezone
from bleach import clean

from ..models import ExecutionResult

logger = logging.getLogger(__name__)


class BaseExecutor:
    """Base class for all executors with security validation"""
    
    def __init__(self, name: str):
        self.name = name
        self.execution_count = 0
        self.total_execution_time = 0.0
    
    async def execute(self, task: Dict[str, Any], params: Dict[str, Any]) -> ExecutionResult:
        """
        Execute a task with given parameters.
        
        Args:
            task: Task definition
            params: Task parameters
            
        Returns:
            ExecutionResult with execution details
        """
        raise NotImplementedError("Subclasses must implement execute()")
    
    def validate_inputs(self, params: Dict[str, Any]) -> bool:
        """
        Validate and sanitize input parameters.
        
        Args:
            params: Parameters to validate
            
        Returns:
            True if valid
            
        Raises:
            ValueError: If validation fails
        """
        # Check for SQL injection patterns
        if 'query' in params:
            if self._contains_sql_injection(params['query']):
                raise ValueError("Potential SQL injection detected in query parameter")
        
        # Check for code injection in scripts
        if 'script' in params:
            if self._contains_code_injection(params['script']):
                raise ValueError("Potential code injection detected in script parameter")
        
        # Sanitize string parameters
        for key, value in params.items():
            if isinstance(value, str):
                params[key] = clean(value, strip=True)
        
        # Validate parameter types
        if not self._validate_parameter_types(params):
            raise ValueError("Parameter type validation failed")
        
        return True
    
    def _contains_sql_injection(self, query: str) -> bool:
        """Check for SQL injection patterns"""
        patterns = [
            r"(\s|^)(union|select|insert|update|delete|drop|create|alter|exec|execute)(\s|$)",
            r"--",
            r";",
            r"\/\*",
            r"\*\/",
            r"xp_",
            r"sp_"
        ]
        
        query_lower = query.lower()
        return any(re.search(p, query_lower, re.IGNORECASE) for p in patterns)
    
    def _contains_code_injection(self, script: str) -> bool:
        """Check for code injection patterns"""
        dangerous_patterns = [
            r"__import__",
            r"eval\s*\(",
            r"exec\s*\(",
            r"compile\s*\(",
            r"open\s*\(",
            r"os\.system",
            r"subprocess\.",
            r"shutil\.",
            r"\.popen\(",
        ]
        
        return any(re.search(p, script, re.IGNORECASE) for p in dangerous_patterns)
    
    def _validate_parameter_types(self, params: Dict[str, Any]) -> bool:
        """Validate parameter types"""
        # Override in subclasses for specific type validation
        return True
    
    def estimate_cost(self, task: Dict[str, Any]) -> float:
        """
        Estimate computational cost for a task.
        
        Args:
            task: Task definition
            
        Returns:
            Estimated cost in arbitrary units
        """
        # Base implementation - override in subclasses
        return 10.0
    
    def get_stats(self) -> Dict[str, Any]:
        """Get executor statistics"""
        avg_time = self.total_execution_time / max(self.execution_count, 1)
        
        return {
            "executor_name": self.name,
            "execution_count": self.execution_count,
            "total_execution_time": self.total_execution_time,
            "average_execution_time": avg_time
        }
    
    def _update_stats(self, execution_time: float):
        """Update execution statistics"""
        self.execution_count += 1
        self.total_execution_time += execution_time

