"""
CodeQuest AI - Gamification API Routes
=======================================
Endpoints for XP, badges, streaks, leaderboards, and certificates.
"""

from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query
from beanie import PydanticObjectId

from app.api.deps import get_current_user, get_current_admin_user
from app.models import User, LeaderboardPeriod
from app.services.gamification_service import GamificationService
from app.schemas.gamification import (
    XPEventResponse,
    BadgeDefinitionCreate,
    BadgeDefinitionResponse,
    UserBadgeResponse,
    StreakResponse,
    LeaderboardResponse,
    CertificateResponse,
)

router = APIRouter(prefix="/gamification", tags=["Gamification"])


# ==================== XP Endpoints ====================

@router.get("/xp/history", response_model=List[XPEventResponse])
async def get_xp_history(
    limit: int = Query(50, ge=1, le=200),
    current_user: User = Depends(get_current_user)
):
    """Get XP history for current user."""
    events = await GamificationService.get_user_xp_history(current_user.id, limit=limit)
    return events


@router.get("/xp/leaderboard")
async def get_xp_leaderboard(
    limit: int = Query(100, ge=1, le=500),
):
    """Get XP leaderboard (top users by total XP)."""
    leaderboard = await GamificationService.get_xp_leaderboard(limit=limit)
    return {"leaderboard": leaderboard}


# ==================== Badge Endpoints ====================

@router.post("/badges", response_model=BadgeDefinitionResponse, status_code=status.HTTP_201_CREATED)
async def create_badge(
    badge_data: BadgeDefinitionCreate,
    current_user: User = Depends(get_current_admin_user)
):
    """Create a new badge definition (Admin only)."""
    try:
        badge = await GamificationService.create_badge(
            key=badge_data.key,
            name=badge_data.name,
            description=badge_data.description,
            icon=badge_data.icon,
            image_url=badge_data.image_url,
            color=badge_data.color,
            category=badge_data.category,
            rarity=badge_data.rarity,
            rule_type=badge_data.rule_type,
            rule_config=badge_data.rule_config,
            is_secret=badge_data.is_secret,
        )
        return badge
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/badges", response_model=List[BadgeDefinitionResponse])
async def list_all_badges():
    """Get all badge definitions."""
    badges = await GamificationService.get_all_badges()
    return badges


@router.get("/badges/me", response_model=List[UserBadgeResponse])
async def get_my_badges(current_user: User = Depends(get_current_user)):
    """Get all badges for current user."""
    badges = await GamificationService.get_user_badges(current_user.id)
    return badges


@router.get("/badges/user/{user_id}", response_model=List[UserBadgeResponse])
async def get_user_badges(user_id: str):
    """Get all badges for a specific user."""
    badges = await GamificationService.get_user_badges(PydanticObjectId(user_id))
    return badges


@router.post("/badges/{badge_key}/award")
async def award_badge_to_user(
    badge_key: str,
    user_id: str,
    reason: Optional[str] = None,
    current_user: User = Depends(get_current_admin_user)
):
    """Manually award a badge to a user (Admin only)."""
    badge = await GamificationService.award_badge(
        user_id=PydanticObjectId(user_id),
        badge_key=badge_key,
        reason=reason
    )
    if not badge:
        raise HTTPException(status_code=404, detail="Badge not found or already awarded")
    return {"success": True, "badge": badge}


@router.post("/badges/check")
async def check_badges(current_user: User = Depends(get_current_user)):
    """Check and award applicable badges for current user."""
    await GamificationService.check_and_award_badges(current_user.id)
    return {"success": True, "message": "Badges checked and awarded"}


# ==================== Streak Endpoints ====================

@router.get("/streak/me", response_model=StreakResponse)
async def get_my_streak(current_user: User = Depends(get_current_user)):
    """Get streak for current user."""
    streak = await GamificationService.get_streak(current_user.id)
    if not streak:
        # Create new streak
        streak = await GamificationService.update_streak(current_user.id)
    return streak


@router.get("/streak/{user_id}", response_model=StreakResponse)
async def get_user_streak(user_id: str):
    """Get streak for a specific user."""
    streak = await GamificationService.get_streak(PydanticObjectId(user_id))
    if not streak:
        raise HTTPException(status_code=404, detail="Streak not found")
    return streak


@router.post("/streak/update", response_model=StreakResponse)
async def update_my_streak(current_user: User = Depends(get_current_user)):
    """Update streak for current user (called on daily activity)."""
    streak = await GamificationService.update_streak(current_user.id)
    return streak


# ==================== Leaderboard Endpoints ====================

@router.get("/leaderboard/{period}", response_model=LeaderboardResponse)
async def get_leaderboard(
    period: LeaderboardPeriod,
    force_refresh: bool = Query(False)
):
    """
    Get leaderboard for a specific period.
    
    Periods:
    - daily: Today's leaderboard
    - weekly: This week's leaderboard
    - monthly: This month's leaderboard
    - all_time: All-time leaderboard
    """
    leaderboard = await GamificationService.get_leaderboard(
        period=period,
        force_recompute=force_refresh
    )
    return leaderboard


@router.post("/leaderboard/{period}/compute")
async def compute_leaderboard(
    period: LeaderboardPeriod,
    current_user: User = Depends(get_current_admin_user)
):
    """Manually trigger leaderboard computation (Admin only)."""
    leaderboard = await GamificationService.compute_leaderboard(period)
    return {
        "success": True,
        "period": period,
        "total_users": leaderboard.total_users,
        "computed_at": leaderboard.computed_at
    }


# ==================== Certificate Endpoints ====================

@router.post("/certificates/issue")
async def issue_certificate(
    course_id: str,
    current_user: User = Depends(get_current_user)
):
    """Issue a certificate for course completion."""
    # Check if course is completed
    from app.services.content_service import ContentService
    enrollment = await ContentService.get_enrollment(
        user_id=current_user.id,
        course_id=PydanticObjectId(course_id)
    )
    
    if not enrollment or enrollment.status != "completed":
        raise HTTPException(
            status_code=400,
            detail="Course must be completed before issuing certificate"
        )
    
    certificate = await GamificationService.issue_certificate(
        user_id=current_user.id,
        course_id=PydanticObjectId(course_id)
    )
    
    if not certificate:
        raise HTTPException(status_code=500, detail="Failed to issue certificate")
    
    # Update enrollment
    enrollment.certificate_issued = True
    enrollment.certificate_id = str(certificate.id)
    enrollment.certificate_issued_at = certificate.issued_at
    await enrollment.save()
    
    # Award completion XP
    await GamificationService.award_xp(
        user_id=current_user.id,
        action_type="COURSE_COMPLETE",
        description=f"Completed course: {certificate.course_title}",
        reference_type="course",
        reference_id=course_id,
        idempotency_key=f"course_complete_{current_user.id}_{course_id}"
    )
    
    return certificate


@router.get("/certificates/me", response_model=List[CertificateResponse])
async def get_my_certificates(current_user: User = Depends(get_current_user)):
    """Get all certificates for current user."""
    certificates = await GamificationService.get_user_certificates(current_user.id)
    return certificates


@router.get("/certificates/verify/{code}", response_model=CertificateResponse)
async def verify_certificate(code: str):
    """Verify a certificate by its code."""
    certificate = await GamificationService.verify_certificate(code)
    if not certificate:
        raise HTTPException(status_code=404, detail="Certificate not found")
    return certificate


@router.get("/certificates/{certificate_id}", response_model=CertificateResponse)
async def get_certificate(certificate_id: str):
    """Get certificate by ID."""
    from app.models import Certificate
    certificate = await Certificate.get(PydanticObjectId(certificate_id))
    if not certificate:
        raise HTTPException(status_code=404, detail="Certificate not found")
    return certificate
