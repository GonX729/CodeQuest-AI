"""
CodeQuest AI - Content Service
================================
Business logic for managing courses, modules, and lessons.
"""

from typing import List, Optional, Dict, Any
from datetime import datetime
from beanie import PydanticObjectId
from beanie.operators import In, Set

from app.models import (
    Course,
    Module,
    Lesson,
    CourseEnrollment,
    LessonProgress,
    ModuleProgress,
    User,
    ContentStatus,
)


class ContentService:
    """Service for managing learning content."""
    
    # ==================== Course Management ====================
    
    @staticmethod
    async def create_course(
        title: str,
        description: str,
        short_description: str,
        author_id: PydanticObjectId,
        **kwargs
    ) -> Course:
        """Create a new course."""
        # Get author info
        author = await User.get(author_id)
        if not author:
            raise ValueError("Author not found")
        
        # Generate slug from title
        slug = title.lower().replace(" ", "-").replace("_", "-")
        
        course = Course(
            title=title,
            description=description,
            short_description=short_description,
            slug=slug,
            author_id=author_id,
            author_name=author.username,
            **kwargs
        )
        await course.save()
        return course
    
    @staticmethod
    async def get_course(course_id: PydanticObjectId) -> Optional[Course]:
        """Get course by ID."""
        return await Course.get(course_id)
    
    @staticmethod
    async def get_course_by_slug(slug: str) -> Optional[Course]:
        """Get course by slug."""
        return await Course.find_one(Course.slug == slug)
    
    @staticmethod
    async def list_courses(
        status: Optional[ContentStatus] = None,
        category: Optional[str] = None,
        difficulty: Optional[str] = None,
        is_featured: Optional[bool] = None,
        skip: int = 0,
        limit: int = 20
    ) -> List[Course]:
        """List courses with filters."""
        query = Course.find()
        
        if status:
            query = query.find(Course.status == status)
        if category:
            query = query.find(Course.category == category)
        if difficulty:
            query = query.find(Course.difficulty == difficulty)
        if is_featured is not None:
            query = query.find(Course.is_featured == is_featured)
        
        return await query.sort(-Course.order, -Course.created_at).skip(skip).limit(limit).to_list()
    
    @staticmethod
    async def update_course(course_id: PydanticObjectId, **updates) -> Optional[Course]:
        """Update course details."""
        course = await Course.get(course_id)
        if not course:
            return None
        
        updates['last_updated_at'] = datetime.utcnow()
        await course.update(Set(updates))
        return await Course.get(course_id)
    
    @staticmethod
    async def publish_course(course_id: PydanticObjectId) -> Optional[Course]:
        """Publish a course."""
        course = await Course.get(course_id)
        if not course:
            return None
        
        course.status = ContentStatus.PUBLISHED
        course.published_at = datetime.utcnow()
        await course.save()
        return course
    
    # ==================== Module Management ====================
    
    @staticmethod
    async def create_module(
        course_id: PydanticObjectId,
        title: str,
        description: Optional[str] = None,
        **kwargs
    ) -> Module:
        """Create a new module in a course."""
        slug = title.lower().replace(" ", "-")
        
        module = Module(
            course_id=course_id,
            title=title,
            slug=slug,
            description=description,
            **kwargs
        )
        await module.save()
        
        # Update course module count
        course = await Course.get(course_id)
        if course:
            course.modules_count += 1
            await course.save()
        
        return module
    
    @staticmethod
    async def get_modules_by_course(course_id: PydanticObjectId) -> List[Module]:
        """Get all modules in a course."""
        return await Module.find(Module.course_id == course_id).sort(Module.order).to_list()
    
    @staticmethod
    async def update_module(module_id: PydanticObjectId, **updates) -> Optional[Module]:
        """Update module details."""
        module = await Module.get(module_id)
        if not module:
            return None
        
        await module.update(Set(updates))
        return await Module.get(module_id)
    
    # ==================== Lesson Management ====================
    
    @staticmethod
    async def create_lesson(
        module_id: PydanticObjectId,
        course_id: PydanticObjectId,
        title: str,
        mdx_content: str,
        **kwargs
    ) -> Lesson:
        """Create a new lesson in a module."""
        slug = title.lower().replace(" ", "-")
        
        lesson = Lesson(
            module_id=module_id,
            course_id=course_id,
            title=title,
            slug=slug,
            mdx_content=mdx_content,
            **kwargs
        )
        await lesson.save()
        
        # Update module lesson count
        module = await Module.get(module_id)
        if module:
            module.lessons_count += 1
            await module.save()
        
        # Update course lesson count
        course = await Course.get(course_id)
        if course:
            course.lessons_count += 1
            await course.save()
        
        return lesson
    
    @staticmethod
    async def get_lessons_by_module(module_id: PydanticObjectId) -> List[Lesson]:
        """Get all lessons in a module."""
        return await Lesson.find(Lesson.module_id == module_id).sort(Lesson.order).to_list()
    
    @staticmethod
    async def get_lesson(lesson_id: PydanticObjectId) -> Optional[Lesson]:
        """Get lesson by ID."""
        lesson = await Lesson.get(lesson_id)
        if lesson:
            # Increment view count
            lesson.views_count += 1
            await lesson.save()
        return lesson
    
    @staticmethod
    async def update_lesson(lesson_id: PydanticObjectId, **updates) -> Optional[Lesson]:
        """Update lesson details."""
        lesson = await Lesson.get(lesson_id)
        if not lesson:
            return None
        
        await lesson.update(Set(updates))
        return await Lesson.get(lesson_id)
    
    # ==================== Enrollment Management ====================
    
    @staticmethod
    async def enroll_user(user_id: PydanticObjectId, course_id: PydanticObjectId) -> CourseEnrollment:
        """Enroll a user in a course."""
        # Check if already enrolled
        existing = await CourseEnrollment.find_one(
            CourseEnrollment.user_id == user_id,
            CourseEnrollment.course_id == course_id
        )
        if existing:
            return existing
        
        # Get course details
        course = await Course.get(course_id)
        if not course:
            raise ValueError("Course not found")
        
        # Get module and lesson counts
        modules = await Module.find(Module.course_id == course_id).to_list()
        lessons_count = sum(m.lessons_count for m in modules)
        
        enrollment = CourseEnrollment(
            user_id=user_id,
            course_id=course_id,
            modules_total=len(modules),
            lessons_total=lessons_count,
        )
        await enrollment.save()
        
        # Update course enrollment count
        course.enrollments_count += 1
        await course.save()
        
        return enrollment
    
    @staticmethod
    async def get_user_enrollments(user_id: PydanticObjectId) -> List[CourseEnrollment]:
        """Get all course enrollments for a user."""
        return await CourseEnrollment.find(CourseEnrollment.user_id == user_id).to_list()
    
    @staticmethod
    async def get_enrollment(user_id: PydanticObjectId, course_id: PydanticObjectId) -> Optional[CourseEnrollment]:
        """Get specific enrollment."""
        return await CourseEnrollment.find_one(
            CourseEnrollment.user_id == user_id,
            CourseEnrollment.course_id == course_id
        )
    
    # ==================== Progress Tracking ====================
    
    @staticmethod
    async def start_lesson(
        user_id: PydanticObjectId,
        lesson_id: PydanticObjectId
    ) -> LessonProgress:
        """Start or resume a lesson."""
        lesson = await Lesson.get(lesson_id)
        if not lesson:
            raise ValueError("Lesson not found")
        
        # Get or create progress
        progress = await LessonProgress.find_one(
            LessonProgress.user_id == user_id,
            LessonProgress.lesson_id == lesson_id
        )
        
        if not progress:
            progress = LessonProgress(
                user_id=user_id,
                lesson_id=lesson_id,
                module_id=lesson.module_id,
                course_id=lesson.course_id,
                status="in_progress",
                started_at=datetime.utcnow(),
            )
            await progress.save()
        else:
            progress.status = "in_progress"
            progress.last_accessed_at = datetime.utcnow()
            await progress.save()
        
        return progress
    
    @staticmethod
    async def complete_lesson(
        user_id: PydanticObjectId,
        lesson_id: PydanticObjectId,
        time_spent: int = 0
    ) -> LessonProgress:
        """Mark lesson as completed."""
        progress = await LessonProgress.find_one(
            LessonProgress.user_id == user_id,
            LessonProgress.lesson_id == lesson_id
        )
        
        if not progress:
            lesson = await Lesson.get(lesson_id)
            progress = LessonProgress(
                user_id=user_id,
                lesson_id=lesson_id,
                module_id=lesson.module_id,
                course_id=lesson.course_id,
            )
        
        progress.status = "completed"
        progress.progress_percentage = 100
        progress.completed_at = datetime.utcnow()
        progress.time_spent_seconds += time_spent
        await progress.save()
        
        # Update lesson completion count
        lesson = await Lesson.get(lesson_id)
        if lesson:
            lesson.completions_count += 1
            await lesson.save()
        
        # Update module progress
        await ContentService._update_module_progress(user_id, progress.module_id)
        
        # Update course progress
        await ContentService._update_course_progress(user_id, progress.course_id)
        
        return progress
    
    @staticmethod
    async def _update_module_progress(user_id: PydanticObjectId, module_id: PydanticObjectId):
        """Update module progress based on lesson completions."""
        # Get all lessons in module
        lessons = await Lesson.find(Lesson.module_id == module_id).to_list()
        lesson_ids = [lesson.id for lesson in lessons]
        
        # Get completed lessons
        completed_progresses = await LessonProgress.find(
            LessonProgress.user_id == user_id,
            LessonProgress.module_id == module_id,
            LessonProgress.status == "completed"
        ).to_list()
        
        # Get or create module progress
        module_progress = await ModuleProgress.find_one(
            ModuleProgress.user_id == user_id,
            ModuleProgress.module_id == module_id
        )
        
        if not module_progress:
            module = await Module.get(module_id)
            module_progress = ModuleProgress(
                user_id=user_id,
                module_id=module_id,
                course_id=module.course_id,
                lessons_total=len(lessons),
            )
        
        module_progress.lessons_completed = len(completed_progresses)
        module_progress.lessons_total = len(lessons)
        
        if len(lessons) > 0:
            module_progress.progress_percentage = int((len(completed_progresses) / len(lessons)) * 100)
        
        if module_progress.progress_percentage == 100:
            module_progress.status = "completed"
            if not module_progress.completed_at:
                module_progress.completed_at = datetime.utcnow()
        elif module_progress.progress_percentage > 0:
            module_progress.status = "in_progress"
        
        await module_progress.save()
    
    @staticmethod
    async def _update_course_progress(user_id: PydanticObjectId, course_id: PydanticObjectId):
        """Update course progress based on lesson completions."""
        enrollment = await CourseEnrollment.find_one(
            CourseEnrollment.user_id == user_id,
            CourseEnrollment.course_id == course_id
        )
        
        if not enrollment:
            return
        
        # Get completed lessons count
        completed_lessons = await LessonProgress.find(
            LessonProgress.user_id == user_id,
            LessonProgress.course_id == course_id,
            LessonProgress.status == "completed"
        ).count()
        
        # Get completed modules count
        completed_modules = await ModuleProgress.find(
            ModuleProgress.user_id == user_id,
            ModuleProgress.course_id == course_id,
            ModuleProgress.status == "completed"
        ).count()
        
        enrollment.lessons_completed = completed_lessons
        enrollment.modules_completed = completed_modules
        
        if enrollment.lessons_total > 0:
            enrollment.progress_percentage = int((completed_lessons / enrollment.lessons_total) * 100)
        
        if enrollment.progress_percentage == 100:
            enrollment.status = "completed"
            if not enrollment.completed_at:
                enrollment.completed_at = datetime.utcnow()
        elif enrollment.progress_percentage > 0:
            enrollment.status = "in_progress"
            if not enrollment.started_at:
                enrollment.started_at = datetime.utcnow()
        
        await enrollment.save()
    
    @staticmethod
    async def get_lesson_progress(user_id: PydanticObjectId, lesson_id: PydanticObjectId) -> Optional[LessonProgress]:
        """Get user's progress for a specific lesson."""
        return await LessonProgress.find_one(
            LessonProgress.user_id == user_id,
            LessonProgress.lesson_id == lesson_id
        )
    
    @staticmethod
    async def get_course_progress_details(user_id: PydanticObjectId, course_id: PydanticObjectId) -> Dict[str, Any]:
        """Get detailed progress for a course."""
        enrollment = await CourseEnrollment.find_one(
            CourseEnrollment.user_id == user_id,
            CourseEnrollment.course_id == course_id
        )
        
        if not enrollment:
            return None
        
        # Get module progresses
        module_progresses = await ModuleProgress.find(
            ModuleProgress.user_id == user_id,
            ModuleProgress.course_id == course_id
        ).to_list()
        
        # Get lesson progresses
        lesson_progresses = await LessonProgress.find(
            LessonProgress.user_id == user_id,
            LessonProgress.course_id == course_id
        ).to_list()
        
        return {
            "enrollment": enrollment,
            "module_progresses": module_progresses,
            "lesson_progresses": lesson_progresses,
        }
