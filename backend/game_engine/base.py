"""
CodeQuest AI - Game Engine Base
================================
Base classes and interfaces for game modes.
"""

from abc import ABC, abstractmethod
from typing import Dict, Any, List, Optional
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum


class GameStatus(str, Enum):
    """Game session status."""
    NOT_STARTED = "not_started"
    WAITING = "waiting"
    IN_PROGRESS = "in_progress"
    PAUSED = "paused"
    COMPLETED = "completed"
    FAILED = "failed"
    TIMED_OUT = "timed_out"


@dataclass
class GameSession:
    """
    Represents an active game session.
    
    Tracks all state for a single game attempt.
    """
    id: str
    user_id: str
    game_mode: str
    challenge_id: str
    status: GameStatus = GameStatus.NOT_STARTED
    
    # Timing
    started_at: Optional[datetime] = None
    ended_at: Optional[datetime] = None
    time_limit: int = 300  # seconds
    time_elapsed: int = 0
    
    # Progress
    current_step: int = 0
    total_steps: int = 1
    
    # Scoring
    score: float = 0.0
    max_score: float = 100.0
    xp_earned: int = 0
    bonus_xp: int = 0
    
    # Attempts
    attempts: int = 0
    max_attempts: Optional[int] = None
    hints_used: int = 0
    
    # Game-specific data
    game_data: Dict[str, Any] = field(default_factory=dict)
    history: List[Dict[str, Any]] = field(default_factory=list)
    
    @property
    def is_active(self) -> bool:
        """Check if game is currently active."""
        return self.status == GameStatus.IN_PROGRESS
    
    @property
    def is_finished(self) -> bool:
        """Check if game has ended."""
        return self.status in [
            GameStatus.COMPLETED,
            GameStatus.FAILED,
            GameStatus.TIMED_OUT
        ]
    
    @property
    def time_remaining(self) -> int:
        """Get remaining time in seconds."""
        return max(0, self.time_limit - self.time_elapsed)
    
    @property
    def progress_percentage(self) -> float:
        """Get completion percentage."""
        if self.total_steps == 0:
            return 0.0
        return (self.current_step / self.total_steps) * 100


@dataclass
class GameResult:
    """Result of a completed game session."""
    session_id: str
    user_id: str
    game_mode: str
    challenge_id: str
    
    # Outcome
    success: bool
    status: GameStatus
    
    # Scoring
    score: float
    max_score: float
    score_percentage: float
    
    # XP & Rewards
    xp_earned: int
    bonus_xp: int
    total_xp: int
    
    # Stats
    time_taken: int
    attempts: int
    hints_used: int
    
    # Detailed breakdown
    breakdown: Dict[str, Any] = field(default_factory=dict)
    achievements: List[str] = field(default_factory=list)


class GameMode(ABC):
    """
    Abstract base class for game modes.
    
    All game modes must implement these methods.
    """
    
    name: str
    description: str
    icon: str
    
    @abstractmethod
    async def initialize_session(
        self,
        user_id: str,
        challenge_id: str,
        **options
    ) -> GameSession:
        """
        Initialize a new game session.
        
        Args:
            user_id: Player's user ID
            challenge_id: Challenge to play
            **options: Game-specific options
            
        Returns:
            Initialized GameSession
        """
        pass
    
    @abstractmethod
    async def process_action(
        self,
        session: GameSession,
        action: str,
        data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Process a player action.
        
        Args:
            session: Current game session
            action: Action type
            data: Action data
            
        Returns:
            Result of the action
        """
        pass
    
    @abstractmethod
    async def submit_solution(
        self,
        session: GameSession,
        solution: str
    ) -> GameResult:
        """
        Submit a solution for evaluation.
        
        Args:
            session: Current game session
            solution: Player's solution
            
        Returns:
            GameResult with outcome
        """
        pass
    
    @abstractmethod
    async def get_hint(
        self,
        session: GameSession,
        hint_index: int
    ) -> Optional[str]:
        """
        Get a hint for the current challenge.
        
        Args:
            session: Current game session
            hint_index: Which hint to retrieve
            
        Returns:
            Hint string or None
        """
        pass
    
    def calculate_score(
        self,
        session: GameSession,
        tests_passed: int,
        total_tests: int
    ) -> float:
        """Calculate score based on test results."""
        base_score = (tests_passed / total_tests * 100) if total_tests > 0 else 0
        
        # Time bonus (up to 20%)
        time_ratio = session.time_elapsed / session.time_limit
        time_bonus = max(0, (1 - time_ratio) * 20)
        
        # Hint penalty (5% per hint)
        hint_penalty = session.hints_used * 5
        
        # Attempt penalty (2% per extra attempt after first)
        attempt_penalty = max(0, (session.attempts - 1) * 2)
        
        final_score = base_score + time_bonus - hint_penalty - attempt_penalty
        return max(0, min(100, final_score))
    
    def calculate_xp(
        self,
        session: GameSession,
        base_xp: int,
        score: float
    ) -> Dict[str, int]:
        """Calculate XP earned."""
        # Base XP scaled by score
        earned_xp = int(base_xp * (score / 100))
        
        # Bonus XP for perfect score
        bonus_xp = 0
        if score >= 95:
            bonus_xp += int(base_xp * 0.25)
        
        # Speed bonus
        time_ratio = session.time_elapsed / session.time_limit
        if time_ratio < 0.5:
            bonus_xp += int(base_xp * 0.15)
        
        # First attempt bonus
        if session.attempts == 1:
            bonus_xp += int(base_xp * 0.1)
        
        return {
            "base_xp": earned_xp,
            "bonus_xp": bonus_xp,
            "total_xp": earned_xp + bonus_xp,
        }


class GameEventType(str, Enum):
    """Types of game events."""
    SESSION_START = "session_start"
    SESSION_END = "session_end"
    SOLUTION_SUBMIT = "solution_submit"
    HINT_REQUEST = "hint_request"
    TIME_UPDATE = "time_update"
    PROGRESS_UPDATE = "progress_update"
    ACHIEVEMENT = "achievement"


@dataclass
class GameEvent:
    """Game event for real-time updates."""
    type: GameEventType
    session_id: str
    user_id: str
    data: Dict[str, Any]
    timestamp: datetime = field(default_factory=datetime.utcnow)
