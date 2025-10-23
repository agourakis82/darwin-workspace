"""
Plugin Messaging System

Event-driven communication system for inter-plugin messaging,
enabling asynchronous communication, event broadcasting, and
real-time updates across the plugin ecosystem.
"""

import asyncio
import logging
from typing import Dict, List, Any, Optional, Callable, Set
from dataclasses import dataclass, field
from enum import Enum
from datetime import datetime
import json
from collections import defaultdict

logger = logging.getLogger(__name__)

class MessagePriority(Enum):
    """Message priority levels"""
    LOW = 0
    NORMAL = 1
    HIGH = 2
    CRITICAL = 3

class MessageType(Enum):
    """Message types"""
    EVENT = "event"
    COMMAND = "command"
    QUERY = "query"
    RESPONSE = "response"
    NOTIFICATION = "notification"
    ERROR = "error"

@dataclass
class Message:
    """Message object for plugin communication"""
    id: str
    type: MessageType
    source_plugin: str
    target_plugin: Optional[str] = None  # None for broadcast
    topic: str = ""
    payload: Dict[str, Any] = field(default_factory=dict)
    priority: MessagePriority = MessagePriority.NORMAL
    correlation_id: Optional[str] = None
    reply_to: Optional[str] = None
    timestamp: datetime = field(default_factory=datetime.now)
    ttl: Optional[float] = None  # Time to live in seconds
    metadata: Dict[str, Any] = field(default_factory=dict)

@dataclass
class Subscription:
    """Subscription to a topic"""
    subscriber_id: str
    topic: str
    callback: Callable
    filters: Dict[str, Any] = field(default_factory=dict)
    priority: MessagePriority = MessagePriority.NORMAL

class EventBus:
    """
    Event bus for plugin communication
    
    Features:
    - Topic-based pub/sub
    - Priority queues
    - Message filtering
    - Dead letter queue
    - Message persistence (optional)
    """
    
    def __init__(self):
        self.subscriptions: Dict[str, List[Subscription]] = defaultdict(list)
        self.message_queue: asyncio.PriorityQueue = asyncio.PriorityQueue()
        self.dead_letter_queue: List[Message] = []
        self.message_history: List[Message] = []
        self.max_history = 1000
        self.running = False
        self.worker_task: Optional[asyncio.Task] = None
        
        logger.info("Event Bus initialized")
    
    def subscribe(
        self,
        subscriber_id: str,
        topic: str,
        callback: Callable,
        filters: Dict[str, Any] = None,
        priority: MessagePriority = MessagePriority.NORMAL
    ):
        """
        Subscribe to a topic
        
        Args:
            subscriber_id: Unique subscriber identifier
            topic: Topic to subscribe to (supports wildcards: *, **)
            callback: Async callback function
            filters: Optional message filters
            priority: Subscription priority
        """
        subscription = Subscription(
            subscriber_id=subscriber_id,
            topic=topic,
            callback=callback,
            filters=filters or {},
            priority=priority
        )
        
        self.subscriptions[topic].append(subscription)
        logger.info(f"Subscription added: {subscriber_id} -> {topic}")
    
    def unsubscribe(self, subscriber_id: str, topic: Optional[str] = None):
        """
        Unsubscribe from topic(s)
        
        Args:
            subscriber_id: Subscriber to unsubscribe
            topic: Specific topic to unsubscribe from, or None for all
        """
        if topic:
            self.subscriptions[topic] = [
                sub for sub in self.subscriptions[topic]
                if sub.subscriber_id != subscriber_id
            ]
            logger.info(f"Unsubscribed: {subscriber_id} from {topic}")
        else:
            # Unsubscribe from all topics
            for topic_subs in self.subscriptions.values():
                topic_subs[:] = [
                    sub for sub in topic_subs
                    if sub.subscriber_id != subscriber_id
                ]
            logger.info(f"Unsubscribed: {subscriber_id} from all topics")
    
    async def publish(
        self,
        message: Message,
        wait_for_delivery: bool = False
    ) -> bool:
        """
        Publish a message to the event bus
        
        Args:
            message: Message to publish
            wait_for_delivery: Wait for message delivery
            
        Returns:
            True if message was queued successfully
        """
        try:
            # Add to message queue with priority
            priority_value = -message.priority.value  # Negative for highest first
            await self.message_queue.put((priority_value, message))
            
            # Add to history
            self._add_to_history(message)
            
            logger.debug(f"Message published: {message.id} -> {message.topic}")
            
            if wait_for_delivery:
                # Wait for message to be processed
                await asyncio.sleep(0.1)  # Simple wait, could be improved
            
            return True
            
        except Exception as e:
            logger.error(f"Error publishing message: {e}")
            return False
    
    async def start(self):
        """Start the event bus worker"""
        if self.running:
            logger.warning("Event bus already running")
            return
        
        self.running = True
        self.worker_task = asyncio.create_task(self._process_messages())
        logger.info("Event bus started")
    
    async def stop(self):
        """Stop the event bus worker"""
        self.running = False
        if self.worker_task:
            self.worker_task.cancel()
            try:
                await self.worker_task
            except asyncio.CancelledError:
                pass
        logger.info("Event bus stopped")
    
    async def _process_messages(self):
        """Process messages from the queue"""
        while self.running:
            try:
                # Get message from queue with timeout
                try:
                    priority, message = await asyncio.wait_for(
                        self.message_queue.get(),
                        timeout=1.0
                    )
                except asyncio.TimeoutError:
                    continue
                
                # Check TTL
                if message.ttl:
                    age = (datetime.now() - message.timestamp).total_seconds()
                    if age > message.ttl:
                        logger.warning(f"Message expired: {message.id}")
                        self.dead_letter_queue.append(message)
                        continue
                
                # Deliver message
                await self._deliver_message(message)
                
            except Exception as e:
                logger.error(f"Error processing message: {e}")
    
    async def _deliver_message(self, message: Message):
        """Deliver message to subscribers"""
        # Find matching subscriptions
        matching_subs = self._find_matching_subscriptions(message)
        
        if not matching_subs:
            logger.debug(f"No subscribers for message: {message.topic}")
            return
        
        # Deliver to all matching subscribers
        delivery_tasks = []
        for subscription in matching_subs:
            task = asyncio.create_task(
                self._call_subscriber(subscription, message)
            )
            delivery_tasks.append(task)
        
        # Wait for all deliveries
        results = await asyncio.gather(*delivery_tasks, return_exceptions=True)
        
        # Log delivery results
        successful = sum(1 for r in results if r is True)
        failed = len(results) - successful
        
        logger.debug(
            f"Message delivered: {message.id} -> "
            f"{successful} successful, {failed} failed"
        )
    
    async def _call_subscriber(
        self,
        subscription: Subscription,
        message: Message
    ) -> bool:
        """Call subscriber callback"""
        try:
            # Check if callback is async
            if asyncio.iscoroutinefunction(subscription.callback):
                await subscription.callback(message)
            else:
                subscription.callback(message)
            return True
            
        except Exception as e:
            logger.error(
                f"Error calling subscriber {subscription.subscriber_id}: {e}"
            )
            return False
    
    def _find_matching_subscriptions(
        self,
        message: Message
    ) -> List[Subscription]:
        """Find subscriptions matching the message"""
        matching = []
        
        # Direct topic match
        if message.topic in self.subscriptions:
            for sub in self.subscriptions[message.topic]:
                if self._matches_filters(message, sub.filters):
                    matching.append(sub)
        
        # Wildcard matching
        for topic, subs in self.subscriptions.items():
            if self._topic_matches(message.topic, topic):
                for sub in subs:
                    if self._matches_filters(message, sub.filters):
                        matching.append(sub)
        
        # Sort by priority
        matching.sort(key=lambda s: s.priority.value, reverse=True)
        
        return matching
    
    def _topic_matches(self, message_topic: str, pattern: str) -> bool:
        """Check if message topic matches subscription pattern"""
        # Simple wildcard matching
        if pattern == "*":
            return True
        if pattern == "**":
            return True
        if "*" in pattern:
            # Convert to regex-like matching
            pattern_parts = pattern.split("*")
            topic = message_topic
            for part in pattern_parts:
                if part and part not in topic:
                    return False
                if part:
                    topic = topic.split(part, 1)[1]
            return True
        return message_topic == pattern
    
    def _matches_filters(
        self,
        message: Message,
        filters: Dict[str, Any]
    ) -> bool:
        """Check if message matches subscription filters"""
        if not filters:
            return True
        
        for key, value in filters.items():
            # Check in payload
            if key in message.payload:
                if message.payload[key] != value:
                    return False
            # Check in metadata
            elif key in message.metadata:
                if message.metadata[key] != value:
                    return False
            # Check message attributes
            elif hasattr(message, key):
                if getattr(message, key) != value:
                    return False
            else:
                return False
        
        return True
    
    def _add_to_history(self, message: Message):
        """Add message to history"""
        self.message_history.append(message)
        
        # Trim history if needed
        if len(self.message_history) > self.max_history:
            self.message_history = self.message_history[-self.max_history:]
    
    def get_message_history(
        self,
        topic: Optional[str] = None,
        limit: int = 100
    ) -> List[Message]:
        """Get message history"""
        if topic:
            history = [m for m in self.message_history if m.topic == topic]
        else:
            history = self.message_history
        
        return history[-limit:]
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get event bus statistics"""
        return {
            "running": self.running,
            "total_subscriptions": sum(len(subs) for subs in self.subscriptions.values()),
            "topics": len(self.subscriptions),
            "queue_size": self.message_queue.qsize(),
            "dead_letter_queue_size": len(self.dead_letter_queue),
            "history_size": len(self.message_history),
            "subscriptions_by_topic": {
                topic: len(subs)
                for topic, subs in self.subscriptions.items()
            }
        }


class PluginMessenger:
    """
    High-level messenger for plugin communication
    
    Provides simplified interface for plugins to communicate
    """
    
    def __init__(self, event_bus: EventBus):
        self.event_bus = event_bus
        self.plugin_id: Optional[str] = None
        self.request_handlers: Dict[str, Callable] = {}
        
        logger.info("Plugin Messenger initialized")
    
    def register_plugin(self, plugin_id: str):
        """Register a plugin with the messenger"""
        self.plugin_id = plugin_id
        logger.info(f"Plugin registered: {plugin_id}")
    
    async def send_event(
        self,
        topic: str,
        payload: Dict[str, Any],
        target_plugin: Optional[str] = None,
        priority: MessagePriority = MessagePriority.NORMAL
    ) -> bool:
        """
        Send an event
        
        Args:
            topic: Event topic
            payload: Event payload
            target_plugin: Target plugin (None for broadcast)
            priority: Message priority
            
        Returns:
            True if sent successfully
        """
        if not self.plugin_id:
            raise ValueError("Plugin not registered")
        
        message = Message(
            id=f"{self.plugin_id}_{datetime.now().timestamp()}",
            type=MessageType.EVENT,
            source_plugin=self.plugin_id,
            target_plugin=target_plugin,
            topic=topic,
            payload=payload,
            priority=priority
        )
        
        return await self.event_bus.publish(message)
    
    async def send_command(
        self,
        target_plugin: str,
        command: str,
        parameters: Dict[str, Any],
        wait_for_response: bool = True,
        timeout: float = 30.0
    ) -> Optional[Any]:
        """
        Send a command to another plugin
        
        Args:
            target_plugin: Target plugin
            command: Command name
            parameters: Command parameters
            wait_for_response: Wait for response
            timeout: Response timeout
            
        Returns:
            Command response if wait_for_response is True
        """
        if not self.plugin_id:
            raise ValueError("Plugin not registered")
        
        message_id = f"{self.plugin_id}_{datetime.now().timestamp()}"
        
        message = Message(
            id=message_id,
            type=MessageType.COMMAND,
            source_plugin=self.plugin_id,
            target_plugin=target_plugin,
            topic=f"command.{target_plugin}.{command}",
            payload={"command": command, "parameters": parameters},
            priority=MessagePriority.HIGH,
            reply_to=f"response.{self.plugin_id}"
        )
        
        if wait_for_response:
            # Subscribe to response
            response_future = asyncio.Future()
            
            def response_handler(msg: Message):
                if msg.correlation_id == message_id:
                    if not response_future.done():
                        response_future.set_result(msg.payload)
            
            self.event_bus.subscribe(
                subscriber_id=f"{self.plugin_id}_response_{message_id}",
                topic=f"response.{self.plugin_id}",
                callback=response_handler
            )
            
            # Send command
            await self.event_bus.publish(message)
            
            # Wait for response with timeout
            try:
                response = await asyncio.wait_for(response_future, timeout=timeout)
                return response
            except asyncio.TimeoutError:
                logger.error(f"Command timeout: {target_plugin}.{command}")
                return None
            finally:
                # Cleanup subscription
                self.event_bus.unsubscribe(
                    f"{self.plugin_id}_response_{message_id}",
                    f"response.{self.plugin_id}"
                )
        else:
            # Fire and forget
            return await self.event_bus.publish(message)
    
    async def query(
        self,
        target_plugin: str,
        query: str,
        parameters: Dict[str, Any],
        timeout: float = 30.0
    ) -> Optional[Any]:
        """
        Query another plugin for data
        
        Args:
            target_plugin: Target plugin
            query: Query name
            parameters: Query parameters
            timeout: Response timeout
            
        Returns:
            Query result
        """
        return await self.send_command(
            target_plugin=target_plugin,
            command=query,
            parameters=parameters,
            wait_for_response=True,
            timeout=timeout
        )
    
    def subscribe_to_events(
        self,
        topic: str,
        callback: Callable,
        filters: Dict[str, Any] = None
    ):
        """
        Subscribe to events
        
        Args:
            topic: Event topic (supports wildcards)
            callback: Callback function
            filters: Optional filters
        """
        if not self.plugin_id:
            raise ValueError("Plugin not registered")
        
        self.event_bus.subscribe(
            subscriber_id=self.plugin_id,
            topic=topic,
            callback=callback,
            filters=filters
        )
    
    def register_command_handler(
        self,
        command: str,
        handler: Callable
    ):
        """
        Register a command handler
        
        Args:
            command: Command name
            handler: Handler function
        """
        if not self.plugin_id:
            raise ValueError("Plugin not registered")
        
        self.request_handlers[command] = handler
        
        # Subscribe to command topic
        async def command_callback(message: Message):
            try:
                # Execute handler
                result = await handler(message.payload.get("parameters", {}))
                
                # Send response
                if message.reply_to:
                    response = Message(
                        id=f"{self.plugin_id}_{datetime.now().timestamp()}",
                        type=MessageType.RESPONSE,
                        source_plugin=self.plugin_id,
                        target_plugin=message.source_plugin,
                        topic=message.reply_to,
                        payload=result,
                        correlation_id=message.id
                    )
                    await self.event_bus.publish(response)
                    
            except Exception as e:
                logger.error(f"Error handling command {command}: {e}")
                
                # Send error response
                if message.reply_to:
                    error_response = Message(
                        id=f"{self.plugin_id}_{datetime.now().timestamp()}",
                        type=MessageType.ERROR,
                        source_plugin=self.plugin_id,
                        target_plugin=message.source_plugin,
                        topic=message.reply_to,
                        payload={"error": str(e)},
                        correlation_id=message.id
                    )
                    await self.event_bus.publish(error_response)
        
        self.event_bus.subscribe(
            subscriber_id=f"{self.plugin_id}_command_{command}",
            topic=f"command.{self.plugin_id}.{command}",
            callback=command_callback,
            priority=MessagePriority.HIGH
        )
    
    async def broadcast(
        self,
        topic: str,
        payload: Dict[str, Any],
        priority: MessagePriority = MessagePriority.NORMAL
    ):
        """
        Broadcast message to all subscribers
        
        Args:
            topic: Broadcast topic
            payload: Message payload
            priority: Message priority
        """
        await self.send_event(
            topic=topic,
            payload=payload,
            target_plugin=None,
            priority=priority
        )


# Global event bus instance
_global_event_bus: Optional[EventBus] = None

def get_event_bus() -> EventBus:
    """Get global event bus instance"""
    global _global_event_bus
    if _global_event_bus is None:
        _global_event_bus = EventBus()
    return _global_event_bus

def create_messenger(plugin_id: str) -> PluginMessenger:
    """
    Create a messenger for a plugin
    
    Args:
        plugin_id: Plugin identifier
        
    Returns:
        PluginMessenger instance
    """
    event_bus = get_event_bus()
    messenger = PluginMessenger(event_bus)
    messenger.register_plugin(plugin_id)
    return messenger



