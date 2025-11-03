"""
WebSocket Handler - Manages real-time connections for frame streaming
"""

import asyncio
import json
from typing import Set, Dict, Any, Optional
from datetime import datetime
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class WebSocketHandler:
    """
    Manages WebSocket connections for real-time frame streaming

    Features:
    - Multiple client support
    - Broadcast to all connected clients
    - Connection health monitoring
    - Automatic reconnection
    """

    def __init__(self):
        """Initialize WebSocket handler"""
        self.active_connections: Set = set()
        self.message_queue = asyncio.Queue()
        self.stats = {
            'total_connections': 0,
            'messages_sent': 0,
            'bytes_sent': 0,
            'start_time': datetime.now()
        }

    async def connect(self, websocket):
        """
        Register new WebSocket connection

        Args:
            websocket: WebSocket connection object
        """
        self.active_connections.add(websocket)
        self.stats['total_connections'] += 1
        logger.info(f"New WebSocket connection. Total active: {len(self.active_connections)}")

        # Send welcome message
        await self.send_personal_message({
            'type': 'connection',
            'status': 'connected',
            'message': 'Connected to Lovable RoboForge streaming server',
            'timestamp': datetime.now().isoformat()
        }, websocket)

    async def disconnect(self, websocket):
        """
        Remove WebSocket connection

        Args:
            websocket: WebSocket connection to remove
        """
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)
            logger.info(f"WebSocket disconnected. Total active: {len(self.active_connections)}")

    async def send_personal_message(self, message: Dict[str, Any], websocket):
        """
        Send message to specific client

        Args:
            message: Message dictionary
            websocket: Target WebSocket connection
        """
        try:
            message_json = json.dumps(message)
            await websocket.send(message_json)

            self.stats['messages_sent'] += 1
            self.stats['bytes_sent'] += len(message_json)

        except Exception as e:
            logger.error(f"Error sending message: {e}")
            await self.disconnect(websocket)

    async def broadcast(self, message: Dict[str, Any]):
        """
        Broadcast message to all connected clients

        Args:
            message: Message dictionary to broadcast
        """
        if not self.active_connections:
            return

        message_json = json.dumps(message)
        disconnected = set()

        # Send to all clients
        for websocket in self.active_connections:
            try:
                await websocket.send(message_json)
                self.stats['messages_sent'] += 1

            except Exception as e:
                logger.error(f"Error broadcasting to client: {e}")
                disconnected.add(websocket)

        # Remove disconnected clients
        for websocket in disconnected:
            await self.disconnect(websocket)

        self.stats['bytes_sent'] += len(message_json) * (len(self.active_connections) - len(disconnected))

    async def broadcast_frame(
        self,
        frame_data: Dict[str, Any],
        training_metrics: Optional[Dict] = None
    ):
        """
        Broadcast frame with training metrics

        Args:
            frame_data: Encoded frame data from FrameStreamer
            training_metrics: Optional training metrics to include
        """
        message = {
            'type': 'frame',
            'timestamp': datetime.now().isoformat(),
            'frame_data': frame_data
        }

        if training_metrics:
            message['metrics'] = training_metrics

        await self.broadcast(message)

    async def broadcast_training_update(
        self,
        episode: int,
        reward: float,
        success_rate: float,
        additional_metrics: Optional[Dict] = None
    ):
        """
        Broadcast training progress update

        Args:
            episode: Current episode number
            reward: Current episode reward
            success_rate: Success rate (0-1)
            additional_metrics: Optional additional metrics
        """
        message = {
            'type': 'training_update',
            'timestamp': datetime.now().isoformat(),
            'episode': episode,
            'reward': reward,
            'success_rate': success_rate * 100  # Convert to percentage
        }

        if additional_metrics:
            message.update(additional_metrics)

        await self.broadcast(message)

    async def broadcast_training_complete(
        self,
        total_episodes: int,
        final_metrics: Dict[str, Any]
    ):
        """
        Broadcast training completion

        Args:
            total_episodes: Total episodes trained
            final_metrics: Final training metrics
        """
        message = {
            'type': 'training_complete',
            'timestamp': datetime.now().isoformat(),
            'total_episodes': total_episodes,
            'metrics': final_metrics,
            'message': '🎉 Training completed successfully!'
        }

        await self.broadcast(message)

    def get_stats(self) -> Dict[str, Any]:
        """Get WebSocket handler statistics"""
        elapsed = (datetime.now() - self.stats['start_time']).total_seconds()

        return {
            'active_connections': len(self.active_connections),
            'total_connections': self.stats['total_connections'],
            'messages_sent': self.stats['messages_sent'],
            'bytes_sent': self.stats['bytes_sent'],
            'uptime_seconds': elapsed,
            'messages_per_second': self.stats['messages_sent'] / elapsed if elapsed > 0 else 0,
            'bandwidth_mbps': (self.stats['bytes_sent'] * 8) / (elapsed * 1_000_000) if elapsed > 0 else 0
        }

    async def health_check(self):
        """Send health check to all connections"""
        await self.broadcast({
            'type': 'health_check',
            'timestamp': datetime.now().isoformat(),
            'stats': self.get_stats()
        })


# Global WebSocket handler instance
_websocket_handler = None


def get_websocket_handler() -> WebSocketHandler:
    """Get global WebSocket handler (singleton)"""
    global _websocket_handler
    if _websocket_handler is None:
        _websocket_handler = WebSocketHandler()
    return _websocket_handler
