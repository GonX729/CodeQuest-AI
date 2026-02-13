"""
CodeQuest AI - Match Model
===========================
PvP match and leaderboard MongoDB documents using Beanie ODM.
"""

from datetime import datetime
from typing import Optional, List
from enum import Enum as PyEnum

from beanie import Document, Indexed, PydanticObjectId
from pydantic import Field, BaseModel as PydanticBaseModel

from app.models.base import BaseDocument


class MatchStatus(str, PyEnum):
    """Match status enumeration."""
    WAITING = "waiting"       # Waiting for opponent
    MATCHED = "matched"       # Opponent found
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    CANCELLED = "cancelled"
    DRAW = "draw"


class MatchType(str, PyEnum):
    """Type of PvP match."""
    RANKED = "ranked"
    CASUAL = "casual"
    TOURNAMENT = "tournament"
    PRACTICE = "practice"


class PlayerStats(PydanticBaseModel):
    """Embedded player stats for a match."""
    user_id: str
    username: str
    rating_before: Optional[int] = None
    rating_after: Optional[int] = None
    score: float = Field(default=0.0, ge=0.0, le=100.0)
    time_ms: int = Field(default=0, ge=0)
    tests_passed: int = Field(default=0, ge=0)
    tests_total: int = Field(default=0, ge=0)
    submission_id: Optional[str] = None
    submitted_at: Optional[datetime] = None
    is_winner: bool = Field(default=False)


class Match(BaseDocument):
    """
    PvP coding match document.
    
    MongoDB Design:
    - Player stats embedded (part of match context)
    - Challenge info denormalized for quick display
    - Room ID for WebSocket routing
    
    Indexes:
    - room_id (unique)
    - status
    - (match_type, status) compound
    - player1_id
    - player2_id
    - created_at
    """
    
    # Embedded player stats
    player1: PlayerStats
    player2: Optional[PlayerStats] = None
    
    # Challenge reference with denormalized info
    challenge_id: Indexed(str)  # type: ignore
    challenge_title: str = Field(default="")
    challenge_difficulty: str = Field(default="medium")
    
    # Match info
    match_type: MatchType = Field(default=MatchType.CASUAL)
    status: MatchStatus = Field(default=MatchStatus.WAITING)
    
    # Timing
    scheduled_at: Optional[datetime] = None
    started_at: Optional[datetime] = None
    ended_at: Optional[datetime] = None
    time_limit: int = Field(default=600, gt=0)  # 10 min in seconds
    
    # Results
    winner_id: Optional[str] = None
    is_draw: bool = Field(default=False)
    
    # XP rewards
    winner_xp: int = Field(default=50, ge=0)
    loser_xp: int = Field(default=10, ge=0)
    draw_xp: int = Field(default=25, ge=0)
    
    # Match room (for WebSocket)
    room_id: Indexed(str, unique=True)  # type: ignore
    
    # Tournament reference (if part of tournament)
    tournament_id: Optional[str] = None
    tournament_round: Optional[int] = None
    
    class Settings:
        name = "matches"
        use_revision = True
        indexes = [
            "room_id",
            "status",
            "challenge_id",
            "created_at",
            [
                ("match_type", 1),
                ("status", 1),
            ],
            [
                ("player1.user_id", 1),
            ],
            [
                ("player2.user_id", 1),
            ],
        ]
    
    @property
    def is_complete(self) -> bool:
        """Check if match is finished."""
        return self.status in [MatchStatus.COMPLETED, MatchStatus.DRAW, MatchStatus.CANCELLED]
    
    @property
    def duration(self) -> Optional[int]:
        """Get match duration in seconds."""
        if self.started_at and self.ended_at:
            return int((self.ended_at - self.started_at).total_seconds())
        return None
    
    def start_match(self) -> None:
        """Mark match as started."""
        self.status = MatchStatus.IN_PROGRESS
        self.started_at = datetime.utcnow()
    
    def complete_match(
        self,
        winner_id: Optional[str] = None,
        is_draw: bool = False
    ) -> None:
        """Complete the match with results."""
        self.ended_at = datetime.utcnow()
        self.is_draw = is_draw
        
        if is_draw:
            self.status = MatchStatus.DRAW
        else:
            self.status = MatchStatus.COMPLETED
            self.winner_id = winner_id
            
            # Update player winner flags
            if self.player1 and self.player1.user_id == winner_id:
                self.player1.is_winner = True
            elif self.player2 and self.player2.user_id == winner_id:
                self.player2.is_winner = True
    
    def calculate_rating_change(self, k_factor: int = 32) -> tuple[int, int]:
        """
        Calculate ELO rating changes for both players.
        Returns (player1_change, player2_change).
        """
        if not self.player1 or not self.player2:
            return (0, 0)
        
        r1 = self.player1.rating_before or 1000
        r2 = self.player2.rating_before or 1000
        
        # Expected scores
        e1 = 1 / (1 + 10 ** ((r2 - r1) / 400))
        e2 = 1 - e1
        
        # Actual scores
        if self.is_draw:
            s1, s2 = 0.5, 0.5
        elif self.winner_id == self.player1.user_id:
            s1, s2 = 1, 0
        else:
            s1, s2 = 0, 1
        
        # Rating changes
        change1 = round(k_factor * (s1 - e1))
        change2 = round(k_factor * (s2 - e2))
        
        return (change1, change2)


class LeaderboardEntry(PydanticBaseModel):
    """Embedded leaderboard entry."""
    user_id: str
    username: str
    avatar_url: Optional[str] = None
    rank: int = Field(ge=1)
    score: float = Field(default=0.0)
    xp: int = Field(default=0, ge=0)
    rating: int = Field(default=1000)
    wins: int = Field(default=0, ge=0)
    losses: int = Field(default=0, ge=0)
    challenges_completed: int = Field(default=0, ge=0)


class Leaderboard(BaseDocument):
    """
    Leaderboard document with embedded entries.
    
    MongoDB Design:
    - Entries embedded for fast retrieval (top N users)
    - Separate documents for different board types/periods
    - Entries sorted by rank
    
    Indexes:
    - (board_type, period) compound unique
    - board_type
    """
    
    # Leaderboard type
    board_type: str = Field(max_length=50)
    # Types: "global", "weekly", "daily", "game_mode", "category"
    
    board_key: str = Field(default="default", max_length=100)
    # Key for subcategories (e.g., game mode name)
    
    # Period (for weekly/daily boards)
    period: str = Field(default="all_time")  # e.g., "2024-W01", "2024-01-15", "all_time"
    period_start: Optional[datetime] = None
    period_end: Optional[datetime] = None
    
    # Embedded entries (top N, typically 100)
    entries: List[LeaderboardEntry] = Field(default_factory=list)
    
    # Last updated
    last_calculated: datetime = Field(default_factory=datetime.utcnow)
    
    class Settings:
        name = "leaderboards"
        use_revision = True
        indexes = [
            "board_type",
            [
                ("board_type", 1),
                ("period", 1),
            ],
        ]
    
    def get_user_rank(self, user_id: str) -> Optional[int]:
        """Get a user's rank on this leaderboard."""
        for entry in self.entries:
            if entry.user_id == user_id:
                return entry.rank
        return None
    
    def update_entry(self, entry: LeaderboardEntry) -> None:
        """Update or add an entry, maintaining sort order."""
        # Remove existing entry if present
        self.entries = [e for e in self.entries if e.user_id != entry.user_id]
        
        # Add new entry
        self.entries.append(entry)
        
        # Sort by score descending
        self.entries.sort(key=lambda e: e.score, reverse=True)
        
        # Update ranks
        for i, e in enumerate(self.entries):
            e.rank = i + 1
        
        # Keep top 100
        self.entries = self.entries[:100]
        
        self.last_calculated = datetime.utcnow()


class Prize(PydanticBaseModel):
    """Embedded tournament prize."""
    place: int = Field(ge=1)
    xp_reward: int = Field(default=0, ge=0)
    badge_id: Optional[str] = None
    badge_name: Optional[str] = None
    title: Optional[str] = None  # e.g., "Tournament Champion"


class TournamentRound(PydanticBaseModel):
    """Embedded tournament round."""
    round_number: int
    name: str  # e.g., "Quarter Finals"
    match_ids: List[str] = Field(default_factory=list)
    is_complete: bool = Field(default=False)
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None


class Tournament(BaseDocument):
    """
    Tournament document for organized competitions.
    
    MongoDB Design:
    - Prizes embedded (part of tournament definition)
    - Rounds embedded (limited count, always accessed together)
    - Participants in separate collection (can be many)
    
    Indexes:
    - slug (unique)
    - status
    - tournament_start
    """
    
    # Basic info
    name: str = Field(max_length=200)
    slug: Indexed(str, unique=True)  # type: ignore
    description: str
    
    # Visual
    banner_url: Optional[str] = Field(default=None, max_length=500)
    
    # Schedule
    registration_start: datetime
    registration_end: datetime
    tournament_start: datetime
    tournament_end: Optional[datetime] = None
    
    # Structure
    format: str = Field(default="single_elimination", max_length=50)
    # Formats: single_elimination, double_elimination, round_robin, swiss
    
    max_participants: int = Field(default=64, ge=2)
    current_participants: int = Field(default=0, ge=0)
    
    # Entry requirements
    min_rating: int = Field(default=0, ge=0)
    min_level: int = Field(default=1, ge=1)
    entry_fee: int = Field(default=0, ge=0)  # in virtual currency
    
    # Embedded prizes
    prizes: List[Prize] = Field(default_factory=list)
    
    # Challenge pool (IDs)
    challenge_pool: List[str] = Field(default_factory=list)
    
    # Status
    status: str = Field(default="upcoming", max_length=20)
    # Statuses: upcoming, registration, in_progress, completed, cancelled
    
    # Embedded rounds
    rounds: List[TournamentRound] = Field(default_factory=list)
    current_round: int = Field(default=0, ge=0)
    
    # Stats
    total_matches: int = Field(default=0, ge=0)
    completed_matches: int = Field(default=0, ge=0)
    
    # Winner (when complete)
    winner_id: Optional[str] = None
    winner_username: Optional[str] = None
    
    class Settings:
        name = "tournaments"
        use_revision = True
        indexes = [
            "slug",
            "status",
            "tournament_start",
        ]
    
    def can_register(self) -> bool:
        """Check if registration is open."""
        now = datetime.utcnow()
        return (
            self.status == "registration" and
            self.registration_start <= now <= self.registration_end and
            self.current_participants < self.max_participants
        )


class TournamentParticipant(BaseDocument):
    """
    Tournament participation document.
    
    Separate collection because tournaments can have many participants.
    
    Indexes:
    - tournament_id
    - user_id
    - (tournament_id, user_id) compound unique
    """
    
    tournament_id: Indexed(str)  # type: ignore
    user_id: Indexed(str)  # type: ignore
    
    # Denormalized user info
    username: str = Field(default="")
    rating_at_registration: int = Field(default=1000)
    
    # Registration
    registered_at: datetime = Field(default_factory=datetime.utcnow)
    seed: Optional[int] = None
    
    # Results
    final_placement: Optional[int] = None
    matches_played: int = Field(default=0, ge=0)
    matches_won: int = Field(default=0, ge=0)
    
    # Elimination
    is_eliminated: bool = Field(default=False)
    eliminated_at: Optional[datetime] = None
    eliminated_by_user_id: Optional[str] = None
    eliminated_in_round: Optional[int] = None
    
    class Settings:
        name = "tournament_participants"
        use_revision = True
        indexes = [
            "tournament_id",
            "user_id",
            [
                ("tournament_id", 1),
                ("user_id", 1),
            ],
        ]

