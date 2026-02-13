"""
CodeQuest AI - User Routes
===========================
User profile and management endpoints using MongoDB/Beanie ODM.
"""

from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query

from app.models import User, UserRole
from app.schemas import (
    UserResponse, UserUpdate, UserListResponse, UserPublicResponse,
    ProfileUpdate, ProfileResponse, ProfileStats,
    UserBadgeResponse, UserGameStats, APIResponse
)
from app.services import UserService
from app.api.deps import get_current_user, require_roles


router = APIRouter(prefix="/users", tags=["Users"])


@router.get(
    "/me",
    response_model=UserResponse,
    summary="Get current user profile"
)
async def get_current_user_profile(
    current_user: User = Depends(get_current_user)
):
    """
    Get the currently authenticated user's full profile.
    """
    return UserResponse.model_validate(current_user)


@router.patch(
    "/me",
    response_model=UserResponse,
    summary="Update current user"
)
async def update_current_user(
    update_data: UserUpdate,
    current_user: User = Depends(get_current_user),
):
    """
    Update the current user's account information.
    """
    user_service = UserService()
    
    try:
        updated_user = await user_service.update_user(
            str(current_user.id), update_data
        )
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    
    return UserResponse.model_validate(updated_user)


@router.patch(
    "/me/profile",
    response_model=ProfileResponse,
    summary="Update user profile"
)
async def update_profile(
    profile_data: ProfileUpdate,
    current_user: User = Depends(get_current_user),
):
    """
    Update the current user's profile information.
    """
    user_service = UserService()
    
    profile = await user_service.update_profile(
        str(current_user.id), profile_data
    )
    
    if not profile:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Profile not found"
        )
    
    return ProfileResponse.model_validate(profile)


@router.get(
    "/me/stats",
    response_model=UserGameStats,
    summary="Get current user's game statistics"
)
async def get_my_stats(
    current_user: User = Depends(get_current_user),
):
    """
    Get comprehensive gaming statistics for the current user.
    """
    user_service = UserService()
    
    try:
        stats = await user_service.get_user_stats(str(current_user.id))
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User stats not found"
        )
    
    # Calculate favorite language from submissions
    from app.models import Submission
    submissions = await Submission.find(
        Submission.user_id == str(current_user.id)
    ).to_list()
    
    # Calculate favorite language
    language_counts: dict[str, int] = {}
    for s in submissions:
        language_counts[s.language] = language_counts.get(s.language, 0) + 1
    favorite_language = max(language_counts, key=language_counts.get) if language_counts else "python"
    
    # Get badges earned count from profile
    badges_earned = len(current_user.profile.badges) if current_user.profile and hasattr(current_user.profile, 'badges') and current_user.profile.badges else 0
    
    return UserGameStats(
        **stats,
        favorite_language=favorite_language,
        strongest_category=stats.get("strongest_category", "loops"),
        badges_earned=badges_earned,
    )


@router.get(
    "/me/badges",
    response_model=list[UserBadgeResponse],
    summary="Get current user's badges"
)
async def get_my_badges(
    current_user: User = Depends(get_current_user),
):
    """
    Get all badges earned by the current user.
    """
    # Return badges from embedded profile if available
    if current_user.profile and current_user.profile.badges:
        return [
            UserBadgeResponse(
                badge_id=badge.badge_id,
                earned_at=badge.earned_at,
            )
            for badge in current_user.profile.badges
        ]
    return []


@router.get(
    "/{user_id}",
    response_model=UserPublicResponse,
    summary="Get user public profile"
)
async def get_user_profile(
    user_id: str,
):
    """
    Get a user's public profile information.
    """
    user_service = UserService()
    user = await user_service.get_by_id(user_id)
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    return UserPublicResponse(
        id=str(user.id),
        username=user.username,
        display_name=user.profile.display_name if user.profile else None,
        avatar_url=user.profile.avatar_url if user.profile else None,
        level=user.profile.level if user.profile else 1,
        rating=user.profile.rating if user.profile else 1000,
        total_challenges=user.profile.total_challenges if user.profile else 0,
    )


@router.get(
    "/username/{username}",
    response_model=UserPublicResponse,
    summary="Get user by username"
)
async def get_user_by_username(
    username: str,
):
    """
    Get a user's public profile by username.
    """
    user_service = UserService()
    user = await user_service.get_by_username(username)
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    return UserPublicResponse(
        id=str(user.id),
        username=user.username,
        display_name=user.profile.display_name if user.profile else None,
        avatar_url=user.profile.avatar_url if user.profile else None,
        level=user.profile.level if user.profile else 1,
        rating=user.profile.rating if user.profile else 1000,
        total_challenges=user.profile.total_challenges if user.profile else 0,
    )


# ========================
# Admin Routes
# ========================

@router.get(
    "",
    response_model=UserListResponse,
    summary="List all users (admin)"
)
async def list_users(
    page: int = Query(1, ge=1),
    per_page: int = Query(20, ge=1, le=100),
    search: Optional[str] = None,
    current_user: User = Depends(require_roles(UserRole.ADMIN)),
):
    """
    Get paginated list of all users. Requires admin role.
    """
    user_service = UserService()
    users, total = await user_service.get_users(
        page=page,
        per_page=per_page,
        search=search,
    )
    
    items = [
        UserPublicResponse(
            id=str(user.id),
            username=user.username,
            display_name=user.profile.display_name if user.profile else None,
            avatar_url=user.profile.avatar_url if user.profile else None,
            level=user.profile.level if user.profile else 1,
            rating=user.profile.rating if user.profile else 1000,
            total_challenges=user.profile.total_challenges if user.profile else 0,
        )
        for user in users
    ]
    
    return UserListResponse(
        users=items,
        total=total,
        page=page,
        per_page=per_page,
        pages=(total + per_page - 1) // per_page,
    )


@router.delete(
    "/{user_id}",
    response_model=APIResponse,
    summary="Delete user (admin)"
)
async def delete_user(
    user_id: str,
    current_user: User = Depends(require_roles(UserRole.ADMIN)),
):
    """
    Delete (deactivate) a user account. Requires admin role.
    """
    if user_id == str(current_user.id):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot delete your own account"
        )
    
    user_service = UserService()
    success = await user_service.delete_user(user_id)
    
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    return APIResponse(
        success=True,
        message="User deleted successfully"
    )
