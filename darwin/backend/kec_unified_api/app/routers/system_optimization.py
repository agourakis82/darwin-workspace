"""
System Optimization and Monitoring API
Endpoints for system monitoring, optimization, and performance management
"""

import logging
from typing import Dict, List, Any, Optional
from fastapi import APIRouter, HTTPException, BackgroundTasks
from pydantic import BaseModel

from ..services.system_monitor import get_system_monitor, SystemMonitor
from ..services.intelligent_cache import get_intelligent_cache, IntelligentCache
from ..services.auto_optimizer import get_auto_optimizer, AutoOptimizer

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v1/system", tags=["System Optimization"])


# Pydantic models
class SystemStatusResponse(BaseModel):
    status: str
    message: str
    data: Optional[Dict[str, Any]] = None


class OptimizationRequest(BaseModel):
    targets: Optional[List[str]] = None
    force_optimization: bool = False


class CacheWarmingRequest(BaseModel):
    patterns: List[str]
    loader_function: Optional[str] = None


class ParameterUpdateRequest(BaseModel):
    parameters: Dict[str, Any]


# System Monitor Endpoints
@router.get("/monitor/status", response_model=SystemStatusResponse)
async def get_system_monitor_status():
    """Get system monitoring status"""
    try:
        monitor = get_system_monitor()
        metrics = monitor.get_current_metrics()
        
        return SystemStatusResponse(
            status="success",
            message="System monitoring status retrieved",
            data={
                "monitoring_active": monitor.is_monitoring,
                "metrics": metrics,
                "history_sizes": {
                    "system_metrics": len(monitor.system_metrics_history),
                    "kec_metrics": len(monitor.kec_metrics_history),
                    "health_history": len(monitor.health_history)
                }
            }
        )
    except Exception as e:
        logger.error(f"Error getting system monitor status: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/monitor/metrics", response_model=SystemStatusResponse)
async def get_current_metrics():
    """Get current system metrics"""
    try:
        monitor = get_system_monitor()
        metrics = monitor.get_current_metrics()
        
        return SystemStatusResponse(
            status="success",
            message="Current system metrics retrieved",
            data=metrics
        )
    except Exception as e:
        logger.error(f"Error getting current metrics: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/monitor/performance", response_model=SystemStatusResponse)
async def get_performance_summary():
    """Get performance summary"""
    try:
        monitor = get_system_monitor()
        summary = monitor.get_performance_summary()
        
        return SystemStatusResponse(
            status="success",
            message="Performance summary retrieved",
            data=summary
        )
    except Exception as e:
        logger.error(f"Error getting performance summary: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/monitor/start", response_model=SystemStatusResponse)
async def start_system_monitoring():
    """Start system monitoring"""
    try:
        monitor = get_system_monitor()
        await monitor.start_monitoring()
        
        return SystemStatusResponse(
            status="success",
            message="System monitoring started"
        )
    except Exception as e:
        logger.error(f"Error starting system monitoring: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/monitor/stop", response_model=SystemStatusResponse)
async def stop_system_monitoring():
    """Stop system monitoring"""
    try:
        monitor = get_system_monitor()
        await monitor.stop_monitoring()
        
        return SystemStatusResponse(
            status="success",
            message="System monitoring stopped"
        )
    except Exception as e:
        logger.error(f"Error stopping system monitoring: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# Intelligent Cache Endpoints
@router.get("/cache/stats", response_model=SystemStatusResponse)
async def get_cache_stats():
    """Get cache statistics"""
    try:
        cache = get_intelligent_cache()
        stats = await cache.get_stats()
        
        return SystemStatusResponse(
            status="success",
            message="Cache statistics retrieved",
            data=stats.__dict__
        )
    except Exception as e:
        logger.error(f"Error getting cache stats: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/cache/warm", response_model=SystemStatusResponse)
async def warm_cache(request: CacheWarmingRequest):
    """Warm cache with specified patterns"""
    try:
        cache = get_intelligent_cache()
        
        # Simple loader function for demo
        async def demo_loader(pattern: str):
            return {"pattern": pattern, "data": f"cached_data_for_{pattern}"}
        
        await cache.warm_cache(request.patterns, demo_loader)
        
        return SystemStatusResponse(
            status="success",
            message=f"Cache warming started for {len(request.patterns)} patterns",
            data={"patterns": request.patterns}
        )
    except Exception as e:
        logger.error(f"Error warming cache: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.delete("/cache/clear", response_model=SystemStatusResponse)
async def clear_cache():
    """Clear all cache"""
    try:
        cache = get_intelligent_cache()
        
        # Clear memory cache
        cache.memory_cache.clear()
        cache.current_memory_size = 0
        
        # Clear disk cache
        for key in list(cache.disk_cache_index.keys()):
            await cache.delete(key)
        
        return SystemStatusResponse(
            status="success",
            message="Cache cleared successfully"
        )
    except Exception as e:
        logger.error(f"Error clearing cache: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/cache/invalidate", response_model=SystemStatusResponse)
async def invalidate_cache_by_tags(tags: List[str]):
    """Invalidate cache entries by tags"""
    try:
        cache = get_intelligent_cache()
        await cache.invalidate_by_tags(tags)
        
        return SystemStatusResponse(
            status="success",
            message=f"Cache invalidated for tags: {tags}"
        )
    except Exception as e:
        logger.error(f"Error invalidating cache: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# Auto Optimizer Endpoints
@router.get("/optimizer/status", response_model=SystemStatusResponse)
async def get_optimizer_status():
    """Get auto optimizer status"""
    try:
        optimizer = get_auto_optimizer()
        status = optimizer.get_optimization_status()
        
        return SystemStatusResponse(
            status="success",
            message="Auto optimizer status retrieved",
            data=status
        )
    except Exception as e:
        logger.error(f"Error getting optimizer status: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/optimizer/recommendations", response_model=SystemStatusResponse)
async def get_optimization_recommendations():
    """Get optimization recommendations"""
    try:
        optimizer = get_auto_optimizer()
        recommendations = optimizer.get_optimization_recommendations()
        
        return SystemStatusResponse(
            status="success",
            message="Optimization recommendations retrieved",
            data={"recommendations": recommendations}
        )
    except Exception as e:
        logger.error(f"Error getting optimization recommendations: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/optimizer/run", response_model=SystemStatusResponse)
async def run_optimization(request: OptimizationRequest):
    """Run optimization process"""
    try:
        optimizer = get_auto_optimizer()
        
        if optimizer.is_optimizing:
            return SystemStatusResponse(
                status="warning",
                message="Optimization already in progress"
            )
        
        # Force optimization if requested
        if request.force_optimization:
            # Trigger optimization manually
            current_state = await optimizer._collect_system_state()
            await optimizer._run_optimization(current_state)
        
        return SystemStatusResponse(
            status="success",
            message="Optimization process initiated"
        )
    except Exception as e:
        logger.error(f"Error running optimization: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/optimizer/start", response_model=SystemStatusResponse)
async def start_auto_optimizer():
    """Start auto optimizer"""
    try:
        optimizer = get_auto_optimizer()
        await optimizer.start()
        
        return SystemStatusResponse(
            status="success",
            message="Auto optimizer started"
        )
    except Exception as e:
        logger.error(f"Error starting auto optimizer: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/optimizer/stop", response_model=SystemStatusResponse)
async def stop_auto_optimizer():
    """Stop auto optimizer"""
    try:
        optimizer = get_auto_optimizer()
        await optimizer.stop()
        
        return SystemStatusResponse(
            status="success",
            message="Auto optimizer stopped"
        )
    except Exception as e:
        logger.error(f"Error stopping auto optimizer: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.put("/optimizer/parameters", response_model=SystemStatusResponse)
async def update_optimization_parameters(request: ParameterUpdateRequest):
    """Update optimization parameters"""
    try:
        optimizer = get_auto_optimizer()
        
        # Validate parameters
        valid_parameters = {
            'cache_size_mb', 'validation_timeout_ms', 'max_concurrent_validations',
            'batch_size', 'compression_enabled', 'ml_prediction_enabled',
            'parallel_processing', 'memory_optimization'
        }
        
        invalid_params = set(request.parameters.keys()) - valid_parameters
        if invalid_params:
            raise HTTPException(
                status_code=400,
                detail=f"Invalid parameters: {invalid_params}"
            )
        
        # Update parameters
        optimizer.current_parameters.update(request.parameters)
        
        return SystemStatusResponse(
            status="success",
            message="Optimization parameters updated",
            data={"updated_parameters": request.parameters}
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error updating optimization parameters: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# System Health Endpoint
@router.get("/health", response_model=SystemStatusResponse)
async def get_system_health():
    """Get comprehensive system health"""
    try:
        monitor = get_system_monitor()
        cache = get_intelligent_cache()
        optimizer = get_auto_optimizer()
        
        # Get current metrics
        current_metrics = monitor.get_current_metrics()
        cache_stats = await cache.get_stats()
        optimizer_status = optimizer.get_optimization_status()
        
        # Determine overall health
        overall_health = "healthy"
        issues = []
        
        if current_metrics.get("health_status", {}).get("overall_status") == "critical":
            overall_health = "critical"
            issues.extend(current_metrics.get("health_status", {}).get("issues", []))
        elif current_metrics.get("health_status", {}).get("overall_status") == "warning":
            overall_health = "warning"
            issues.extend(current_metrics.get("health_status", {}).get("issues", []))
        
        if cache_stats.memory_usage_percent > 90:
            overall_health = "warning" if overall_health == "healthy" else overall_health
            issues.append(f"High cache memory usage: {cache_stats.memory_usage_percent:.1f}%")
        
        if optimizer.is_optimizing:
            issues.append("System optimization in progress")
        
        return SystemStatusResponse(
            status="success",
            message="System health retrieved",
            data={
                "overall_health": overall_health,
                "issues": issues,
                "components": {
                    "monitoring": {
                        "active": monitor.is_monitoring,
                        "status": "operational"
                    },
                    "cache": {
                        "hit_rate": cache_stats.hit_rate,
                        "memory_usage": cache_stats.memory_usage_percent,
                        "status": "operational"
                    },
                    "optimizer": {
                        "active": optimizer_status["is_optimizing"],
                        "ml_models": optimizer_status["ml_models_trained"],
                        "status": "operational"
                    }
                },
                "metrics": current_metrics,
                "cache_stats": cache_stats.__dict__,
                "optimizer_status": optimizer_status
            }
        )
    except Exception as e:
        logger.error(f"Error getting system health: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# System Information Endpoint
@router.get("/info", response_model=SystemStatusResponse)
async def get_system_info():
    """Get system information and capabilities"""
    try:
        return SystemStatusResponse(
            status="success",
            message="System information retrieved",
            data={
                "system_name": "KEC Validation System",
                "version": "1.0.0",
                "capabilities": {
                    "system_monitoring": {
                        "enabled": True,
                        "features": [
                            "Real-time metrics collection",
                            "Performance tracking",
                            "Health status monitoring",
                            "Alert system"
                        ]
                    },
                    "intelligent_caching": {
                        "enabled": True,
                        "features": [
                            "Multi-level caching",
                            "ML-based prediction",
                            "Automatic cache warming",
                            "Smart eviction policies",
                            "Cache compression"
                        ]
                    },
                    "auto_optimization": {
                        "enabled": True,
                        "features": [
                            "Multi-objective optimization",
                            "Real-time parameter tuning",
                            "Performance prediction",
                            "Resource allocation optimization",
                            "Adaptive algorithms"
                        ]
                    }
                },
                "endpoints": {
                    "monitoring": [
                        "/api/v1/system/monitor/status",
                        "/api/v1/system/monitor/metrics",
                        "/api/v1/system/monitor/performance"
                    ],
                    "cache": [
                        "/api/v1/system/cache/stats",
                        "/api/v1/system/cache/warm",
                        "/api/v1/system/cache/clear"
                    ],
                    "optimization": [
                        "/api/v1/system/optimizer/status",
                        "/api/v1/system/optimizer/recommendations",
                        "/api/v1/system/optimizer/run"
                    ]
                }
            }
        )
    except Exception as e:
        logger.error(f"Error getting system info: {e}")
        raise HTTPException(status_code=500, detail=str(e))
