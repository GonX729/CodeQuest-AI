"""
CodeQuest AI - WebSocket Manager
================================
Real-time communication for PvP and live updates.
"""

from typing import Dict, List, Optional, Any, Set
from dataclasses import dataclass, field
from datetime import datetime
import json
import asyncio
from fastapi import WebSocket, WebSocketDisconnect
from pydantic import BaseModel


class WSMessage(BaseModel):
    """WebSocket message format."""
    type: str
    data: Dict[str, Any]
    timestamp: Optional[str] = None
    
    def __init__(self, **data):
        if "timestamp" not in data:
            data["timestamp"] = datetime.utcnow().isoformat()
        super().__init__(**data)


@dataclass
class Connection:
    """WebSocket connection wrapper."""
    websocket: WebSocket
    user_id: str
    username: str
    connected_at: datetime = field(default_factory=datetime.utcnow)
    rooms: Set[str] = field(default_factory=set)
    
    async def send(self, message: WSMessage):
        """Send message to this connection."""
        await self.websocket.send_json(message.model_dump())
    
    async def send_raw(self, data: dict):
        """Send raw data to this connection."""
        await self.websocket.send_json(data)


class ConnectionManager:
    """
    WebSocket Connection Manager
    
    Handles:
    - User connections and disconnections
    - Room-based messaging (for matches, lobbies)
    - Broadcast messaging
    - Presence tracking
    """
    
    def __init__(self):
        # All active connections: user_id -> Connection
        self.connections: Dict[str, Connection] = {}
        
        # Room memberships: room_id -> set of user_ids
        self.rooms: Dict[str, Set[str]] = {}
        
        # Match queues by game mode
        self.match_queues: Dict[str, List[str]] = {}
        
        # Active matches: match_id -> match_data
        self.active_matches: Dict[str, Dict] = {}
    
    async def connect(
        self,
        websocket: WebSocket,
        user_id: str,
        username: str
    ) -> Connection:
        """Accept and register a new WebSocket connection."""
        await websocket.accept()
        
        connection = Connection(
            websocket=websocket,
            user_id=user_id,
            username=username,
        )
        
        # Handle existing connection (reconnection)
        if user_id in self.connections:
            old_conn = self.connections[user_id]
            try:
                await old_conn.websocket.close()
            except Exception:
                pass
        
        self.connections[user_id] = connection
        
        # Notify about presence
        await self.broadcast_presence(user_id, "online")
        
        return connection
    
    async def disconnect(self, user_id: str):
        """Handle user disconnection."""
        if user_id not in self.connections:
            return
        
        connection = self.connections[user_id]
        
        # Leave all rooms
        for room_id in list(connection.rooms):
            await self.leave_room(user_id, room_id)
        
        # Remove from match queues
        for queue in self.match_queues.values():
            if user_id in queue:
                queue.remove(user_id)
        
        # Remove connection
        del self.connections[user_id]
        
        # Notify about presence
        await self.broadcast_presence(user_id, "offline")
    
    async def send_to_user(self, user_id: str, message: WSMessage) -> bool:
        """Send message to specific user."""
        if user_id not in self.connections:
            return False
        
        try:
            await self.connections[user_id].send(message)
            return True
        except Exception:
            await self.disconnect(user_id)
            return False
    
    async def broadcast(self, message: WSMessage, exclude: Set[str] = None):
        """Broadcast message to all connected users."""
        exclude = exclude or set()
        
        for user_id, connection in list(self.connections.items()):
            if user_id in exclude:
                continue
            
            try:
                await connection.send(message)
            except Exception:
                await self.disconnect(user_id)
    
    async def broadcast_to_room(
        self,
        room_id: str,
        message: WSMessage,
        exclude: Set[str] = None
    ):
        """Broadcast message to all users in a room."""
        if room_id not in self.rooms:
            return
        
        exclude = exclude or set()
        
        for user_id in list(self.rooms[room_id]):
            if user_id in exclude:
                continue
            
            await self.send_to_user(user_id, message)
    
    async def join_room(self, user_id: str, room_id: str):
        """Add user to a room."""
        if user_id not in self.connections:
            return
        
        if room_id not in self.rooms:
            self.rooms[room_id] = set()
        
        self.rooms[room_id].add(user_id)
        self.connections[user_id].rooms.add(room_id)
        
        # Notify room members
        await self.broadcast_to_room(
            room_id,
            WSMessage(
                type="room_join",
                data={
                    "user_id": user_id,
                    "username": self.connections[user_id].username,
                    "room_id": room_id,
                }
            ),
            exclude={user_id}
        )
    
    async def leave_room(self, user_id: str, room_id: str):
        """Remove user from a room."""
        if room_id not in self.rooms:
            return
        
        self.rooms[room_id].discard(user_id)
        
        if user_id in self.connections:
            self.connections[user_id].rooms.discard(room_id)
        
        # Clean up empty rooms
        if not self.rooms[room_id]:
            del self.rooms[room_id]
        else:
            # Notify remaining members
            await self.broadcast_to_room(
                room_id,
                WSMessage(
                    type="room_leave",
                    data={
                        "user_id": user_id,
                        "room_id": room_id,
                    }
                )
            )
    
    async def broadcast_presence(self, user_id: str, status: str):
        """Broadcast user presence update to friends."""
        if user_id in self.connections:
            username = self.connections[user_id].username
        else:
            username = "Unknown"
        
        # In production, only notify friends
        await self.broadcast(
            WSMessage(
                type="presence",
                data={
                    "user_id": user_id,
                    "username": username,
                    "status": status,
                }
            ),
            exclude={user_id}
        )
    
    # Match-making functions
    async def join_match_queue(self, user_id: str, game_mode: str) -> Optional[str]:
        """Join matchmaking queue for a game mode."""
        if game_mode not in self.match_queues:
            self.match_queues[game_mode] = []
        
        queue = self.match_queues[game_mode]
        
        # Check if already in queue
        if user_id in queue:
            return None
        
        queue.append(user_id)
        
        # Notify user
        await self.send_to_user(
            user_id,
            WSMessage(
                type="queue_joined",
                data={
                    "game_mode": game_mode,
                    "position": len(queue),
                }
            )
        )
        
        # Try to create match
        return await self._try_create_match(game_mode)
    
    async def leave_match_queue(self, user_id: str, game_mode: str):
        """Leave matchmaking queue."""
        if game_mode in self.match_queues:
            queue = self.match_queues[game_mode]
            if user_id in queue:
                queue.remove(user_id)
                
                await self.send_to_user(
                    user_id,
                    WSMessage(
                        type="queue_left",
                        data={"game_mode": game_mode}
                    )
                )
    
    async def _try_create_match(self, game_mode: str) -> Optional[str]:
        """Try to create a match from queued players."""
        queue = self.match_queues.get(game_mode, [])
        
        if len(queue) < 2:
            return None
        
        # Get two players
        player1_id = queue.pop(0)
        player2_id = queue.pop(0)
        
        # Create match
        match_id = f"match_{datetime.utcnow().timestamp()}"
        room_id = f"match_{match_id}"
        
        self.active_matches[match_id] = {
            "id": match_id,
            "game_mode": game_mode,
            "players": [player1_id, player2_id],
            "room_id": room_id,
            "created_at": datetime.utcnow().isoformat(),
            "status": "starting",
        }
        
        # Add players to match room
        await self.join_room(player1_id, room_id)
        await self.join_room(player2_id, room_id)
        
        # Notify players
        for player_id in [player1_id, player2_id]:
            opponent_id = player2_id if player_id == player1_id else player1_id
            opponent = self.connections.get(opponent_id)
            
            await self.send_to_user(
                player_id,
                WSMessage(
                    type="match_found",
                    data={
                        "match_id": match_id,
                        "game_mode": game_mode,
                        "opponent": {
                            "user_id": opponent_id,
                            "username": opponent.username if opponent else "Unknown",
                        }
                    }
                )
            )
        
        return match_id
    
    async def send_match_update(
        self,
        match_id: str,
        update_type: str,
        data: Dict[str, Any]
    ):
        """Send update to all players in a match."""
        if match_id not in self.active_matches:
            return
        
        match = self.active_matches[match_id]
        room_id = match["room_id"]
        
        await self.broadcast_to_room(
            room_id,
            WSMessage(
                type=f"match_{update_type}",
                data={
                    "match_id": match_id,
                    **data
                }
            )
        )
    
    async def end_match(self, match_id: str, winner_id: Optional[str] = None):
        """End a match and clean up."""
        if match_id not in self.active_matches:
            return
        
        match = self.active_matches[match_id]
        room_id = match["room_id"]
        
        # Notify players
        await self.broadcast_to_room(
            room_id,
            WSMessage(
                type="match_ended",
                data={
                    "match_id": match_id,
                    "winner_id": winner_id,
                }
            )
        )
        
        # Clean up room
        for player_id in match["players"]:
            await self.leave_room(player_id, room_id)
        
        del self.active_matches[match_id]
    
    def get_online_users(self) -> List[Dict[str, str]]:
        """Get list of online users."""
        return [
            {
                "user_id": user_id,
                "username": conn.username,
                "connected_at": conn.connected_at.isoformat(),
            }
            for user_id, conn in self.connections.items()
        ]
    
    def get_room_members(self, room_id: str) -> List[str]:
        """Get list of users in a room."""
        return list(self.rooms.get(room_id, set()))
    
    def is_online(self, user_id: str) -> bool:
        """Check if user is online."""
        return user_id in self.connections


# Global connection manager instance
manager = ConnectionManager()
