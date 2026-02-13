"""
CodeQuest AI - Submission Model
================================
Code submission and feedback MongoDB documents using Beanie ODM.
Feedback is embedded within submissions for atomic updates.
"""

from datetime import datetime
from typing import Optional, List
from enum import Enum as PyEnum

from beanie import Document, Indexed, PydanticObjectId
from pydantic import Field, BaseModel as PydanticBaseModel

from app.models.base import BaseDocument


class SubmissionStatus(str, PyEnum):
    """Submission status enumeration."""
    PENDING = "pending"
    RUNNING = "running"
    ACCEPTED = "accepted"
    WRONG_ANSWER = "wrong_answer"
    TIME_LIMIT_EXCEEDED = "time_limit_exceeded"
    MEMORY_LIMIT_EXCEEDED = "memory_limit_exceeded"
    RUNTIME_ERROR = "runtime_error"
    COMPILATION_ERROR = "compilation_error"
    PARTIAL = "partial"


class FeedbackType(str, PyEnum):
    """Type of AI feedback."""
    SYNTAX_ERROR = "syntax_error"
    LOGIC_ERROR = "logic_error"
    PERFORMANCE = "performance"
    STYLE = "style"
    HINT = "hint"
    ENCOURAGEMENT = "encouragement"
    EXPLANATION = "explanation"


class TestResult(PydanticBaseModel):
    """Embedded test case result."""
    test_case_index: int
    passed: bool
    input: Optional[str] = None
    expected_output: Optional[str] = None
    actual_output: Optional[str] = None
    execution_time: float = Field(default=0.0, ge=0.0)
    memory_used: float = Field(default=0.0, ge=0.0)
    error: Optional[str] = None
    is_hidden: bool = Field(default=False)


class SubmissionFeedback(PydanticBaseModel):
    """
    Embedded AI-generated feedback for submissions.
    Embedded within Submission for atomic updates and co-location.
    
    Attributes:
        feedback_type: Type of feedback
        message: Feedback message
        code_snippet: Relevant code snippet
        line_start: Start line number reference
        line_end: End line number reference
        suggestion: Suggested improvement
        severity: Issue severity (1-5)
    """
    
    # Feedback content
    feedback_type: FeedbackType
    message: str
    
    # Code reference
    code_snippet: Optional[str] = None
    line_start: Optional[int] = None
    line_end: Optional[int] = None
    
    # Suggestion
    suggestion: Optional[str] = None
    suggested_code: Optional[str] = None
    
    # Metadata
    severity: int = Field(default=1, ge=1, le=5)
    is_actionable: bool = Field(default=True)
    
    # AI confidence
    confidence: float = Field(default=1.0, ge=0.0, le=1.0)
    
    # User interaction
    was_helpful: Optional[bool] = None
    
    # Timestamp
    created_at: datetime = Field(default_factory=datetime.utcnow)


class PerformanceMetrics(PydanticBaseModel):
    """Embedded performance metrics for submission."""
    execution_time_ms: float = Field(default=0.0, ge=0.0)
    memory_used_mb: float = Field(default=0.0, ge=0.0)
    cpu_time_ms: float = Field(default=0.0, ge=0.0)
    time_complexity: Optional[str] = None
    space_complexity: Optional[str] = None


class XPReward(PydanticBaseModel):
    """Embedded XP reward breakdown."""
    base_xp: int = Field(default=0, ge=0)
    bonus_xp: int = Field(default=0, ge=0)
    streak_bonus: int = Field(default=0, ge=0)
    speed_bonus: int = Field(default=0, ge=0)
    first_solve_bonus: int = Field(default=0, ge=0)
    hint_penalty: int = Field(default=0, ge=0)
    total_xp: int = Field(default=0, ge=0)


class Submission(BaseDocument):
    """
    Code submission document.
    
    MongoDB Design:
    - TestResults embedded (part of submission, limited count)
    - Feedback embedded (tightly coupled, typically 1-5 items)
    - PerformanceMetrics embedded (always accessed together)
    - XPReward embedded (calculated once, stored with submission)
    - User/Challenge referenced by ID (separate collections)
    
    Indexes:
    - user_id
    - challenge_id
    - (user_id, challenge_id) compound
    - status
    - created_at
    """
    
    # References (stored as strings for flexibility)
    user_id: Indexed(str)  # type: ignore
    challenge_id: Indexed(str)  # type: ignore
    
    # Denormalized info for quick display
    challenge_title: str = Field(default="")
    username: str = Field(default="")
    
    # Code
    code: str
    language: str = Field(max_length=50)
    
    # Status & Results
    status: SubmissionStatus = Field(default=SubmissionStatus.PENDING)
    score: float = Field(default=0.0, ge=0.0, le=100.0)
    
    # Embedded performance metrics
    performance: PerformanceMetrics = Field(default_factory=PerformanceMetrics)
    
    # Time to solve (user time, not execution time)
    time_taken: int = Field(default=0, ge=0)  # seconds
    
    # Embedded test results
    test_results: List[TestResult] = Field(default_factory=list)
    tests_passed: int = Field(default=0, ge=0)
    tests_total: int = Field(default=0, ge=0)
    
    # Embedded XP reward
    xp_reward: XPReward = Field(default_factory=XPReward)
    
    # Hints used
    hints_used: int = Field(default=0, ge=0)
    hints_revealed: List[int] = Field(default_factory=list)  # Indices of revealed hints
    
    # Attempt tracking
    attempt_number: int = Field(default=1, ge=1)
    is_first_solve: bool = Field(default=False)
    is_best_submission: bool = Field(default=False)
    
    # Error info (if any)
    error_message: Optional[str] = None
    error_line: Optional[int] = None
    error_type: Optional[str] = None
    
    # Embedded AI feedback
    feedback: List[SubmissionFeedback] = Field(default_factory=list)
    feedback_generated: bool = Field(default=False)
    
    # Match reference (for PvP submissions)
    match_id: Optional[str] = None
    
    class Settings:
        name = "submissions"
        use_revision = True
        validate_on_save = True
        indexes = [
            "user_id",
            "challenge_id",
            "status",
            "created_at",
            [
                ("user_id", 1),
                ("challenge_id", 1),
            ],
            [
                ("user_id", 1),
                ("created_at", -1),
            ],
        ]
    
    @property
    def is_solved(self) -> bool:
        """Check if submission is accepted."""
        return self.status == SubmissionStatus.ACCEPTED
    
    @property
    def pass_rate(self) -> float:
        """Calculate test pass rate."""
        if self.tests_total == 0:
            return 0.0
        return self.tests_passed / self.tests_total * 100
    
    @property
    def total_xp(self) -> int:
        """Get total XP earned."""
        return self.xp_reward.total_xp
    
    def add_feedback(self, feedback: SubmissionFeedback) -> None:
        """Add feedback to submission."""
        self.feedback.append(feedback)
        self.feedback_generated = True
    
    def calculate_xp(
        self,
        base_points: int,
        is_first_solve: bool = False,
        streak_days: int = 0,
        time_bonus_threshold: int = 0
    ) -> XPReward:
        """
        Calculate XP reward for this submission.
        
        Args:
            base_points: Challenge base points
            is_first_solve: Whether this is user's first solve
            streak_days: User's current streak
            time_bonus_threshold: Time threshold for speed bonus
        
        Returns:
            XPReward with breakdown
        """
        if self.status != SubmissionStatus.ACCEPTED:
            return XPReward()
        
        reward = XPReward(base_xp=base_points)
        
        # First solve bonus (25%)
        if is_first_solve:
            reward.first_solve_bonus = int(base_points * 0.25)
        
        # Streak bonus (2% per day, max 20%)
        if streak_days > 0:
            streak_multiplier = min(streak_days * 0.02, 0.20)
            reward.streak_bonus = int(base_points * streak_multiplier)
        
        # Speed bonus (if under threshold)
        if time_bonus_threshold > 0 and self.time_taken < time_bonus_threshold:
            speed_ratio = 1 - (self.time_taken / time_bonus_threshold)
            reward.speed_bonus = int(base_points * 0.15 * speed_ratio)
        
        # Hint penalty (5% per hint used)
        if self.hints_used > 0:
            hint_penalty = min(self.hints_used * 0.05, 0.25)
            reward.hint_penalty = int(base_points * hint_penalty)
        
        # Calculate total
        reward.total_xp = (
            reward.base_xp +
            reward.bonus_xp +
            reward.first_solve_bonus +
            reward.streak_bonus +
            reward.speed_bonus -
            reward.hint_penalty
        )
        
        self.xp_reward = reward
        return reward

