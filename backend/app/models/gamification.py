"""
CodeQuest AI - Gamification Models
===================================
Models for XP, badges, streaks, leaderboards, and certificates.
"""

from datetime import datetime, timedelta
from typing import Optional, List, Dict, Any
from enum import Enum as PyEnum

from beanie import Document, PydanticObjectId
from pydantic import Field, BaseModel as PydanticBaseModel

from app.models.base import BaseDocument


class XPActionType(str, PyEnum):
    """Types of actions that award XP."""
    LESSON_COMPLETE = "lesson_complete"
    MODULE_COMPLETE = "module_complete"
    COURSE_COMPLETE = "course_complete"
    QUIZ_PASS = "quiz_pass"
    QUIZ_PERFECT = "quiz_perfect"
    CHALLENGE_COMPLETE = "challenge_complete"
    CHALLENGE_FIRST_TRY = "challenge_first_try"
    DAILY_LOGIN = "daily_login"
    STREAK_MILESTONE = "streak_milestone"
    REFERRAL = "referral"
    CODE_REVIEW = "code_review"
    HELP_OTHERS = "help_others"


class BadgeRarity(str, PyEnum):
    """Badge rarity levels."""
    COMMON = "common"
    UNCOMMON = "uncommon"
    RARE = "rare"
    EPIC = "epic"
    LEGENDARY = "legendary"


class BadgeCategory(str, PyEnum):
    """Badge categories."""
    ACHIEVEMENT = "achievement"
    MILESTONE = "milestone"
    STREAK = "streak"
    MASTERY = "mastery"
    SPECIAL = "special"


class LeaderboardPeriod(str, PyEnum):
    """Leaderboard time periods."""
    DAILY = "daily"
    WEEKLY = "weekly"
    MONTHLY = "monthly"
    ALL_TIME = "all_time"


class XPEvent(BaseDocument):
    """
    Track individual XP-earning events.
    Immutable record for audit trail.
    """
    
    # Relationships
    user_id: PydanticObjectId
    
    # Event details
    action_type: XPActionType
    xp_amount: int = Field(ge=0)
    
    # Reference to related entity
    reference_type: Optional[str] = None  # "lesson", "challenge", "quiz", etc.
    reference_id: Optional[str] = None
    
    # Metadata
    description: str
    metadata: Dict[str, Any] = Field(default_factory=dict)
    
    # Idempotency
    idempotency_key: Optional[str] = None  # To prevent duplicate XP awards
    
    class Settings:
        name = "xp_events"
        indexes = [
            "user_id",
            "action_type",
            "created_at",
            "idempotency_key",
            ("user_id", "created_at"),
        ]


class BadgeDefinition(BaseDocument):
    """
    Define available badges in the system.
    Created by admins, awarded to users.
    """
    
    # Badge identity
    key: str = Field(unique=True, max_length=100)  # Unique identifier
    name: str = Field(max_length=100)
    description: str = Field(max_length=500)
    
    # Visual
    icon: str  # Emoji or icon identifier
    image_url: Optional[str] = None
    color: str = Field(default="#3B82F6")  # Hex color
    
    # Categorization
    category: BadgeCategory = Field(default=BadgeCategory.ACHIEVEMENT)
    rarity: BadgeRarity = Field(default=BadgeRarity.COMMON)
    
    # Awarding rules
    rule_type: str  # "manual", "auto", "trigger"
    rule_config: Dict[str, Any] = Field(default_factory=dict)
    """
    Examples of rule_config:
    - {"type": "streak", "days": 7}
    - {"type": "lessons_completed", "count": 10}
    - {"type": "perfect_quizzes", "count": 5}
    - {"type": "challenges_won", "count": 100}
    """
    
    # Stats
    times_awarded: int = Field(default=0)
    
    # Status
    is_active: bool = Field(default=True)
    is_secret: bool = Field(default=False)  # Hidden until earned
    
    class Settings:
        name = "badge_definitions"
        indexes = [
            "key",
            "category",
            "rarity",
            "is_active",
        ]


class UserBadge(BaseDocument):
    """
    Track badges awarded to users.
    """
    
    # Relationships
    user_id: PydanticObjectId
    badge_key: str  # Reference to BadgeDefinition.key
    
    # Award details
    awarded_at: datetime = Field(default_factory=datetime.utcnow)
    awarded_reason: Optional[str] = None
    
    # Progress (for progressive badges)
    progress: int = Field(default=100)  # Percentage
    
    # Showcase
    is_showcased: bool = Field(default=False)  # Display on profile
    
    class Settings:
        name = "user_badges"
        indexes = [
            "user_id",
            "badge_key",
            ("user_id", "badge_key"),
            "awarded_at",
        ]


class Streak(BaseDocument):
    """
    Track user activity streaks.
    Updated daily based on user activity.
    """
    
    # Relationships
    user_id: PydanticObjectId = Field(unique=True)
    
    # Current streak
    current_streak: int = Field(default=0, ge=0)
    longest_streak: int = Field(default=0, ge=0)
    
    # Dates
    last_activity_date: Optional[datetime] = None
    streak_started_date: Optional[datetime] = None
    
    # Freeze (allow one day miss)
    freeze_count: int = Field(default=0, ge=0)
    max_freezes: int = Field(default=2)
    
    # Milestones achieved
    milestones_achieved: List[int] = Field(default_factory=list)  # [7, 30, 100, 365]
    
    class Settings:
        name = "streaks"
        indexes = [
            "user_id",
            "current_streak",
        ]
    
    def update_streak(self, activity_date: datetime) -> tuple[bool, int]:
        """
        Update streak based on activity.
        Returns (streak_continued, new_streak_value)
        """
        if not self.last_activity_date:
            # First activity
            self.current_streak = 1
            self.longest_streak = 1
            self.streak_started_date = activity_date
            self.last_activity_date = activity_date
            return (True, 1)
        
        # Calculate days since last activity
        days_diff = (activity_date.date() - self.last_activity_date.date()).days
        
        if days_diff == 0:
            # Same day, no change
            return (True, self.current_streak)
        elif days_diff == 1:
            # Consecutive day, increment streak
            self.current_streak += 1
            self.longest_streak = max(self.longest_streak, self.current_streak)
            self.last_activity_date = activity_date
            return (True, self.current_streak)
        elif days_diff == 2 and self.freeze_count < self.max_freezes:
            # One day missed, use freeze
            self.freeze_count += 1
            self.current_streak += 1
            self.longest_streak = max(self.longest_streak, self.current_streak)
            self.last_activity_date = activity_date
            return (True, self.current_streak)
        else:
            # Streak broken
            self.current_streak = 1
            self.streak_started_date = activity_date
            self.last_activity_date = activity_date
            self.freeze_count = 0
            return (False, 1)


class LeaderboardEntry(PydanticBaseModel):
    """Individual leaderboard entry."""
    user_id: str
    username: str
    display_name: Optional[str] = None
    avatar_url: Optional[str] = None
    xp: int
    level: int
    rank: int


class Leaderboard(BaseDocument):
    """
    Cached leaderboard snapshots.
    Recomputed periodically to avoid expensive queries.
    """
    
    # Period
    period: LeaderboardPeriod
    period_start: datetime
    period_end: datetime
    
    # Entries (top N users)
    entries: List[LeaderboardEntry] = Field(default_factory=list)
    
    # Computed
    computed_at: datetime = Field(default_factory=datetime.utcnow)
    total_users: int = Field(default=0)
    
    class Settings:
        name = "leaderboards"
        indexes = [
            "period",
            "period_start",
            ("period", "period_start"),
        ]


class Certificate(BaseDocument):
    """
    Course completion certificates.
    """
    
    # Relationships
    user_id: PydanticObjectId
    course_id: PydanticObjectId
    
    # Certificate details
    certificate_code: str = Field(unique=True)  # Short verification code
    full_name: str
    course_title: str
    
    # Issuing
    issued_at: datetime = Field(default_factory=datetime.utcnow)
    issuer: str = Field(default="CodeQuest AI")
    
    # File
    pdf_url: Optional[str] = None  # URL to generated PDF
    
    # Verification
    is_valid: bool = Field(default=True)
    verified_count: int = Field(default=0)
    
    class Settings:
        name = "certificates"
        indexes = [
            "user_id",
            "course_id",
            "certificate_code",
            ("user_id", "course_id"),
        ]


class XPConfig(PydanticBaseModel):
    """Configuration for XP rewards."""
    lesson_complete: int = 50
    module_complete: int = 100
    course_complete: int = 500
    quiz_pass: int = 25
    quiz_perfect: int = 50
    challenge_complete: int = 30
    challenge_first_try: int = 50
    daily_login: int = 5
    streak_7_days: int = 100
    streak_30_days: int = 500
    streak_100_days: int = 2000
    referral: int = 100
