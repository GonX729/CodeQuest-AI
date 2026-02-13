"""
CodeQuest AI - Code Prediction Game Mode
=========================================
Predict code output challenges.
"""

from typing import Dict, Any, List, Optional
from uuid import uuid4
from datetime import datetime

from game_engine.base import (
    GameMode, GameSession, GameResult, GameStatus, GameEventType
)


class CodePredictionGame(GameMode):
    """
    Code Prediction - Predict the Output
    
    Players analyze code snippets and predict their output without
    running them. Teaches code reading, mental execution, and deep
    understanding of language semantics.
    
    Game Mechanics:
    - Multiple choice and free text
    - Increasing complexity
    - Streak bonuses
    - Time pressure
    - Explanation mode
    """
    
    name = "Code Prediction"
    description = "Read code and predict its output without running it"
    icon = "🔮"
    
    # Prediction categories
    CATEGORIES = {
        "basic_output": "Basic Output",
        "loops": "Loop Iterations",
        "recursion": "Recursion",
        "exceptions": "Error Handling",
        "edge_cases": "Edge Cases",
        "tricky": "Tricky Code",
    }
    
    async def initialize_session(
        self,
        user_id: str,
        challenge_id: str,
        **options
    ) -> GameSession:
        """Initialize a Code Prediction game session."""
        session = GameSession(
            id=str(uuid4()),
            user_id=user_id,
            game_mode="code_prediction",
            challenge_id=challenge_id,
            status=GameStatus.IN_PROGRESS,
            started_at=datetime.utcnow(),
            time_limit=options.get("time_limit", 600),  # 10 minutes
            game_data={
                "challenges": options.get("challenges", []),
                "current_challenge": 0,
                "answers": [],
                "streak": 0,
                "max_streak": 0,
                "category": options.get("category", "basic_output"),
                "difficulty": options.get("difficulty", "medium"),
                "mode": options.get("mode", "multiple_choice"),  # or "free_text"
            }
        )
        
        return session
    
    async def process_action(
        self,
        session: GameSession,
        action: str,
        data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Process player action in Code Prediction."""
        if action == "get_challenge":
            return await self._get_challenge(session)
        elif action == "submit_prediction":
            return await self._submit_prediction(session, data)
        elif action == "explain_answer":
            return await self._explain_answer(session)
        elif action == "skip_challenge":
            return await self._skip_challenge(session)
        elif action == "get_hint":
            return await self._get_hint(session)
        else:
            return {"error": f"Unknown action: {action}"}
    
    async def _get_challenge(self, session: GameSession) -> Dict[str, Any]:
        """Get the current code challenge."""
        game_data = session.game_data
        current_idx = game_data["current_challenge"]
        
        if current_idx >= len(game_data["challenges"]):
            session.status = GameStatus.COMPLETED
            return {
                "complete": True,
                "message": "All challenges completed!",
                "final_stats": {
                    "correct": sum(1 for a in game_data["answers"] if a["correct"]),
                    "total": len(game_data["answers"]),
                    "max_streak": game_data["max_streak"],
                },
            }
        
        challenge = game_data["challenges"][current_idx]
        
        response = {
            "challenge_number": current_idx + 1,
            "total_challenges": len(game_data["challenges"]),
            "code": challenge["code"],
            "language": challenge.get("language", "python"),
            "streak": game_data["streak"],
        }
        
        # Add options for multiple choice
        if game_data["mode"] == "multiple_choice":
            response["options"] = challenge.get("options", [])
        
        return response
    
    async def _submit_prediction(
        self,
        session: GameSession,
        data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Submit a prediction for the current challenge."""
        game_data = session.game_data
        current_idx = game_data["current_challenge"]
        
        if current_idx >= len(game_data["challenges"]):
            return {"error": "No more challenges"}
        
        challenge = game_data["challenges"][current_idx]
        prediction = data.get("prediction", "")
        
        session.attempts += 1
        
        # Normalize answers for comparison
        correct_answer = str(challenge.get("answer", "")).strip()
        user_answer = str(prediction).strip()
        
        # Check correctness (case-insensitive for text outputs)
        is_correct = self._compare_outputs(user_answer, correct_answer)
        
        # Calculate points
        base_points = 100
        streak_multiplier = 1 + (game_data["streak"] * 0.1)  # 10% per streak
        
        if is_correct:
            game_data["streak"] += 1
            if game_data["streak"] > game_data["max_streak"]:
                game_data["max_streak"] = game_data["streak"]
            
            points = int(base_points * streak_multiplier)
            session.score += points
        else:
            game_data["streak"] = 0
            points = 0
        
        # Record answer
        game_data["answers"].append({
            "challenge_idx": current_idx,
            "prediction": user_answer,
            "correct_answer": correct_answer,
            "correct": is_correct,
            "points": points,
        })
        
        # Move to next challenge
        game_data["current_challenge"] += 1
        
        response = {
            "correct": is_correct,
            "your_answer": user_answer,
            "correct_answer": correct_answer,
            "points_earned": points,
            "streak": game_data["streak"],
        }
        
        # Check if complete
        if game_data["current_challenge"] >= len(game_data["challenges"]):
            session.status = GameStatus.COMPLETED
            response["complete"] = True
            response["final_score"] = session.score
        
        return response
    
    def _compare_outputs(self, user: str, correct: str) -> bool:
        """Compare user answer with correct answer."""
        # Normalize whitespace
        user_normalized = ' '.join(user.split())
        correct_normalized = ' '.join(correct.split())
        
        # Case-insensitive comparison for most outputs
        if user_normalized.lower() == correct_normalized.lower():
            return True
        
        # Try numeric comparison
        try:
            if float(user) == float(correct):
                return True
        except (ValueError, TypeError):
            pass
        
        # Check for common format variations
        # e.g., "None" vs "null", "True" vs "true"
        equivalents = {
            "none": ["null", "nil"],
            "true": ["1", "yes"],
            "false": ["0", "no"],
        }
        
        user_lower = user_normalized.lower()
        correct_lower = correct_normalized.lower()
        
        for key, values in equivalents.items():
            if correct_lower == key and user_lower in values:
                return True
            if user_lower == key and correct_lower in values:
                return True
        
        return False
    
    async def _explain_answer(self, session: GameSession) -> Dict[str, Any]:
        """Get an explanation for the last answer."""
        game_data = session.game_data
        
        if not game_data["answers"]:
            return {"error": "No previous answer to explain"}
        
        last_answer = game_data["answers"][-1]
        challenge_idx = last_answer["challenge_idx"]
        challenge = game_data["challenges"][challenge_idx]
        
        session.hints_used += 1
        
        return {
            "code": challenge["code"],
            "correct_answer": last_answer["correct_answer"],
            "explanation": challenge.get("explanation", "Study how the code executes step by step."),
            "step_by_step": challenge.get("step_by_step", []),
        }
    
    async def _skip_challenge(self, session: GameSession) -> Dict[str, Any]:
        """Skip the current challenge."""
        game_data = session.game_data
        current_idx = game_data["current_challenge"]
        
        if current_idx >= len(game_data["challenges"]):
            return {"error": "No more challenges"}
        
        challenge = game_data["challenges"][current_idx]
        
        # Record as skipped (incorrect)
        game_data["answers"].append({
            "challenge_idx": current_idx,
            "prediction": "(skipped)",
            "correct_answer": challenge.get("answer", ""),
            "correct": False,
            "points": 0,
            "skipped": True,
        })
        
        # Reset streak
        game_data["streak"] = 0
        
        # Move to next
        game_data["current_challenge"] += 1
        
        return {
            "skipped": True,
            "correct_answer": challenge.get("answer", ""),
            "challenges_remaining": len(game_data["challenges"]) - game_data["current_challenge"],
        }
    
    async def _get_hint(self, session: GameSession) -> Dict[str, Any]:
        """Get a hint for the current challenge."""
        game_data = session.game_data
        current_idx = game_data["current_challenge"]
        
        if current_idx >= len(game_data["challenges"]):
            return {"error": "No current challenge"}
        
        challenge = game_data["challenges"][current_idx]
        session.hints_used += 1
        
        hints = challenge.get("hints", [])
        hint_idx = min(session.hints_used - 1, len(hints) - 1)
        
        if hints and hint_idx >= 0:
            hint = hints[hint_idx]
        else:
            # Generate a generic hint
            hint = "Trace through the code line by line..."
        
        return {
            "hint": hint,
            "hints_used": session.hints_used,
        }
    
    async def submit_solution(self, session: GameSession, solution: str) -> GameResult:
        """Submit an answer prediction."""
        await self._submit_answer(session, {"answer": solution})
        return self._build_result(session)
    
    async def get_hint(self, session: GameSession, hint_index: int) -> Optional[str]:
        """Get a hint for the current prediction challenge."""
        game_data = session.game_data
        current_idx = game_data.get("current_challenge", 0)
        
        if current_idx >= len(game_data.get("challenges", [])):
            return None
        
        challenge = game_data["challenges"][current_idx]
        hints = challenge.get("hints", [
            "Trace through the code step by step",
            "Pay attention to variable values as they change",
            "Consider edge cases and special values",
        ])
        
        if 0 <= hint_index < len(hints):
            session.hints_used += 1
            return hints[hint_index]
        return None
    
    def _build_result(self, session: GameSession) -> GameResult:
        """Build GameResult from session state."""
        game_data = session.game_data
        time_taken = session.time_elapsed
        
        answers = game_data.get("answers", [])
        correct_count = sum(1 for a in answers if a.get("correct"))
        total_count = len(answers)
        
        accuracy = correct_count / total_count if total_count > 0 else 0
        max_streak = game_data.get("max_streak", 0)
        
        # Score is accumulated during play
        final_score = session.score
        
        # Time bonus
        time_bonus = max(0, (session.time_limit - time_taken) / session.time_limit * 50)
        final_score += time_bonus
        
        # Streak bonus
        streak_bonus = max_streak * 20
        final_score += streak_bonus
        
        # Hint penalty
        hint_penalty = session.hints_used * 15
        final_score = max(0, final_score - hint_penalty)
        
        max_score = total_count * 150 + 50 + 200 if total_count > 0 else 400
        score_percentage = (final_score / max_score) * 100 if max_score > 0 else 0
        
        # XP calculation
        base_xp = correct_count * 15
        accuracy_bonus = int(50 * accuracy)
        streak_xp = max_streak * 10
        total_xp = base_xp + accuracy_bonus + streak_xp
        
        return GameResult(
            session_id=session.id,
            user_id=session.user_id,
            game_mode="code_prediction",
            challenge_id=session.challenge_id,
            success=accuracy >= 0.6,  # 60% to pass
            status=session.status,
            score=final_score,
            max_score=max_score,
            score_percentage=score_percentage,
            xp_earned=base_xp,
            bonus_xp=accuracy_bonus + streak_xp,
            total_xp=total_xp,
            time_taken=time_taken,
            attempts=session.attempts,
            hints_used=session.hints_used,
            breakdown={
                "correct": correct_count,
                "total": total_count,
                "accuracy": round(accuracy * 100, 1),
                "max_streak": max_streak,
                "time_bonus": time_bonus,
                "streak_bonus": streak_bonus,
                "hint_penalty": hint_penalty,
                "category": game_data.get("category", "general"),
            }
        )
