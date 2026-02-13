"""
CodeQuest AI - MongoDB Database Configuration
===============================================
Async MongoDB connection using Motor + Beanie ODM.
Production-grade setup with connection pooling and lifecycle management.
"""

from typing import Optional
from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase
from beanie import init_beanie
import logging

from app.core.config import settings

logger = logging.getLogger(__name__)


class MongoDB:
    """MongoDB connection manager with singleton pattern."""
    
    client: Optional[AsyncIOMotorClient] = None
    database: Optional[AsyncIOMotorDatabase] = None
    
    @classmethod
    async def connect(cls) -> None:
        """
        Initialize MongoDB connection with Motor client.
        Sets up connection pooling and initializes Beanie ODM.
        """
        try:
            # Create Motor client with connection pooling
            cls.client = AsyncIOMotorClient(
                settings.mongodb_url,
                maxPoolSize=settings.mongodb_pool_size,
                minPoolSize=settings.mongodb_min_pool_size,
                maxIdleTimeMS=settings.mongodb_max_idle_time_ms,
                serverSelectionTimeoutMS=5000,
                connectTimeoutMS=10000,
                retryWrites=True,
                w="majority",  # Write concern for data durability
            )
            
            # Get database instance
            cls.database = cls.client[settings.mongodb_database]
            
            # Test connection
            await cls.client.admin.command('ping')
            logger.info(f"✅ Connected to MongoDB: {settings.mongodb_database}")
            
            # Initialize Beanie with document models
            # Import here to avoid circular imports
            from app.models import (
                User,
                Challenge,
                Submission,
                Badge,
                Match,
                UserProgress,
                LearningPath,
                DailyChallenge,
                Leaderboard,
                Tournament,
                Course,
                Module,
                Lesson,
                LessonProgress,
                ModuleProgress,
                CourseEnrollment,
                XPEvent,
                BadgeDefinition,
                UserBadge,
                Streak,
                GamificationLeaderboard,
                Certificate,
            )
            
            await init_beanie(
                database=cls.database,
                document_models=[
                    User,
                    Challenge,
                    Submission,
                    Badge,
                    Match,
                    UserProgress,
                    LearningPath,
                    DailyChallenge,
                    Leaderboard,
                    Tournament,
                    Course,
                    Module,
                    Lesson,
                    LessonProgress,
                    ModuleProgress,
                    CourseEnrollment,
                    XPEvent,
                    BadgeDefinition,
                    UserBadge,
                    Streak,
                    GamificationLeaderboard,
                    Certificate,
                ],
                allow_index_dropping=True,
            )
            
            logger.info("✅ Beanie ODM initialized with all document models")
            
            # Create indexes
            await cls._create_indexes()
            
        except Exception as e:
            logger.error(f"❌ Failed to connect to MongoDB: {e}")
            raise
    
    @classmethod
    async def disconnect(cls) -> None:
        """Close MongoDB connection gracefully."""
        if cls.client:
            cls.client.close()
            cls.client = None
            cls.database = None
            logger.info("🔌 Disconnected from MongoDB")
    
    @classmethod
    async def _create_indexes(cls) -> None:
        """
        Create database indexes for optimal query performance.
        Indexes are idempotent - safe to run multiple times.
        """
        if cls.database is None:
            return
        
        try:
            # Note: Beanie will handle index creation automatically
            # during init_beanie, so we skip manual index creation
            logger.info("✅ Index creation delegated to Beanie ODM")
            
        except Exception as e:
            logger.warning(f"⚠️ Index creation warning: {e}")
    
    @classmethod
    def get_database(cls) -> AsyncIOMotorDatabase:
        """Get the database instance."""
        if cls.database is None:
            raise RuntimeError("Database not initialized. Call connect() first.")
        return cls.database
    
    @classmethod
    def get_client(cls) -> AsyncIOMotorClient:
        """Get the Motor client instance."""
        if not cls.client:
            raise RuntimeError("MongoDB client not initialized. Call connect() first.")
        return cls.client


# Database dependency for FastAPI
async def get_db() -> AsyncIOMotorDatabase:
    """
    FastAPI dependency to get database instance.
    Use this in route handlers for database access.
    """
    return MongoDB.get_database()


# Lifecycle functions for FastAPI app
async def init_db() -> None:
    """Initialize database connection on app startup."""
    await MongoDB.connect()


async def close_db() -> None:
    """Close database connection on app shutdown."""
    await MongoDB.disconnect()
