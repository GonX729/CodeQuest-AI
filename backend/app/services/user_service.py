"""
CodeQuest AI - User Service
============================
Business logic for user management using MongoDB/Beanie ODM.
"""

from datetime import datetime
from typing import Optional, List
import re

from beanie import PydanticObjectId
from beanie.operators import RegEx

from app.core.security import get_password_hash, verify_password, create_token_pair
from app.models import User, UserProfile, UserRole, SkillLevel
from app.schemas import (
    UserCreate, UserUpdate, UserResponse, ProfileUpdate,
    AuthResponse, Token
)


class UserService:
    """Service for user-related operations using MongoDB."""
    
    def __init__(self):
        """Initialize UserService. No database session needed with Beanie."""
        pass
    
    # ========================
    # User CRUD
    # ========================
    
    async def create_user(self, user_data: UserCreate) -> User:
        """
        Create a new user with embedded profile.
        
        Args:
            user_data: User registration data
            
        Returns:
            Created user instance
            
        Raises:
            ValueError: If email or username already exists
        """
        # Check for existing email
        existing_email = await self.get_by_email(user_data.email)
        if existing_email:
            raise ValueError("Email already registered")
        
        # Check for existing username
        existing_username = await self.get_by_username(user_data.username)
        if existing_username:
            raise ValueError("Username already taken")
        
        # Create user with embedded profile
        user = User(
            email=user_data.email,
            username=user_data.username.lower(),
            hashed_password=get_password_hash(user_data.password),
            is_active=True,
            is_verified=False,
            role=UserRole.STUDENT,
            profile=UserProfile(
                display_name=user_data.username,
                skill_level=SkillLevel.BEGINNER,
            ),
        )
        
        await user.insert()
        return user
    
    async def get_by_id(self, user_id: str) -> Optional[User]:
        """Get user by ID."""
        try:
            # Try to parse as ObjectId
            obj_id = PydanticObjectId(user_id)
            return await User.get(obj_id)
        except Exception:
            # If not a valid ObjectId, return None
            return None
    
    async def get_by_email(self, email: str) -> Optional[User]:
        """Get user by email."""
        return await User.find_one(User.email == email)
    
    async def get_by_username(self, username: str) -> Optional[User]:
        """Get user by username (case-insensitive)."""
        return await User.find_one(User.username == username.lower())
    
    async def update_user(self, user_id: str, user_data: UserUpdate) -> Optional[User]:
        """Update user information."""
        user = await self.get_by_id(user_id)
        if not user:
            return None
        
        update_data = user_data.model_dump(exclude_unset=True)
        
        # Check for duplicate email
        if "email" in update_data and update_data["email"] != user.email:
            existing = await self.get_by_email(update_data["email"])
            if existing:
                raise ValueError("Email already in use")
        
        # Check for duplicate username
        if "username" in update_data and update_data["username"] != user.username:
            existing = await self.get_by_username(update_data["username"])
            if existing:
                raise ValueError("Username already taken")
            update_data["username"] = update_data["username"].lower()
        
        # Update fields
        for field, value in update_data.items():
            setattr(user, field, value)
        
        user.updated_at = datetime.utcnow()
        await user.save()
        return user
    
    async def delete_user(self, user_id: str) -> bool:
        """Delete a user (soft delete by deactivating)."""
        user = await self.get_by_id(user_id)
        if not user:
            return False
        
        user.is_active = False
        user.updated_at = datetime.utcnow()
        await user.save()
        return True
    
    async def hard_delete_user(self, user_id: str) -> bool:
        """Permanently delete a user."""
        user = await self.get_by_id(user_id)
        if not user:
            return False
        
        await user.delete()
        return True
    
    # ========================
    # Authentication
    # ========================
    
    async def authenticate(self, email: str, password: str) -> Optional[User]:
        """
        Authenticate user by email and password.
        
        Returns:
            User if credentials valid, None otherwise
        """
        user = await self.get_by_email(email)
        if not user:
            return None
        
        if not verify_password(password, user.hashed_password):
            return None
        
        if not user.is_active:
            return None
        
        # Update last login
        user.last_login = datetime.utcnow()
        await user.save()
        
        return user
    
    async def login(self, email: str, password: str) -> Optional[AuthResponse]:
        """
        Authenticate and return tokens.
        
        Returns:
            AuthResponse with user and tokens
        """
        user = await self.authenticate(email, password)
        if not user:
            return None
        
        tokens = create_token_pair(
            str(user.id),
            additional_claims={"role": user.role.value}
        )
        
        return AuthResponse(
            user=UserResponse.model_validate(user),
            tokens=Token(
                access_token=tokens.access_token,
                refresh_token=tokens.refresh_token,
                expires_in=tokens.expires_in,
            )
        )
    
    async def change_password(
        self,
        user_id: str,
        current_password: str,
        new_password: str
    ) -> bool:
        """Change user's password."""
        user = await self.get_by_id(user_id)
        if not user:
            return False
        
        if not verify_password(current_password, user.hashed_password):
            return False
        
        user.hashed_password = get_password_hash(new_password)
        user.updated_at = datetime.utcnow()
        await user.save()
        return True
    
    # ========================
    # Profile Management
    # ========================
    
    async def update_profile(
        self,
        user_id: str,
        profile_data: ProfileUpdate
    ) -> Optional[UserProfile]:
        """Update user's embedded profile."""
        user = await self.get_by_id(user_id)
        if not user:
            return None
        
        update_data = profile_data.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(user.profile, field, value)
        
        user.updated_at = datetime.utcnow()
        await user.save()
        return user.profile
    
    async def add_xp(self, user_id: str, xp_amount: int) -> dict:
        """
        Add XP to user and handle level ups.
        
        Returns:
            Dict with new XP, level, and level_up flag
        """
        user = await self.get_by_id(user_id)
        if not user:
            raise ValueError("User not found")
        
        old_level = user.profile.level
        leveled_up = user.add_xp(xp_amount)
        
        await user.save()
        
        return {
            "xp": user.profile.xp,
            "level": user.profile.level,
            "level_up": leveled_up,
            "xp_for_next_level": user.profile.xp_for_next_level,
        }
    
    async def update_streak(self, user_id: str) -> int:
        """Update user's daily streak."""
        user = await self.get_by_id(user_id)
        if not user:
            return 0
        
        user.update_streak()
        await user.save()
        
        return user.profile.streak_days
    
    # ========================
    # Queries
    # ========================
    
    async def get_users(
        self,
        page: int = 1,
        per_page: int = 20,
        search: Optional[str] = None,
        is_active: Optional[bool] = None
    ) -> tuple[List[User], int]:
        """Get paginated list of users."""
        # Build query
        query = User.find()
        
        if is_active is not None:
            query = query.find(User.is_active == is_active)
        
        if search:
            # Case-insensitive regex search on username or email
            search_regex = re.compile(re.escape(search), re.IGNORECASE)
            query = query.find(
                {"$or": [
                    {"username": {"$regex": search_regex}},
                    {"email": {"$regex": search_regex}}
                ]}
            )
        
        # Get total count
        total = await query.count()
        
        # Get paginated results
        users = await query.skip((page - 1) * per_page).limit(per_page).to_list()
        
        return users, total
    
    async def get_user_stats(self, user_id: str) -> dict:
        """Get comprehensive user statistics."""
        user = await self.get_by_id(user_id)
        if not user:
            raise ValueError("User not found")
        
        profile = user.profile
        
        return {
            "xp": profile.xp,
            "level": profile.level,
            "rating": profile.rating,
            "global_rank": profile.global_rank,
            "streak_days": profile.streak_days,
            "longest_streak": profile.longest_streak,
            "total_challenges": profile.total_challenges,
            "challenges_won": profile.challenges_won,
            "total_matches": profile.total_matches,
            "matches_won": profile.matches_won,
            "win_rate": profile.win_rate,
            "total_coding_time": profile.total_coding_time,
            "average_solve_time": profile.average_solve_time,
            "skill_level": profile.skill_level.value,
        }
    
    async def get_top_users(
        self,
        limit: int = 10,
        sort_by: str = "xp"
    ) -> List[User]:
        """Get top users by specified metric."""
        sort_field = f"profile.{sort_by}" if sort_by != "rating" else "profile.rating"
        
        users = await User.find(
            User.is_active == True
        ).sort(
            [(sort_field, -1)]
        ).limit(limit).to_list()
        
        return users
    
    async def award_badge(
        self,
        user_id: str,
        badge_id: str,
        badge_name: str
    ) -> bool:
        """Award a badge to user."""
        user = await self.get_by_id(user_id)
        if not user:
            return False
        
        # Check if already has badge
        if user.has_badge(badge_id):
            return False
        
        user.add_badge(badge_id, badge_name)
        await user.save()
        return True

