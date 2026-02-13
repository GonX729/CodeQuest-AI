"""
CodeQuest AI - WebSocket Routes
===============================
WebSocket endpoints for real-time features.
"""

from typing import Optional
from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Query, Depends
from jose import JWTError, jwt

from app.core.config import settings
from app.core.websocket import manager, WSMessage


router = APIRouter()


async def get_user_from_token(token: str) -> Optional[dict]:
    """Validate token and extract user info."""
    try:
        payload = jwt.decode(
            token,
            settings.SECRET_KEY,
            algorithms=[settings.ALGORITHM]
        )
        user_id = payload.get("sub")
        username = payload.get("username", "Unknown")
        
        if user_id:
            return {"user_id": user_id, "username": username}
    except JWTError:
        pass
    return None


@router.websocket("/ws")
async def websocket_endpoint(
    websocket: WebSocket,
    token: str = Query(...),
):
    """
    Main WebSocket endpoint.
    
    Connect with: ws://host/ws?token=<jwt_token>
    
    Message types:
    - ping: Keep-alive
    - join_room: Join a chat/match room
    - leave_room: Leave a room
    - room_message: Send message to room
    - join_queue: Join matchmaking queue
    - leave_queue: Leave matchmaking queue
    - match_action: Perform match action
    - emote: Send emote
    """
    # Authenticate
    user_data = await get_user_from_token(token)
    
    if not user_data:
        await websocket.close(code=4001, reason="Invalid token")
        return
    
    user_id = user_data["user_id"]
    username = user_data["username"]
    
    # Connect
    connection = await manager.connect(websocket, user_id, username)
    
    try:
        # Send welcome message
        await connection.send(WSMessage(
            type="connected",
            data={
                "user_id": user_id,
                "username": username,
                "message": "Connected to CodeQuest AI",
            }
        ))
        
        # Listen for messages
        while True:
            data = await websocket.receive_json()
            
            msg_type = data.get("type", "")
            msg_data = data.get("data", {})
            
            await handle_message(user_id, msg_type, msg_data)
    
    except WebSocketDisconnect:
        await manager.disconnect(user_id)
    except Exception as e:
        await manager.disconnect(user_id)


async def handle_message(user_id: str, msg_type: str, msg_data: dict):
    """Handle incoming WebSocket message."""
    
    if msg_type == "ping":
        await manager.send_to_user(
            user_id,
            WSMessage(type="pong", data={})
        )
    
    elif msg_type == "join_room":
        room_id = msg_data.get("room_id")
        if room_id:
            await manager.join_room(user_id, room_id)
            await manager.send_to_user(
                user_id,
                WSMessage(
                    type="room_joined",
                    data={"room_id": room_id}
                )
            )
    
    elif msg_type == "leave_room":
        room_id = msg_data.get("room_id")
        if room_id:
            await manager.leave_room(user_id, room_id)
    
    elif msg_type == "room_message":
        room_id = msg_data.get("room_id")
        message = msg_data.get("message", "")
        
        if room_id and message:
            connection = manager.connections.get(user_id)
            await manager.broadcast_to_room(
                room_id,
                WSMessage(
                    type="message",
                    data={
                        "room_id": room_id,
                        "user_id": user_id,
                        "username": connection.username if connection else "Unknown",
                        "message": message,
                    }
                )
            )
    
    elif msg_type == "join_queue":
        game_mode = msg_data.get("game_mode", "syntax_clash")
        match_id = await manager.join_match_queue(user_id, game_mode)
        
        if match_id:
            # Match was created immediately
            pass
    
    elif msg_type == "leave_queue":
        game_mode = msg_data.get("game_mode", "syntax_clash")
        await manager.leave_match_queue(user_id, game_mode)
    
    elif msg_type == "match_ready":
        match_id = msg_data.get("match_id")
        if match_id and match_id in manager.active_matches:
            await manager.send_match_update(
                match_id,
                "player_ready",
                {"user_id": user_id}
            )
    
    elif msg_type == "match_progress":
        match_id = msg_data.get("match_id")
        progress = msg_data.get("progress", 0)
        
        if match_id and match_id in manager.active_matches:
            await manager.send_match_update(
                match_id,
                "progress",
                {
                    "user_id": user_id,
                    "progress": progress,
                }
            )
    
    elif msg_type == "match_submit":
        match_id = msg_data.get("match_id")
        
        if match_id and match_id in manager.active_matches:
            await manager.send_match_update(
                match_id,
                "submission",
                {"user_id": user_id}
            )
    
    elif msg_type == "emote":
        room_id = msg_data.get("room_id")
        emote = msg_data.get("emote", "")
        
        if room_id and emote:
            connection = manager.connections.get(user_id)
            await manager.broadcast_to_room(
                room_id,
                WSMessage(
                    type="emote",
                    data={
                        "user_id": user_id,
                        "username": connection.username if connection else "Unknown",
                        "emote": emote,
                    }
                ),
                exclude={user_id}
            )
    
    elif msg_type == "get_online":
        online_users = manager.get_online_users()
        await manager.send_to_user(
            user_id,
            WSMessage(
                type="online_users",
                data={"users": online_users}
            )
        )
    
    else:
        await manager.send_to_user(
            user_id,
            WSMessage(
                type="error",
                data={"message": f"Unknown message type: {msg_type}"}
            )
        )


@router.websocket("/ws/spectate/{match_id}")
async def spectate_match(
    websocket: WebSocket,
    match_id: str,
    token: str = Query(None),
):
    """
    Spectate a live match.
    
    Allows viewing match progress without participating.
    """
    await websocket.accept()
    
    # Verify match exists
    if match_id not in manager.active_matches:
        await websocket.send_json({
            "type": "error",
            "data": {"message": "Match not found"}
        })
        await websocket.close()
        return
    
    match = manager.active_matches[match_id]
    spectator_room = f"spectate_{match_id}"
    
    # Create spectator ID
    import uuid
    spectator_id = f"spectator_{uuid.uuid4()}"
    
    # Add to spectator room (not the match room)
    if spectator_room not in manager.rooms:
        manager.rooms[spectator_room] = set()
    manager.rooms[spectator_room].add(spectator_id)
    
    try:
        # Send initial match state
        await websocket.send_json({
            "type": "match_state",
            "data": {
                "match_id": match_id,
                "game_mode": match["game_mode"],
                "players": match["players"],
                "status": match["status"],
            }
        })
        
        # Keep connection alive and forward match updates
        while True:
            try:
                # Just keep alive, updates come from match room
                data = await websocket.receive_json()
                
                if data.get("type") == "ping":
                    await websocket.send_json({"type": "pong"})
            except WebSocketDisconnect:
                break
    
    finally:
        if spectator_room in manager.rooms:
            manager.rooms[spectator_room].discard(spectator_id)
