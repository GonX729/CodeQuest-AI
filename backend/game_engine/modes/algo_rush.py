"""
CodeQuest AI - Algo Rush Game Mode
===================================
Speed-based algorithm challenges.
"""

from typing import Dict, Any, List, Optional
from uuid import uuid4
from datetime import datetime
import random

from game_engine.base import (
    GameMode, GameSession, GameResult, GameStatus, GameEventType
)


class AlgoRushGame(GameMode):
    """
    Algo Rush - Speed Coding
    
    Time-pressured algorithm challenges where speed and
    accuracy both matter. Perfect for practicing quick thinking.
    
    Game Mechanics:
    - Countdown timer
    - Multiple quick challenges
    - Combo multipliers for streaks
    - Progressive difficulty
    """
    
    name = "Algo Rush"
    description = "Race against time to solve algorithm challenges"
    icon = "⚡"
    
    # Rush difficulty modifiers
    DIFFICULTY_SETTINGS = {
        "easy": {
            "time_per_problem": 120,
            "problems_count": 5,
            "base_points": 100,
        },
        "medium": {
            "time_per_problem": 90,
            "problems_count": 7,
            "base_points": 150,
        },
        "hard": {
            "time_per_problem": 60,
            "problems_count": 10,
            "base_points": 200,
        },
    }
    
    async def initialize_session(
        self,
        user_id: str,
        challenge_id: str,
        **options
    ) -> GameSession:
        """Initialize an Algo Rush game session."""
        difficulty = options.get("difficulty", "medium")
        settings = self.DIFFICULTY_SETTINGS.get(difficulty, self.DIFFICULTY_SETTINGS["medium"])
        
        problems = options.get("problems", self._generate_problems(settings["problems_count"]))
        
        session = GameSession(
            id=str(uuid4()),
            user_id=user_id,
            game_mode="algo_rush",
            challenge_id=challenge_id,
            status=GameStatus.IN_PROGRESS,
            started_at=datetime.utcnow(),
            time_limit=settings["time_per_problem"] * settings["problems_count"],
            game_data={
                "difficulty": difficulty,
                "problems": problems,
                "current_problem_index": 0,
                "solved_problems": [],
                "failed_problems": [],
                "combo_streak": 0,
                "max_combo": 0,
                "time_per_problem": settings["time_per_problem"],
                "base_points": settings["base_points"],
                "problem_start_time": datetime.utcnow().isoformat(),
                "total_score": 0,
            }
        )
        
        return session
    
    async def process_action(
        self,
        session: GameSession,
        action: str,
        data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Process player action in Algo Rush."""
        if action == "submit_answer":
            return await self._submit_answer(session, data)
        elif action == "skip_problem":
            return await self._skip_problem(session)
        elif action == "get_current_problem":
            return await self._get_current_problem(session)
        elif action == "use_time_bonus":
            return await self._use_time_bonus(session)
        else:
            return {"success": False, "error": "Unknown action"}
    
    async def submit_solution(
        self,
        session: GameSession,
        solution: str
    ) -> GameResult:
        """Submit answer for current problem and end if last."""
        # Submit current answer
        result = await self._submit_answer(session, {"answer": solution})
        
        # Check if all problems completed
        problems = session.game_data["problems"]
        solved = session.game_data["solved_problems"]
        failed = session.game_data["failed_problems"]
        
        if len(solved) + len(failed) >= len(problems):
            return await self._finish_rush(session)
        
        # Continue if more problems
        return GameResult(
            session_id=session.id,
            user_id=session.user_id,
            game_mode="algo_rush",
            challenge_id=session.challenge_id,
            success=result.get("correct", False),
            status=GameStatus.IN_PROGRESS,
            score=session.game_data["total_score"],
            max_score=len(problems) * 200,
            score_percentage=0,
            xp_earned=0,
            bonus_xp=0,
            total_xp=0,
            time_taken=session.time_elapsed,
            attempts=session.attempts,
            hints_used=session.hints_used,
            breakdown={
                "problems_solved": len(solved),
                "problems_remaining": len(problems) - len(solved) - len(failed),
                "current_combo": session.game_data["combo_streak"],
            }
        )
    
    async def get_hint(
        self,
        session: GameSession,
        hint_index: int
    ) -> Optional[str]:
        """Get a hint for current problem."""
        idx = session.game_data["current_problem_index"]
        problems = session.game_data["problems"]
        
        if idx >= len(problems):
            return None
        
        problem = problems[idx]
        hints = problem.get("hints", [
            "Think about the pattern in the examples.",
            "Consider edge cases.",
            "Try a different approach.",
        ])
        
        if hint_index < len(hints):
            session.hints_used += 1
            # Using a hint breaks combo
            session.game_data["combo_streak"] = 0
            return hints[hint_index]
        return None
    
    async def _submit_answer(
        self,
        session: GameSession,
        data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Submit answer for current problem."""
        answer = data.get("answer", "").strip()
        idx = session.game_data["current_problem_index"]
        problems = session.game_data["problems"]
        
        if idx >= len(problems):
            return {"success": False, "error": "No more problems"}
        
        problem = problems[idx]
        session.attempts += 1
        
        # Check answer
        correct_answers = problem.get("answers", [problem.get("answer", "")])
        is_correct = answer.lower() in [a.lower() for a in correct_answers]
        
        # Calculate time taken
        start_time = datetime.fromisoformat(session.game_data["problem_start_time"])
        time_taken = (datetime.utcnow() - start_time).total_seconds()
        
        if is_correct:
            # Calculate points with time bonus and combo
            base_points = session.game_data["base_points"]
            time_bonus = self._calculate_time_bonus(time_taken, session.game_data["time_per_problem"])
            combo = session.game_data["combo_streak"] + 1
            combo_multiplier = min(1 + (combo * 0.1), 2.0)  # Max 2x
            
            points = int(base_points * time_bonus * combo_multiplier)
            
            session.game_data["solved_problems"].append({
                "index": idx,
                "time_taken": time_taken,
                "points": points,
                "combo": combo,
            })
            session.game_data["combo_streak"] = combo
            session.game_data["max_combo"] = max(combo, session.game_data["max_combo"])
            session.game_data["total_score"] += points
            
            result = {
                "success": True,
                "correct": True,
                "points": points,
                "time_bonus": time_bonus,
                "combo": combo,
                "message": f"Correct! +{points} points (Combo x{combo})",
            }
        else:
            session.game_data["failed_problems"].append({
                "index": idx,
                "time_taken": time_taken,
                "answer": answer,
            })
            session.game_data["combo_streak"] = 0
            
            result = {
                "success": True,
                "correct": False,
                "points": 0,
                "combo": 0,
                "message": "Incorrect! Combo broken.",
                "correct_answer": correct_answers[0] if correct_answers else "",
            }
        
        # Move to next problem
        session.game_data["current_problem_index"] += 1
        session.game_data["problem_start_time"] = datetime.utcnow().isoformat()
        
        # Add next problem info if available
        if idx + 1 < len(problems):
            result["next_problem"] = self._format_problem(problems[idx + 1])
            result["problems_remaining"] = len(problems) - idx - 1
        else:
            result["rush_complete"] = True
        
        return result
    
    async def _skip_problem(self, session: GameSession) -> Dict[str, Any]:
        """Skip current problem (counts as wrong)."""
        return await self._submit_answer(session, {"answer": ""})
    
    async def _get_current_problem(self, session: GameSession) -> Dict[str, Any]:
        """Get current problem details."""
        idx = session.game_data["current_problem_index"]
        problems = session.game_data["problems"]
        
        if idx >= len(problems):
            return {"success": False, "error": "No more problems", "rush_complete": True}
        
        problem = problems[idx]
        start_time = datetime.fromisoformat(session.game_data["problem_start_time"])
        elapsed = (datetime.utcnow() - start_time).total_seconds()
        
        return {
            "success": True,
            "problem": self._format_problem(problem),
            "problem_number": idx + 1,
            "total_problems": len(problems),
            "time_elapsed": elapsed,
            "time_remaining": max(0, session.game_data["time_per_problem"] - elapsed),
            "current_combo": session.game_data["combo_streak"],
            "total_score": session.game_data["total_score"],
        }
    
    async def _use_time_bonus(self, session: GameSession) -> Dict[str, Any]:
        """Use collected time bonus (power-up feature)."""
        # Add 30 seconds to current problem
        start = datetime.fromisoformat(session.game_data["problem_start_time"])
        session.game_data["problem_start_time"] = (start + timedelta(seconds=30)).isoformat()
        
        return {
            "success": True,
            "message": "+30 seconds added!",
        }
    
    async def _finish_rush(self, session: GameSession) -> GameResult:
        """Finish the Algo Rush and calculate final results."""
        problems = session.game_data["problems"]
        solved = session.game_data["solved_problems"]
        
        # Calculate final score
        total_score = session.game_data["total_score"]
        max_score = len(problems) * session.game_data["base_points"] * 2  # Perfect play
        score_percentage = (total_score / max_score * 100) if max_score > 0 else 0
        
        success = len(solved) >= len(problems) // 2  # Pass if half solved
        
        session.status = GameStatus.COMPLETED if success else GameStatus.FAILED
        session.score = score_percentage
        session.ended_at = datetime.utcnow()
        
        # Calculate XP
        xp_data = self.calculate_xp(session, 100, score_percentage)
        
        return GameResult(
            session_id=session.id,
            user_id=session.user_id,
            game_mode="algo_rush",
            challenge_id=session.challenge_id,
            success=success,
            status=session.status,
            score=total_score,
            max_score=max_score,
            score_percentage=score_percentage,
            xp_earned=xp_data["base_xp"],
            bonus_xp=xp_data["bonus_xp"],
            total_xp=xp_data["total_xp"],
            time_taken=session.time_elapsed,
            attempts=session.attempts,
            hints_used=session.hints_used,
            breakdown={
                "problems_solved": len(solved),
                "problems_failed": len(session.game_data["failed_problems"]),
                "total_problems": len(problems),
                "max_combo": session.game_data["max_combo"],
                "total_points": total_score,
                "average_time": sum(s["time_taken"] for s in solved) / len(solved) if solved else 0,
            }
        )
    
    def _calculate_time_bonus(self, time_taken: float, time_limit: float) -> float:
        """Calculate time bonus multiplier."""
        if time_taken <= time_limit * 0.25:  # Super fast
            return 2.0
        elif time_taken <= time_limit * 0.5:  # Fast
            return 1.5
        elif time_taken <= time_limit * 0.75:  # Normal
            return 1.2
        elif time_taken <= time_limit:  # In time
            return 1.0
        else:  # Over time
            return 0.5
    
    def _format_problem(self, problem: Dict[str, Any]) -> Dict[str, Any]:
        """Format problem for client (hide answer)."""
        return {
            "id": problem.get("id"),
            "type": problem.get("type", "algorithm"),
            "title": problem.get("title", "Quick Challenge"),
            "description": problem.get("description", ""),
            "examples": problem.get("examples", []),
            "difficulty": problem.get("difficulty", "medium"),
        }
    
    def _generate_problems(self, count: int) -> List[Dict[str, Any]]:
        """Generate sample algorithm problems."""
        sample_problems = [
            {
                "id": "p1",
                "type": "output",
                "title": "What's the Output?",
                "description": "What is the output of: print(2 ** 3)",
                "answer": "8",
                "difficulty": "easy",
            },
            {
                "id": "p2",
                "type": "complexity",
                "title": "Time Complexity",
                "description": "What is the time complexity of binary search?",
                "answers": ["O(log n)", "O(logn)", "log n"],
                "difficulty": "medium",
            },
            {
                "id": "p3",
                "type": "fill_blank",
                "title": "Complete the Code",
                "description": "Complete: for i in ___(10):",
                "answer": "range",
                "difficulty": "easy",
            },
            {
                "id": "p4",
                "type": "math",
                "title": "Array Sum",
                "description": "What is sum([1, 2, 3, 4, 5])?",
                "answer": "15",
                "difficulty": "easy",
            },
            {
                "id": "p5",
                "type": "algorithm",
                "title": "Sort Result",
                "description": "What is sorted([3, 1, 4, 1, 5])?",
                "answers": ["[1, 1, 3, 4, 5]", "[1,1,3,4,5]"],
                "difficulty": "easy",
            },
            {
                "id": "p6",
                "type": "concept",
                "title": "Data Structure",
                "description": "LIFO is associated with which data structure?",
                "answers": ["stack", "Stack"],
                "difficulty": "medium",
            },
            {
                "id": "p7",
                "type": "output",
                "title": "String Operation",
                "description": "What is 'hello'[::-1]?",
                "answers": ["olleh", "'olleh'"],
                "difficulty": "medium",
            },
            {
                "id": "p8",
                "type": "boolean",
                "title": "True or False",
                "description": "Is [] == False in Python?",
                "answers": ["false", "False", "no"],
                "difficulty": "hard",
            },
            {
                "id": "p9",
                "type": "count",
                "title": "Loop Count",
                "description": "How many times does 'for i in range(5)' loop?",
                "answer": "5",
                "difficulty": "easy",
            },
            {
                "id": "p10",
                "type": "concept",
                "title": "Algorithm Type",
                "description": "Merge sort uses which technique?",
                "answers": ["divide and conquer", "divide-and-conquer", "d&c"],
                "difficulty": "medium",
            },
        ]
        
        # Shuffle and return requested count
        random.shuffle(sample_problems)
        return sample_problems[:count]
