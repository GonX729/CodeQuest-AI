"""
CodeQuest AI - AI Duel Game Mode
=================================
Challenge AI opponents of varying difficulty.
"""

from typing import Dict, Any, List, Optional
from uuid import uuid4
from datetime import datetime
from enum import Enum
import random

from game_engine.base import (
    GameMode, GameSession, GameResult, GameStatus, GameEventType
)


class AIDifficulty(str, Enum):
    """AI opponent difficulty levels."""
    NOVICE = "novice"
    INTERMEDIATE = "intermediate"
    ADVANCED = "advanced"
    EXPERT = "expert"
    MASTER = "master"


class AIPersonality(str, Enum):
    """AI opponent personalities affecting behavior."""
    METHODICAL = "methodical"      # Steady, predictable
    AGGRESSIVE = "aggressive"       # Fast, sometimes wrong
    DEFENSIVE = "defensive"         # Careful, thorough
    UNPREDICTABLE = "unpredictable" # Random timing


class AIDuelGame(GameMode):
    """
    AI Duel - Challenge the AI
    
    Practice against AI opponents of varying difficulty levels.
    Good for learning without pressure of real opponents.
    
    Game Mechanics:
    - Multiple AI difficulty levels
    - AI "thinks" and solves at realistic speeds
    - Learning from AI solutions
    - Progressive unlocking
    """
    
    name = "AI Duel"
    description = "Challenge AI opponents to improve your skills"
    icon = "🤖"
    
    # AI configuration by difficulty
    AI_CONFIG = {
        AIDifficulty.NOVICE: {
            "name": "Rookie Bot",
            "avatar": "🤖",
            "min_solve_time": 180,  # seconds
            "max_solve_time": 300,
            "error_rate": 0.3,      # 30% chance of wrong answer
            "hint_frequency": 0.7,   # Often uses hints
            "elo": 600,
            "xp_multiplier": 0.5,
        },
        AIDifficulty.INTERMEDIATE: {
            "name": "Coder Bot",
            "avatar": "🦾",
            "min_solve_time": 120,
            "max_solve_time": 200,
            "error_rate": 0.15,
            "hint_frequency": 0.3,
            "elo": 1000,
            "xp_multiplier": 1.0,
        },
        AIDifficulty.ADVANCED: {
            "name": "Algorithm Prime",
            "avatar": "🧠",
            "min_solve_time": 60,
            "max_solve_time": 120,
            "error_rate": 0.05,
            "hint_frequency": 0.1,
            "elo": 1400,
            "xp_multiplier": 1.5,
        },
        AIDifficulty.EXPERT: {
            "name": "Neural Nexus",
            "avatar": "⚡",
            "min_solve_time": 30,
            "max_solve_time": 60,
            "error_rate": 0.02,
            "hint_frequency": 0,
            "elo": 1800,
            "xp_multiplier": 2.0,
        },
        AIDifficulty.MASTER: {
            "name": "Quantum Core",
            "avatar": "🌟",
            "min_solve_time": 15,
            "max_solve_time": 30,
            "error_rate": 0.01,
            "hint_frequency": 0,
            "elo": 2200,
            "xp_multiplier": 3.0,
        },
    }
    
    async def initialize_session(
        self,
        user_id: str,
        challenge_id: str,
        **options
    ) -> GameSession:
        """Initialize an AI Duel session."""
        # Map common difficulty strings to AIDifficulty enum
        difficulty_mapping = {
            "easy": AIDifficulty.NOVICE,
            "medium": AIDifficulty.INTERMEDIATE,
            "hard": AIDifficulty.ADVANCED,
            "expert": AIDifficulty.EXPERT,
            "master": AIDifficulty.MASTER,
        }
        
        raw_difficulty = options.get("difficulty", AIDifficulty.INTERMEDIATE)
        if isinstance(raw_difficulty, str):
            difficulty = difficulty_mapping.get(raw_difficulty.lower(), AIDifficulty.INTERMEDIATE)
        elif isinstance(raw_difficulty, AIDifficulty):
            difficulty = raw_difficulty
        else:
            difficulty = AIDifficulty.INTERMEDIATE
            
        ai_config = self.AI_CONFIG[difficulty]
        personality = options.get("personality", AIPersonality.METHODICAL)
        
        # Calculate AI solve time based on config
        ai_solve_time = random.uniform(
            ai_config["min_solve_time"],
            ai_config["max_solve_time"]
        )
        
        # Adjust for personality
        if personality == AIPersonality.AGGRESSIVE:
            ai_solve_time *= 0.7
        elif personality == AIPersonality.DEFENSIVE:
            ai_solve_time *= 1.3
        elif personality == AIPersonality.UNPREDICTABLE:
            ai_solve_time = random.uniform(
                ai_config["min_solve_time"] * 0.5,
                ai_config["max_solve_time"] * 1.5
            )
        
        session = GameSession(
            id=str(uuid4()),
            user_id=user_id,
            game_mode="ai_duel",
            challenge_id=challenge_id,
            status=GameStatus.IN_PROGRESS,
            started_at=datetime.utcnow(),
            time_limit=options.get("time_limit", 600),
            game_data={
                "difficulty": difficulty.value,
                "ai_name": ai_config["name"],
                "ai_avatar": ai_config["avatar"],
                "ai_elo": ai_config["elo"],
                "ai_solve_time": ai_solve_time,
                "ai_will_solve": random.random() > ai_config["error_rate"],
                "ai_hints_used": int(random.random() < ai_config["hint_frequency"]) * random.randint(1, 3),
                "ai_progress": 0,
                "ai_submitted": False,
                "ai_solution": None,
                "personality": personality.value,
                "user_progress": 0,
                "user_submitted": False,
                "winner": None,
                "xp_multiplier": ai_config["xp_multiplier"],
                "challenge_data": options.get("challenge_data", {}),
                "show_ai_solution_after": options.get("show_solution", True),
            }
        )
        
        return session
    
    async def process_action(
        self,
        session: GameSession,
        action: str,
        data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Process player action in AI Duel."""
        # Update AI progress
        await self._update_ai_progress(session)
        
        if action == "update_progress":
            return await self._update_user_progress(session, data)
        elif action == "submit_code":
            return await self._submit_user_code(session, data)
        elif action == "get_state":
            return await self._get_duel_state(session)
        elif action == "request_hint":
            return await self._request_hint(session, data)
        elif action == "surrender":
            return await self._surrender(session)
        elif action == "get_ai_solution":
            return await self._get_ai_solution(session)
        else:
            return {"success": False, "error": "Unknown action"}
    
    async def submit_solution(
        self,
        session: GameSession,
        solution: str
    ) -> GameResult:
        """Submit solution and determine winner."""
        result = await self._submit_user_code(session, {"code": solution})
        
        if not result.get("accepted"):
            # User's solution wasn't accepted
            return GameResult(
                session_id=session.id,
                user_id=session.user_id,
                game_mode="ai_duel",
                challenge_id=session.challenge_id,
                success=False,
                status=GameStatus.IN_PROGRESS,
                score=0,
                max_score=100,
                score_percentage=0,
                xp_earned=0,
                bonus_xp=0,
                total_xp=0,
                time_taken=session.time_elapsed,
                attempts=session.attempts,
                hints_used=session.hints_used,
                breakdown={
                    "solution_accepted": False,
                    "error": result.get("error", "Solution not accepted"),
                }
            )
        
        return await self._determine_winner(session, result)
    
    async def get_hint(
        self,
        session: GameSession,
        hint_index: int
    ) -> Optional[str]:
        """Get a hint during AI duel."""
        hints = [
            "Take a moment to understand the problem completely.",
            "Think about edge cases.",
            "Consider the time complexity of your approach.",
            "Don't rush - accuracy matters as much as speed.",
        ]
        
        if hint_index < len(hints):
            session.hints_used += 1
            return hints[hint_index]
        return None
    
    async def _update_ai_progress(self, session: GameSession) -> None:
        """Update AI's simulated progress."""
        if session.game_data["ai_submitted"]:
            return
        
        elapsed = session.time_elapsed
        ai_solve_time = session.game_data["ai_solve_time"]
        
        # Calculate progress (0-100)
        if elapsed >= ai_solve_time and session.game_data["ai_will_solve"]:
            session.game_data["ai_progress"] = 100
            session.game_data["ai_submitted"] = True
            session.game_data["ai_solution"] = {
                "submitted_at": datetime.utcnow().isoformat(),
                "time_taken": ai_solve_time,
                "score": random.randint(85, 100) if session.game_data["ai_will_solve"] else 0,
            }
        else:
            # Simulate gradual progress with some variance
            base_progress = (elapsed / ai_solve_time) * 100
            variance = random.uniform(-5, 5)
            session.game_data["ai_progress"] = min(99, max(0, base_progress + variance))
    
    async def _update_user_progress(
        self,
        session: GameSession,
        data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Update user's progress indicator."""
        progress = data.get("progress", 0)
        session.game_data["user_progress"] = min(100, max(0, progress))
        
        return {
            "success": True,
            "user_progress": session.game_data["user_progress"],
            "ai_progress": session.game_data["ai_progress"],
            "ai_submitted": session.game_data["ai_submitted"],
        }
    
    async def _submit_user_code(
        self,
        session: GameSession,
        data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Submit user's solution."""
        code = data.get("code", "")
        session.attempts += 1
        
        # Evaluate solution (simplified)
        evaluation = self._evaluate_solution(code)
        
        if evaluation["accepted"]:
            session.game_data["user_submitted"] = True
            session.game_data["user_solution"] = {
                "code": code,
                "submitted_at": datetime.utcnow().isoformat(),
                "time_taken": session.time_elapsed,
                "score": evaluation["score"],
            }
            
            return {
                "success": True,
                "accepted": True,
                "score": evaluation["score"],
                "time_taken": session.time_elapsed,
            }
        
        return {
            "success": True,
            "accepted": False,
            "error": evaluation.get("error", "Solution not accepted"),
            "test_results": evaluation.get("test_results", []),
        }
    
    async def _get_duel_state(self, session: GameSession) -> Dict[str, Any]:
        """Get current duel state."""
        await self._update_ai_progress(session)
        
        return {
            "success": True,
            "time_elapsed": session.time_elapsed,
            "time_remaining": max(0, session.time_limit - session.time_elapsed),
            "user": {
                "progress": session.game_data["user_progress"],
                "submitted": session.game_data["user_submitted"],
                "hints_used": session.hints_used,
            },
            "ai": {
                "name": session.game_data["ai_name"],
                "avatar": session.game_data["ai_avatar"],
                "difficulty": session.game_data["difficulty"],
                "progress": session.game_data["ai_progress"],
                "submitted": session.game_data["ai_submitted"],
                "elo": session.game_data["ai_elo"],
            },
            "status": "completed" if session.game_data.get("winner") else "in_progress",
            "winner": session.game_data.get("winner"),
        }
    
    async def _request_hint(
        self,
        session: GameSession,
        data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Request a hint (costs XP)."""
        hint_index = data.get("hint_index", session.hints_used)
        hint = await self.get_hint(session, hint_index)
        
        if hint:
            return {
                "success": True,
                "hint": hint,
                "hints_used": session.hints_used,
                "xp_penalty": 10 * session.hints_used,
            }
        
        return {
            "success": False,
            "error": "No more hints available",
        }
    
    async def _surrender(self, session: GameSession) -> Dict[str, Any]:
        """User surrenders the duel."""
        session.game_data["winner"] = "ai"
        session.status = GameStatus.FAILED
        session.ended_at = datetime.utcnow()
        
        return {
            "success": True,
            "surrendered": True,
            "winner": "ai",
            "ai_name": session.game_data["ai_name"],
        }
    
    async def _get_ai_solution(self, session: GameSession) -> Dict[str, Any]:
        """Get AI's solution (after match ends)."""
        if not session.game_data.get("winner"):
            return {
                "success": False,
                "error": "Match must be completed first",
            }
        
        if not session.game_data.get("show_ai_solution_after"):
            return {
                "success": False,
                "error": "AI solution not available for this challenge",
            }
        
        # Generate sample AI solution
        ai_solution = self._generate_ai_solution(session.game_data["difficulty"])
        
        return {
            "success": True,
            "solution": ai_solution,
            "explanation": "This is how the AI approached the problem.",
            "learning_points": [
                "Notice the efficient use of data structures.",
                "The solution handles edge cases properly.",
                "Time complexity is optimized.",
            ],
        }
    
    async def _determine_winner(
        self,
        session: GameSession,
        user_result: Dict[str, Any]
    ) -> GameResult:
        """Determine the winner of the duel."""
        user_solution = session.game_data.get("user_solution", {})
        ai_solution = session.game_data.get("ai_solution", {})
        
        user_time = user_solution.get("time_taken", float("inf"))
        ai_time = ai_solution.get("time_taken", float("inf")) if ai_solution else float("inf")
        
        user_score = user_solution.get("score", 0)
        ai_score = ai_solution.get("score", 0) if ai_solution else 0
        
        # Determine winner
        if user_score > ai_score:
            winner = "user"
        elif ai_score > user_score:
            winner = "ai"
        elif user_time < ai_time:
            winner = "user"
        elif ai_time < user_time:
            winner = "ai"
        else:
            winner = "tie"
        
        session.game_data["winner"] = winner
        session.status = GameStatus.COMPLETED
        session.ended_at = datetime.utcnow()
        
        # Calculate XP
        xp_multiplier = session.game_data["xp_multiplier"]
        base_xp = 50  # Participation
        
        if winner == "user":
            base_xp = int(150 * xp_multiplier)
            bonus_xp = int(50 * xp_multiplier)
        elif winner == "tie":
            base_xp = int(100 * xp_multiplier)
            bonus_xp = 0
        else:
            base_xp = 50
            bonus_xp = 0
        
        # Hint penalty
        hint_penalty = session.hints_used * 10
        bonus_xp = max(0, bonus_xp - hint_penalty)
        
        final_score = user_score if user_score else 0
        session.score = final_score
        
        return GameResult(
            session_id=session.id,
            user_id=session.user_id,
            game_mode="ai_duel",
            challenge_id=session.challenge_id,
            success=winner == "user",
            status=session.status,
            score=final_score,
            max_score=100,
            score_percentage=final_score,
            xp_earned=base_xp,
            bonus_xp=bonus_xp,
            total_xp=base_xp + bonus_xp,
            time_taken=session.time_elapsed,
            attempts=session.attempts,
            hints_used=session.hints_used,
            breakdown={
                "winner": winner,
                "user_time": user_time,
                "ai_time": ai_time,
                "user_score": user_score,
                "ai_score": ai_score,
                "ai_name": session.game_data["ai_name"],
                "ai_difficulty": session.game_data["difficulty"],
                "xp_multiplier": xp_multiplier,
                "hint_penalty": hint_penalty,
            }
        )
    
    def _evaluate_solution(self, code: str) -> Dict[str, Any]:
        """Evaluate user's solution."""
        # Simplified evaluation
        if not code.strip():
            return {
                "accepted": False,
                "score": 0,
                "error": "Empty solution",
            }
        
        if len(code) < 10:
            return {
                "accepted": False,
                "score": 0,
                "error": "Solution too short",
            }
        
        # Simulate test results
        score = random.randint(70, 100) if "def " in code or "class " in code else random.randint(50, 80)
        
        return {
            "accepted": True,
            "score": score,
            "test_results": [
                {"test": 1, "passed": True},
                {"test": 2, "passed": True},
                {"test": 3, "passed": score >= 80},
            ],
        }
    
    def _generate_ai_solution(self, difficulty: str) -> str:
        """Generate a sample AI solution."""
        solutions = {
            "novice": '''def solve(n):
    # Simple approach
    result = []
    for i in range(n):
        result.append(i * 2)
    return result''',
            
            "intermediate": '''def solve(n):
    """Solve the problem efficiently."""
    return [i * 2 for i in range(n)]''',
            
            "advanced": '''def solve(n: int) -> list[int]:
    """
    Optimal solution with O(n) time complexity.
    Uses list comprehension for efficiency.
    """
    return [i << 1 for i in range(n)]  # Bit shift for multiplication''',
            
            "expert": '''from typing import Generator

def solve(n: int) -> Generator[int, None, None]:
    """
    Memory-efficient generator solution.
    O(n) time, O(1) space complexity.
    """
    return (i << 1 for i in range(n))''',
            
            "master": '''from functools import lru_cache
from typing import Iterator

def solve(n: int) -> Iterator[int]:
    """
    Highly optimized solution with memoization
    for repeated calls and lazy evaluation.
    """
    @lru_cache(maxsize=None)
    def _compute(i: int) -> int:
        return i << 1
    
    return map(_compute, range(n))''',
        }
        
        return solutions.get(difficulty, solutions["intermediate"])
