"""Logging configuration for DARWIN META-RESEARCH BRAIN."""

import logging
import sys
import json
import time
from typing import Optional, Dict, Any
from contextvars import ContextVar

# Request context for distributed tracing
request_id_var: ContextVar[str] = ContextVar('request_id', default='')

# Basic logging setup
def setup_logging(level: str = "INFO"):
    """Setup basic logging configuration."""
    logging.basicConfig(
        level=getattr(logging, level.upper(), logging.INFO),
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        handlers=[logging.StreamHandler(sys.stdout)]
    )

def get_logger(name: str) -> logging.Logger:
    """Get a logger instance."""
    return logging.getLogger(f"darwin.{name}")

def get_domain_logger(domain: str, component: str) -> logging.Logger:
    """Get a domain-specific logger."""
    return logging.getLogger(f"darwin.{domain}.{component}")

def log_performance(
    logger: logging.Logger,
    operation: str,
    duration_ms: float,
    metadata: Optional[Dict[str, Any]] = None
):
    """
    Log performance metrics in structured JSON format.
    
    This enables easy parsing and analysis of performance data.
    
    Args:
        logger: Logger instance
        operation: Operation name (e.g., "search", "embedding", "rerank")
        duration_ms: Operation duration in milliseconds
        metadata: Additional metadata (query_length, results_count, etc.)
    
    Example:
        log_performance(logger, "search", 45.3, {"results": 5, "reranked": True})
        
    Output:
        {"type": "performance", "operation": "search", "duration_ms": 45.3, "results": 5, "reranked": true}
    """
    log_data = {
        'type': 'performance',
        'operation': operation,
        'duration_ms': round(duration_ms, 2),
        'request_id': request_id_var.get(),
        'timestamp': time.time()
    }
    
    if metadata:
        log_data.update(metadata)
    
    logger.info(json.dumps(log_data))

__all__ = ["setup_logging", "get_logger", "get_domain_logger", "log_performance", "request_id_var"]