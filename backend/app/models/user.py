"""
CodeQuest AI - User Model
==========================
User and Profile MongoDB documents using Beanie ODM.
Profile is embedded within User for 1:1 relationship optimization.
"""

from datetime import datetime
from typing import Optional, List
from enum import Enum as PyEnum

from beanie import Document, Indexed, PydanticObjectId, Link
from pydantic import Field, EmailStr, BaseModel as PydanticBaseModel

from app.models.base import BaseDocument


class UserRole(str, PyEnum):
    """User role enumeration."""
    STUDENT = "student"
    TEACHER = "teacher"
    ADMIN = "admin"


class SkillLevel(str, PyEnum):
    """User skill level enumeration."""
    BEGINNER = "beginner"
    INTERMEDIATE = "intermediate"
    ADVANCED = "advanced"
    EXPERT = "expert"


class LearningPreferences(PydanticBaseModel):
    """User learning preferences embedded document."""
    preferred_topics: List[str] = Field(default_factory=list)
    daily_goal_minutes: int = Field(default=30)
    notification_enabled: bool = Field(default=True)
    difficulty_preference: str = Field(default="adaptive")


class UserProfile(PydanticBaseModel):
    """
    Embedded user profile with gaming stats.
    Embedded in User document for optimal read performance.
    
    Attributes:
        display_name: Public display name
        avatar_url: Profile picture URL
        bio: User biography
        xp: Experience points
        level: Current level
        skill_level: Assessed skill level
    """
    
    # Profile info
    display_name: Optional[str] = Field(default=None, max_length=100)
    avatar_url: Optional[str] = Field(default=None, max_length=500)
    bio: Optional[str] = Field(default=None, max_length=1000)
    
    # Gaming stats
    xp: int = Field(default=0, ge=0)
    level: int = Field(default=1, ge=1)
    skill_level: SkillLevel = Field(default=SkillLevel.BEGINNER)
    
    # Preferences
    preferred_language: str = Field(default="python", max_length=50)
    preferred_difficulty: str = Field(default="easy", max_length=20)
    
    # Streak & Activity
    streak_days: int = Field(default=0, ge=0)
    longest_streak: int = Field(default=0, ge=0)
    last_activity_date: Optional[datetime] = Field(default=None)
    
    # Performance stats
    total_challenges: int = Field(default=0, ge=0)
    challenges_won: int = Field(default=0, ge=0)
    total_matches: int = Field(default=0, ge=0)
    matches_won: int = Field(default=0, ge=0)
    win_rate: float = Field(default=0.0, ge=0.0, le=100.0)
    
    # Time stats
    total_coding_time: int = Field(default=0, ge=0)  # in seconds
    average_solve_time: float = Field(default=0.0, ge=0.0)
    
    # Ranking
    global_rank: Optional[int] = Field(default=None)
    rating: int = Field(default=1000)  # ELO-style rating
    
    # Learning path (reference by ID string)
    current_path_id: Optional[str] = Field(default=None)
    learning_preferences: LearningPreferences = Field(default_factory=LearningPreferences)
    
    @property
    def xp_for_next_level(self) -> int:
        """Calculate XP needed for next level."""
        return self.level * 100 + (self.level ** 2) * 50
    
    @property
    def level_progress(self) -> float:
        """Calculate progress to next level as percentage."""
        current_level_xp = (self.level - 1) * 100 + ((self.level - 1) ** 2) * 50
        next_level_xp = self.xp_for_next_level
        if next_level_xp == current_level_xp:
            return 0.0
        progress = (self.xp - current_level_xp) / (next_level_xp - current_level_xp)
        return min(1.0, max(0.0, progress))


class EarnedBadge(PydanticBaseModel):
    """Embedded badge reference with earn date."""
    badge_id: str
    badge_name: str
    earned_at: datetime = Field(default_factory=datetime.utcnow)


class User(BaseDocument):
    """
    User document for authentication and profile.
    
    MongoDB Design:
    - Profile is embedded (1:1, always accessed together)
    - Badges are embedded as lightweight references
    - Submissions, Progress are referenced (separate collections)
    
    Indexes:
    - email (unique)
    - username (unique)
    - profile.skill_level
    - created_at
    """
    
    # Authentication fields
    email: Indexed(EmailStr, unique=True)  # type: ignore
    username: Indexed(str, unique=True)  # type: ignore
    hashed_password: str
    
    # Status fields
    is_active: bool = Field(default=True)
    is_verified: bool = Field(default=False)
    role: UserRole = Field(default=UserRole.STUDENT)
    
    # OAuth fields
    oauth_provider: Optional[str] = Field(default=None, max_length=50)
    oauth_id: Optional[str] = Field(default=None, max_length=255)
    
    # Last activity
    last_login: Optional[datetime] = Field(default=None)
    
    # Embedded profile (1:1 relationship - embed for performance)
    profile: UserProfile = Field(default_factory=UserProfile)
    
    # Embedded badge references (lightweight, denormalized for quick access)
    earned_badges: List[EarnedBadge] = Field(default_factory=list)
    
    class Settings:
        name = "users"
        use_revision = True
        validate_on_save = True
        indexes = [
            "email",
            "username",
            "profile.skill_level",
            "is_active",
            "created_at",
        ]
    
    @property
    def id_str(self) -> str:
        """Return string representation of user ID."""
        return str(self.id) if self.id else ""
    
    def add_badge(self, badge_id: str, badge_name: str) -> None:
        """Add a badge to user's earned badges."""
        if not any(b.badge_id == badge_id for b in self.earned_badges):
            self.earned_badges.append(
                EarnedBadge(badge_id=badge_id, badge_name=badge_name)
            )
    
    def has_badge(self, badge_id: str) -> bool:
        """Check if user has a specific badge."""
        return any(b.badge_id == badge_id for b in self.earned_badges)
    
    def add_xp(self, amount: int) -> bool:
        """
        Add XP and check for level up.
        Returns True if user leveled up.
        """
        self.profile.xp += amount
        leveled_up = False
        
        while self.profile.xp >= self.profile.xp_for_next_level:
            self.profile.level += 1
            leveled_up = True
        
        return leveled_up
    
    def update_streak(self) -> bool:
        """
        Update daily streak based on last activity.
        Returns True if streak was extended.
        """
        now = datetime.utcnow()
        
        if self.profile.last_activity_date:
            days_since = (now.date() - self.profile.last_activity_date.date()).days
            
            if days_since == 1:
                # Continue streak
                self.profile.streak_days += 1
                if self.profile.streak_days > self.profile.longest_streak:
                    self.profile.longest_streak = self.profile.streak_days
                self.profile.last_activity_date = now
                return True
            elif days_since > 1:
                # Streak broken
                self.profile.streak_days = 1
        else:
            # First activity
            self.profile.streak_days = 1
        
        self.profile.last_activity_date = now
        return False

