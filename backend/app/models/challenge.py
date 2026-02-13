"""
CodeQuest AI - Challenge Model
===============================
Challenge and game-related MongoDB documents using Beanie ODM.
Test cases and hints are embedded within challenges.
"""

from datetime import datetime, date
from typing import Optional, List
from enum import Enum as PyEnum

from beanie import Document, Indexed, PydanticObjectId
from pydantic import Field, BaseModel as PydanticBaseModel, field_validator

from app.models.base import BaseDocument


class GameMode(str, PyEnum):
    """Available game modes."""
    CODE_MAZE = "code_maze"
    BUG_HUNTER = "bug_hunter"
    ALGO_RUSH = "algo_rush"
    SYNTAX_CLASH = "syntax_clash"
    BUILD_RUN = "build_run"
    AI_DUEL = "ai_duel"
    # New game modes
    CODE_BREAKER = "code_breaker"
    DATA_QUEST = "data_quest"
    PATTERN_MASTER = "pattern_master"
    CODE_GOLF = "code_golf"
    REFACTOR_PRO = "refactor_pro"
    ARCADE_MODE = "arcade_mode"
    TEAM_BATTLE = "team_battle"
    CODE_REVIEW = "code_review"
    CODE_PREDICTION = "code_prediction"


class Difficulty(str, PyEnum):
    """Challenge difficulty levels."""
    EASY = "easy"
    MEDIUM = "medium"
    HARD = "hard"
    EXPERT = "expert"


class ChallengeCategory(str, PyEnum):
    """Challenge categories/topics."""
    LOOPS = "loops"
    CONDITIONALS = "conditionals"
    FUNCTIONS = "functions"
    ARRAYS = "arrays"
    STRINGS = "strings"
    RECURSION = "recursion"
    SORTING = "sorting"
    SEARCHING = "searching"
    TREES = "trees"
    GRAPHS = "graphs"
    DYNAMIC_PROGRAMMING = "dynamic_programming"
    OOP = "oop"
    DATA_STRUCTURES = "data_structures"
    ALGORITHMS = "algorithms"
    DEBUGGING = "debugging"
    SYNTAX = "syntax"


class TestCase(PydanticBaseModel):
    """Embedded test case document."""
    input: str
    expected_output: str
    description: Optional[str] = None
    is_hidden: bool = Field(default=False)
    weight: float = Field(default=1.0, ge=0.0)


class Example(PydanticBaseModel):
    """Embedded example document for problem description."""
    input: str
    output: str
    explanation: Optional[str] = None


class ChallengeStats(PydanticBaseModel):
    """Embedded statistics for challenge."""
    total_attempts: int = Field(default=0, ge=0)
    total_solves: int = Field(default=0, ge=0)
    success_rate: float = Field(default=0.0, ge=0.0, le=100.0)
    average_time: float = Field(default=0.0, ge=0.0)
    average_score: float = Field(default=0.0, ge=0.0, le=100.0)


class Challenge(BaseDocument):
    """
    Coding challenge/problem document.
    
    MongoDB Design:
    - Test cases embedded (integral to challenge, limited count)
    - Hints embedded (always accessed with challenge)
    - Examples embedded (part of problem description)
    - Stats embedded (updated atomically with challenge)
    - Submissions referenced (separate collection, can be large)
    
    Indexes:
    - slug (unique)
    - game_mode
    - difficulty
    - category
    - (game_mode, difficulty, is_active) compound
    - text index on title, description, tags
    """
    
    # Basic info
    title: str = Field(..., max_length=200)
    slug: Indexed(str, unique=True)  # type: ignore
    description: str
    
    # Classification
    game_mode: GameMode
    difficulty: Difficulty = Field(default=Difficulty.EASY)
    category: ChallengeCategory
    tags: List[str] = Field(default_factory=list)
    
    # Points & Limits
    points: int = Field(default=100, gt=0)
    time_limit: int = Field(default=300, gt=0)  # seconds
    memory_limit: int = Field(default=128, gt=0)  # MB
    
    # Code templates
    starter_code: Optional[str] = Field(default=None)
    solution: Optional[str] = Field(default=None)
    
    # For Bug Hunter mode - buggy code to fix
    buggy_code: Optional[str] = Field(default=None)
    bug_description: Optional[str] = Field(default=None)
    
    # Embedded test cases
    test_cases: List[TestCase] = Field(default_factory=list)
    hidden_test_cases: List[TestCase] = Field(default_factory=list)
    
    # Embedded hints (progressive - revealed one at a time)
    hints: List[str] = Field(default_factory=list)
    
    # Additional info
    constraints: Optional[str] = Field(default=None)
    examples: List[Example] = Field(default_factory=list)
    
    # Supported languages
    supported_languages: List[str] = Field(
        default=["python", "javascript", "java", "cpp"]
    )
    
    # Embedded stats (denormalized for quick reads)
    stats: ChallengeStats = Field(default_factory=ChallengeStats)
    
    # Status
    is_active: bool = Field(default=True)
    is_premium: bool = Field(default=False)
    
    # Author reference (user ID as string)
    author_id: Optional[str] = Field(default=None)
    
    class Settings:
        name = "challenges"
        use_revision = True
        validate_on_save = True
        indexes = [
            "slug",
            "game_mode",
            "difficulty",
            "category",
            "is_active",
            [
                ("game_mode", 1),
                ("difficulty", 1),
                ("is_active", 1),
            ],
        ]
    
    @property
    def hint_count(self) -> int:
        """Get number of available hints."""
        return len(self.hints)
    
    @property
    def test_case_count(self) -> int:
        """Get total number of test cases."""
        return len(self.test_cases) + len(self.hidden_test_cases)
    
    @property
    def visible_test_case_count(self) -> int:
        """Get number of visible test cases."""
        return len(self.test_cases)
    
    def get_all_test_cases(self) -> List[TestCase]:
        """Get all test cases (visible + hidden)."""
        return self.test_cases + self.hidden_test_cases
    
    def update_stats(
        self,
        solved: bool,
        time_taken: float,
        score: float
    ) -> None:
        """
        Update challenge statistics after a submission.
        Uses running average calculation for efficiency.
        """
        self.stats.total_attempts += 1
        
        if solved:
            self.stats.total_solves += 1
        
        # Update success rate
        self.stats.success_rate = (
            self.stats.total_solves / self.stats.total_attempts * 100
        )
        
        # Update running averages
        n = self.stats.total_attempts
        self.stats.average_time = (
            (self.stats.average_time * (n - 1) + time_taken) / n
        )
        self.stats.average_score = (
            (self.stats.average_score * (n - 1) + score) / n
        )


class DailyChallenge(BaseDocument):
    """
    Daily challenge assignment document.
    
    Tracks which challenge is the daily challenge for each day.
    Includes denormalized challenge info for quick display.
    """
    
    # Challenge reference (ID as string)
    challenge_id: str
    
    # Denormalized challenge info for quick display
    challenge_title: str = Field(default="")
    challenge_difficulty: Difficulty = Field(default=Difficulty.EASY)
    challenge_category: ChallengeCategory = Field(default=ChallengeCategory.ALGORITHMS)
    
    # Date (unique per day)
    date: Indexed(datetime, unique=True)  # type: ignore
    
    # Bonus multiplier for daily challenge
    bonus_multiplier: float = Field(default=1.5, ge=1.0)
    
    # Stats for this daily challenge
    participants: int = Field(default=0, ge=0)
    completions: int = Field(default=0, ge=0)
    
    class Settings:
        name = "daily_challenges"
        use_revision = True
        indexes = [
            "date",
            "challenge_id",
        ]

