"""
CodeQuest AI - Challenge Schemas
=================================
Pydantic schemas for challenge-related operations.
"""

from datetime import datetime
from typing import Optional, List, Any
from pydantic import BaseModel, Field


# ========================
# Test Case Schemas
# ========================

class TestCase(BaseModel):
    """Test case schema."""
    input: Any
    expected_output: Any
    description: Optional[str] = None
    is_sample: bool = True


class TestResult(BaseModel):
    """Test execution result."""
    test_case_index: int
    passed: bool
    actual_output: Optional[Any] = None
    expected_output: Optional[Any] = None
    execution_time: float = 0.0
    error_message: Optional[str] = None


# ========================
# Challenge Schemas
# ========================

class ChallengeBase(BaseModel):
    """Base challenge schema."""
    title: str = Field(..., min_length=1, max_length=200)
    description: str = Field(..., min_length=10)
    game_mode: str
    difficulty: str = "easy"
    category: str
    points: int = Field(default=100, ge=1)
    time_limit: int = Field(default=300, ge=30)  # seconds


class ChallengeCreate(ChallengeBase):
    """Schema for creating a challenge."""
    slug: Optional[str] = None
    tags: List[str] = []
    starter_code: Optional[str] = None
    solution: Optional[str] = None
    buggy_code: Optional[str] = None
    bug_description: Optional[str] = None
    test_cases: List[TestCase] = []
    hidden_test_cases: List[TestCase] = []
    hints: List[str] = []
    constraints: Optional[str] = None
    examples: List[dict] = []
    supported_languages: List[str] = ["python", "javascript", "java", "cpp"]


class ChallengeUpdate(BaseModel):
    """Schema for updating a challenge."""
    title: Optional[str] = Field(None, min_length=1, max_length=200)
    description: Optional[str] = None
    difficulty: Optional[str] = None
    points: Optional[int] = Field(None, ge=1)
    time_limit: Optional[int] = Field(None, ge=30)
    starter_code: Optional[str] = None
    hints: Optional[List[str]] = None
    is_active: Optional[bool] = None


class ChallengeResponse(BaseModel):
    """Challenge response schema (no solution)."""
    id: str
    title: str
    slug: str
    description: str
    game_mode: str
    difficulty: str
    category: str
    tags: List[str]
    points: int
    time_limit: int
    memory_limit: int
    starter_code: Optional[str]
    test_cases: List[TestCase]  # Only sample test cases
    hints: List[str]
    constraints: Optional[str]
    examples: List[dict]
    supported_languages: List[str]
    total_attempts: int
    total_solves: int
    success_rate: float
    average_time: float
    is_active: bool
    is_premium: bool
    created_at: datetime
    
    class Config:
        from_attributes = True


class ChallengeListItem(BaseModel):
    """Challenge list item (minimal info)."""
    id: str
    title: str
    slug: str
    game_mode: str
    difficulty: str
    category: str
    points: int
    success_rate: float
    is_solved: bool = False  # User-specific
    
    class Config:
        from_attributes = True


class ChallengeListResponse(BaseModel):
    """Paginated challenge list response."""
    challenges: List[ChallengeListItem]
    total: int
    page: int
    per_page: int
    pages: int


class DailyChallengeResponse(BaseModel):
    """Daily challenge response."""
    challenge: ChallengeResponse
    date: datetime
    bonus_multiplier: float
    is_completed: bool = False
    
    class Config:
        from_attributes = True


# ========================
# Bug Hunter Specific
# ========================

class BugHunterChallenge(BaseModel):
    """Bug Hunter mode specific schema."""
    id: str
    title: str
    description: str
    buggy_code: str
    bug_description: str
    expected_behavior: str
    hints: List[str]
    difficulty: str
    time_limit: int


# ========================
# Filter Schemas
# ========================

class ChallengeFilter(BaseModel):
    """Challenge filter options."""
    game_mode: Optional[str] = None
    difficulty: Optional[str] = None
    category: Optional[str] = None
    tags: Optional[List[str]] = None
    search: Optional[str] = None
    is_solved: Optional[bool] = None
    sort_by: str = "created_at"
    sort_order: str = "desc"
