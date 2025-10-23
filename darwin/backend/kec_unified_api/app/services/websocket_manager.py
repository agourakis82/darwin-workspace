"""
WebSocket Manager for Real-time PBPK Simulation
Handles WebSocket connections for live simulation updates

Features:
- Connection management
- Room-based broadcasting
- Simulation progress updates
- Error handling
- Heartbeat/ping-pong
- Authentication
"""

import asyncio
import json
import logging
from typing import Dict, List, Set, Optional, Any
from datetime import datetime
import uuid

try:
    from fastapi import WebSocket, WebSocketDisconnect
    from fastapi.websockets import WebSocketState
    WEBSOCKET_AVAILABLE = True
except ImportError:
    WEBSOCKET_AVAILABLE = False

logger = logging.getLogger(__name__)


class ConnectionManager:
    """
    Manages WebSocket connections for real-time updates
    
    Features:
    - Room-based broadcasting
    - Connection lifecycle management
    - Message queuing
    - Authentication
    """
    
    def __init__(self):
        # Active connections by room
        self.active_connections: Dict[str, Set[WebSocket]] = {}
        # Connection metadata
        self.connection_metadata: Dict[WebSocket, Dict[str, Any]] = {}
        # Message queues for offline connections
        self.message_queues: Dict[WebSocket, List[Dict]] = {}
        
        logger.info("WebSocket ConnectionManager initialized")
    
    async def connect(self, websocket: WebSocket, room: str, user_id: Optional[str] = None):
        """
        Accept a new WebSocket connection
        
        Args:
            websocket: WebSocket connection
            room: Room identifier (e.g., simulation_id)
            user_id: Optional user identifier
        """
        await websocket.accept()
        
        # Add to room
        if room not in self.active_connections:
            self.active_connections[room] = set()
        
        self.active_connections[room].add(websocket)
        
        # Store metadata
        self.connection_metadata[websocket] = {
            "room": room,
            "user_id": user_id,
            "connected_at": datetime.utcnow(),
            "last_ping": datetime.utcnow()
        }
        
        # Initialize message queue
        self.message_queues[websocket] = []
        
        logger.info(f"WebSocket connected to room '{room}' (user: {user_id})")
        
        # Send welcome message
        await self.send_personal_message({
            "type": "connection_established",
            "room": room,
            "timestamp": datetime.utcnow().isoformat(),
            "message": "Connected to simulation room"
        }, websocket)
    
    def disconnect(self, websocket: WebSocket):
        """
        Remove a WebSocket connection
        
        Args:
            websocket: WebSocket connection to remove
        """
        if websocket in self.connection_metadata:
            metadata = self.connection_metadata[websocket]
            room = metadata["room"]
            
            # Remove from room
            if room in self.active_connections:
                self.active_connections[room].discard(websocket)
                
                # Clean up empty rooms
                if not self.active_connections[room]:
                    del self.active_connections[room]
            
            # Clean up metadata
            del self.connection_metadata[websocket]
            
            # Clean up message queue
            if websocket in self.message_queues:
                del self.message_queues[websocket]
            
            logger.info(f"WebSocket disconnected from room '{room}'")
    
    async def send_personal_message(self, message: Dict[str, Any], websocket: WebSocket):
        """
        Send a message to a specific WebSocket connection
        
        Args:
            message: Message to send
            websocket: Target WebSocket connection
        """
        try:
            if websocket.client_state == WebSocketState.CONNECTED:
                await websocket.send_text(json.dumps(message))
            else:
                # Queue message for later delivery
                self.message_queues[websocket].append(message)
        except Exception as e:
            logger.error(f"Error sending personal message: {e}")
            self.disconnect(websocket)
    
    async def broadcast_to_room(self, message: Dict[str, Any], room: str, exclude: Optional[WebSocket] = None):
        """
        Broadcast a message to all connections in a room
        
        Args:
            message: Message to broadcast
            room: Room identifier
            exclude: Optional WebSocket to exclude from broadcast
        """
        if room not in self.active_connections:
            logger.warning(f"Room '{room}' not found for broadcast")
            return
        
        disconnected = set()
        
        for websocket in self.active_connections[room]:
            if exclude and websocket == exclude:
                continue
            
            try:
                if websocket.client_state == WebSocketState.CONNECTED:
                    await websocket.send_text(json.dumps(message))
                else:
                    # Queue message for later delivery
                    self.message_queues[websocket].append(message)
            except Exception as e:
                logger.error(f"Error broadcasting to room '{room}': {e}")
                disconnected.add(websocket)
        
        # Clean up disconnected connections
        for websocket in disconnected:
            self.disconnect(websocket)
    
    async def send_queued_messages(self, websocket: WebSocket):
        """
        Send queued messages to a reconnected WebSocket
        
        Args:
            websocket: WebSocket connection
        """
        if websocket not in self.message_queues:
            return
        
        queued_messages = self.message_queues[websocket]
        if not queued_messages:
            return
        
        logger.info(f"Sending {len(queued_messages)} queued messages")
        
        for message in queued_messages:
            await self.send_personal_message(message, websocket)
        
        # Clear queue after sending
        self.message_queues[websocket] = []
    
    async def ping_connections(self):
        """
        Send ping to all connections to check if they're alive
        """
        ping_message = {
            "type": "ping",
            "timestamp": datetime.utcnow().isoformat()
        }
        
        disconnected = set()
        
        for websocket in list(self.connection_metadata.keys()):
            try:
                if websocket.client_state == WebSocketState.CONNECTED:
                    await websocket.send_text(json.dumps(ping_message))
                    self.connection_metadata[websocket]["last_ping"] = datetime.utcnow()
                else:
                    disconnected.add(websocket)
            except Exception as e:
                logger.error(f"Error pinging connection: {e}")
                disconnected.add(websocket)
        
        # Clean up disconnected connections
        for websocket in disconnected:
            self.disconnect(websocket)
    
    def get_room_stats(self) -> Dict[str, Any]:
        """
        Get statistics about active connections
        
        Returns:
            Dictionary with connection statistics
        """
        total_connections = sum(len(connections) for connections in self.active_connections.values())
        
        return {
            "total_connections": total_connections,
            "active_rooms": len(self.active_connections),
            "rooms": {
                room: len(connections) 
                for room, connections in self.active_connections.items()
            },
            "timestamp": datetime.utcnow().isoformat()
        }


class SimulationWebSocketManager:
    """
    Specialized WebSocket manager for PBPK simulations
    
    Features:
    - Simulation progress updates
    - Real-time compartment data
    - Error notifications
    - Completion notifications
    """
    
    def __init__(self, connection_manager: ConnectionManager):
        self.connection_manager = connection_manager
        self.active_simulations: Dict[str, Dict[str, Any]] = {}
        
        logger.info("SimulationWebSocketManager initialized")
    
    async def start_simulation(
        self,
        simulation_id: str,
        room: str,
        drug_data: Dict[str, Any],
        dosing_regimen: Dict[str, Any],
        parameters: Dict[str, Any]
    ):
        """
        Start a new PBPK simulation
        
        Args:
            simulation_id: Unique simulation identifier
            room: WebSocket room for this simulation
            drug_data: Drug information
            dosing_regimen: Dosing parameters
            parameters: PBPK model parameters
        """
        self.active_simulations[simulation_id] = {
            "room": room,
            "status": "starting",
            "progress": 0,
            "current_time": 0,
            "total_time": dosing_regimen.get("duration", 24),
            "drug_data": drug_data,
            "dosing_regimen": dosing_regimen,
            "parameters": parameters,
            "started_at": datetime.utcnow(),
            "results": None,
            "error": None
        }
        
        # Notify clients that simulation is starting
        await self.connection_manager.broadcast_to_room({
            "type": "simulation_started",
            "simulation_id": simulation_id,
            "status": "starting",
            "progress": 0,
            "timestamp": datetime.utcnow().isoformat()
        }, room)
        
        logger.info(f"Simulation {simulation_id} started in room {room}")
    
    async def update_simulation_progress(
        self,
        simulation_id: str,
        progress: float,
        current_time: float,
        compartment_data: Optional[Dict[str, Any]] = None
    ):
        """
        Update simulation progress
        
        Args:
            simulation_id: Simulation identifier
            progress: Progress percentage (0-100)
            current_time: Current simulation time
            compartment_data: Optional compartment concentration data
        """
        if simulation_id not in self.active_simulations:
            logger.warning(f"Simulation {simulation_id} not found")
            return
        
        simulation = self.active_simulations[simulation_id]
        simulation["progress"] = progress
        simulation["current_time"] = current_time
        
        # Prepare update message
        update_message = {
            "type": "simulation_progress",
            "simulation_id": simulation_id,
            "status": "running",
            "progress": progress,
            "current_time": current_time,
            "total_time": simulation["total_time"],
            "timestamp": datetime.utcnow().isoformat()
        }
        
        # Add compartment data if provided
        if compartment_data:
            update_message["compartment_data"] = compartment_data
        
        # Broadcast to room
        await self.connection_manager.broadcast_to_room(
            update_message,
            simulation["room"]
        )
        
        logger.debug(f"Simulation {simulation_id} progress: {progress:.1f}%")
    
    async def complete_simulation(
        self,
        simulation_id: str,
        results: Dict[str, Any]
    ):
        """
        Mark simulation as completed
        
        Args:
            simulation_id: Simulation identifier
            results: Final simulation results
        """
        if simulation_id not in self.active_simulations:
            logger.warning(f"Simulation {simulation_id} not found")
            return
        
        simulation = self.active_simulations[simulation_id]
        simulation["status"] = "completed"
        simulation["progress"] = 100
        simulation["results"] = results
        simulation["completed_at"] = datetime.utcnow()
        
        # Broadcast completion
        await self.connection_manager.broadcast_to_room({
            "type": "simulation_completed",
            "simulation_id": simulation_id,
            "status": "completed",
            "progress": 100,
            "results": results,
            "timestamp": datetime.utcnow().isoformat()
        }, simulation["room"])
        
        logger.info(f"Simulation {simulation_id} completed")
    
    async def fail_simulation(
        self,
        simulation_id: str,
        error: str
    ):
        """
        Mark simulation as failed
        
        Args:
            simulation_id: Simulation identifier
            error: Error message
        """
        if simulation_id not in self.active_simulations:
            logger.warning(f"Simulation {simulation_id} not found")
            return
        
        simulation = self.active_simulations[simulation_id]
        simulation["status"] = "failed"
        simulation["error"] = error
        simulation["failed_at"] = datetime.utcnow()
        
        # Broadcast failure
        await self.connection_manager.broadcast_to_room({
            "type": "simulation_failed",
            "simulation_id": simulation_id,
            "status": "failed",
            "error": error,
            "timestamp": datetime.utcnow().isoformat()
        }, simulation["room"])
        
        logger.error(f"Simulation {simulation_id} failed: {error}")
    
    def get_simulation_status(self, simulation_id: str) -> Optional[Dict[str, Any]]:
        """
        Get current status of a simulation
        
        Args:
            simulation_id: Simulation identifier
        
        Returns:
            Simulation status or None if not found
        """
        return self.active_simulations.get(simulation_id)
    
    def list_active_simulations(self) -> Dict[str, Dict[str, Any]]:
        """
        List all active simulations
        
        Returns:
            Dictionary of active simulations
        """
        return self.active_simulations.copy()
    
    def cleanup_simulation(self, simulation_id: str):
        """
        Clean up completed/failed simulation
        
        Args:
            simulation_id: Simulation identifier
        """
        if simulation_id in self.active_simulations:
            del self.active_simulations[simulation_id]
            logger.info(f"Cleaned up simulation {simulation_id}")


# Global instances
_connection_manager: Optional[ConnectionManager] = None
_simulation_manager: Optional[SimulationWebSocketManager] = None


def get_connection_manager() -> ConnectionManager:
    """Get or create global connection manager"""
    global _connection_manager
    if _connection_manager is None:
        _connection_manager = ConnectionManager()
    return _connection_manager


def get_simulation_manager() -> SimulationWebSocketManager:
    """Get or create global simulation manager"""
    global _simulation_manager
    if _simulation_manager is None:
        _simulation_manager = SimulationWebSocketManager(get_connection_manager())
    return _simulation_manager


# Background task for ping/pong
async def websocket_heartbeat():
    """Background task to ping WebSocket connections"""
    connection_manager = get_connection_manager()
    
    while True:
        try:
            await connection_manager.ping_connections()
            await asyncio.sleep(30)  # Ping every 30 seconds
        except Exception as e:
            logger.error(f"WebSocket heartbeat error: {e}")
            await asyncio.sleep(30)
