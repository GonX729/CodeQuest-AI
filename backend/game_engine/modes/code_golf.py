"""
CodeQuest AI - Code Golf Game Mode
===================================
Write the shortest code to solve problems.
"""

from typing import Dict, Any, List, Optional
from uuid import uuid4
from datetime import datetime

from game_engine.base import (
    GameMode, GameSession, GameResult, GameStatus, GameEventType
)


class CodeGolfGame(GameMode):
    """
    Code Golf - Shortest Code Wins
    
    Players compete to write the shortest possible code that solves
    the given problem. Teaches creative problem solving, language
    tricks, and optimization techniques.
    
    Game Mechanics:
    - Character count scoring
    - Multiple language support
    - Leaderboard per challenge
    - Correctness verification
    - Byte count for tie-breakers
    """
    
    name = "Code Golf"
    description = "Write the shortest code to solve the problem"
    icon = "🏃"
    
    # Supported languages with typical character savings
    LANGUAGES = {
        "python": {"name": "Python", "avg_length": 1.0},
        "javascript": {"name": "JavaScript", "avg_length": 1.1},
        "ruby": {"name": "Ruby", "avg_length": 0.9},
        "perl": {"name": "Perl", "avg_length": 0.7},
        "golfscript": {"name": "GolfScript", "avg_length": 0.3},
    }
    
    async def initialize_session(
        self,
        user_id: str,
        challenge_id: str,
        **options
    ) -> GameSession:
        """Initialize a Code Golf game session."""
        language = options.get("language", "python")
        
        session = GameSession(
            id=str(uuid4()),
            user_id=user_id,
            game_mode="code_golf",
            challenge_id=challenge_id,
            status=GameStatus.IN_PROGRESS,
            started_at=datetime.utcnow(),
            time_limit=options.get("time_limit", 1800),  # 30 minutes
            game_data={
                "language": language,
                "problem_description": options.get("problem_description", ""),
                "test_cases": options.get("test_cases", []),
                "par_score": options.get("par_score", 100),  # Target character count
                "world_record": options.get("world_record", 50),
                "submissions": [],
                "best_length": float("inf"),
                "best_code": None,
            }
        )
        
        return session
    
    async def process_action(
        self,
        session: GameSession,
        action: str,
        data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Process player action in Code Golf."""
        if action == "submit_code":
            return await self._submit_code(session, data)
        elif action == "test_code":
            return await self._test_code(session, data)
        elif action == "get_stats":
            return await self._get_stats(session)
        elif action == "get_hint":
            return await self._get_hint(session)
        else:
            return {"error": f"Unknown action: {action}"}
    
    async def _submit_code(
        self,
        session: GameSession,
        data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Submit code for scoring."""
        code = data.get("code", "")
        session.attempts += 1
        
        # Calculate lengths
        char_count = len(code)
        byte_count = len(code.encode('utf-8'))
        
        # Verify correctness
        test_results = await self._run_tests(code, session.game_data["test_cases"])
        all_passed = all(r["passed"] for r in test_results)
        
        submission = {
            "code": code,
            "char_count": char_count,
            "byte_count": byte_count,
            "passed": all_passed,
            "timestamp": datetime.utcnow().isoformat(),
        }
        session.game_data["submissions"].append(submission)
        
        if not all_passed:
            return {
                "success": False,
                "message": "Code doesn't pass all test cases.",
                "test_results": test_results,
                "char_count": char_count,
            }
        
        # Update best score
        if char_count < session.game_data["best_length"]:
            session.game_data["best_length"] = char_count
            session.game_data["best_code"] = code
        
        session.status = GameStatus.COMPLETED
        
        # Score comparison
        par = session.game_data["par_score"]
        world_record = session.game_data["world_record"]
        
        if char_count <= world_record:
            rank = "🏆 World Record!"
        elif char_count <= par * 0.5:
            rank = "⭐ Exceptional"
        elif char_count <= par * 0.75:
            rank = "🥇 Excellent"
        elif char_count <= par:
            rank = "🥈 Great"
        else:
            rank = "🥉 Good"
        
        return {
            "success": True,
            "message": f"Solution accepted! {rank}",
            "char_count": char_count,
            "byte_count": byte_count,
            "par_score": par,
            "rank": rank,
            "improvement_possible": char_count - world_record if char_count > world_record else 0,
        }
    
    async def _test_code(
        self,
        session: GameSession,
        data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Test code without submitting."""
        code = data.get("code", "")
        test_cases = session.game_data["test_cases"]
        
        results = await self._run_tests(code, test_cases)
        
        return {
            "char_count": len(code),
            "test_results": results,
            "all_passed": all(r["passed"] for r in results),
        }
    
    async def _run_tests(
        self,
        code: str,
        test_cases: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """Run code against test cases."""
        # Placeholder - real implementation would execute code safely
        results = []
        for i, test in enumerate(test_cases):
            results.append({
                "test_id": i,
                "input": test.get("input"),
                "expected": test.get("expected"),
                "actual": None,  # Would be filled by actual execution
                "passed": False,  # Would be determined by execution
            })
        return results
    
    async def _get_stats(self, session: GameSession) -> Dict[str, Any]:
        """Get current game statistics."""
        return {
            "submissions": len(session.game_data["submissions"]),
            "best_length": session.game_data["best_length"] if session.game_data["best_length"] < float("inf") else None,
            "par_score": session.game_data["par_score"],
            "world_record": session.game_data["world_record"],
        }
    
    async def _get_hint(self, session: GameSession) -> Dict[str, Any]:
        """Get a hint for code golf."""
        session.hints_used += 1
        
        hints = [
            "Use single-letter variable names",
            "Remove unnecessary whitespace",
            "Use list comprehensions instead of loops",
            "Chain operations where possible",
            "Use built-in functions creatively",
            "Consider using lambda functions",
            "Explore operator overloading tricks",
        ]
        
        hint_idx = (session.hints_used - 1) % len(hints)
        
        return {
            "hint": hints[hint_idx],
            "hints_used": session.hints_used,
        }
    
    async def submit_solution(
        self,
        session: GameSession,
        solution: str
    ) -> GameResult:
        """Submit a code golf solution."""
        session.attempts += 1
        
        char_count = len(solution)
        
        # Run tests
        test_results = await self._run_tests(solution, session.game_data["test_cases"])
        all_passed = all(r["passed"] for r in test_results)
        
        session.game_data["submissions"].append({
            "code": solution,
            "char_count": char_count,
            "passed": all_passed,
            "timestamp": datetime.utcnow().isoformat(),
        })
        
        if all_passed:
            session.status = GameStatus.COMPLETED
            if char_count < session.game_data["best_length"]:
                session.game_data["best_length"] = char_count
                session.game_data["best_code"] = solution
        
        return await self._build_result(session)
    
    async def get_hint(
        self,
        session: GameSession,
        hint_index: int
    ) -> Optional[str]:
        """Get a hint for code golf."""
        hints = [
            "Use single-letter variable names",
            "Remove unnecessary whitespace",
            "Use list comprehensions instead of loops",
            "Chain operations where possible",
            "Use built-in functions creatively",
            "Consider using lambda functions",
            "Explore operator overloading tricks",
        ]
        
        if hint_index < len(hints):
            session.hints_used += 1
            return hints[hint_index]
        return None
    
    async def _build_result(self, session: GameSession) -> GameResult:
        """Build the game result."""
        time_taken = session.time_elapsed
        attempts = session.attempts
        hints_used = session.hints_used
        
        best_length = session.game_data["best_length"]
        par = session.game_data["par_score"]
        world_record = session.game_data["world_record"]
        
        # Base score based on code length vs par
        if session.status == GameStatus.COMPLETED and best_length < float("inf"):
            if best_length <= world_record:
                base_score = 150
            elif best_length <= par * 0.5:
                base_score = 130
            elif best_length <= par * 0.75:
                base_score = 110
            elif best_length <= par:
                base_score = 100
            else:
                base_score = max(50, 100 - (best_length - par))
        else:
            base_score = 0
        
        # Time bonus
        time_bonus = max(0, (session.time_limit - time_taken) / session.time_limit * 20)
        
        # Penalties
        hint_penalty = hints_used * 10
        
        final_score = max(0, base_score + time_bonus - hint_penalty)
        max_score = 170
        
        # XP calculation
        if session.status == GameStatus.COMPLETED:
            if best_length <= par:
                base_xp = 150
            else:
                base_xp = 100
        else:
            base_xp = 20
        
        bonus_xp = int(time_bonus) + (50 if best_length <= world_record else 0)
        
        return GameResult(
            session_id=session.id,
            user_id=session.user_id,
            game_mode="code_golf",
            challenge_id=session.challenge_id,
            success=session.status == GameStatus.COMPLETED,
            status=session.status,
            score=final_score,
            max_score=max_score,
            score_percentage=(final_score / max_score) * 100,
            xp_earned=base_xp,
            bonus_xp=bonus_xp,
            total_xp=base_xp + bonus_xp,
            time_taken=time_taken,
            attempts=attempts,
            hints_used=hints_used,
            breakdown={
                "base_score": base_score,
                "time_bonus": time_bonus,
                "hint_penalty": hint_penalty,
                "best_length": best_length if best_length < float("inf") else None,
                "par_score": par,
                "world_record": world_record,
                "language": session.game_data["language"],
            }
        )
