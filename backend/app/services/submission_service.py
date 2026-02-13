"""
CodeQuest AI - Submission Service
==================================
Business logic for code submissions and evaluation using MongoDB/Beanie ODM.
"""

from datetime import datetime
from typing import Optional, List, Any

from beanie import PydanticObjectId

from app.models import (
    Submission, Challenge, User,
    SubmissionStatus, FeedbackType,
    TestResult, SubmissionFeedback, XPReward, PerformanceMetrics
)
from app.schemas import (
    SubmissionCreate, SubmissionResponse, TestCaseResult
)


class SubmissionService:
    """Service for submission-related operations using MongoDB."""
    
    def __init__(self):
        """Initialize SubmissionService. No database session needed with Beanie."""
        pass
    
    # ========================
    # Submission CRUD
    # ========================
    
    async def create_submission(
        self,
        user_id: str,
        submission_data: SubmissionCreate,
        start_time: Optional[datetime] = None
    ) -> Submission:
        """Create a new submission."""
        # Get challenge for validation
        try:
            challenge = await Challenge.get(PydanticObjectId(submission_data.challenge_id))
        except Exception:
            challenge = None
        
        if not challenge:
            raise ValueError("Challenge not found")
        
        # Get attempt number
        attempt_count = await Submission.find(
            Submission.user_id == user_id,
            Submission.challenge_id == submission_data.challenge_id
        ).count()
        attempt_number = attempt_count + 1
        
        # Check if first solve for user
        is_first_solve = attempt_number == 1
        
        # Calculate time taken
        time_taken = 0
        if start_time:
            time_taken = int((datetime.utcnow() - start_time).total_seconds())
        
        # Calculate total tests
        total_tests = len(challenge.test_cases) + len(challenge.hidden_test_cases)
        
        submission = Submission(
            user_id=user_id,
            challenge_id=submission_data.challenge_id,
            code=submission_data.code,
            language=submission_data.language,
            status=SubmissionStatus.PENDING,
            attempt_number=attempt_number,
            is_first_solve=is_first_solve,
            time_taken=time_taken,
            tests_total=total_tests,
            tests_passed=0,
            score=0.0,
            test_results=[],
        )
        
        await submission.insert()
        return submission
    
    async def get_by_id(self, submission_id: str) -> Optional[Submission]:
        """Get submission by ID."""
        try:
            obj_id = PydanticObjectId(submission_id)
            return await Submission.get(obj_id)
        except Exception:
            return None
    
    async def get_user_submissions(
        self,
        user_id: str,
        challenge_id: Optional[str] = None,
        page: int = 1,
        per_page: int = 20
    ) -> tuple[List[Submission], int]:
        """Get user's submissions with pagination."""
        query = Submission.find(Submission.user_id == user_id)
        
        if challenge_id:
            query = query.find(Submission.challenge_id == challenge_id)
        
        # Get total
        total = await query.count()
        
        # Get results with sorting and pagination
        submissions = await query.sort(-Submission.created_at).skip(
            (page - 1) * per_page
        ).limit(per_page).to_list()
        
        return submissions, total
    
    # ========================
    # Evaluation
    # ========================
    
    async def evaluate_submission(
        self,
        submission_id: str,
        test_results: List[TestCaseResult]
    ) -> Submission:
        """Evaluate a submission based on test results."""
        submission = await self.get_by_id(submission_id)
        if not submission:
            raise ValueError("Submission not found")
        
        # Calculate results
        tests_passed = sum(1 for t in test_results if t.passed)
        tests_total = len(test_results)
        
        # Determine status
        if tests_passed == tests_total:
            status = SubmissionStatus.ACCEPTED
        elif tests_passed > 0:
            status = SubmissionStatus.PARTIAL
        else:
            # Check for specific error types
            has_runtime_error = any(
                t.error and "runtime" in t.error.lower()
                for t in test_results
            )
            has_timeout = any(
                t.error and "timeout" in t.error.lower()
                for t in test_results
            )
            
            if has_timeout:
                status = SubmissionStatus.TIME_LIMIT_EXCEEDED
            elif has_runtime_error:
                status = SubmissionStatus.RUNTIME_ERROR
            else:
                status = SubmissionStatus.WRONG_ANSWER
        
        # Calculate score (0-100)
        score = (tests_passed / tests_total * 100) if tests_total > 0 else 0
        
        # Calculate execution time (average across tests)
        execution_time = sum(t.execution_time for t in test_results) / len(test_results) if test_results else 0
        
        # Convert to embedded TestResult documents
        embedded_results = [
            TestResult(
                test_case_id=str(i),
                passed=t.passed,
                execution_time=t.execution_time,
                memory_used=getattr(t, 'memory_used', None),
                actual_output=getattr(t, 'actual_output', None),
                expected_output=getattr(t, 'expected_output', None),
                error_message=t.error
            )
            for i, t in enumerate(test_results)
        ]
        
        # Update submission
        submission.status = status
        submission.score = score
        submission.tests_passed = tests_passed
        submission.tests_total = tests_total
        submission.test_results = embedded_results
        
        # Update performance metrics
        submission.performance = PerformanceMetrics(
            execution_time_ms=execution_time,
            memory_used_kb=max((t.memory_used or 0) for t in test_results) if test_results else 0,
        )
        
        # Extract error info if any
        for t in test_results:
            if t.error:
                submission.error_message = t.error
                break
        
        await submission.save()
        return submission
    
    async def calculate_xp_reward(
        self,
        submission: Submission,
        challenge: Challenge,
        hints_used: int = 0
    ) -> dict:
        """Calculate XP reward for a submission."""
        if submission.status != SubmissionStatus.ACCEPTED:
            return {"base_xp": 0, "bonus_xp": 0, "total_xp": 0}
        
        # Base XP from challenge points
        base_xp = challenge.points
        
        # Bonus XP calculations
        bonus_xp = 0
        bonuses = []
        
        # First solve bonus (25%)
        if submission.is_first_solve:
            first_bonus = int(base_xp * 0.25)
            bonus_xp += first_bonus
            bonuses.append({"type": "first_solve", "amount": first_bonus})
        
        # Speed bonus (up to 50% for solving in <50% of time limit)
        if challenge.time_limit and submission.time_taken:
            time_ratio = submission.time_taken / challenge.time_limit
            if time_ratio < 0.5:
                speed_bonus = int(base_xp * 0.5 * (1 - time_ratio * 2))
                bonus_xp += speed_bonus
                bonuses.append({"type": "speed", "amount": speed_bonus})
        
        # Perfect score bonus (10%)
        if submission.score == 100:
            perfect_bonus = int(base_xp * 0.1)
            bonus_xp += perfect_bonus
            bonuses.append({"type": "perfect_score", "amount": perfect_bonus})
        
        # Hint penalty
        hint_penalty = hints_used * 10  # -10 XP per hint used
        
        total_xp = max(0, base_xp + bonus_xp - hint_penalty)
        
        # Update submission with XP reward
        submission.xp_reward = XPReward(
            base_xp=base_xp,
            bonus_xp=bonus_xp,
            hint_penalty=hint_penalty,
            total_xp=total_xp,
            bonuses=bonuses
        )
        submission.hints_used = hints_used
        
        await submission.save()
        
        return {
            "base_xp": base_xp,
            "bonus_xp": bonus_xp,
            "hint_penalty": hint_penalty,
            "total_xp": total_xp,
            "bonuses": bonuses,
        }
    
    # ========================
    # Feedback
    # ========================
    
    async def add_feedback(
        self,
        submission_id: str,
        feedback_type: FeedbackType,
        message: str,
        **kwargs
    ) -> SubmissionFeedback:
        """Add feedback to a submission."""
        submission = await self.get_by_id(submission_id)
        if not submission:
            raise ValueError("Submission not found")
        
        feedback = SubmissionFeedback(
            feedback_type=feedback_type,
            message=message,
            code_snippet=kwargs.get("code_snippet"),
            line_start=kwargs.get("line_start"),
            line_end=kwargs.get("line_end"),
            suggestion=kwargs.get("suggestion"),
            suggested_code=kwargs.get("suggested_code"),
            severity=kwargs.get("severity", 1),
            is_actionable=kwargs.get("is_actionable", True),
            confidence=kwargs.get("confidence", 1.0),
        )
        
        # Add to embedded feedback list
        if submission.feedback is None:
            submission.feedback = []
        submission.feedback.append(feedback)
        
        await submission.save()
        return feedback
    
    async def get_feedback(
        self,
        submission_id: str
    ) -> List[SubmissionFeedback]:
        """Get all feedback for a submission."""
        submission = await self.get_by_id(submission_id)
        if not submission or not submission.feedback:
            return []
        
        # Sort by severity descending
        return sorted(submission.feedback, key=lambda f: f.severity, reverse=True)
    
    async def rate_feedback(
        self,
        submission_id: str,
        feedback_index: int,
        was_helpful: bool
    ) -> bool:
        """Rate feedback helpfulness."""
        submission = await self.get_by_id(submission_id)
        if not submission or not submission.feedback:
            return False
        
        if feedback_index >= len(submission.feedback):
            return False
        
        submission.feedback[feedback_index].was_helpful = was_helpful
        await submission.save()
        return True
    
    # ========================
    # Statistics
    # ========================
    
    async def get_user_stats(self, user_id: str) -> dict:
        """Get user's submission statistics using aggregation."""
        pipeline = [
            {"$match": {"user_id": user_id}},
            {
                "$group": {
                    "_id": None,
                    "total_submissions": {"$sum": 1},
                    "accepted_submissions": {
                        "$sum": {"$cond": [{"$eq": ["$status", "accepted"]}, 1, 0]}
                    },
                    "unique_challenges": {"$addToSet": {
                        "$cond": [{"$eq": ["$status", "accepted"]}, "$challenge_id", None]
                    }},
                    "total_base_xp": {
                        "$sum": {"$ifNull": ["$xp_reward.base_xp", 0]}
                    },
                    "total_bonus_xp": {
                        "$sum": {"$ifNull": ["$xp_reward.bonus_xp", 0]}
                    },
                    "avg_score": {"$avg": "$score"},
                }
            },
            {
                "$project": {
                    "total_submissions": 1,
                    "accepted_submissions": 1,
                    "unique_challenges_solved": {
                        "$size": {
                            "$filter": {
                                "input": "$unique_challenges",
                                "cond": {"$ne": ["$$this", None]}
                            }
                        }
                    },
                    "total_xp_earned": {"$add": ["$total_base_xp", "$total_bonus_xp"]},
                    "average_score": "$avg_score",
                    "acceptance_rate": {
                        "$multiply": [
                            {"$divide": [
                                "$accepted_submissions",
                                {"$max": ["$total_submissions", 1]}
                            ]},
                            100
                        ]
                    }
                }
            }
        ]
        
        results = await Submission.aggregate(pipeline).to_list()
        
        if results:
            result = results[0]
            return {
                "total_submissions": result.get("total_submissions", 0),
                "accepted_submissions": result.get("accepted_submissions", 0),
                "unique_challenges_solved": result.get("unique_challenges_solved", 0),
                "total_xp_earned": int(result.get("total_xp_earned", 0)),
                "average_score": float(result.get("average_score", 0) or 0),
                "acceptance_rate": float(result.get("acceptance_rate", 0) or 0),
            }
        
        return {
            "total_submissions": 0,
            "accepted_submissions": 0,
            "unique_challenges_solved": 0,
            "total_xp_earned": 0,
            "average_score": 0.0,
            "acceptance_rate": 0.0,
        }
    
    async def get_recent_submissions(
        self,
        user_id: str,
        limit: int = 10
    ) -> List[Submission]:
        """Get user's most recent submissions."""
        return await Submission.find(
            Submission.user_id == user_id
        ).sort(-Submission.created_at).limit(limit).to_list()
    
    async def get_challenge_submissions(
        self,
        challenge_id: str,
        status: Optional[SubmissionStatus] = None,
        page: int = 1,
        per_page: int = 20
    ) -> tuple[List[Submission], int]:
        """Get submissions for a specific challenge."""
        query = Submission.find(Submission.challenge_id == challenge_id)
        
        if status:
            query = query.find(Submission.status == status)
        
        total = await query.count()
        
        submissions = await query.sort(-Submission.created_at).skip(
            (page - 1) * per_page
        ).limit(per_page).to_list()
        
        return submissions, total
    
    async def get_leaderboard_submissions(
        self,
        challenge_id: str,
        limit: int = 10
    ) -> List[dict]:
        """Get top submissions for a challenge leaderboard."""
        pipeline = [
            {
                "$match": {
                    "challenge_id": challenge_id,
                    "status": "accepted"
                }
            },
            {"$sort": {"score": -1, "time_taken": 1}},
            {
                "$group": {
                    "_id": "$user_id",
                    "best_submission": {"$first": "$$ROOT"}
                }
            },
            {"$replaceRoot": {"newRoot": "$best_submission"}},
            {"$sort": {"score": -1, "time_taken": 1}},
            {"$limit": limit}
        ]
        
        results = await Submission.aggregate(pipeline).to_list()
        return results

