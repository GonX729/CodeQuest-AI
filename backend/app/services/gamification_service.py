"""
CodeQuest AI - Gamification Service
====================================
Business logic for XP, badges, streaks, leaderboards, and certificates.
"""

from typing import List, Optional, Dict, Any
from datetime import datetime, timedelta
import secrets
import string
from beanie import PydanticObjectId
from beanie.operators import In, Set

from app.models import (
    User,
    XPEvent,
    XPActionType,
    BadgeDefinition,
    UserBadge,
    Streak,
    GamificationLeaderboard,
    Certificate,
    LeaderboardPeriod,
    XPConfig,
    GamificationLeaderboardEntry,
)


class GamificationService:
    """Service for gamification features."""
    
    # XP Configuration
    xp_config = XPConfig()
    
    # ==================== XP System ====================
    
    @staticmethod
    async def award_xp(
        user_id: PydanticObjectId,
        action_type: XPActionType,
        xp_amount: Optional[int] = None,
        description: str = "",
        reference_type: Optional[str] = None,
        reference_id: Optional[str] = None,
        idempotency_key: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> tuple[XPEvent, bool]:
        """
        Award XP to a user for an action.
        Returns (XPEvent, level_up_occurred)
        """
        # Check idempotency
        if idempotency_key:
            existing = await XPEvent.find_one(XPEvent.idempotency_key == idempotency_key)
            if existing:
                return (existing, False)
        
        # Determine XP amount if not provided
        if xp_amount is None:
            xp_amount = GamificationService._get_default_xp_amount(action_type)
        
        # Create XP event
        xp_event = XPEvent(
            user_id=user_id,
            action_type=action_type,
            xp_amount=xp_amount,
            description=description,
            reference_type=reference_type,
            reference_id=reference_id,
            idempotency_key=idempotency_key,
            metadata=metadata or {},
        )
        await xp_event.save()
        
        # Update user's total XP and check for level up
        user = await User.get(user_id)
        if not user:
            return (xp_event, False)
        
        old_level = user.profile.level
        user.profile.xp += xp_amount
        
        # Calculate new level
        new_level = GamificationService._calculate_level(user.profile.xp)
        level_up = new_level > old_level
        user.profile.level = new_level
        
        await user.save()
        
        return (xp_event, level_up)
    
    @staticmethod
    def _get_default_xp_amount(action_type: XPActionType) -> int:
        """Get default XP amount for action type."""
        config = GamificationService.xp_config
        mapping = {
            XPActionType.LESSON_COMPLETE: config.lesson_complete,
            XPActionType.MODULE_COMPLETE: config.module_complete,
            XPActionType.COURSE_COMPLETE: config.course_complete,
            XPActionType.QUIZ_PASS: config.quiz_pass,
            XPActionType.QUIZ_PERFECT: config.quiz_perfect,
            XPActionType.CHALLENGE_COMPLETE: config.challenge_complete,
            XPActionType.CHALLENGE_FIRST_TRY: config.challenge_first_try,
            XPActionType.DAILY_LOGIN: config.daily_login,
            XPActionType.REFERRAL: config.referral,
        }
        return mapping.get(action_type, 10)
    
    @staticmethod
    def _calculate_level(total_xp: int) -> int:
        """Calculate level based on total XP."""
        # Formula: level = floor(sqrt(xp / 100))
        # Level 1: 0-99 XP
        # Level 2: 100-399 XP
        # Level 3: 400-899 XP
        # Level 4: 900-1599 XP
        # etc.
        import math
        return max(1, int(math.sqrt(total_xp / 100)) + 1)
    
    @staticmethod
    async def get_user_xp_history(
        user_id: PydanticObjectId,
        limit: int = 50
    ) -> List[XPEvent]:
        """Get user's recent XP events."""
        return await XPEvent.find(
            XPEvent.user_id == user_id
        ).sort(-XPEvent.created_at).limit(limit).to_list()
    
    @staticmethod
    async def get_xp_leaderboard(limit: int = 100) -> List[Dict[str, Any]]:
        """Get top users by XP."""
        users = await User.find().sort(-User.profile.xp).limit(limit).to_list()
        
        leaderboard = []
        for rank, user in enumerate(users, 1):
            leaderboard.append({
                "rank": rank,
                "user_id": str(user.id),
                "username": user.username,
                "display_name": user.profile.display_name,
                "avatar_url": user.profile.avatar_url,
                "xp": user.profile.xp,
                "level": user.profile.level,
            })
        
        return leaderboard
    
    # ==================== Badge System ====================
    
    @staticmethod
    async def create_badge(
        key: str,
        name: str,
        description: str,
        icon: str,
        **kwargs
    ) -> BadgeDefinition:
        """Create a new badge definition."""
        badge = BadgeDefinition(
            key=key,
            name=name,
            description=description,
            icon=icon,
            **kwargs
        )
        await badge.save()
        return badge
    
    @staticmethod
    async def award_badge(
        user_id: PydanticObjectId,
        badge_key: str,
        reason: Optional[str] = None
    ) -> Optional[UserBadge]:
        """Award a badge to a user."""
        # Check if badge exists
        badge_def = await BadgeDefinition.find_one(BadgeDefinition.key == badge_key)
        if not badge_def:
            return None
        
        # Check if user already has badge
        existing = await UserBadge.find_one(
            UserBadge.user_id == user_id,
            UserBadge.badge_key == badge_key
        )
        if existing:
            return existing
        
        # Award badge
        user_badge = UserBadge(
            user_id=user_id,
            badge_key=badge_key,
            awarded_reason=reason,
        )
        await user_badge.save()
        
        # Update badge award count
        badge_def.times_awarded += 1
        await badge_def.save()
        
        return user_badge
    
    @staticmethod
    async def get_user_badges(user_id: PydanticObjectId) -> List[Dict[str, Any]]:
        """Get all badges for a user with definitions."""
        user_badges = await UserBadge.find(UserBadge.user_id == user_id).to_list()
        
        result = []
        for ub in user_badges:
            badge_def = await BadgeDefinition.find_one(BadgeDefinition.key == ub.badge_key)
            if badge_def:
                result.append({
                    "badge": badge_def,
                    "awarded_at": ub.awarded_at,
                    "awarded_reason": ub.awarded_reason,
                    "is_showcased": ub.is_showcased,
                })
        
        return result
    
    @staticmethod
    async def get_all_badges() -> List[BadgeDefinition]:
        """Get all badge definitions."""
        return await BadgeDefinition.find(BadgeDefinition.is_active == True).to_list()
    
    @staticmethod
    async def check_and_award_badges(user_id: PydanticObjectId):
        """Check all badge criteria and award applicable badges."""
        user = await User.get(user_id)
        if not user:
            return
        
        # Get user stats
        xp_events = await XPEvent.find(XPEvent.user_id == user_id).to_list()
        user_badges = await UserBadge.find(UserBadge.user_id == user_id).to_list()
        awarded_keys = {ub.badge_key for ub in user_badges}
        
        # Get all active badges
        all_badges = await BadgeDefinition.find(
            BadgeDefinition.is_active == True,
            BadgeDefinition.rule_type == "auto"
        ).to_list()
        
        # Check each badge's criteria
        for badge in all_badges:
            if badge.key in awarded_keys:
                continue  # Already has this badge
            
            if await GamificationService._check_badge_criteria(user, badge, xp_events):
                await GamificationService.award_badge(user_id, badge.key)
    
    @staticmethod
    async def _check_badge_criteria(user: User, badge: BadgeDefinition, xp_events: List[XPEvent]) -> bool:
        """Check if user meets badge criteria."""
        config = badge.rule_config
        rule_type = config.get("type")
        
        if rule_type == "xp_milestone":
            required_xp = config.get("xp", 0)
            return user.profile.xp >= required_xp
        
        elif rule_type == "level_milestone":
            required_level = config.get("level", 0)
            return user.profile.level >= required_level
        
        elif rule_type == "streak":
            streak = await Streak.find_one(Streak.user_id == user.id)
            required_days = config.get("days", 0)
            return streak and streak.current_streak >= required_days
        
        elif rule_type == "lessons_completed":
            from app.models import LessonProgress
            count = await LessonProgress.find(
                LessonProgress.user_id == user.id,
                LessonProgress.status == "completed"
            ).count()
            return count >= config.get("count", 0)
        
        elif rule_type == "perfect_quizzes":
            from app.models import LessonProgress
            perfect_count = await LessonProgress.find(
                LessonProgress.user_id == user.id,
                LessonProgress.quiz_score == LessonProgress.quiz_max_score
            ).count()
            return perfect_count >= config.get("count", 0)
        
        return False
    
    # ==================== Streak System ====================
    
    @staticmethod
    async def update_streak(user_id: PydanticObjectId) -> Streak:
        """Update user's streak based on today's activity."""
        # Get or create streak
        streak = await Streak.find_one(Streak.user_id == user_id)
        if not streak:
            streak = Streak(user_id=user_id)
        
        # Update streak
        now = datetime.utcnow()
        streak_continued, new_streak = streak.update_streak(now)
        
        await streak.save()
        
        # Award XP for streak milestones
        if new_streak in [7, 30, 100, 365] and new_streak not in streak.milestones_achieved:
            streak.milestones_achieved.append(new_streak)
            await streak.save()
            
            # Award milestone XP
            xp_amounts = {7: 100, 30: 500, 100: 2000, 365: 10000}
            await GamificationService.award_xp(
                user_id,
                XPActionType.STREAK_MILESTONE,
                xp_amount=xp_amounts.get(new_streak, 0),
                description=f"{new_streak}-day streak milestone!",
            )
        
        return streak
    
    @staticmethod
    async def get_streak(user_id: PydanticObjectId) -> Optional[Streak]:
        """Get user's streak."""
        return await Streak.find_one(Streak.user_id == user_id)
    
    # ==================== Leaderboard System ====================
    
    @staticmethod
    async def compute_leaderboard(period: LeaderboardPeriod) -> GamificationLeaderboard:
        """Compute and cache leaderboard for a period."""
        now = datetime.utcnow()
        
        # Determine period boundaries
        if period == LeaderboardPeriod.DAILY:
            period_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
            period_end = period_start + timedelta(days=1)
        elif period == LeaderboardPeriod.WEEKLY:
            days_since_monday = now.weekday()
            period_start = (now - timedelta(days=days_since_monday)).replace(hour=0, minute=0, second=0, microsecond=0)
            period_end = period_start + timedelta(days=7)
        elif period == LeaderboardPeriod.MONTHLY:
            period_start = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
            next_month = period_start + timedelta(days=32)
            period_end = next_month.replace(day=1)
        else:  # ALL_TIME
            period_start = datetime(2020, 1, 1)
            period_end = now + timedelta(days=365)
        
        # Get XP events in period
        if period == LeaderboardPeriod.ALL_TIME:
            # Use user's total XP
            users = await User.find().sort(-User.profile.xp).limit(100).to_list()
            entries = [
                GamificationLeaderboardEntry(
                    user_id=str(user.id),
                    username=user.username,
                    display_name=user.profile.display_name,
                    avatar_url=user.profile.avatar_url,
                    xp=user.profile.xp,
                    level=user.profile.level,
                    rank=rank
                )
                for rank, user in enumerate(users, 1)
            ]
        else:
            # Aggregate XP for period
            xp_events = await XPEvent.find(
                XPEvent.created_at >= period_start,
                XPEvent.created_at < period_end
            ).to_list()
            
            # Sum XP by user
            user_xp_map = {}
            for event in xp_events:
                user_id = str(event.user_id)
                user_xp_map[user_id] = user_xp_map.get(user_id, 0) + event.xp_amount
            
            # Sort and get top users
            sorted_users = sorted(user_xp_map.items(), key=lambda x: x[1], reverse=True)[:100]
            
            # Build entries
            entries = []
            for rank, (user_id_str, xp) in enumerate(sorted_users, 1):
                user = await User.get(PydanticObjectId(user_id_str))
                if user:
                    entries.append(
                        GamificationLeaderboardEntry(
                            user_id=user_id_str,
                            username=user.username,
                            display_name=user.profile.display_name,
                            avatar_url=user.profile.avatar_url,
                            xp=xp,
                            level=user.profile.level,
                            rank=rank
                        )
                    )
        
        # Save or update leaderboard
        leaderboard = await GamificationLeaderboard.find_one(
            GamificationLeaderboard.period == period,
            GamificationLeaderboard.period_start == period_start
        )
        
        if not leaderboard:
            leaderboard = GamificationLeaderboard(
                period=period,
                period_start=period_start,
                period_end=period_end,
                entries=entries,
                total_users=len(entries),
            )
        else:
            leaderboard.entries = entries
            leaderboard.total_users = len(entries)
            leaderboard.computed_at = now
        
        await leaderboard.save()
        return leaderboard
    
    @staticmethod
    async def get_leaderboard(period: LeaderboardPeriod, force_recompute: bool = False) -> GamificationLeaderboard:
        """Get leaderboard for a period, computing if needed."""
        now = datetime.utcnow()
        
        # Determine period start
        if period == LeaderboardPeriod.DAILY:
            period_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
        elif period == LeaderboardPeriod.WEEKLY:
            days_since_monday = now.weekday()
            period_start = (now - timedelta(days=days_since_monday)).replace(hour=0, minute=0, second=0, microsecond=0)
        elif period == LeaderboardPeriod.MONTHLY:
            period_start = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        else:  # ALL_TIME
            period_start = datetime(2020, 1, 1)
        
        # Try to get cached leaderboard
        if not force_recompute:
            leaderboard = await GamificationLeaderboard.find_one(
                GamificationLeaderboard.period == period,
                GamificationLeaderboard.period_start == period_start
            )
            
            # Check if recent enough (within 1 hour for non-all-time)
            if leaderboard:
                age = (now - leaderboard.computed_at).total_seconds()
                if period == LeaderboardPeriod.ALL_TIME and age < 3600:  # 1 hour
                    return leaderboard
                elif age < 1800:  # 30 minutes for other periods
                    return leaderboard
        
        # Compute new leaderboard
        return await GamificationService.compute_leaderboard(period)
    
    # ==================== Certificate System ====================
    
    @staticmethod
    async def issue_certificate(
        user_id: PydanticObjectId,
        course_id: PydanticObjectId,
    ) -> Optional[Certificate]:
        """Issue a certificate for course completion."""
        # Check if already issued
        existing = await Certificate.find_one(
            Certificate.user_id == user_id,
            Certificate.course_id == course_id
        )
        if existing:
            return existing
        
        # Get user and course
        from app.models import User, Course
        user = await User.get(user_id)
        course = await Course.get(course_id)
        
        if not user or not course:
            return None
        
        # Generate unique code
        code = GamificationService._generate_certificate_code()
        
        # Create certificate
        certificate = Certificate(
            user_id=user_id,
            course_id=course_id,
            certificate_code=code,
            full_name=user.profile.display_name or user.username,
            course_title=course.title,
        )
        await certificate.save()
        
        return certificate
    
    @staticmethod
    def _generate_certificate_code() -> str:
        """Generate a unique certificate verification code."""
        chars = string.ascii_uppercase + string.digits
        return ''.join(secrets.choice(chars) for _ in range(12))
    
    @staticmethod
    async def verify_certificate(code: str) -> Optional[Certificate]:
        """Verify a certificate by code."""
        certificate = await Certificate.find_one(Certificate.certificate_code == code)
        if certificate:
            certificate.verified_count += 1
            await certificate.save()
        return certificate
    
    @staticmethod
    async def get_user_certificates(user_id: PydanticObjectId) -> List[Certificate]:
        """Get all certificates for a user."""
        return await Certificate.find(Certificate.user_id == user_id).to_list()
