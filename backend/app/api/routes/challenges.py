"""
CodeQuest AI - Challenge Routes
================================
Challenge management and retrieval endpoints using MongoDB/Beanie ODM.
"""

from typing import Optional, List
from fastapi import APIRouter, Depends, HTTPException, status, Query

from app.models import User, UserRole
from app.schemas import (
    ChallengeCreate, ChallengeUpdate, ChallengeResponse,
    ChallengeListResponse, ChallengeListItem, ChallengeFilter,
    DailyChallengeResponse, HintRequest, HintResponse, APIResponse
)
from app.services import ChallengeService
from app.api.deps import get_current_user, get_optional_user, require_roles


router = APIRouter(prefix="/challenges", tags=["Challenges"])


@router.get(
    "",
    response_model=ChallengeListResponse,
    summary="Get all challenges"
)
async def get_challenges(
    page: int = Query(1, ge=1),
    per_page: int = Query(20, ge=1, le=100),
    game_mode: Optional[str] = None,
    difficulty: Optional[str] = None,
    category: Optional[str] = None,
    search: Optional[str] = None,
    sort_by: str = "created_at",
    sort_order: str = "desc",
    current_user: Optional[User] = Depends(get_optional_user),
):
    """
    Get paginated list of challenges with optional filters.
    
    - **game_mode**: Filter by game mode (code_maze, bug_hunter, etc.)
    - **difficulty**: Filter by difficulty (easy, medium, hard, expert)
    - **category**: Filter by category (loops, arrays, etc.)
    - **search**: Search in title and description
    """
    filters = ChallengeFilter(
        game_mode=game_mode,
        difficulty=difficulty,
        category=category,
        search=search,
        sort_by=sort_by,
        sort_order=sort_order,
    )
    
    challenge_service = ChallengeService()
    challenges, total = await challenge_service.get_challenges(
        filters=filters,
        page=page,
        per_page=per_page,
        user_id=str(current_user.id) if current_user else None
    )
    
    # Get solved status if user is logged in
    solved_status = {}
    if current_user and challenges:
        challenge_ids = [str(c.id) for c in challenges]
        solved_status = await challenge_service.get_user_challenge_status(
            challenge_ids, str(current_user.id)
        )
    
    # Build response
    items = []
    for challenge in challenges:
        item = ChallengeListItem(
            id=str(challenge.id),
            title=challenge.title,
            slug=challenge.slug,
            game_mode=challenge.game_mode.value,
            difficulty=challenge.difficulty.value,
            category=challenge.category.value,
            points=challenge.points,
            success_rate=challenge.stats.success_rate if challenge.stats else 0,
            is_solved=solved_status.get(str(challenge.id), False),
        )
        items.append(item)
    
    return ChallengeListResponse(
        challenges=items,
        total=total,
        page=page,
        per_page=per_page,
        pages=(total + per_page - 1) // per_page,
    )


@router.get(
    "/daily",
    response_model=DailyChallengeResponse,
    summary="Get today's daily challenge"
)
async def get_daily_challenge(
    current_user: Optional[User] = Depends(get_optional_user),
):
    """
    Get the daily challenge with bonus XP multiplier.
    """
    challenge_service = ChallengeService()
    daily = await challenge_service.get_daily_challenge()
    
    if not daily:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No daily challenge set for today"
        )
    
    # Get challenge details
    challenge = await challenge_service.get_by_id(daily.challenge_id)
    if not challenge:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Daily challenge not found"
        )
    
    # Check if user completed it
    is_completed = False
    if current_user:
        is_completed = await challenge_service.check_user_solved(
            str(challenge.id), str(current_user.id)
        )
    
    return DailyChallengeResponse(
        challenge=ChallengeResponse.model_validate(challenge),
        date=daily.date,
        bonus_multiplier=daily.bonus_multiplier,
        is_completed=is_completed,
    )


@router.get(
    "/random",
    response_model=ChallengeResponse,
    summary="Get a random challenge"
)
async def get_random_challenge(
    game_mode: Optional[str] = None,
    difficulty: Optional[str] = None,
    current_user: User = Depends(get_current_user),
):
    """
    Get a random challenge, optionally filtered by mode and difficulty.
    Excludes challenges the user has already solved.
    """
    challenge_service = ChallengeService()
    
    # Get challenges user has already solved
    from app.models import Submission, SubmissionStatus
    solved_submissions = await Submission.find(
        Submission.user_id == str(current_user.id),
        Submission.status == SubmissionStatus.ACCEPTED
    ).to_list()
    exclude_ids = list(set(s.challenge_id for s in solved_submissions))
    
    challenge = await challenge_service.get_random_challenge(
        game_mode=game_mode,
        difficulty=difficulty,
        exclude_ids=exclude_ids,
    )
    
    if not challenge:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No matching challenges found"
        )
    
    return ChallengeResponse.model_validate(challenge)


@router.get(
    "/{challenge_id}",
    response_model=ChallengeResponse,
    summary="Get challenge by ID"
)
async def get_challenge(
    challenge_id: str,
):
    """
    Get detailed information about a specific challenge.
    """
    challenge_service = ChallengeService()
    challenge = await challenge_service.get_by_id(challenge_id)
    
    if not challenge:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Challenge not found"
        )
    
    return ChallengeResponse.model_validate(challenge)


@router.get(
    "/slug/{slug}",
    response_model=ChallengeResponse,
    summary="Get challenge by slug"
)
async def get_challenge_by_slug(
    slug: str,
):
    """
    Get challenge by its URL slug.
    """
    challenge_service = ChallengeService()
    challenge = await challenge_service.get_by_slug(slug)
    
    if not challenge:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Challenge not found"
        )
    
    return ChallengeResponse.model_validate(challenge)


@router.post(
    "",
    response_model=ChallengeResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new challenge"
)
async def create_challenge(
    challenge_data: ChallengeCreate,
    current_user: User = Depends(require_roles(UserRole.ADMIN, UserRole.TEACHER)),
):
    """
    Create a new challenge. Requires admin or teacher role.
    """
    challenge_service = ChallengeService()
    
    challenge = await challenge_service.create_challenge(
        challenge_data,
        author_id=str(current_user.id)
    )
    
    return ChallengeResponse.model_validate(challenge)


@router.patch(
    "/{challenge_id}",
    response_model=ChallengeResponse,
    summary="Update a challenge"
)
async def update_challenge(
    challenge_id: str,
    update_data: ChallengeUpdate,
    current_user: User = Depends(require_roles(UserRole.ADMIN, UserRole.TEACHER)),
):
    """
    Update a challenge. Requires admin or teacher role.
    """
    challenge_service = ChallengeService()
    
    challenge = await challenge_service.update_challenge(
        challenge_id, update_data
    )
    
    if not challenge:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Challenge not found"
        )
    
    return ChallengeResponse.model_validate(challenge)


@router.delete(
    "/{challenge_id}",
    response_model=APIResponse,
    summary="Delete a challenge"
)
async def delete_challenge(
    challenge_id: str,
    current_user: User = Depends(require_roles(UserRole.ADMIN)),
):
    """
    Delete (deactivate) a challenge. Requires admin role.
    """
    challenge_service = ChallengeService()
    
    success = await challenge_service.delete_challenge(challenge_id)
    
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Challenge not found"
        )
    
    return APIResponse(
        success=True,
        message="Challenge deleted successfully"
    )


@router.post(
    "/{challenge_id}/hint",
    response_model=HintResponse,
    summary="Get a hint for a challenge"
)
async def get_hint(
    challenge_id: str,
    hint_request: HintRequest,
    current_user: User = Depends(get_current_user),
):
    """
    Get a hint for a challenge. Each hint incurs an XP penalty.
    """
    challenge_service = ChallengeService()
    
    hint_data = await challenge_service.get_hint(
        challenge_id,
        hint_request.hint_index
    )
    
    if not hint_data:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Hint not available"
        )
    
    return HintResponse(**hint_data)
