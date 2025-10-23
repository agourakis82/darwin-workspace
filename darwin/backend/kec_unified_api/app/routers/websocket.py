"""
WebSocket Endpoints for Real-time PBPK Simulation
Provides WebSocket connections for live simulation updates

Endpoints:
- /ws/simulation/{simulation_id}: Real-time simulation updates
- /ws/dashboard: Dashboard status updates
- /ws/notifications: System notifications
"""

import asyncio
import json
import logging
from typing import Dict, Any, Optional
from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Depends, HTTPException
from fastapi.websockets import WebSocketState

from ..services.websocket_manager import (
    get_connection_manager,
    get_simulation_manager,
    websocket_heartbeat
)

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/ws", tags=["WebSocket"])


@router.websocket("/simulation/{simulation_id}")
async def simulation_websocket(
    websocket: WebSocket,
    simulation_id: str,
    user_id: Optional[str] = None
):
    """
    WebSocket endpoint for real-time PBPK simulation updates
    
    Args:
        websocket: WebSocket connection
        simulation_id: Unique simulation identifier
        user_id: Optional user identifier
    """
    connection_manager = get_connection_manager()
    simulation_manager = get_simulation_manager()
    
    # Room identifier (simulation_id)
    room = f"simulation_{simulation_id}"
    
    try:
        # Accept connection
        await connection_manager.connect(websocket, room, user_id)
        
        # Send queued messages if any
        await connection_manager.send_queued_messages(websocket)
        
        # Send current simulation status if available
        simulation_status = simulation_manager.get_simulation_status(simulation_id)
        if simulation_status:
            await connection_manager.send_personal_message({
                "type": "simulation_status",
                "simulation_id": simulation_id,
                "status": simulation_status["status"],
                "progress": simulation_status["progress"],
                "current_time": simulation_status["current_time"],
                "total_time": simulation_status["total_time"],
                "timestamp": simulation_status.get("started_at", "").isoformat() if simulation_status.get("started_at") else ""
            }, websocket)
        
        # Keep connection alive and handle messages
        while True:
            try:
                # Wait for messages from client
                data = await websocket.receive_text()
                message = json.loads(data)
                
                # Handle different message types
                await handle_simulation_message(
                    websocket,
                    simulation_id,
                    message,
                    connection_manager,
                    simulation_manager
                )
                
            except WebSocketDisconnect:
                logger.info(f"WebSocket disconnected for simulation {simulation_id}")
                break
            except json.JSONDecodeError:
                logger.error(f"Invalid JSON received from simulation {simulation_id}")
                await connection_manager.send_personal_message({
                    "type": "error",
                    "message": "Invalid JSON format"
                }, websocket)
            except Exception as e:
                logger.error(f"Error handling simulation message: {e}")
                await connection_manager.send_personal_message({
                    "type": "error",
                    "message": f"Server error: {str(e)}"
                }, websocket)
    
    except WebSocketDisconnect:
        logger.info(f"WebSocket disconnected for simulation {simulation_id}")
    except Exception as e:
        logger.error(f"WebSocket error for simulation {simulation_id}: {e}")
    finally:
        # Clean up connection
        connection_manager.disconnect(websocket)


@router.websocket("/dashboard")
async def dashboard_websocket(
    websocket: WebSocket,
    user_id: Optional[str] = None
):
    """
    WebSocket endpoint for dashboard status updates
    
    Args:
        websocket: WebSocket connection
        user_id: Optional user identifier
    """
    connection_manager = get_connection_manager()
    room = "dashboard"
    
    try:
        # Accept connection
        await connection_manager.connect(websocket, room, user_id)
        
        # Send current system status
        await connection_manager.send_personal_message({
            "type": "system_status",
            "status": "connected",
            "timestamp": connection_manager.get_room_stats()["timestamp"]
        }, websocket)
        
        # Keep connection alive
        while True:
            try:
                # Wait for messages from client
                data = await websocket.receive_text()
                message = json.loads(data)
                
                # Handle dashboard messages
                await handle_dashboard_message(
                    websocket,
                    message,
                    connection_manager
                )
                
            except WebSocketDisconnect:
                logger.info("Dashboard WebSocket disconnected")
                break
            except json.JSONDecodeError:
                logger.error("Invalid JSON received from dashboard")
                await connection_manager.send_personal_message({
                    "type": "error",
                    "message": "Invalid JSON format"
                }, websocket)
            except Exception as e:
                logger.error(f"Error handling dashboard message: {e}")
                await connection_manager.send_personal_message({
                    "type": "error",
                    "message": f"Server error: {str(e)}"
                }, websocket)
    
    except WebSocketDisconnect:
        logger.info("Dashboard WebSocket disconnected")
    except Exception as e:
        logger.error(f"Dashboard WebSocket error: {e}")
    finally:
        # Clean up connection
        connection_manager.disconnect(websocket)


@router.websocket("/notifications")
async def notifications_websocket(
    websocket: WebSocket,
    user_id: Optional[str] = None
):
    """
    WebSocket endpoint for system notifications
    
    Args:
        websocket: WebSocket connection
        user_id: Optional user identifier
    """
    connection_manager = get_connection_manager()
    room = "notifications"
    
    try:
        # Accept connection
        await connection_manager.connect(websocket, room, user_id)
        
        # Send welcome notification
        await connection_manager.send_personal_message({
            "type": "notification",
            "level": "info",
            "title": "Connected",
            "message": "You are now receiving system notifications",
            "timestamp": connection_manager.get_room_stats()["timestamp"]
        }, websocket)
        
        # Keep connection alive
        while True:
            try:
                # Wait for messages from client
                data = await websocket.receive_text()
                message = json.loads(data)
                
                # Handle notification messages
                await handle_notification_message(
                    websocket,
                    message,
                    connection_manager
                )
                
            except WebSocketDisconnect:
                logger.info("Notifications WebSocket disconnected")
                break
            except json.JSONDecodeError:
                logger.error("Invalid JSON received from notifications")
                await connection_manager.send_personal_message({
                    "type": "error",
                    "message": "Invalid JSON format"
                }, websocket)
            except Exception as e:
                logger.error(f"Error handling notification message: {e}")
                await connection_manager.send_personal_message({
                    "type": "error",
                    "message": f"Server error: {str(e)}"
                }, websocket)
    
    except WebSocketDisconnect:
        logger.info("Notifications WebSocket disconnected")
    except Exception as e:
        logger.error(f"Notifications WebSocket error: {e}")
    finally:
        # Clean up connection
        connection_manager.disconnect(websocket)


async def handle_simulation_message(
    websocket: WebSocket,
    simulation_id: str,
    message: Dict[str, Any],
    connection_manager,
    simulation_manager
):
    """
    Handle messages from simulation WebSocket clients
    
    Args:
        websocket: WebSocket connection
        simulation_id: Simulation identifier
        message: Message from client
        connection_manager: Connection manager instance
        simulation_manager: Simulation manager instance
    """
    message_type = message.get("type")
    
    if message_type == "ping":
        # Respond to ping
        await connection_manager.send_personal_message({
            "type": "pong",
            "timestamp": message.get("timestamp", "")
        }, websocket)
    
    elif message_type == "get_status":
        # Send current simulation status
        status = simulation_manager.get_simulation_status(simulation_id)
        if status:
            await connection_manager.send_personal_message({
                "type": "simulation_status",
                "simulation_id": simulation_id,
                "status": status["status"],
                "progress": status["progress"],
                "current_time": status["current_time"],
                "total_time": status["total_time"],
                "results": status.get("results"),
                "error": status.get("error")
            }, websocket)
        else:
            await connection_manager.send_personal_message({
                "type": "error",
                "message": f"Simulation {simulation_id} not found"
            }, websocket)
    
    elif message_type == "start_simulation":
        # Start a new simulation
        drug_data = message.get("drug_data", {})
        dosing_regimen = message.get("dosing_regimen", {})
        parameters = message.get("parameters", {})
        
        await simulation_manager.start_simulation(
            simulation_id,
            f"simulation_{simulation_id}",
            drug_data,
            dosing_regimen,
            parameters
        )
    
    elif message_type == "stop_simulation":
        # Stop current simulation
        await simulation_manager.fail_simulation(
            simulation_id,
            "Simulation stopped by user"
        )
    
    else:
        # Unknown message type
        await connection_manager.send_personal_message({
            "type": "error",
            "message": f"Unknown message type: {message_type}"
        }, websocket)


async def handle_dashboard_message(
    websocket: WebSocket,
    message: Dict[str, Any],
    connection_manager
):
    """
    Handle messages from dashboard WebSocket clients
    
    Args:
        websocket: WebSocket connection
        message: Message from client
        connection_manager: Connection manager instance
    """
    message_type = message.get("type")
    
    if message_type == "ping":
        # Respond to ping
        await connection_manager.send_personal_message({
            "type": "pong",
            "timestamp": message.get("timestamp", "")
        }, websocket)
    
    elif message_type == "get_stats":
        # Send connection statistics
        stats = connection_manager.get_room_stats()
        await connection_manager.send_personal_message({
            "type": "connection_stats",
            "stats": stats
        }, websocket)
    
    elif message_type == "subscribe_plugin":
        # Subscribe to plugin updates
        plugin_id = message.get("plugin_id")
        if plugin_id:
            # Add to plugin-specific room
            plugin_room = f"plugin_{plugin_id}"
            await connection_manager.connect(websocket, plugin_room)
            await connection_manager.send_personal_message({
                "type": "subscribed",
                "plugin_id": plugin_id,
                "room": plugin_room
            }, websocket)
    
    else:
        # Unknown message type
        await connection_manager.send_personal_message({
            "type": "error",
            "message": f"Unknown message type: {message_type}"
        }, websocket)


async def handle_notification_message(
    websocket: WebSocket,
    message: Dict[str, Any],
    connection_manager
):
    """
    Handle messages from notifications WebSocket clients
    
    Args:
        websocket: WebSocket connection
        message: Message from client
        connection_manager: Connection manager instance
    """
    message_type = message.get("type")
    
    if message_type == "ping":
        # Respond to ping
        await connection_manager.send_personal_message({
            "type": "pong",
            "timestamp": message.get("timestamp", "")
        }, websocket)
    
    elif message_type == "mark_read":
        # Mark notification as read
        notification_id = message.get("notification_id")
        if notification_id:
            await connection_manager.send_personal_message({
                "type": "notification_read",
                "notification_id": notification_id
            }, websocket)
    
    else:
        # Unknown message type
        await connection_manager.send_personal_message({
            "type": "error",
            "message": f"Unknown message type: {message_type}"
        }, websocket)


# HTTP endpoints for WebSocket management
@router.get("/stats")
async def get_websocket_stats():
    """Get WebSocket connection statistics"""
    connection_manager = get_connection_manager()
    return connection_manager.get_room_stats()


@router.get("/simulations")
async def get_active_simulations():
    """Get list of active simulations"""
    simulation_manager = get_simulation_manager()
    return {
        "active_simulations": simulation_manager.list_active_simulations(),
        "total_count": len(simulation_manager.list_active_simulations())
    }


@router.post("/simulations/{simulation_id}/start")
async def start_simulation_endpoint(
    simulation_id: str,
    drug_data: Dict[str, Any],
    dosing_regimen: Dict[str, Any],
    parameters: Dict[str, Any]
):
    """
    Start a new PBPK simulation via HTTP
    
    Args:
        simulation_id: Unique simulation identifier
        drug_data: Drug information
        dosing_regimen: Dosing parameters
        parameters: PBPK model parameters
    
    Returns:
        Simulation status
    """
    simulation_manager = get_simulation_manager()
    
    # Check if simulation already exists
    if simulation_manager.get_simulation_status(simulation_id):
        raise HTTPException(
            status_code=400,
            detail=f"Simulation {simulation_id} already exists"
        )
    
    # Start simulation
    await simulation_manager.start_simulation(
        simulation_id,
        f"simulation_{simulation_id}",
        drug_data,
        dosing_regimen,
        parameters
    )
    
    return {
        "simulation_id": simulation_id,
        "status": "started",
        "message": "Simulation started successfully"
    }


@router.post("/simulations/{simulation_id}/stop")
async def stop_simulation_endpoint(simulation_id: str):
    """
    Stop a PBPK simulation via HTTP
    
    Args:
        simulation_id: Simulation identifier
    
    Returns:
        Stop confirmation
    """
    simulation_manager = get_simulation_manager()
    
    # Check if simulation exists
    if not simulation_manager.get_simulation_status(simulation_id):
        raise HTTPException(
            status_code=404,
            detail=f"Simulation {simulation_id} not found"
        )
    
    # Stop simulation
    await simulation_manager.fail_simulation(
        simulation_id,
        "Simulation stopped via HTTP endpoint"
    )
    
    return {
        "simulation_id": simulation_id,
        "status": "stopped",
        "message": "Simulation stopped successfully"
    }


@router.get("/simulations/{simulation_id}/status")
async def get_simulation_status_endpoint(simulation_id: str):
    """
    Get simulation status via HTTP
    
    Args:
        simulation_id: Simulation identifier
    
    Returns:
        Current simulation status
    """
    simulation_manager = get_simulation_manager()
    
    status = simulation_manager.get_simulation_status(simulation_id)
    if not status:
        raise HTTPException(
            status_code=404,
            detail=f"Simulation {simulation_id} not found"
        )
    
    return {
        "simulation_id": simulation_id,
        "status": status
    }
