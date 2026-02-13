"""
CodeQuest AI - Match Schemas
=============================
Pydantic schemas for PvP matches and tournaments.
"""

from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, Field


# ========================
# Match Schemas
# ========================

class MatchCreate(BaseModel):
    """Schema for creating/joining a match."""
    match_type: str = "casual"  # casual, ranked
    preferred_difficulty: Optional[str] = None


class MatchResponse(BaseModel):
    """Match response schema."""
    id: str
    room_id: str
    player1_id: str
    player2_id: Optional[str]
    challenge_id: str
    match_type: str
    status: str
    time_limit: int
    scheduled_at: Optional[datetime]
    started_at: Optional[datetime]
    ended_at: Optional[datetime]
    winner_id: Optional[str]
    player1_score: float
    player2_score: float
    player1_time: int
    player2_time: int
    created_at: datetime
    
    class Config:
        from_attributes = True


class MatchResult(BaseModel):
    """Match result schema."""
    match_id: str
    winner_id: Optional[str]
    is_draw: bool
    player1: "MatchPlayerResult"
    player2: Optional["MatchPlayerResult"]
    rating_changes: Optional["RatingChanges"]
    xp_rewards: "XPRewards"


class MatchPlayerResult(BaseModel):
    """Individual player's match result."""
    user_id: str
    username: str
    score: float
    tests_passed: int
    time_ms: int
    submission_id: Optional[str]


class RatingChanges(BaseModel):
    """Rating changes for ranked matches."""
    player1_before: int
    player1_after: int
    player1_change: int
    player2_before: Optional[int]
    player2_after: Optional[int]
    player2_change: Optional[int]


class XPRewards(BaseModel):
    """XP rewards from match."""
    winner_xp: int
    loser_xp: int
    bonus_xp: int = 0


class MatchListItem(BaseModel):
    """Match list item."""
    id: str
    opponent_username: str
    opponent_rating: int
    match_type: str
    status: str
    is_winner: bool
    rating_change: int
    xp_earned: int
    created_at: datetime
    
    class Config:
        from_attributes = True


class MatchHistoryResponse(BaseModel):
    """Match history response."""
    matches: List[MatchListItem]
    total: int
    wins: int
    losses: int
    draws: int
    page: int
    per_page: int


# ========================
# Matchmaking Schemas
# ========================

class MatchmakingRequest(BaseModel):
    """Request to enter matchmaking queue."""
    match_type: str = "casual"
    rating_range: Optional[int] = 200  # +/- from player's rating


class MatchmakingStatus(BaseModel):
    """Matchmaking status response."""
    status: str  # "queued", "matched", "cancelled"
    queue_position: Optional[int]
    estimated_wait: Optional[int]  # seconds
    match_id: Optional[str]


# ========================
# Leaderboard Schemas
# ========================

class LeaderboardEntry(BaseModel):
    """Single leaderboard entry."""
    rank: int
    user_id: str
    username: str
    display_name: Optional[str]
    avatar_url: Optional[str]
    score: float
    xp: int
    rating: int
    wins: int
    challenges_completed: int
    
    class Config:
        from_attributes = True


class LeaderboardResponse(BaseModel):
    """Leaderboard response."""
    board_type: str
    board_key: str
    entries: List[LeaderboardEntry]
    total_entries: int
    current_user_rank: Optional[int]
    period_start: Optional[datetime]
    period_end: Optional[datetime]


class LeaderboardFilter(BaseModel):
    """Leaderboard filter options."""
    board_type: str = "global"  # global, weekly, daily, game_mode, category
    board_key: str = "default"
    page: int = 1
    per_page: int = 50


# ========================
# Tournament Schemas
# ========================

class TournamentCreate(BaseModel):
    """Schema for creating a tournament."""
    name: str = Field(..., min_length=1, max_length=200)
    description: str
    banner_url: Optional[str] = None
    registration_start: datetime
    registration_end: datetime
    tournament_start: datetime
    format: str = "single_elimination"
    max_participants: int = Field(default=64, ge=4, le=256)
    min_rating: int = 0
    min_level: int = 1
    entry_fee: int = 0
    prizes: List[dict] = []
    challenge_pool: List[str] = []


class TournamentResponse(BaseModel):
    """Tournament response schema."""
    id: str
    name: str
    slug: str
    description: str
    banner_url: Optional[str]
    registration_start: datetime
    registration_end: datetime
    tournament_start: datetime
    tournament_end: Optional[datetime]
    format: str
    max_participants: int
    current_participants: int
    min_rating: int
    min_level: int
    entry_fee: int
    prizes: List[dict]
    status: str
    total_matches: int
    completed_matches: int
    bracket_data: Optional[dict]
    created_at: datetime
    
    class Config:
        from_attributes = True


class TournamentListItem(BaseModel):
    """Tournament list item."""
    id: str
    name: str
    slug: str
    banner_url: Optional[str]
    tournament_start: datetime
    status: str
    current_participants: int
    max_participants: int
    entry_fee: int
    
    class Config:
        from_attributes = True


class TournamentRegistration(BaseModel):
    """Tournament registration request."""
    tournament_id: str


class TournamentBracket(BaseModel):
    """Tournament bracket data."""
    tournament_id: str
    rounds: List["BracketRound"]


class BracketRound(BaseModel):
    """Single bracket round."""
    round_number: int
    matches: List["BracketMatch"]


class BracketMatch(BaseModel):
    """Bracket match info."""
    match_id: str
    player1_id: Optional[str]
    player1_username: Optional[str]
    player2_id: Optional[str]
    player2_username: Optional[str]
    winner_id: Optional[str]
    status: str


# Forward references
MatchResult.model_rebuild()
TournamentBracket.model_rebuild()
