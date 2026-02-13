"""
CodeQuest AI - User Schemas
============================
Pydantic schemas for user-related operations.
"""

from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, EmailStr, Field, field_validator, field_serializer
from beanie import PydanticObjectId
import re


# ========================
# Base Schemas
# ========================

class UserBase(BaseModel):
    """Base user schema with common fields."""
    email: EmailStr
    username: str = Field(..., min_length=3, max_length=50)
    
    @field_validator("username")
    @classmethod
    def validate_username(cls, v: str) -> str:
        """Validate username format."""
        if not re.match(r"^[a-zA-Z0-9_]+$", v):
            raise ValueError("Username can only contain letters, numbers, and underscores")
        return v.lower()


# ========================
# Request Schemas
# ========================

class UserCreate(UserBase):
    """Schema for user registration."""
    password: str = Field(..., min_length=8, max_length=128)
    confirm_password: str
    
    @field_validator("password")
    @classmethod
    def validate_password(cls, v: str) -> str:
        """Validate password strength."""
        if not re.search(r"[A-Z]", v):
            raise ValueError("Password must contain at least one uppercase letter")
        if not re.search(r"[a-z]", v):
            raise ValueError("Password must contain at least one lowercase letter")
        if not re.search(r"\d", v):
            raise ValueError("Password must contain at least one digit")
        return v
    
    @field_validator("confirm_password")
    @classmethod
    def passwords_match(cls, v: str, info) -> str:
        """Check that passwords match."""
        if "password" in info.data and v != info.data["password"]:
            raise ValueError("Passwords do not match")
        return v


class UserLogin(BaseModel):
    """Schema for user login."""
    email: EmailStr
    password: str


class UserUpdate(BaseModel):
    """Schema for updating user info."""
    email: Optional[EmailStr] = None
    username: Optional[str] = Field(None, min_length=3, max_length=50)


class PasswordChange(BaseModel):
    """Schema for changing password."""
    current_password: str
    new_password: str = Field(..., min_length=8, max_length=128)
    confirm_password: str
    
    @field_validator("confirm_password")
    @classmethod
    def passwords_match(cls, v: str, info) -> str:
        if "new_password" in info.data and v != info.data["new_password"]:
            raise ValueError("Passwords do not match")
        return v


class PasswordReset(BaseModel):
    """Schema for password reset."""
    token: str
    new_password: str = Field(..., min_length=8, max_length=128)


# ========================
# Profile Schemas
# ========================

class ProfileBase(BaseModel):
    """Base profile schema."""
    display_name: Optional[str] = Field(None, max_length=100)
    bio: Optional[str] = Field(None, max_length=500)
    avatar_url: Optional[str] = None
    preferred_language: str = "python"


class ProfileUpdate(ProfileBase):
    """Schema for updating profile."""
    pass


class ProfileStats(BaseModel):
    """Profile statistics schema."""
    xp: int = 0
    level: int = 1
    skill_level: str = "beginner"
    streak_days: int = 0
    longest_streak: int = 0
    total_challenges: int = 0
    challenges_won: int = 0
    total_matches: int = 0
    matches_won: int = 0
    win_rate: float = 0.0
    total_coding_time: int = 0
    average_solve_time: float = 0.0
    global_rank: Optional[int] = None
    rating: int = 1000
    xp_for_next_level: int = 150
    level_progress: float = 0.0


class ProfileResponse(ProfileBase):
    """Schema for profile response."""
    xp: int
    level: int
    skill_level: str
    rating: int
    streak_days: int
    total_challenges: int
    win_rate: float
    global_rank: Optional[int]
    
    class Config:
        from_attributes = True


# ========================
# Response Schemas
# ========================

class UserResponse(BaseModel):
    """Schema for user response (no sensitive data)."""
    id: PydanticObjectId | str
    email: EmailStr
    username: str
    is_active: bool
    is_verified: bool
    role: str
    last_login: Optional[datetime] = None
    created_at: datetime
    profile: Optional[ProfileResponse] = None
    
    @field_serializer('id')
    def serialize_id(self, value: PydanticObjectId | str) -> str:
        """Convert PydanticObjectId to string."""
        return str(value)
    
    class Config:
        from_attributes = True


class UserPublicResponse(BaseModel):
    """Public user info (for leaderboards, profiles)."""
    id: PydanticObjectId | str
    username: str
    display_name: Optional[str] = None
    avatar_url: Optional[str] = None
    level: int = 1
    rating: int = 1000
    total_challenges: int = 0
    
    @field_serializer('id')
    def serialize_id(self, value: PydanticObjectId | str) -> str:
        """Convert PydanticObjectId to string."""
        return str(value)
    
    class Config:
        from_attributes = True


class UserListResponse(BaseModel):
    """Schema for paginated user list."""
    users: List[UserPublicResponse]
    total: int
    page: int
    per_page: int
    pages: int


# ========================
# Auth Schemas
# ========================

class Token(BaseModel):
    """Token response schema."""
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int


class TokenRefresh(BaseModel):
    """Schema for token refresh."""
    refresh_token: str


class AuthResponse(BaseModel):
    """Auth response with user and tokens."""
    user: UserResponse
    tokens: Token


# ========================
# Badge Schemas
# ========================

class BadgeResponse(BaseModel):
    """Badge response schema."""
    id: str
    name: str
    slug: str
    description: str
    icon_url: str
    color: str
    rarity: str
    xp_reward: int
    
    class Config:
        from_attributes = True


class UserBadgeResponse(BaseModel):
    """User's earned badge response."""
    badge: BadgeResponse
    earned_at: datetime
    is_featured: bool
    
    class Config:
        from_attributes = True
