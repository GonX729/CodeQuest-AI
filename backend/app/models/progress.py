"""
CodeQuest AI - Progress Model
==============================
User progress, achievements, and badges MongoDB documents using Beanie ODM.
"""

from datetime import datetime
from typing import Optional, List
from enum import Enum as PyEnum

from beanie import Document, Indexed, PydanticObjectId
from pydantic import Field, BaseModel as PydanticBaseModel

from app.models.base import BaseDocument


class BadgeRarity(str, PyEnum):
    """Badge rarity levels."""
    COMMON = "common"
    UNCOMMON = "uncommon"
    RARE = "rare"
    EPIC = "epic"
    LEGENDARY = "legendary"


class BadgeCriteria(PydanticBaseModel):
    """Embedded criteria for auto-awarding badges."""
    criteria_type: str  # e.g., "challenges_completed", "streak_days", "xp_earned"
    target_value: int
    game_mode: Optional[str] = None
    category: Optional[str] = None
    difficulty: Optional[str] = None
    comparison: str = Field(default="gte")  # gte, lte, eq


class Badge(BaseDocument):
    """
    Achievement badge definition document.
    
    Standalone collection - badges are shared catalog items.
    Users reference badges by ID.
    
    Indexes:
    - name (unique)
    - slug (unique)
    - rarity
    - is_active
    """
    
    # Basic info
    name: Indexed(str, unique=True)  # type: ignore
    slug: Indexed(str, unique=True)  # type: ignore
    description: str
    
    # Visual
    icon_url: str
    color: str = Field(default="#FFD700", max_length=20)
    
    # Classification
    rarity: BadgeRarity = Field(default=BadgeRarity.COMMON)
    category: str = Field(default="general", max_length=50)
    
    # Rewards
    xp_reward: int = Field(default=50, ge=0)
    
    # Auto-award criteria (embedded)
    criteria: Optional[BadgeCriteria] = None
    
    # Status
    is_active: bool = Field(default=True)
    is_secret: bool = Field(default=False)  # Hidden until earned
    
    # Stats
    times_awarded: int = Field(default=0, ge=0)
    
    class Settings:
        name = "badges"
        use_revision = True
        indexes = [
            "name",
            "slug",
            "rarity",
            "is_active",
            "category",
        ]
    
    def increment_awarded(self) -> None:
        """Increment times_awarded counter."""
        self.times_awarded += 1


class ProgressStats(PydanticBaseModel):
    """Embedded progress statistics."""
    challenges_attempted: int = Field(default=0, ge=0)
    challenges_completed: int = Field(default=0, ge=0)
    total_xp: int = Field(default=0, ge=0)
    total_time: int = Field(default=0, ge=0)  # seconds
    best_score: float = Field(default=0.0, ge=0.0, le=100.0)
    average_score: float = Field(default=0.0, ge=0.0, le=100.0)
    accuracy: float = Field(default=0.0, ge=0.0, le=100.0)


class StreakInfo(PydanticBaseModel):
    """Embedded streak information."""
    current_streak: int = Field(default=0, ge=0)
    best_streak: int = Field(default=0, ge=0)
    last_activity: Optional[datetime] = None


class UserProgress(BaseDocument):
    """
    User's progress in different areas document.
    
    Tracks progress per category/game mode.
    Separate collection because users can have many progress entries.
    
    MongoDB Design:
    - Stats embedded (always accessed together)
    - Streak info embedded (updated frequently)
    - User referenced by ID
    
    Indexes:
    - user_id
    - (user_id, progress_type, progress_key) compound unique
    - progress_type
    """
    
    # User reference
    user_id: Indexed(str)  # type: ignore
    
    # What this progress tracks
    progress_type: str = Field(max_length=50)
    # Types: "game_mode", "category", "learning_path", "daily_streak"
    
    progress_key: str = Field(max_length=100)
    # Key: game mode name, category name, path id, etc.
    
    # Embedded progress stats
    stats: ProgressStats = Field(default_factory=ProgressStats)
    
    # Embedded streak info
    streak: StreakInfo = Field(default_factory=StreakInfo)
    
    # Learning metrics
    mastery_level: float = Field(default=0.0, ge=0.0, le=1.0)
    
    class Settings:
        name = "user_progress"
        use_revision = True
        indexes = [
            "user_id",
            "progress_type",
            [
                ("user_id", 1),
                ("progress_type", 1),
                ("progress_key", 1),
            ],
        ]
    
    def update_stats(
        self,
        completed: bool,
        score: float,
        time_taken: int,
        xp_earned: int
    ) -> None:
        """Update progress stats after completing a challenge."""
        self.stats.challenges_attempted += 1
        
        if completed:
            self.stats.challenges_completed += 1
        
        self.stats.total_xp += xp_earned
        self.stats.total_time += time_taken
        
        # Update best score
        if score > self.stats.best_score:
            self.stats.best_score = score
        
        # Update running average score
        n = self.stats.challenges_attempted
        self.stats.average_score = (
            (self.stats.average_score * (n - 1) + score) / n
        )
        
        # Update accuracy
        if self.stats.challenges_attempted > 0:
            self.stats.accuracy = (
                self.stats.challenges_completed / 
                self.stats.challenges_attempted * 100
            )


class LearningModule(PydanticBaseModel):
    """Embedded learning module within a path."""
    module_id: str
    title: str
    description: Optional[str] = None
    challenge_ids: List[str] = Field(default_factory=list)
    order: int = Field(default=0)
    estimated_minutes: int = Field(default=30)


class LearningPath(BaseDocument):
    """
    Predefined learning path/curriculum document.
    
    A structured sequence of challenges for learning specific topics.
    Modules are embedded as they're part of the path definition.
    
    Indexes:
    - slug (unique)
    - difficulty
    - is_active
    - is_featured
    """
    
    # Basic info
    name: str = Field(max_length=200)
    slug: Indexed(str, unique=True)  # type: ignore
    description: str
    
    # Visual
    icon_url: Optional[str] = Field(default=None, max_length=500)
    color: str = Field(default="#3B82F6", max_length=20)
    
    # Classification
    difficulty: str = Field(default="beginner", max_length=20)
    target_audience: str = Field(default="all", max_length=100)
    estimated_hours: int = Field(default=10, ge=1)
    
    # Embedded modules
    modules: List[LearningModule] = Field(default_factory=list)
    
    # Computed stats
    total_challenges: int = Field(default=0, ge=0)
    total_xp: int = Field(default=0, ge=0)
    
    # Prerequisites (list of path IDs)
    prerequisites: List[str] = Field(default_factory=list)
    
    # Tags for discoverability
    tags: List[str] = Field(default_factory=list)
    
    # Status
    is_active: bool = Field(default=True)
    is_featured: bool = Field(default=False)
    
    # Stats
    enrollments: int = Field(default=0, ge=0)
    completions: int = Field(default=0, ge=0)
    average_rating: float = Field(default=0.0, ge=0.0, le=5.0)
    
    class Settings:
        name = "learning_paths"
        use_revision = True
        indexes = [
            "slug",
            "difficulty",
            "is_active",
            "is_featured",
        ]
    
    def calculate_totals(self) -> None:
        """Recalculate total challenges and estimated XP."""
        total = 0
        for module in self.modules:
            total += len(module.challenge_ids)
        self.total_challenges = total
    
    def get_challenge_ids(self) -> List[str]:
        """Get all challenge IDs in order."""
        ids = []
        for module in sorted(self.modules, key=lambda m: m.order):
            ids.extend(module.challenge_ids)
        return ids


class UserLearningPathProgress(PydanticBaseModel):
    """Embedded module progress."""
    module_id: str
    completed_challenges: List[str] = Field(default_factory=list)
    is_completed: bool = Field(default=False)
    completed_at: Optional[datetime] = None


class UserLearningPath(BaseDocument):
    """
    User's enrollment in a learning path document.
    
    Indexes:
    - user_id
    - path_id
    - (user_id, path_id) compound unique
    - is_completed
    """
    
    # References
    user_id: Indexed(str)  # type: ignore
    path_id: Indexed(str)  # type: ignore
    
    # Denormalized path info
    path_name: str = Field(default="")
    path_difficulty: str = Field(default="beginner")
    
    # Progress tracking
    current_module_index: int = Field(default=0, ge=0)
    current_challenge_index: int = Field(default=0, ge=0)
    
    # Embedded module progress
    module_progress: List[UserLearningPathProgress] = Field(default_factory=list)
    
    # Overall progress
    completed_challenges: List[str] = Field(default_factory=list)
    progress_percentage: float = Field(default=0.0, ge=0.0, le=100.0)
    
    # XP and time
    xp_earned: int = Field(default=0, ge=0)
    time_spent: int = Field(default=0, ge=0)  # seconds
    
    # Status
    is_completed: bool = Field(default=False)
    started_at: datetime = Field(default_factory=datetime.utcnow)
    completed_at: Optional[datetime] = None
    
    # Rating
    user_rating: Optional[int] = Field(default=None, ge=1, le=5)
    
    class Settings:
        name = "user_learning_paths"
        use_revision = True
        indexes = [
            "user_id",
            "path_id",
            "is_completed",
            [
                ("user_id", 1),
                ("path_id", 1),
            ],
        ]
    
    def mark_challenge_complete(
        self,
        challenge_id: str,
        xp: int,
        time_taken: int,
        total_challenges: int
    ) -> bool:
        """
        Mark a challenge as complete.
        Returns True if this completes the path.
        """
        if challenge_id not in self.completed_challenges:
            self.completed_challenges.append(challenge_id)
            self.xp_earned += xp
            self.time_spent += time_taken
            
            # Update progress percentage
            self.progress_percentage = (
                len(self.completed_challenges) / total_challenges * 100
            )
            
            # Check if path is complete
            if len(self.completed_challenges) >= total_challenges:
                self.is_completed = True
                self.completed_at = datetime.utcnow()
                return True
        
        return False

