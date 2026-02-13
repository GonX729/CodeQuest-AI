"""
CodeQuest AI - Game API Routes
==============================
API endpoints for game modes and sessions using MongoDB/Beanie ODM.
"""

from typing import Optional, List
from fastapi import APIRouter, Depends, HTTPException, status, Query
from pydantic import BaseModel

from app.api.deps import get_current_user
from app.models.user import User
from game_engine import (
    get_game_mode,
    list_game_modes,
    GameStatus,
)


router = APIRouter(prefix="/games", tags=["games"])


# Request/Response schemas
class GameStartRequest(BaseModel):
    """Request to start a new game."""
    game_mode: str
    challenge_id: str
    difficulty: Optional[str] = "medium"
    time_limit: Optional[int] = None
    options: Optional[dict] = {}


class GameActionRequest(BaseModel):
    """Request to perform a game action."""
    action: str
    data: Optional[dict] = {}


class GameSubmitRequest(BaseModel):
    """Request to submit a solution."""
    code: str


class GameResponse(BaseModel):
    """Standard game response."""
    success: bool
    message: Optional[str] = None
    data: Optional[dict] = None


# In-memory session storage (use Redis in production)
active_sessions = {}


@router.get("/modes")
async def get_game_modes():
    """Get all available game modes."""
    modes = list_game_modes()
    return {
        "success": True,
        "modes": modes,
    }


@router.get("/modes/{mode_id}")
async def get_game_mode_details(mode_id: str):
    """Get details for a specific game mode."""
    mode_class = get_game_mode(mode_id)
    
    if not mode_class:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Game mode '{mode_id}' not found"
        )
    
    mode = mode_class()
    
    return {
        "success": True,
        "mode": {
            "id": mode_id,
            "name": mode.name,
            "description": mode.description,
            "icon": mode.icon,
        }
    }


@router.post("/start", response_model=GameResponse)
async def start_game(
    request: GameStartRequest,
    current_user: User = Depends(get_current_user),
):
    """Start a new game session."""
    mode_class = get_game_mode(request.game_mode)
    
    if not mode_class:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Unknown game mode: {request.game_mode}"
        )
    
    # Initialize game mode
    game = mode_class()
    
    # Merge options
    options = request.options or {}
    options["difficulty"] = request.difficulty
    if request.time_limit:
        options["time_limit"] = request.time_limit
    options["username"] = current_user.username
    
    # Create session
    session = await game.initialize_session(
        user_id=str(current_user.id),
        challenge_id=request.challenge_id,
        **options
    )
    
    # Store session
    active_sessions[session.id] = {
        "session": session,
        "game": game,
    }
    
    return GameResponse(
        success=True,
        message=f"Started {game.name} session",
        data={
            "session_id": session.id,
            "game_mode": request.game_mode,
            "status": session.status.value,
            "time_limit": session.time_limit,
            "game_data": {
                k: v for k, v in session.game_data.items()
                if k not in ["correct_answer", "answers", "bugs"]  # Hide sensitive data
            },
        }
    )


@router.post("/{session_id}/action", response_model=GameResponse)
async def perform_action(
    session_id: str,
    request: GameActionRequest,
    current_user: User = Depends(get_current_user),
):
    """Perform an action in a game session."""
    session_data = active_sessions.get(session_id)
    
    if not session_data:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Game session not found"
        )
    
    session = session_data["session"]
    game = session_data["game"]
    
    # Verify ownership
    if session.user_id != str(current_user.id):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not your game session"
        )
    
    # Check if session is still active
    if session.status not in [GameStatus.IN_PROGRESS, GameStatus.WAITING]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Session is {session.status.value}"
        )
    
    # Process action
    result = await game.process_action(session, request.action, request.data or {})
    
    return GameResponse(
        success=result.get("success", True),
        message=result.get("message"),
        data=result
    )


@router.post("/{session_id}/submit", response_model=GameResponse)
async def submit_solution(
    session_id: str,
    request: GameSubmitRequest,
    current_user: User = Depends(get_current_user),
):
    """Submit a solution for a game session."""
    session_data = active_sessions.get(session_id)
    
    if not session_data:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Game session not found"
        )
    
    session = session_data["session"]
    game = session_data["game"]
    
    # Verify ownership
    if session.user_id != str(current_user.id):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not your game session"
        )
    
    # Submit solution
    result = await game.submit_solution(session, request.code)
    
    # If completed, save to database and update user stats
    if session.status in [GameStatus.COMPLETED, GameStatus.FAILED]:
        from app.services.submission_service import SubmissionService
        from app.services.user_service import UserService
        from app.schemas import SubmissionCreate
        
        try:
            # Save submission to database
            submission_service = SubmissionService()
            submission_data = SubmissionCreate(
                challenge_id=session.challenge_id,
                code=request.code,
                language=request.language if hasattr(request, 'language') else "python",
            )
            submission = await submission_service.create_submission(
                user_id=str(current_user.id),
                submission_data=submission_data,
            )
            
            # Update user XP and stats if successful
            if result.success and result.total_xp > 0:
                user_service = UserService()
                await user_service.add_xp(str(current_user.id), result.total_xp)
        except Exception as e:
            # Log but don't fail the request
            import logging
            logging.getLogger(__name__).error(f"Failed to save game submission: {e}")
    
    return GameResponse(
        success=True,
        message="Solution submitted",
        data={
            "success": result.success,
            "status": result.status.value,
            "score": result.score,
            "max_score": result.max_score,
            "score_percentage": result.score_percentage,
            "xp_earned": result.xp_earned,
            "bonus_xp": result.bonus_xp,
            "total_xp": result.total_xp,
            "time_taken": result.time_taken,
            "attempts": result.attempts,
            "hints_used": result.hints_used,
            "breakdown": result.breakdown,
        }
    )


@router.get("/{session_id}/hint")
async def get_hint(
    session_id: str,
    hint_index: int = Query(0, ge=0),
    current_user: User = Depends(get_current_user),
):
    """Get a hint for the current challenge."""
    session_data = active_sessions.get(session_id)
    
    if not session_data:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Game session not found"
        )
    
    session = session_data["session"]
    game = session_data["game"]
    
    # Verify ownership
    if session.user_id != str(current_user.id):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not your game session"
        )
    
    hint = await game.get_hint(session, hint_index)
    
    if hint is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No more hints available"
        )
    
    return {
        "success": True,
        "hint": hint,
        "hint_index": hint_index,
        "hints_used": session.hints_used,
        "xp_penalty": hint_index * 10,  # Progressive penalty
    }


@router.get("/{session_id}/state")
async def get_session_state(
    session_id: str,
    current_user: User = Depends(get_current_user),
):
    """Get current state of a game session."""
    session_data = active_sessions.get(session_id)
    
    if not session_data:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Game session not found"
        )
    
    session = session_data["session"]
    
    # Verify ownership
    if session.user_id != str(current_user.id):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not your game session"
        )
    
    return {
        "success": True,
        "session": {
            "id": session.id,
            "game_mode": session.game_mode,
            "status": session.status.value,
            "score": session.score,
            "time_elapsed": session.time_elapsed,
            "time_remaining": max(0, session.time_limit - session.time_elapsed) if session.time_limit else None,
            "attempts": session.attempts,
            "hints_used": session.hints_used,
        }
    }


@router.delete("/{session_id}")
async def end_session(
    session_id: str,
    current_user: User = Depends(get_current_user),
):
    """End and cleanup a game session."""
    session_data = active_sessions.get(session_id)
    
    if not session_data:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Game session not found"
        )
    
    session = session_data["session"]
    
    # Verify ownership
    if session.user_id != str(current_user.id):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not your game session"
        )
    
    # Remove session
    del active_sessions[session_id]
    
    return {
        "success": True,
        "message": "Session ended",
    }


@router.get("/active")
async def get_active_sessions(
    current_user: User = Depends(get_current_user),
):
    """Get user's active game sessions."""
    user_sessions = [
        {
            "session_id": session_id,
            "game_mode": data["session"].game_mode,
            "status": data["session"].status.value,
            "started_at": data["session"].started_at.isoformat(),
        }
        for session_id, data in active_sessions.items()
        if data["session"].user_id == str(current_user.id)
    ]
    
    return {
        "success": True,
        "sessions": user_sessions,
    }
