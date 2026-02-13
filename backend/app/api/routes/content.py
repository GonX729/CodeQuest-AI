"""
CodeQuest AI - Content API Routes
==================================
Endpoints for managing courses, modules, lessons, and progress.
"""

from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query
from beanie import PydanticObjectId

from app.api.deps import get_current_user, get_current_admin_user
from app.models import User
from app.services.content_service import ContentService
from app.services.gamification_service import GamificationService
from app.models import XPActionType
from app.schemas.content import (
    CourseCreate,
    CourseUpdate,
    CourseResponse,
    CourseListResponse,
    ModuleCreate,
    ModuleUpdate,
    ModuleResponse,
    LessonCreate,
    LessonUpdate,
    LessonResponse,
    EnrollmentResponse,
    ProgressResponse,
)

router = APIRouter(prefix="/content", tags=["Content"])


# ==================== Course Endpoints ====================

@router.post("/courses", response_model=CourseResponse, status_code=status.HTTP_201_CREATED)
async def create_course(
    course_data: CourseCreate,
    current_user: User = Depends(get_current_admin_user)
):
    """Create a new course (Admin only)."""
    try:
        course = await ContentService.create_course(
            title=course_data.title,
            description=course_data.description,
            short_description=course_data.short_description,
            author_id=current_user.id,
            category=course_data.category,
            tags=course_data.tags,
            difficulty=course_data.difficulty,
            language=course_data.language,
            thumbnail_url=course_data.thumbnail_url,
            banner_url=course_data.banner_url,
        )
        return course
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/courses", response_model=CourseListResponse)
async def list_courses(
    status: Optional[str] = Query(None),
    category: Optional[str] = Query(None),
    difficulty: Optional[str] = Query(None),
    is_featured: Optional[bool] = Query(None),
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
):
    """List all courses with filters."""
    courses = await ContentService.list_courses(
        status=status,
        category=category,
        difficulty=difficulty,
        is_featured=is_featured,
        skip=skip,
        limit=limit,
    )
    return {"courses": courses, "total": len(courses)}


@router.get("/courses/{course_id}", response_model=CourseResponse)
async def get_course(course_id: str):
    """Get course by ID."""
    course = await ContentService.get_course(PydanticObjectId(course_id))
    if not course:
        raise HTTPException(status_code=404, detail="Course not found")
    return course


@router.get("/courses/slug/{slug}", response_model=CourseResponse)
async def get_course_by_slug(slug: str):
    """Get course by slug."""
    course = await ContentService.get_course_by_slug(slug)
    if not course:
        raise HTTPException(status_code=404, detail="Course not found")
    return course


@router.put("/courses/{course_id}", response_model=CourseResponse)
async def update_course(
    course_id: str,
    course_data: CourseUpdate,
    current_user: User = Depends(get_current_admin_user)
):
    """Update course (Admin only)."""
    course = await ContentService.update_course(
        PydanticObjectId(course_id),
        **course_data.dict(exclude_unset=True)
    )
    if not course:
        raise HTTPException(status_code=404, detail="Course not found")
    return course


@router.post("/courses/{course_id}/publish", response_model=CourseResponse)
async def publish_course(
    course_id: str,
    current_user: User = Depends(get_current_admin_user)
):
    """Publish a course (Admin only)."""
    course = await ContentService.publish_course(PydanticObjectId(course_id))
    if not course:
        raise HTTPException(status_code=404, detail="Course not found")
    return course


# ==================== Module Endpoints ====================

@router.post("/courses/{course_id}/modules", response_model=ModuleResponse, status_code=status.HTTP_201_CREATED)
async def create_module(
    course_id: str,
    module_data: ModuleCreate,
    current_user: User = Depends(get_current_admin_user)
):
    """Create a new module in a course (Admin only)."""
    try:
        module = await ContentService.create_module(
            course_id=PydanticObjectId(course_id),
            title=module_data.title,
            description=module_data.description,
            summary=module_data.summary,
            order=module_data.order,
        )
        return module
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/courses/{course_id}/modules", response_model=List[ModuleResponse])
async def get_course_modules(course_id: str):
    """Get all modules in a course."""
    modules = await ContentService.get_modules_by_course(PydanticObjectId(course_id))
    return modules


@router.put("/modules/{module_id}", response_model=ModuleResponse)
async def update_module(
    module_id: str,
    module_data: ModuleUpdate,
    current_user: User = Depends(get_current_admin_user)
):
    """Update module (Admin only)."""
    module = await ContentService.update_module(
        PydanticObjectId(module_id),
        **module_data.dict(exclude_unset=True)
    )
    if not module:
        raise HTTPException(status_code=404, detail="Module not found")
    return module


# ==================== Lesson Endpoints ====================

@router.post("/modules/{module_id}/lessons", response_model=LessonResponse, status_code=status.HTTP_201_CREATED)
async def create_lesson(
    module_id: str,
    lesson_data: LessonCreate,
    current_user: User = Depends(get_current_admin_user)
):
    """Create a new lesson in a module (Admin only)."""
    try:
        lesson = await ContentService.create_lesson(
            module_id=PydanticObjectId(module_id),
            course_id=PydanticObjectId(lesson_data.course_id),
            title=lesson_data.title,
            mdx_content=lesson_data.mdx_content,
            description=lesson_data.description,
            video_url=lesson_data.video_url,
            duration_minutes=lesson_data.duration_minutes,
            xp_reward=lesson_data.xp_reward,
            order=lesson_data.order,
        )
        return lesson
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/modules/{module_id}/lessons", response_model=List[LessonResponse])
async def get_module_lessons(module_id: str):
    """Get all lessons in a module."""
    lessons = await ContentService.get_lessons_by_module(PydanticObjectId(module_id))
    return lessons


@router.get("/lessons/{lesson_id}", response_model=LessonResponse)
async def get_lesson(lesson_id: str):
    """Get lesson by ID."""
    lesson = await ContentService.get_lesson(PydanticObjectId(lesson_id))
    if not lesson:
        raise HTTPException(status_code=404, detail="Lesson not found")
    return lesson


@router.put("/lessons/{lesson_id}", response_model=LessonResponse)
async def update_lesson(
    lesson_id: str,
    lesson_data: LessonUpdate,
    current_user: User = Depends(get_current_admin_user)
):
    """Update lesson (Admin only)."""
    lesson = await ContentService.update_lesson(
        PydanticObjectId(lesson_id),
        **lesson_data.dict(exclude_unset=True)
    )
    if not lesson:
        raise HTTPException(status_code=404, detail="Lesson not found")
    return lesson


# ==================== Enrollment Endpoints ====================

@router.post("/courses/{course_id}/enroll", response_model=EnrollmentResponse)
async def enroll_in_course(
    course_id: str,
    current_user: User = Depends(get_current_user)
):
    """Enroll current user in a course."""
    try:
        enrollment = await ContentService.enroll_user(
            user_id=current_user.id,
            course_id=PydanticObjectId(course_id)
        )
        return enrollment
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/enrollments", response_model=List[EnrollmentResponse])
async def get_my_enrollments(current_user: User = Depends(get_current_user)):
    """Get all enrollments for current user."""
    enrollments = await ContentService.get_user_enrollments(current_user.id)
    return enrollments


@router.get("/courses/{course_id}/enrollment", response_model=EnrollmentResponse)
async def get_course_enrollment(
    course_id: str,
    current_user: User = Depends(get_current_user)
):
    """Get enrollment for specific course."""
    enrollment = await ContentService.get_enrollment(
        user_id=current_user.id,
        course_id=PydanticObjectId(course_id)
    )
    if not enrollment:
        raise HTTPException(status_code=404, detail="Not enrolled in this course")
    return enrollment


# ==================== Progress Endpoints ====================

@router.post("/lessons/{lesson_id}/start", response_model=ProgressResponse)
async def start_lesson(
    lesson_id: str,
    current_user: User = Depends(get_current_user)
):
    """Start or resume a lesson."""
    try:
        progress = await ContentService.start_lesson(
            user_id=current_user.id,
            lesson_id=PydanticObjectId(lesson_id)
        )
        
        # Update streak
        await GamificationService.update_streak(current_user.id)
        
        return progress
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/lessons/{lesson_id}/complete")
async def complete_lesson(
    lesson_id: str,
    time_spent: int = 0,
    current_user: User = Depends(get_current_user)
):
    """Mark lesson as completed and award XP."""
    try:
        progress = await ContentService.complete_lesson(
            user_id=current_user.id,
            lesson_id=PydanticObjectId(lesson_id),
            time_spent=time_spent
        )
        
        # Award XP
        lesson = await ContentService.get_lesson(PydanticObjectId(lesson_id))
        if lesson:
            xp_event, level_up = await GamificationService.award_xp(
                user_id=current_user.id,
                action_type=XPActionType.LESSON_COMPLETE,
                xp_amount=lesson.xp_reward,
                description=f"Completed lesson: {lesson.title}",
                reference_type="lesson",
                reference_id=str(lesson_id),
                idempotency_key=f"lesson_complete_{current_user.id}_{lesson_id}"
            )
            
            return {
                "progress": progress,
                "xp_earned": xp_event.xp_amount,
                "level_up": level_up,
            }
        
        return {"progress": progress, "xp_earned": 0, "level_up": False}
    
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/lessons/{lesson_id}/progress", response_model=ProgressResponse)
async def get_lesson_progress(
    lesson_id: str,
    current_user: User = Depends(get_current_user)
):
    """Get progress for a specific lesson."""
    progress = await ContentService.get_lesson_progress(
        user_id=current_user.id,
        lesson_id=PydanticObjectId(lesson_id)
    )
    if not progress:
        raise HTTPException(status_code=404, detail="No progress found")
    return progress


@router.get("/courses/{course_id}/progress")
async def get_course_progress(
    course_id: str,
    current_user: User = Depends(get_current_user)
):
    """Get detailed progress for a course."""
    progress = await ContentService.get_course_progress_details(
        user_id=current_user.id,
        course_id=PydanticObjectId(course_id)
    )
    if not progress:
        raise HTTPException(status_code=404, detail="Not enrolled in this course")
    return progress
