"""
CodeQuest AI - Challenge Service
=================================
Business logic for challenge management using MongoDB/Beanie ODM.
"""

from datetime import datetime, date
from typing import Optional, List
import re
import random

from beanie import PydanticObjectId
from beanie.odm.operators.find.comparison import In, NotIn

from app.models import (
    Challenge, DailyChallenge, Submission,
    GameMode, Difficulty, ChallengeCategory, SubmissionStatus,
    TestCase
)
from app.schemas import (
    ChallengeCreate, ChallengeUpdate, ChallengeFilter,
    ChallengeListItem
)


class ChallengeService:
    """Service for challenge-related operations using MongoDB."""
    
    def __init__(self):
        """Initialize ChallengeService. No database session needed with Beanie."""
        pass
    
    # ========================
    # Challenge CRUD
    # ========================
    
    async def create_challenge(
        self,
        challenge_data: ChallengeCreate,
        author_id: Optional[str] = None
    ) -> Challenge:
        """Create a new challenge."""
        # Generate slug from title
        slug = challenge_data.slug or self._generate_slug(challenge_data.title)
        
        # Check for duplicate slug
        existing = await self.get_by_slug(slug)
        if existing:
            slug = f"{slug}-{datetime.utcnow().strftime('%Y%m%d%H%M%S')}"
        
        # Convert test cases to embedded documents
        test_cases = [
            TestCase(**tc.model_dump()) for tc in challenge_data.test_cases
        ] if challenge_data.test_cases else []
        
        hidden_test_cases = [
            TestCase(**tc.model_dump(), is_hidden=True) 
            for tc in challenge_data.hidden_test_cases
        ] if challenge_data.hidden_test_cases else []
        
        challenge = Challenge(
            title=challenge_data.title,
            slug=slug,
            description=challenge_data.description,
            game_mode=GameMode(challenge_data.game_mode),
            difficulty=Difficulty(challenge_data.difficulty),
            category=ChallengeCategory(challenge_data.category),
            tags=challenge_data.tags or [],
            points=challenge_data.points,
            time_limit=challenge_data.time_limit,
            starter_code=challenge_data.starter_code,
            solution=challenge_data.solution,
            buggy_code=challenge_data.buggy_code,
            bug_description=challenge_data.bug_description,
            test_cases=test_cases,
            hidden_test_cases=hidden_test_cases,
            hints=challenge_data.hints or [],
            constraints=challenge_data.constraints,
            examples=challenge_data.examples or [],
            supported_languages=challenge_data.supported_languages or ["python", "javascript", "java", "cpp"],
            author_id=author_id,
        )
        
        await challenge.insert()
        return challenge
    
    async def get_by_id(self, challenge_id: str) -> Optional[Challenge]:
        """Get challenge by ID."""
        try:
            obj_id = PydanticObjectId(challenge_id)
            return await Challenge.get(obj_id)
        except Exception:
            return None
    
    async def get_by_slug(self, slug: str) -> Optional[Challenge]:
        """Get challenge by slug."""
        return await Challenge.find_one(Challenge.slug == slug)
    
    async def update_challenge(
        self,
        challenge_id: str,
        update_data: ChallengeUpdate
    ) -> Optional[Challenge]:
        """Update a challenge."""
        challenge = await self.get_by_id(challenge_id)
        if not challenge:
            return None
        
        data = update_data.model_dump(exclude_unset=True)
        
        for field, value in data.items():
            if field == "difficulty" and value:
                value = Difficulty(value)
            elif field == "game_mode" and value:
                value = GameMode(value)
            elif field == "category" and value:
                value = ChallengeCategory(value)
            setattr(challenge, field, value)
        
        challenge.updated_at = datetime.utcnow()
        await challenge.save()
        return challenge
    
    async def delete_challenge(self, challenge_id: str) -> bool:
        """Delete a challenge (soft delete by deactivating)."""
        challenge = await self.get_by_id(challenge_id)
        if not challenge:
            return False
        
        challenge.is_active = False
        challenge.updated_at = datetime.utcnow()
        await challenge.save()
        return True
    
    # ========================
    # Challenge Queries
    # ========================
    
    async def get_challenges(
        self,
        filters: ChallengeFilter,
        page: int = 1,
        per_page: int = 20,
        user_id: Optional[str] = None
    ) -> tuple[List[Challenge], int]:
        """Get filtered and paginated challenges."""
        # Build query
        query = Challenge.find(Challenge.is_active == True)
        
        # Apply filters
        if filters.game_mode:
            query = query.find(Challenge.game_mode == GameMode(filters.game_mode))
        
        if filters.difficulty:
            query = query.find(Challenge.difficulty == Difficulty(filters.difficulty))
        
        if filters.category:
            query = query.find(Challenge.category == ChallengeCategory(filters.category))
        
        if filters.search:
            # Text search on indexed fields
            search_regex = re.compile(re.escape(filters.search), re.IGNORECASE)
            query = query.find({
                "$or": [
                    {"title": {"$regex": search_regex}},
                    {"description": {"$regex": search_regex}},
                ]
            })
        
        # Get total count
        total = await query.count()
        
        # Apply sorting
        sort_field = filters.sort_by if filters.sort_by else "created_at"
        sort_direction = -1 if filters.sort_order == "desc" else 1
        query = query.sort([(sort_field, sort_direction)])
        
        # Apply pagination
        challenges = await query.skip((page - 1) * per_page).limit(per_page).to_list()
        
        return challenges, total
    
    async def get_by_game_mode(
        self,
        game_mode: str,
        difficulty: Optional[str] = None,
        limit: int = 10
    ) -> List[Challenge]:
        """Get challenges by game mode."""
        query = Challenge.find(
            Challenge.game_mode == GameMode(game_mode),
            Challenge.is_active == True
        )
        
        if difficulty:
            query = query.find(Challenge.difficulty == Difficulty(difficulty))
        
        return await query.limit(limit).to_list()
    
    async def get_random_challenge(
        self,
        game_mode: Optional[str] = None,
        difficulty: Optional[str] = None,
        exclude_ids: List[str] = []
    ) -> Optional[Challenge]:
        """Get a random challenge matching criteria."""
        # Build aggregation pipeline
        pipeline = [{"$match": {"is_active": True}}]
        
        if game_mode:
            pipeline[0]["$match"]["game_mode"] = game_mode
        
        if difficulty:
            pipeline[0]["$match"]["difficulty"] = difficulty
        
        if exclude_ids:
            pipeline[0]["$match"]["_id"] = {"$nin": [PydanticObjectId(id) for id in exclude_ids]}
        
        # Random sample
        pipeline.append({"$sample": {"size": 1}})
        
        results = await Challenge.aggregate(pipeline).to_list()
        
        if results:
            return Challenge(**results[0])
        return None
    
    # ========================
    # Daily Challenge
    # ========================
    
    async def get_daily_challenge(
        self,
        target_date: Optional[date] = None
    ) -> Optional[DailyChallenge]:
        """Get the daily challenge for a specific date."""
        if target_date is None:
            target_date = date.today()
        
        # Find by date (comparing just the date part)
        start_of_day = datetime.combine(target_date, datetime.min.time())
        end_of_day = datetime.combine(target_date, datetime.max.time())
        
        return await DailyChallenge.find_one(
            DailyChallenge.date >= start_of_day,
            DailyChallenge.date <= end_of_day
        )
    
    async def set_daily_challenge(
        self,
        challenge_id: str,
        target_date: Optional[date] = None,
        bonus_multiplier: float = 1.5
    ) -> DailyChallenge:
        """Set the daily challenge for a date."""
        if target_date is None:
            target_date = date.today()
        
        # Get challenge info for denormalization
        challenge = await self.get_by_id(challenge_id)
        if not challenge:
            raise ValueError("Challenge not found")
        
        # Check if already exists
        existing = await self.get_daily_challenge(target_date)
        if existing:
            existing.challenge_id = challenge_id
            existing.challenge_title = challenge.title
            existing.challenge_difficulty = challenge.difficulty
            existing.challenge_category = challenge.category
            existing.bonus_multiplier = bonus_multiplier
            existing.updated_at = datetime.utcnow()
            await existing.save()
            return existing
        
        daily = DailyChallenge(
            challenge_id=challenge_id,
            challenge_title=challenge.title,
            challenge_difficulty=challenge.difficulty,
            challenge_category=challenge.category,
            date=datetime.combine(target_date, datetime.min.time()),
            bonus_multiplier=bonus_multiplier,
        )
        
        await daily.insert()
        return daily
    
    # ========================
    # Statistics
    # ========================
    
    async def update_challenge_stats(
        self,
        challenge_id: str,
        solved: bool,
        time_taken: float,
        score: float
    ) -> None:
        """Update challenge statistics after a submission."""
        challenge = await self.get_by_id(challenge_id)
        if not challenge:
            return
        
        challenge.update_stats(solved, time_taken, score)
        await challenge.save()
    
    async def check_user_solved(
        self,
        challenge_id: str,
        user_id: str
    ) -> bool:
        """Check if user has solved a challenge."""
        count = await Submission.find(
            Submission.challenge_id == challenge_id,
            Submission.user_id == user_id,
            Submission.status == SubmissionStatus.ACCEPTED
        ).count()
        
        return count > 0
    
    async def get_user_challenge_status(
        self,
        challenge_ids: List[str],
        user_id: str
    ) -> dict[str, bool]:
        """Get solved status for multiple challenges."""
        # Aggregation to get distinct solved challenge IDs
        pipeline = [
            {
                "$match": {
                    "challenge_id": {"$in": challenge_ids},
                    "user_id": user_id,
                    "status": SubmissionStatus.ACCEPTED.value
                }
            },
            {
                "$group": {
                    "_id": "$challenge_id"
                }
            }
        ]
        
        results = await Submission.aggregate(pipeline).to_list()
        solved_ids = {r["_id"] for r in results}
        
        return {cid: cid in solved_ids for cid in challenge_ids}
    
    # ========================
    # Helpers
    # ========================
    
    def _generate_slug(self, title: str) -> str:
        """Generate URL-friendly slug from title."""
        slug = title.lower()
        slug = re.sub(r'[^\w\s-]', '', slug)
        slug = re.sub(r'[\s_-]+', '-', slug)
        slug = slug.strip('-')
        return slug
    
    async def get_hint(
        self,
        challenge_id: str,
        hint_index: int
    ) -> Optional[dict]:
        """Get a specific hint for a challenge."""
        challenge = await self.get_by_id(challenge_id)
        if not challenge or not challenge.hints:
            return None
        
        if hint_index >= len(challenge.hints):
            return None
        
        # XP penalty increases with each hint
        xp_penalty = (hint_index + 1) * 10
        
        return {
            "hint": challenge.hints[hint_index],
            "hint_index": hint_index,
            "total_hints": len(challenge.hints),
            "xp_penalty": xp_penalty,
        }
    
    async def get_challenge_stats_aggregated(
        self,
        challenge_id: str
    ) -> dict:
        """Get aggregated statistics for a challenge."""
        pipeline = [
            {"$match": {"challenge_id": challenge_id}},
            {
                "$group": {
                    "_id": "$challenge_id",
                    "total_submissions": {"$sum": 1},
                    "accepted_count": {
                        "$sum": {"$cond": [{"$eq": ["$status", "accepted"]}, 1, 0]}
                    },
                    "avg_score": {"$avg": "$score"},
                    "avg_time": {"$avg": "$time_taken"},
                    "unique_users": {"$addToSet": "$user_id"}
                }
            },
            {
                "$project": {
                    "total_submissions": 1,
                    "accepted_count": 1,
                    "avg_score": 1,
                    "avg_time": 1,
                    "unique_users_count": {"$size": "$unique_users"},
                    "success_rate": {
                        "$multiply": [
                            {"$divide": ["$accepted_count", {"$max": ["$total_submissions", 1]}]},
                            100
                        ]
                    }
                }
            }
        ]
        
        results = await Submission.aggregate(pipeline).to_list()
        
        if results:
            return results[0]
        
        return {
            "total_submissions": 0,
            "accepted_count": 0,
            "avg_score": 0,
            "avg_time": 0,
            "unique_users_count": 0,
            "success_rate": 0
        }

