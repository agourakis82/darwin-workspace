"""
Optimization WebSocket Router
WebSocket endpoints for real-time optimization updates
"""

import asyncio
import json
import logging
import uuid
from typing import Dict, List, Any, Optional, Set
from datetime import datetime, timezone

from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Depends
from fastapi.websockets import WebSocketState

# Import services
from ..services.kec_optimization_pipeline import get_kec_optimization_pipeline
from ..services.geometry_optimizer import get_geometry_optimizer
from ..services.scaffold_generator import get_scaffold_generator

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/ws", tags=["WebSocket"])


# WebSocket connection manager
class ConnectionManager:
    """Manages WebSocket connections for optimization updates"""
    
    def __init__(self):
        self.active_connections: Dict[str, WebSocket] = {}
        self.job_connections: Dict[str, Set[str]] = {}  # job_id -> set of connection_ids
        self.connection_jobs: Dict[str, Set[str]] = {}  # connection_id -> set of job_ids
    
    async def connect(self, websocket: WebSocket, connection_id: str) -> None:
        """Accept WebSocket connection"""
        await websocket.accept()
        self.active_connections[connection_id] = websocket
        self.connection_jobs[connection_id] = set()
        logger.info(f"WebSocket connection established: {connection_id}")
    
    def disconnect(self, connection_id: str) -> None:
        """Remove WebSocket connection"""
        if connection_id in self.active_connections:
            del self.active_connections[connection_id]
        
        # Remove from job subscriptions
        if connection_id in self.connection_jobs:
            for job_id in self.connection_jobs[connection_id]:
                if job_id in self.job_connections:
                    self.job_connections[job_id].discard(connection_id)
                    if not self.job_connections[job_id]:
                        del self.job_connections[job_id]
            del self.connection_jobs[connection_id]
        
        logger.info(f"WebSocket connection closed: {connection_id}")
    
    async def subscribe_to_job(self, connection_id: str, job_id: str) -> None:
        """Subscribe connection to job updates"""
        if connection_id not in self.active_connections:
            return
        
        if job_id not in self.job_connections:
            self.job_connections[job_id] = set()
        
        self.job_connections[job_id].add(connection_id)
        self.connection_jobs[connection_id].add(job_id)
        
        logger.info(f"Connection {connection_id} subscribed to job {job_id}")
    
    async def unsubscribe_from_job(self, connection_id: str, job_id: str) -> None:
        """Unsubscribe connection from job updates"""
        if job_id in self.job_connections:
            self.job_connections[job_id].discard(connection_id)
            if not self.job_connections[job_id]:
                del self.job_connections[job_id]
        
        if connection_id in self.connection_jobs:
            self.connection_jobs[connection_id].discard(job_id)
        
        logger.info(f"Connection {connection_id} unsubscribed from job {job_id}")
    
    async def send_to_connection(self, connection_id: str, message: Dict[str, Any]) -> None:
        """Send message to specific connection"""
        if connection_id in self.active_connections:
            websocket = self.active_connections[connection_id]
            try:
                if websocket.client_state == WebSocketState.CONNECTED:
                    await websocket.send_text(json.dumps(message))
            except Exception as e:
                logger.error(f"Error sending message to connection {connection_id}: {e}")
                self.disconnect(connection_id)
    
    async def broadcast_to_job(self, job_id: str, message: Dict[str, Any]) -> None:
        """Broadcast message to all connections subscribed to job"""
        if job_id in self.job_connections:
            connections = list(self.job_connections[job_id])
            for connection_id in connections:
                await self.send_to_connection(connection_id, message)
    
    async def broadcast_to_all(self, message: Dict[str, Any]) -> None:
        """Broadcast message to all active connections"""
        connections = list(self.active_connections.keys())
        for connection_id in connections:
            await self.send_to_connection(connection_id, message)
    
    def get_connection_count(self) -> int:
        """Get number of active connections"""
        return len(self.active_connections)
    
    def get_job_subscriber_count(self, job_id: str) -> int:
        """Get number of subscribers for a job"""
        return len(self.job_connections.get(job_id, set()))


# Global connection manager
manager = ConnectionManager()


@router.websocket("/optimization/{job_id}")
async def optimization_websocket(websocket: WebSocket, job_id: str):
    """
    WebSocket endpoint for optimization updates
    
    Args:
        websocket: WebSocket connection
        job_id: Optimization job ID
    """
    connection_id = str(uuid.uuid4())
    
    try:
        # Accept connection
        await manager.connect(websocket, connection_id)
        
        # Subscribe to job updates
        await manager.subscribe_to_job(connection_id, job_id)
        
        # Send initial status
        await manager.send_to_connection(connection_id, {
            "type": "connection_established",
            "connection_id": connection_id,
            "job_id": job_id,
            "timestamp": datetime.now(timezone.utc).isoformat()
        })
        
        # Listen for messages
        while True:
            try:
                # Receive message from client
                data = await websocket.receive_text()
                message = json.loads(data)
                
                # Handle different message types
                await handle_websocket_message(connection_id, job_id, message)
                
            except WebSocketDisconnect:
                break
            except json.JSONDecodeError:
                await manager.send_to_connection(connection_id, {
                    "type": "error",
                    "message": "Invalid JSON message",
                    "timestamp": datetime.now(timezone.utc).isoformat()
                })
            except Exception as e:
                logger.error(f"Error handling WebSocket message: {e}")
                await manager.send_to_connection(connection_id, {
                    "type": "error",
                    "message": str(e),
                    "timestamp": datetime.now(timezone.utc).isoformat()
                })
    
    except WebSocketDisconnect:
        logger.info(f"WebSocket disconnected: {connection_id}")
    except Exception as e:
        logger.error(f"WebSocket error: {e}")
    finally:
        # Clean up connection
        manager.disconnect(connection_id)


@router.websocket("/optimization")
async def general_optimization_websocket(websocket: WebSocket):
    """
    General WebSocket endpoint for optimization updates
    
    Args:
        websocket: WebSocket connection
    """
    connection_id = str(uuid.uuid4())
    
    try:
        # Accept connection
        await manager.connect(websocket, connection_id)
        
        # Send initial status
        await manager.send_to_connection(connection_id, {
            "type": "connection_established",
            "connection_id": connection_id,
            "timestamp": datetime.now(timezone.utc).isoformat()
        })
        
        # Listen for messages
        while True:
            try:
                # Receive message from client
                data = await websocket.receive_text()
                message = json.loads(data)
                
                # Handle different message types
                await handle_general_websocket_message(connection_id, message)
                
            except WebSocketDisconnect:
                break
            except json.JSONDecodeError:
                await manager.send_to_connection(connection_id, {
                    "type": "error",
                    "message": "Invalid JSON message",
                    "timestamp": datetime.now(timezone.utc).isoformat()
                })
            except Exception as e:
                logger.error(f"Error handling WebSocket message: {e}")
                await manager.send_to_connection(connection_id, {
                    "type": "error",
                    "message": str(e),
                    "timestamp": datetime.now(timezone.utc).isoformat()
                })
    
    except WebSocketDisconnect:
        logger.info(f"WebSocket disconnected: {connection_id}")
    except Exception as e:
        logger.error(f"WebSocket error: {e}")
    finally:
        # Clean up connection
        manager.disconnect(connection_id)


async def handle_websocket_message(connection_id: str, job_id: str, message: Dict[str, Any]):
    """
    Handle WebSocket message for specific job
    
    Args:
        connection_id: Connection ID
        job_id: Job ID
        message: Message data
    """
    message_type = message.get("type")
    
    try:
        if message_type == "subscribe":
            # Subscribe to job updates
            await manager.subscribe_to_job(connection_id, job_id)
            await manager.send_to_connection(connection_id, {
                "type": "subscribed",
                "job_id": job_id,
                "timestamp": datetime.now(timezone.utc).isoformat()
            })
        
        elif message_type == "unsubscribe":
            # Unsubscribe from job updates
            await manager.unsubscribe_from_job(connection_id, job_id)
            await manager.send_to_connection(connection_id, {
                "type": "unsubscribed",
                "job_id": job_id,
                "timestamp": datetime.now(timezone.utc).isoformat()
            })
        
        elif message_type == "get_status":
            # Get job status
            status = await get_job_status(job_id)
            await manager.send_to_connection(connection_id, {
                "type": "status_update",
                "job_id": job_id,
                "status": status,
                "timestamp": datetime.now(timezone.utc).isoformat()
            })
        
        elif message_type == "get_progress":
            # Get job progress
            progress = await get_job_progress(job_id)
            await manager.send_to_connection(connection_id, {
                "type": "progress_update",
                "job_id": job_id,
                "progress": progress,
                "timestamp": datetime.now(timezone.utc).isoformat()
            })
        
        else:
            await manager.send_to_connection(connection_id, {
                "type": "error",
                "message": f"Unknown message type: {message_type}",
                "timestamp": datetime.now(timezone.utc).isoformat()
            })
    
    except Exception as e:
        logger.error(f"Error handling WebSocket message: {e}")
        await manager.send_to_connection(connection_id, {
            "type": "error",
            "message": str(e),
            "timestamp": datetime.now(timezone.utc).isoformat()
        })


async def handle_general_websocket_message(connection_id: str, message: Dict[str, Any]):
    """
    Handle general WebSocket message
    
    Args:
        connection_id: Connection ID
        message: Message data
    """
    message_type = message.get("type")
    
    try:
        if message_type == "get_stats":
            # Get optimization statistics
            stats = await get_optimization_stats()
            await manager.send_to_connection(connection_id, {
                "type": "stats_update",
                "stats": stats,
                "timestamp": datetime.now(timezone.utc).isoformat()
            })
        
        elif message_type == "get_active_jobs":
            # Get active jobs
            active_jobs = await get_active_jobs()
            await manager.send_to_connection(connection_id, {
                "type": "active_jobs_update",
                "active_jobs": active_jobs,
                "timestamp": datetime.now(timezone.utc).isoformat()
            })
        
        else:
            await manager.send_to_connection(connection_id, {
                "type": "error",
                "message": f"Unknown message type: {message_type}",
                "timestamp": datetime.now(timezone.utc).isoformat()
            })
    
    except Exception as e:
        logger.error(f"Error handling general WebSocket message: {e}")
        await manager.send_to_connection(connection_id, {
            "type": "error",
            "message": str(e),
            "timestamp": datetime.now(timezone.utc).isoformat()
        })


async def get_job_status(job_id: str) -> Dict[str, Any]:
    """
    Get job status
    
    Args:
        job_id: Job ID
        
    Returns:
        Job status information
    """
    try:
        # Get pipeline
        pipeline = get_kec_optimization_pipeline()
        
        # Get job status
        status = await pipeline.get_pipeline_status(job_id)
        
        return status
        
    except Exception as e:
        logger.error(f"Error getting job status: {e}")
        return {
            "status": "error",
            "message": str(e)
        }


async def get_job_progress(job_id: str) -> Dict[str, Any]:
    """
    Get job progress
    
    Args:
        job_id: Job ID
        
    Returns:
        Job progress information
    """
    try:
        # Get pipeline
        pipeline = get_kec_optimization_pipeline()
        
        # Get job status
        status = await pipeline.get_pipeline_status(job_id)
        
        # Calculate progress
        progress = 0.0
        if status.get("current_iteration") and status.get("max_iterations"):
            progress = (status["current_iteration"] / status["max_iterations"]) * 100
        
        return {
            "job_id": job_id,
            "progress": progress,
            "current_iteration": status.get("current_iteration", 0),
            "max_iterations": status.get("max_iterations", 0),
            "elapsed_time": status.get("elapsed_time", 0),
            "status": status.get("status", "unknown")
        }
        
    except Exception as e:
        logger.error(f"Error getting job progress: {e}")
        return {
            "job_id": job_id,
            "progress": 0.0,
            "error": str(e)
        }


async def get_optimization_stats() -> Dict[str, Any]:
    """
    Get optimization statistics
    
    Returns:
        Optimization statistics
    """
    try:
        # Get service statistics
        optimizer = get_geometry_optimizer()
        generator = get_scaffold_generator()
        pipeline = get_kec_optimization_pipeline()
        
        return {
            "active_connections": manager.get_connection_count(),
            "active_jobs": len(pipeline.active_jobs),
            "completed_jobs": len(pipeline.completed_jobs),
            "generation_stats": generator.get_generation_stats(),
            "pipeline_stats": pipeline.get_pipeline_stats()
        }
        
    except Exception as e:
        logger.error(f"Error getting optimization stats: {e}")
        return {
            "error": str(e)
        }


async def get_active_jobs() -> List[Dict[str, Any]]:
    """
    Get active jobs information
    
    Returns:
        List of active jobs
    """
    try:
        # Get pipeline
        pipeline = get_kec_optimization_pipeline()
        
        active_jobs = []
        for job_id, job_info in pipeline.active_jobs.items():
            active_jobs.append({
                "job_id": job_id,
                "status": job_info.get("status", "unknown"),
                "current_iteration": job_info.get("current_iteration", 0),
                "start_time": job_info.get("start_time"),
                "subscribers": manager.get_job_subscriber_count(job_id)
            })
        
        return active_jobs
        
    except Exception as e:
        logger.error(f"Error getting active jobs: {e}")
        return []


# Broadcast functions for optimization updates
async def broadcast_optimization_update(job_id: str, iteration: int, metrics: Dict[str, Any]):
    """
    Broadcast optimization update
    
    Args:
        job_id: Job ID
        iteration: Current iteration
        metrics: Optimization metrics
    """
    message = {
        "type": "optimization_update",
        "job_id": job_id,
        "iteration": iteration,
        "metrics": metrics,
        "timestamp": datetime.now(timezone.utc).isoformat()
    }
    
    await manager.broadcast_to_job(job_id, message)


async def broadcast_geometry_update(job_id: str, geometry: Any):
    """
    Broadcast geometry update
    
    Args:
        job_id: Job ID
        geometry: Updated geometry
    """
    message = {
        "type": "geometry_update",
        "job_id": job_id,
        "geometry": geometry,
        "timestamp": datetime.now(timezone.utc).isoformat()
    }
    
    await manager.broadcast_to_job(job_id, message)


async def broadcast_convergence_update(job_id: str, convergence_data: Dict[str, Any]):
    """
    Broadcast convergence update
    
    Args:
        job_id: Job ID
        convergence_data: Convergence information
    """
    message = {
        "type": "convergence_update",
        "job_id": job_id,
        "convergence": convergence_data,
        "timestamp": datetime.now(timezone.utc).isoformat()
    }
    
    await manager.broadcast_to_job(job_id, message)


async def broadcast_pareto_update(job_id: str, pareto_data: Dict[str, Any]):
    """
    Broadcast Pareto front update
    
    Args:
        job_id: Job ID
        pareto_data: Pareto front data
    """
    message = {
        "type": "pareto_update",
        "job_id": job_id,
        "pareto": pareto_data,
        "timestamp": datetime.now(timezone.utc).isoformat()
    }
    
    await manager.broadcast_to_job(job_id, message)


async def broadcast_optimization_complete(job_id: str, result: Any):
    """
    Broadcast optimization completion
    
    Args:
        job_id: Job ID
        result: Optimization result
    """
    message = {
        "type": "optimization_complete",
        "job_id": job_id,
        "result": result,
        "timestamp": datetime.now(timezone.utc).isoformat()
    }
    
    await manager.broadcast_to_job(job_id, message)


@router.get("/stats")
async def get_websocket_stats():
    """
    Get WebSocket statistics
    
    Returns:
        WebSocket statistics
    """
    return {
        "active_connections": manager.get_connection_count(),
        "job_connections": len(manager.job_connections),
        "connection_jobs": len(manager.connection_jobs),
        "timestamp": datetime.now(timezone.utc).isoformat()
    }
