"""
CodeQuest AI - Gamification Schemas
====================================
Pydantic schemas for gamification API requests and responses.
"""

from typing import List, Optional, Dict, Any
from datetime import datetime
from pydantic import BaseModel, Field


# ==================== XP Schemas ====================

class XPEventResponse(BaseModel):
    """Schema for XP event."""
    id: str
    user_id: str
    action_type: str
    xp_amount: int
    description: str
    reference_type: Optional[str]
    reference_id: Optional[str]
    metadata: Dict[str, Any]
    created_at: datetime

    class Config:
        from_attributes = True


# ==================== Badge Schemas ====================

class BadgeDefinitionCreate(BaseModel):
    """Schema for creating a badge definition."""
    key: str = Field(max_length=100)
    name: str = Field(max_length=100)
    description: str = Field(max_length=500)
    icon: str
    image_url: Optional[str] = None
    color: str = "#3B82F6"
    category: str = "achievement"
    rarity: str = "common"
    rule_type: str = "manual"
    rule_config: Dict[str, Any] = Field(default_factory=dict)
    is_secret: bool = False


class BadgeDefinitionResponse(BaseModel):
    """Schema for badge definition."""
    id: str
    key: str
    name: str
    description: str
    icon: str
    image_url: Optional[str]
    color: str
    category: str
    rarity: str
    rule_type: str
    rule_config: Dict[str, Any]
    times_awarded: int
    is_active: bool
    is_secret: bool
    created_at: datetime

    class Config:
        from_attributes = True


class UserBadgeResponse(BaseModel):
    """Schema for user badge (with definition)."""
    badge: BadgeDefinitionResponse
    awarded_at: datetime
    awarded_reason: Optional[str]
    is_showcased: bool


# ==================== Streak Schemas ====================

class StreakResponse(BaseModel):
    """Schema for streak."""
    id: str
    user_id: str
    current_streak: int
    longest_streak: int
    last_activity_date: Optional[datetime]
    streak_started_date: Optional[datetime]
    freeze_count: int
    max_freezes: int
    milestones_achieved: List[int]
    updated_at: datetime

    class Config:
        from_attributes = True


# ==================== Leaderboard Schemas ====================

class LeaderboardEntryResponse(BaseModel):
    """Schema for leaderboard entry."""
    user_id: str
    username: str
    display_name: Optional[str]
    avatar_url: Optional[str]
    xp: int
    level: int
    rank: int


class LeaderboardResponse(BaseModel):
    """Schema for leaderboard."""
    id: str
    period: str
    period_start: datetime
    period_end: datetime
    entries: List[LeaderboardEntryResponse]
    total_users: int
    computed_at: datetime

    class Config:
        from_attributes = True


# ==================== Certificate Schemas ====================

class CertificateResponse(BaseModel):
    """Schema for certificate."""
    id: str
    user_id: str
    course_id: str
    certificate_code: str
    full_name: str
    course_title: str
    issued_at: datetime
    issuer: str
    pdf_url: Optional[str]
    is_valid: bool
    verified_count: int

    class Config:
        from_attributes = True
