"""
CodeQuest AI - Content Schemas
===============================
Pydantic schemas for content API requests and responses.
"""

from typing import List, Optional, Dict, Any
from datetime import datetime
from pydantic import BaseModel, Field


# ==================== Course Schemas ====================

class CourseCreate(BaseModel):
    """Schema for creating a course."""
    title: str = Field(max_length=200)
    description: str = Field(max_length=2000)
    short_description: str = Field(max_length=300)
    category: str
    tags: List[str] = Field(default_factory=list)
    difficulty: str = "beginner"
    language: str = "python"
    thumbnail_url: Optional[str] = None
    banner_url: Optional[str] = None


class CourseUpdate(BaseModel):
    """Schema for updating a course."""
    title: Optional[str] = Field(None, max_length=200)
    description: Optional[str] = Field(None, max_length=2000)
    short_description: Optional[str] = Field(None, max_length=300)
    category: Optional[str] = None
    tags: Optional[List[str]] = None
    difficulty: Optional[str] = None
    language: Optional[str] = None
    thumbnail_url: Optional[str] = None
    banner_url: Optional[str] = None
    is_featured: Optional[bool] = None
    status: Optional[str] = None


class CourseResponse(BaseModel):
    """Schema for course response."""
    id: str
    title: str
    slug: str
    description: str
    short_description: str
    category: str
    tags: List[str]
    difficulty: str
    language: str
    thumbnail_url: Optional[str]
    banner_url: Optional[str]
    author_id: str
    author_name: str
    prerequisites: List[str]
    estimated_duration_hours: int
    total_xp_reward: int
    status: str
    published_at: Optional[datetime]
    last_updated_at: datetime
    order: int
    is_featured: bool
    modules_count: int
    lessons_count: int
    enrollments_count: int
    completions_count: int
    average_rating: float
    ratings_count: int
    certificate_enabled: bool
    created_at: datetime

    class Config:
        from_attributes = True


class CourseListResponse(BaseModel):
    """Schema for list of courses."""
    courses: List[CourseResponse]
    total: int


# ==================== Module Schemas ====================

class ModuleCreate(BaseModel):
    """Schema for creating a module."""
    title: str = Field(max_length=200)
    description: Optional[str] = Field(None, max_length=1000)
    summary: Optional[str] = None
    order: int = 0


class ModuleUpdate(BaseModel):
    """Schema for updating a module."""
    title: Optional[str] = Field(None, max_length=200)
    description: Optional[str] = Field(None, max_length=1000)
    summary: Optional[str] = None
    order: Optional[int] = None
    status: Optional[str] = None


class ModuleResponse(BaseModel):
    """Schema for module response."""
    id: str
    course_id: str
    title: str
    slug: str
    description: Optional[str]
    summary: Optional[str]
    estimated_duration_minutes: int
    xp_reward: int
    status: str
    published_at: Optional[datetime]
    order: int
    lessons_count: int
    completions_count: int
    created_at: datetime

    class Config:
        from_attributes = True


# ==================== Lesson Schemas ====================

class LessonCreate(BaseModel):
    """Schema for creating a lesson."""
    course_id: str
    title: str = Field(max_length=200)
    mdx_content: str
    description: Optional[str] = Field(None, max_length=1000)
    video_url: Optional[str] = None
    duration_minutes: int = 15
    xp_reward: int = 50
    order: int = 0


class LessonUpdate(BaseModel):
    """Schema for updating a lesson."""
    title: Optional[str] = Field(None, max_length=200)
    mdx_content: Optional[str] = None
    description: Optional[str] = Field(None, max_length=1000)
    video_url: Optional[str] = None
    duration_minutes: Optional[int] = None
    xp_reward: Optional[int] = None
    order: Optional[int] = None
    status: Optional[str] = None


class ContentBlockResponse(BaseModel):
    """Schema for content block."""
    id: str
    block_type: str
    content: str
    language: Optional[str]
    metadata: Dict[str, Any]
    order: int


class QuizQuestionResponse(BaseModel):
    """Schema for quiz question."""
    id: str
    question_type: str
    question_text: str
    code_snippet: Optional[str]
    options: List[str]
    explanation: Optional[str]
    points: int
    order: int


class QuizResponse(BaseModel):
    """Schema for quiz."""
    id: str
    title: str
    description: Optional[str]
    questions: List[QuizQuestionResponse]
    passing_score: int
    time_limit_minutes: Optional[int]
    max_attempts: int
    shuffle_questions: bool
    total_points: int


class LessonResponse(BaseModel):
    """Schema for lesson response."""
    id: str
    module_id: str
    course_id: str
    title: str
    slug: str
    description: Optional[str]
    mdx_content: str
    content_blocks: List[ContentBlockResponse]
    video_url: Optional[str]
    resources: List[Dict[str, str]]
    quiz: Optional[QuizResponse]
    duration_minutes: int
    xp_reward: int
    prerequisites: List[str]
    version: int
    status: str
    published_at: Optional[datetime]
    order: int
    views_count: int
    completions_count: int
    average_rating: float
    created_at: datetime

    class Config:
        from_attributes = True


# ==================== Progress Schemas ====================

class EnrollmentResponse(BaseModel):
    """Schema for course enrollment."""
    id: str
    user_id: str
    course_id: str
    status: str
    progress_percentage: int
    modules_completed: int
    modules_total: int
    lessons_completed: int
    lessons_total: int
    total_time_spent_seconds: int
    enrolled_at: datetime
    started_at: Optional[datetime]
    completed_at: Optional[datetime]
    last_accessed_at: datetime
    total_xp_earned: int
    user_rating: Optional[int]
    user_review: Optional[str]
    rating_at: Optional[datetime]
    certificate_issued: bool
    certificate_id: Optional[str]
    certificate_issued_at: Optional[datetime]

    class Config:
        from_attributes = True


class ProgressResponse(BaseModel):
    """Schema for lesson/module progress."""
    id: str
    user_id: str
    lesson_id: Optional[str] = None
    module_id: Optional[str] = None
    course_id: str
    status: str
    progress_percentage: int
    quiz_attempts: Optional[int] = None
    quiz_score: Optional[int] = None
    quiz_max_score: Optional[int] = None
    quiz_passed: Optional[bool] = None
    time_spent_seconds: int
    started_at: Optional[datetime]
    completed_at: Optional[datetime]
    last_accessed_at: datetime
    xp_earned: int

    class Config:
        from_attributes = True
