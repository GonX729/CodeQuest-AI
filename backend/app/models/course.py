"""
CodeQuest AI - Learning Content Models
========================================
Models for courses, modules, lessons, and quizzes.
"""

from datetime import datetime
from typing import Optional, List, Dict, Any
from enum import Enum as PyEnum

from beanie import Document, PydanticObjectId, Link
from pydantic import Field, BaseModel as PydanticBaseModel

from app.models.base import BaseDocument


class DifficultyLevel(str, PyEnum):
    """Content difficulty levels."""
    BEGINNER = "beginner"
    EASY = "easy"
    INTERMEDIATE = "intermediate"
    ADVANCED = "advanced"
    EXPERT = "expert"


class ContentStatus(str, PyEnum):
    """Content publication status."""
    DRAFT = "draft"
    PUBLISHED = "published"
    ARCHIVED = "archived"


class QuestionType(str, PyEnum):
    """Quiz question types."""
    MULTIPLE_CHOICE = "multiple_choice"
    TRUE_FALSE = "true_false"
    CODE_EVAL = "code_eval"
    SHORT_ANSWER = "short_answer"


class QuizQuestion(PydanticBaseModel):
    """Individual quiz question."""
    id: str = Field(default_factory=lambda: str(PydanticObjectId()))
    question_type: QuestionType
    question_text: str
    code_snippet: Optional[str] = None
    options: List[str] = Field(default_factory=list)  # For MCQ
    correct_answer: str  # Index for MCQ, "true"/"false", or code output
    explanation: Optional[str] = None
    points: int = Field(default=10, ge=1)
    order: int = Field(default=0)


class Quiz(PydanticBaseModel):
    """Embedded quiz within a lesson or module."""
    id: str = Field(default_factory=lambda: str(PydanticObjectId()))
    title: str
    description: Optional[str] = None
    questions: List[QuizQuestion] = Field(default_factory=list)
    passing_score: int = Field(default=70, ge=0, le=100)
    time_limit_minutes: Optional[int] = None
    max_attempts: int = Field(default=3)
    shuffle_questions: bool = Field(default=False)
    
    @property
    def total_points(self) -> int:
        """Calculate total points for all questions."""
        return sum(q.points for q in self.questions)


class ContentBlock(PydanticBaseModel):
    """Individual content block for MDX rendering."""
    id: str = Field(default_factory=lambda: str(PydanticObjectId()))
    block_type: str  # "text", "code", "video", "image", "exercise"
    content: str
    language: Optional[str] = None  # For code blocks
    metadata: Dict[str, Any] = Field(default_factory=dict)
    order: int = Field(default=0)


class Lesson(BaseDocument):
    """
    Individual lesson within a module.
    Contains MDX content, code snippets, and optional quiz.
    """
    
    # Relationships
    module_id: PydanticObjectId
    course_id: PydanticObjectId  # Denormalized for faster queries
    
    # Basic info
    title: str = Field(max_length=200)
    slug: str = Field(max_length=200)
    description: Optional[str] = Field(default=None, max_length=1000)
    
    # Content
    mdx_content: str  # Full MDX markdown content
    content_blocks: List[ContentBlock] = Field(default_factory=list)
    
    # Media
    video_url: Optional[str] = None
    resources: List[Dict[str, str]] = Field(default_factory=list)  # [{title, url, type}]
    
    # Quiz
    quiz: Optional[Quiz] = None
    
    # Metadata
    duration_minutes: int = Field(default=15)
    xp_reward: int = Field(default=50)
    prerequisites: List[str] = Field(default_factory=list)  # Lesson IDs
    
    # Versioning
    version: int = Field(default=1)
    status: ContentStatus = Field(default=ContentStatus.DRAFT)
    published_at: Optional[datetime] = None
    
    # Order
    order: int = Field(default=0)
    
    # Stats
    views_count: int = Field(default=0)
    completions_count: int = Field(default=0)
    average_rating: float = Field(default=0.0, ge=0.0, le=5.0)
    
    class Settings:
        name = "lessons"
        indexes = [
            "module_id",
            "course_id",
            "slug",
            "status",
            "order",
        ]


class Module(BaseDocument):
    """
    Learning module containing multiple lessons.
    Modules organize lessons into logical units.
    """
    
    # Relationships
    course_id: PydanticObjectId
    
    # Basic info
    title: str = Field(max_length=200)
    slug: str = Field(max_length=200)
    description: Optional[str] = Field(default=None, max_length=1000)
    summary: Optional[str] = None
    
    # Module quiz (optional, in addition to lesson quizzes)
    module_quiz: Optional[Quiz] = None
    
    # Metadata
    estimated_duration_minutes: int = Field(default=60)
    xp_reward: int = Field(default=100)
    
    # Versioning
    status: ContentStatus = Field(default=ContentStatus.DRAFT)
    published_at: Optional[datetime] = None
    
    # Order
    order: int = Field(default=0)
    
    # Stats
    lessons_count: int = Field(default=0)
    completions_count: int = Field(default=0)
    
    class Settings:
        name = "modules"
        indexes = [
            "course_id",
            "slug",
            "status",
            "order",
        ]


class Course(BaseDocument):
    """
    Top-level learning course.
    Contains modules, which contain lessons.
    """
    
    # Basic info
    title: str = Field(max_length=200)
    slug: str = Field(max_length=200)
    description: str = Field(max_length=2000)
    short_description: str = Field(max_length=300)
    
    # Categorization
    category: str  # "web-development", "algorithms", "data-structures", etc.
    tags: List[str] = Field(default_factory=list)
    difficulty: DifficultyLevel = Field(default=DifficultyLevel.BEGINNER)
    language: str = Field(default="python")  # Primary programming language
    
    # Media
    thumbnail_url: Optional[str] = None
    banner_url: Optional[str] = None
    promo_video_url: Optional[str] = None
    
    # Author
    author_id: PydanticObjectId
    author_name: str  # Denormalized for display
    
    # Prerequisites
    prerequisites: List[str] = Field(default_factory=list)  # Course IDs
    
    # Metadata
    estimated_duration_hours: int = Field(default=10)
    total_xp_reward: int = Field(default=1000)
    
    # Versioning
    status: ContentStatus = Field(default=ContentStatus.DRAFT)
    published_at: Optional[datetime] = None
    last_updated_at: datetime = Field(default_factory=datetime.utcnow)
    
    # Order (for featured/recommended sorting)
    order: int = Field(default=0)
    is_featured: bool = Field(default=False)
    
    # Stats
    modules_count: int = Field(default=0)
    lessons_count: int = Field(default=0)
    enrollments_count: int = Field(default=0)
    completions_count: int = Field(default=0)
    average_rating: float = Field(default=0.0, ge=0.0, le=5.0)
    ratings_count: int = Field(default=0)
    
    # Certificate
    certificate_enabled: bool = Field(default=True)
    certificate_template_id: Optional[str] = None
    
    class Settings:
        name = "courses"
        indexes = [
            "slug",
            "status",
            "category",
            "difficulty",
            "is_featured",
            "order",
            ("status", "is_featured"),
        ]


class LessonProgress(BaseDocument):
    """
    Track user progress through lessons.
    """
    
    # Relationships
    user_id: PydanticObjectId
    lesson_id: PydanticObjectId
    module_id: PydanticObjectId  # Denormalized
    course_id: PydanticObjectId  # Denormalized
    
    # Progress
    status: str = Field(default="not_started")  # not_started, in_progress, completed
    progress_percentage: int = Field(default=0, ge=0, le=100)
    
    # Quiz results
    quiz_attempts: int = Field(default=0)
    quiz_score: Optional[int] = None
    quiz_max_score: Optional[int] = None
    quiz_passed: bool = Field(default=False)
    last_quiz_attempt_at: Optional[datetime] = None
    
    # Time tracking
    time_spent_seconds: int = Field(default=0)
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    last_accessed_at: datetime = Field(default_factory=datetime.utcnow)
    
    # XP earned
    xp_earned: int = Field(default=0)
    
    class Settings:
        name = "lesson_progress"
        indexes = [
            "user_id",
            "lesson_id",
            "course_id",
            ("user_id", "lesson_id"),
            ("user_id", "course_id"),
        ]


class ModuleProgress(BaseDocument):
    """
    Track user progress through modules.
    """
    
    # Relationships
    user_id: PydanticObjectId
    module_id: PydanticObjectId
    course_id: PydanticObjectId  # Denormalized
    
    # Progress
    status: str = Field(default="not_started")
    progress_percentage: int = Field(default=0, ge=0, le=100)
    lessons_completed: int = Field(default=0)
    lessons_total: int = Field(default=0)
    
    # Module quiz
    module_quiz_attempts: int = Field(default=0)
    module_quiz_score: Optional[int] = None
    module_quiz_passed: bool = Field(default=False)
    
    # Time tracking
    time_spent_seconds: int = Field(default=0)
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    last_accessed_at: datetime = Field(default_factory=datetime.utcnow)
    
    # XP earned
    xp_earned: int = Field(default=0)
    
    class Settings:
        name = "module_progress"
        indexes = [
            "user_id",
            "module_id",
            "course_id",
            ("user_id", "module_id"),
            ("user_id", "course_id"),
        ]


class CourseEnrollment(BaseDocument):
    """
    Track user course enrollments and overall progress.
    """
    
    # Relationships
    user_id: PydanticObjectId
    course_id: PydanticObjectId
    
    # Progress
    status: str = Field(default="enrolled")  # enrolled, in_progress, completed
    progress_percentage: int = Field(default=0, ge=0, le=100)
    modules_completed: int = Field(default=0)
    modules_total: int = Field(default=0)
    lessons_completed: int = Field(default=0)
    lessons_total: int = Field(default=0)
    
    # Time tracking
    total_time_spent_seconds: int = Field(default=0)
    enrolled_at: datetime = Field(default_factory=datetime.utcnow)
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    last_accessed_at: datetime = Field(default_factory=datetime.utcnow)
    
    # XP
    total_xp_earned: int = Field(default=0)
    
    # Rating
    user_rating: Optional[int] = Field(default=None, ge=1, le=5)
    user_review: Optional[str] = None
    rating_at: Optional[datetime] = None
    
    # Certificate
    certificate_issued: bool = Field(default=False)
    certificate_id: Optional[str] = None
    certificate_issued_at: Optional[datetime] = None
    
    class Settings:
        name = "course_enrollments"
        indexes = [
            "user_id",
            "course_id",
            ("user_id", "course_id"),
            "status",
        ]
