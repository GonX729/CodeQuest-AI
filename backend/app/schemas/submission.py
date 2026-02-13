"""
CodeQuest AI - Submission Schemas
==================================
Pydantic schemas for code submissions and feedback.
"""

from datetime import datetime
from typing import Optional, List, Any
from pydantic import BaseModel, Field


# ========================
# Submission Request
# ========================

class SubmissionCreate(BaseModel):
    """Schema for submitting code."""
    challenge_id: str
    code: str = Field(..., min_length=1)
    language: str = Field(default="python")


class SubmissionRun(BaseModel):
    """Schema for running code without submitting."""
    code: str = Field(..., min_length=1)
    language: str = Field(default="python")
    test_input: Optional[Any] = None


# ========================
# Execution Results
# ========================

class ExecutionResult(BaseModel):
    """Code execution result."""
    success: bool
    output: Optional[str] = None
    error: Optional[str] = None
    execution_time: float = 0.0  # ms
    memory_used: float = 0.0  # MB


class TestCaseResult(BaseModel):
    """Individual test case result."""
    index: int
    passed: bool
    input: Any
    expected_output: Any
    actual_output: Optional[Any] = None
    execution_time: float = 0.0
    error: Optional[str] = None


# ========================
# Submission Response
# ========================

class SubmissionResponse(BaseModel):
    """Submission response schema."""
    id: str
    user_id: str
    challenge_id: str
    code: str
    language: str
    status: str
    score: float
    execution_time: float
    memory_used: float
    time_taken: int  # seconds to solve
    tests_passed: int
    tests_total: int
    xp_earned: int
    bonus_xp: int
    hints_used: int
    attempt_number: int
    is_first_solve: bool
    error_message: Optional[str] = None
    error_line: Optional[int] = None
    test_results: Optional[List[TestCaseResult]] = None
    created_at: datetime
    
    class Config:
        from_attributes = True


class SubmissionListItem(BaseModel):
    """Submission list item (minimal info)."""
    id: str
    challenge_id: str
    status: str
    score: float
    language: str
    execution_time: float
    tests_passed: int
    tests_total: int
    created_at: datetime
    
    class Config:
        from_attributes = True


class SubmissionListResponse(BaseModel):
    """Paginated submission list."""
    submissions: List[SubmissionListItem]
    total: int
    page: int
    per_page: int


# ========================
# Feedback Schemas
# ========================

class FeedbackItem(BaseModel):
    """Single feedback item."""
    id: str
    feedback_type: str
    message: str
    code_snippet: Optional[str] = None
    line_start: Optional[int] = None
    line_end: Optional[int] = None
    suggestion: Optional[str] = None
    suggested_code: Optional[str] = None
    severity: int = 1
    is_actionable: bool = True
    confidence: float = 1.0
    
    class Config:
        from_attributes = True


class FeedbackResponse(BaseModel):
    """Full feedback response for a submission."""
    submission_id: str
    feedback_items: List[FeedbackItem]
    overall_score: float
    summary: str
    improvement_areas: List[str]
    strengths: List[str]
    next_steps: List[str]


class FeedbackRating(BaseModel):
    """Schema for rating feedback helpfulness."""
    feedback_id: str
    was_helpful: bool


# ========================
# Hint Schemas
# ========================

class HintRequest(BaseModel):
    """Request for a hint."""
    challenge_id: str
    hint_index: int = 0  # Which hint to reveal


class HintResponse(BaseModel):
    """Hint response."""
    hint: str
    hint_index: int
    total_hints: int
    xp_penalty: int  # XP deduction for using hint


# ========================
# Code Analysis
# ========================

class CodeAnalysisRequest(BaseModel):
    """Request for code analysis."""
    code: str
    language: str = "python"
    challenge_id: Optional[str] = None


class CodeIssue(BaseModel):
    """Code issue found during analysis."""
    type: str  # "syntax", "logic", "style", "performance"
    severity: str  # "error", "warning", "info"
    message: str
    line: Optional[int] = None
    column: Optional[int] = None
    suggestion: Optional[str] = None


class CodeAnalysisResponse(BaseModel):
    """Code analysis response."""
    is_valid: bool
    issues: List[CodeIssue]
    complexity_score: float  # 0-100
    readability_score: float  # 0-100
    suggestions: List[str]
