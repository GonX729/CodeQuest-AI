"""
CodeQuest AI - API Routes
==========================
Router configuration and exports.
"""

from fastapi import APIRouter

from app.api.routes import auth, users, challenges, submissions, content, gamification, games


# Create main API router
api_router = APIRouter(prefix="/api/v1")

# Include all route modules
api_router.include_router(auth.router)
api_router.include_router(users.router)
api_router.include_router(challenges.router)
api_router.include_router(submissions.router)
api_router.include_router(content.router)
api_router.include_router(gamification.router)
api_router.include_router(games.router)


__all__ = ["api_router"]
