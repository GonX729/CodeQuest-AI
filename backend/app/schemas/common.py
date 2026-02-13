"""
CodeQuest AI - Common Schemas
==============================
Common/shared Pydantic schemas.
"""

from typing import Generic, TypeVar, Optional, List, Any
from pydantic import BaseModel


T = TypeVar("T")


# ========================
# Generic Responses
# ========================

class APIResponse(BaseModel, Generic[T]):
    """Standard API response wrapper."""
    success: bool = True
    message: str = "Success"
    data: Optional[T] = None


class ErrorResponse(BaseModel):
    """Error response schema."""
    success: bool = False
    message: str
    error_code: Optional[str] = None
    details: Optional[dict] = None


class PaginatedResponse(BaseModel, Generic[T]):
    """Generic paginated response."""
    items: List[T]
    total: int
    page: int
    per_page: int
    pages: int
    has_next: bool
    has_prev: bool


# ========================
# Pagination
# ========================

class PaginationParams(BaseModel):
    """Pagination parameters."""
    page: int = 1
    per_page: int = 20
    
    @property
    def skip(self) -> int:
        """Calculate offset for database query."""
        return (self.page - 1) * self.per_page


# ========================
# Health Check
# ========================

class HealthCheck(BaseModel):
    """Health check response."""
    status: str = "healthy"
    version: str
    environment: str
    database: str = "connected"
    redis: str = "connected"


# ========================
# Statistics
# ========================

class GameStats(BaseModel):
    """Overall game statistics."""
    total_users: int
    total_challenges: int
    total_submissions: int
    total_matches: int
    active_users_today: int
    challenges_solved_today: int


class UserGameStats(BaseModel):
    """User's gaming statistics."""
    xp: int
    level: int
    rating: int
    global_rank: Optional[int]
    challenges_completed: int
    matches_played: int
    matches_won: int
    win_rate: float
    streak_days: int
    total_coding_time: int  # seconds
    favorite_language: str
    strongest_category: str
    badges_earned: int


# ========================
# Progress Tracking
# ========================

class ProgressUpdate(BaseModel):
    """Progress update notification."""
    type: str  # "xp", "level", "badge", "achievement", "rank"
    message: str
    data: dict


class XPGain(BaseModel):
    """XP gain details."""
    base_xp: int
    bonus_xp: int
    total_xp: int
    new_total: int
    level_up: bool = False
    new_level: Optional[int] = None


class LevelUp(BaseModel):
    """Level up notification."""
    new_level: int
    xp_for_next_level: int
    rewards: List[str]


# ========================
# Notifications
# ========================

class Notification(BaseModel):
    """User notification."""
    id: str
    type: str  # "achievement", "match", "system", "social"
    title: str
    message: str
    data: Optional[dict] = None
    is_read: bool = False
    created_at: str


# ========================
# WebSocket Messages
# ========================

class WSMessage(BaseModel):
    """WebSocket message format."""
    type: str
    payload: Any
    timestamp: str


class MatchEvent(BaseModel):
    """Match event for real-time updates."""
    event: str  # "player_joined", "match_started", "submission", "match_ended"
    match_id: str
    data: dict


class ChatMessage(BaseModel):
    """In-game chat message."""
    user_id: str
    username: str
    message: str
    timestamp: str
