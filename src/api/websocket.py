# WebSocket support for live alerts and dashboard updates
# Enables real-time report status updates across connected clients

from typing import Set, Dict, Optional
import asyncio
import uuid

class ConnectionManager:
    def __init__(self):
        # Maps connection_id -> {"user_id": str, "report_id": Optional[str]}
        self.active_connections: Dict[str, dict] = {}
        # Maps report_id -> Set of connection_ids interested in this report
        self.report_subscribers: Dict[str, Set[str]] = {}
    
    async def connect(self, connection_id: str, user_id: str, report_id: Optional[str] = None):
        """Client connects to the WebSocket endpoint."""
        self.active_connections[connection_id] = {
            "user_id": user_id,
            "report_id": report_id
        }
        
        if report_id:
            if report_id not in self.report_subscribers:
                self.report_subscribers[report_id] = set()
            self.report_subscribers[report_id].add(connection_id)
    
    async def disconnect(self, connection_id: str):
        """Client disconnects."""
        if connection_id in self.active_connections:
            report_id = self.active_connections[connection_id].get("report_id")
            if report_id and report_id in self.report_subscribers:
                self.report_subscribers[report_id].discard(connection_id)
            del self.active_connections[connection_id]
    
    async def subscribe_report(self, connection_id: str, report_id: str):
        """Subscribe to updates for a specific report."""
        if report_id not in self.report_subscribers:
            self.report_subscribers[report_id] = set()
        self.report_subscribers[report_id].add(connection_id)
    
    async def unsubscribe_report(self, connection_id: str, report_id: str):
        """Unsubscribe from report updates."""
        if report_id in self.report_subscribers:
            self.report_subscribers[report_id].discard(connection_id)
    
    async def broadcast_to_report(self, report_id: str, message: dict):
        """Broadcast a message to all subscribers of a specific report."""
        connections = self.report_subscribers.get(report_id, set())
        for connection_id in connections:
            await self._send_to_connection(connection_id, message)
    
    async def broadcast_to_user(self, user_id: str, message: dict):
        """Broadcast a message to a specific user."""
        for connection_id, conn_info in self.active_connections.items():
            if conn_info.get("user_id") == user_id:
                await self._send_to_connection(connection_id, message)
    
    async def broadcast_all(self, message: dict):
        """Broadcast a message to all connected clients."""
        for connection_id in self.active_connections:
            await self._send_to_connection(connection_id, message)
    
    async def _send_to_connection(self, connection_id: str, message: dict):
        """Send a message to a specific WebSocket connection."""
        # In a real implementation, this would send through the WebSocket
        # For now, we'll just mark it as sent
        pass
    
    def get_active_connections_count(self) -> int:
        """Return the number of active connections."""
        return len(self.active_connections)
    
    def get_report_subscribers_count(self, report_id: str) -> int:
        """Return the number of subscribers for a specific report."""
        return len(self.report_subscribers.get(report_id, set()))