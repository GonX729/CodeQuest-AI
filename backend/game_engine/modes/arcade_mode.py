"""
CodeQuest AI - Arcade Mode Game
================================
Quick mini-games compilation for fast-paced coding fun.
"""

from typing import Dict, Any, List, Optional
from uuid import uuid4
from datetime import datetime
import random

from game_engine.base import (
    GameMode, GameSession, GameResult, GameStatus, GameEventType
)


class ArcadeModeGame(GameMode):
    """
    Arcade Mode - Quick Mini-Games
    
    A collection of fast-paced coding mini-games. Each round presents
    a different type of quick challenge. Perfect for short breaks or
    daily practice.
    
    Game Mechanics:
    - Multiple mini-game types
    - Progressive difficulty
    - Combo multipliers
    - Lives system
    - High score tracking
    """
    
    name = "Arcade Mode"
    description = "Fast-paced mini-games for quick coding practice"
    icon = "🎮"
    
    # Mini-game types
    MINI_GAMES = {
        "quick_fix": {
            "name": "Quick Fix",
            "description": "Fix the single error in the code",
            "time_limit": 30,
        },
        "fill_blank": {
            "name": "Fill the Blank",
            "description": "Complete the missing code",
            "time_limit": 20,
        },
        "output_guess": {
            "name": "Output Guess",
            "description": "Predict the code output",
            "time_limit": 15,
        },
        "speed_type": {
            "name": "Speed Type",
            "description": "Type the code as fast as possible",
            "time_limit": 30,
        },
        "sort_lines": {
            "name": "Sort Lines",
            "description": "Arrange code lines in correct order",
            "time_limit": 25,
        },
        "true_false": {
            "name": "True or False",
            "description": "Is this code correct?",
            "time_limit": 10,
        },
    }
    
    async def initialize_session(
        self,
        user_id: str,
        challenge_id: str,
        **options
    ) -> GameSession:
        """Initialize an Arcade Mode game session."""
        session = GameSession(
            id=str(uuid4()),
            user_id=user_id,
            game_mode="arcade_mode",
            challenge_id=challenge_id,
            status=GameStatus.IN_PROGRESS,
            started_at=datetime.utcnow(),
            time_limit=options.get("time_limit", 300),  # 5 minute session
            game_data={
                "lives": options.get("lives", 3),
                "current_round": 0,
                "total_rounds": options.get("total_rounds", 10),
                "current_mini_game": None,
                "combo": 0,
                "max_combo": 0,
                "rounds_completed": [],
                "mini_game_queue": self._generate_mini_game_queue(options.get("total_rounds", 10)),
            }
        )
        
        return session
    
    def _generate_mini_game_queue(self, count: int) -> List[str]:
        """Generate a random queue of mini-games."""
        mini_game_types = list(self.MINI_GAMES.keys())
        queue = []
        for _ in range(count):
            queue.append(random.choice(mini_game_types))
        return queue
    
    async def process_action(
        self,
        session: GameSession,
        action: str,
        data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Process player action in Arcade Mode."""
        if action == "start_round":
            return await self._start_round(session)
        elif action == "submit_answer":
            return await self._submit_answer(session, data)
        elif action == "skip_round":
            return await self._skip_round(session)
        elif action == "get_status":
            return await self._get_status(session)
        else:
            return {"error": f"Unknown action: {action}"}
    
    async def _start_round(self, session: GameSession) -> Dict[str, Any]:
        """Start a new mini-game round."""
        game_data = session.game_data
        
        if game_data["current_round"] >= game_data["total_rounds"]:
            session.status = GameStatus.COMPLETED
            return {"complete": True, "message": "All rounds completed!"}
        
        if game_data["lives"] <= 0:
            session.status = GameStatus.FAILED
            return {"game_over": True, "message": "No lives remaining!"}
        
        # Get next mini-game
        mini_game_type = game_data["mini_game_queue"][game_data["current_round"]]
        mini_game_config = self.MINI_GAMES[mini_game_type]
        
        # Generate mini-game challenge
        challenge = await self._generate_mini_game(mini_game_type, game_data["current_round"])
        
        game_data["current_mini_game"] = {
            "type": mini_game_type,
            "config": mini_game_config,
            "challenge": challenge,
            "started_at": datetime.utcnow().isoformat(),
        }
        
        return {
            "round": game_data["current_round"] + 1,
            "mini_game": mini_game_type,
            "name": mini_game_config["name"],
            "description": mini_game_config["description"],
            "time_limit": mini_game_config["time_limit"],
            "challenge": challenge,
            "lives": game_data["lives"],
            "combo": game_data["combo"],
        }
    
    async def _generate_mini_game(
        self,
        mini_game_type: str,
        round_num: int
    ) -> Dict[str, Any]:
        """Generate a mini-game challenge."""
        difficulty = min(1 + round_num // 3, 5)  # Difficulty increases every 3 rounds
        
        if mini_game_type == "quick_fix":
            return {
                "code": "def hello():\n    print('Hello World')\n    retrun 'Done'",  # typo
                "correct_code": "def hello():\n    print('Hello World')\n    return 'Done'",
                "difficulty": difficulty,
            }
        elif mini_game_type == "fill_blank":
            return {
                "code": "for i in _____(5):\n    print(i)",
                "answer": "range",
                "difficulty": difficulty,
            }
        elif mini_game_type == "output_guess":
            return {
                "code": "print(2 ** 3)",
                "answer": "8",
                "difficulty": difficulty,
            }
        elif mini_game_type == "speed_type":
            return {
                "code_to_type": "print('Hello, World!')",
                "difficulty": difficulty,
            }
        elif mini_game_type == "sort_lines":
            return {
                "shuffled_lines": ["print(result)", "result = a + b", "a = 5", "b = 3"],
                "correct_order": ["a = 5", "b = 3", "result = a + b", "print(result)"],
                "difficulty": difficulty,
            }
        elif mini_game_type == "true_false":
            return {
                "code": "x = [1, 2, 3]\nprint(len(x))",
                "claim": "This code prints 3",
                "answer": True,
                "difficulty": difficulty,
            }
        
        return {"difficulty": difficulty}
    
    async def _submit_answer(
        self,
        session: GameSession,
        data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Submit an answer for the current mini-game."""
        game_data = session.game_data
        current_game = game_data["current_mini_game"]
        
        if not current_game:
            return {"error": "No active mini-game"}
        
        answer = data.get("answer")
        challenge = current_game["challenge"]
        
        # Check answer based on mini-game type
        correct = await self._check_answer(current_game["type"], answer, challenge)
        
        # Calculate time taken
        started_at = datetime.fromisoformat(current_game["started_at"])
        time_taken = (datetime.utcnow() - started_at).total_seconds()
        time_limit = current_game["config"]["time_limit"]
        
        # Time bonus for fast answers
        time_bonus = max(0, (time_limit - time_taken) / time_limit * 50) if correct else 0
        
        if correct:
            game_data["combo"] += 1
            if game_data["combo"] > game_data["max_combo"]:
                game_data["max_combo"] = game_data["combo"]
            
            # Combo bonus
            combo_multiplier = min(1 + game_data["combo"] * 0.1, 2.0)
            round_score = int((100 + time_bonus) * combo_multiplier)
            
            session.score += round_score
        else:
            game_data["combo"] = 0
            game_data["lives"] -= 1
            round_score = 0
        
        # Record round result
        game_data["rounds_completed"].append({
            "round": game_data["current_round"] + 1,
            "mini_game": current_game["type"],
            "correct": correct,
            "time_taken": time_taken,
            "score": round_score,
        })
        
        game_data["current_round"] += 1
        game_data["current_mini_game"] = None
        session.attempts += 1
        
        # Check for game end
        if game_data["lives"] <= 0:
            session.status = GameStatus.FAILED
            return {
                "correct": correct,
                "game_over": True,
                "message": "Game Over! No lives remaining.",
                "final_score": session.score,
            }
        
        if game_data["current_round"] >= game_data["total_rounds"]:
            session.status = GameStatus.COMPLETED
            return {
                "correct": correct,
                "complete": True,
                "message": "Congratulations! All rounds completed!",
                "final_score": session.score,
            }
        
        return {
            "correct": correct,
            "round_score": round_score,
            "total_score": session.score,
            "combo": game_data["combo"],
            "lives": game_data["lives"],
            "rounds_remaining": game_data["total_rounds"] - game_data["current_round"],
        }
    
    async def _check_answer(
        self,
        mini_game_type: str,
        answer: Any,
        challenge: Dict[str, Any]
    ) -> bool:
        """Check if the answer is correct."""
        if mini_game_type == "quick_fix":
            return answer.strip() == challenge["correct_code"].strip()
        elif mini_game_type == "fill_blank":
            return answer.strip().lower() == challenge["answer"].lower()
        elif mini_game_type == "output_guess":
            return str(answer).strip() == str(challenge["answer"]).strip()
        elif mini_game_type == "speed_type":
            return answer.strip() == challenge["code_to_type"].strip()
        elif mini_game_type == "sort_lines":
            return answer == challenge["correct_order"]
        elif mini_game_type == "true_false":
            return answer == challenge["answer"]
        
        return False
    
    async def _skip_round(self, session: GameSession) -> Dict[str, Any]:
        """Skip the current round (costs a life)."""
        game_data = session.game_data
        
        game_data["lives"] -= 1
        game_data["combo"] = 0
        game_data["current_round"] += 1
        game_data["current_mini_game"] = None
        
        if game_data["lives"] <= 0:
            session.status = GameStatus.FAILED
            return {"game_over": True, "message": "No lives remaining!"}
        
        return {
            "skipped": True,
            "lives": game_data["lives"],
            "rounds_remaining": game_data["total_rounds"] - game_data["current_round"],
        }
    
    async def _get_status(self, session: GameSession) -> Dict[str, Any]:
        """Get current game status."""
        game_data = session.game_data
        
        return {
            "score": session.score,
            "lives": game_data["lives"],
            "current_round": game_data["current_round"],
            "total_rounds": game_data["total_rounds"],
            "combo": game_data["combo"],
            "max_combo": game_data["max_combo"],
        }
    
    async def submit_solution(self, session: GameSession, solution: str) -> GameResult:
        """Submit an arcade answer."""
        # Process as a submit action
        await self._submit_answer(session, {"answer": solution})
        return self._build_result(session)
    
    async def get_hint(self, session: GameSession, hint_index: int) -> Optional[str]:
        """Get a hint for the current mini-game."""
        current_game = session.game_data.get("current_mini_game")
        if not current_game:
            return None
        
        hints = {
            "quick_fix": [
                "Look for syntax errors like missing colons or parentheses",
                "Check for incorrect indentation",
                "Look for typos in keywords",
            ],
            "fill_blank": [
                "Think about what keyword or operator fits here",
                "Consider the context of the surrounding code",
                "What would make this code work correctly?",
            ],
            "output_guess": [
                "Trace through the code step by step",
                "Track variable values as they change",
                "Consider edge cases in the logic",
            ],
            "speed_type": [
                "Focus on accuracy over speed",
                "Watch for special characters",
                "Keep your fingers on home row",
            ],
            "sort_lines": [
                "Think about proper code structure",
                "Consider what needs to be defined before it's used",
                "Look at indentation for clues",
            ],
            "true_false": [
                "Think carefully about Python/JavaScript semantics",
                "Consider edge cases",
                "Remember language-specific quirks",
            ],
        }
        
        game_hints = hints.get(current_game.get("type", ""), ["Think carefully about the problem"])
        if 0 <= hint_index < len(game_hints):
            session.hints_used += 1
            return game_hints[hint_index]
        return None
    
    def _build_result(self, session: GameSession) -> GameResult:
        """Build GameResult from session state."""
        game_data = session.game_data
        time_taken = session.time_elapsed
        
        rounds_correct = sum(1 for r in game_data.get("rounds_completed", []) if r.get("correct"))
        total_rounds = len(game_data.get("rounds_completed", []))
        
        # Score is accumulated during play
        final_score = session.score
        
        # Bonus for completing all rounds
        if session.status == GameStatus.COMPLETED:
            completion_bonus = 200
            final_score += completion_bonus
        else:
            completion_bonus = 0
        
        # Combo bonus
        combo_bonus = game_data.get("max_combo", 0) * 10
        final_score += combo_bonus
        
        max_score = total_rounds * 200 + 200 + 100 if total_rounds > 0 else 500
        score_percentage = (final_score / max_score) * 100 if max_score > 0 else 0
        
        # XP calculation
        base_xp = rounds_correct * 10
        bonus_xp = game_data.get("max_combo", 0) * 5 + (50 if session.status == GameStatus.COMPLETED else 0)
        total_xp = base_xp + bonus_xp
        
        return GameResult(
            session_id=session.id,
            user_id=session.user_id,
            game_mode="arcade_mode",
            challenge_id=session.challenge_id,
            success=session.status == GameStatus.COMPLETED,
            status=session.status,
            score=final_score,
            max_score=max_score,
            score_percentage=score_percentage,
            xp_earned=base_xp,
            bonus_xp=bonus_xp,
            total_xp=total_xp,
            time_taken=time_taken,
            attempts=total_rounds,
            hints_used=session.hints_used,
            breakdown={
                "rounds_completed": total_rounds,
                "rounds_correct": rounds_correct,
                "accuracy": rounds_correct / total_rounds if total_rounds > 0 else 0,
                "max_combo": game_data.get("max_combo", 0),
                "completion_bonus": completion_bonus,
                "combo_bonus": combo_bonus,
                "lives_remaining": game_data.get("lives", 0),
            }
        )
