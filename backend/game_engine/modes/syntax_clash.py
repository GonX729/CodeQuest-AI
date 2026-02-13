"""
CodeQuest AI - Syntax Clash Game Mode
======================================
PvP competitive coding battles.
"""

from typing import Dict, Any, List, Optional
from uuid import uuid4
from datetime import datetime, timedelta
from enum import Enum

from game_engine.base import (
    GameMode, GameSession, GameResult, GameStatus, GameEventType
)


class MatchState(str, Enum):
    """Match states for PvP battles."""
    WAITING = "waiting"
    COUNTDOWN = "countdown"
    ACTIVE = "active"
    JUDGING = "judging"
    COMPLETED = "completed"
    CANCELLED = "cancelled"


class SyntaxClashGame(GameMode):
    """
    Syntax Clash - 1v1 PvP Battles
    
    Real-time competitive coding where two players race to
    solve the same challenge. Winner is determined by speed
    and solution quality.
    
    Game Mechanics:
    - Real-time matchmaking
    - Same challenge for both players
    - Live progress tracking
    - ELO rating changes
    """
    
    name = "Syntax Clash"
    description = "Battle other coders in real-time 1v1 matches"
    icon = "⚔️"
    
    # Match settings
    COUNTDOWN_DURATION = 5  # seconds
    ROUND_TIME_LIMIT = 300  # 5 minutes per round
    MAX_ROUNDS = 3  # Best of 3
    
    # Scoring
    SPEED_BONUS_THRESHOLD = 0.5  # Complete in 50% of time for bonus
    QUALITY_WEIGHT = 0.6
    SPEED_WEIGHT = 0.4
    
    async def initialize_session(
        self,
        user_id: str,
        challenge_id: str,
        **options
    ) -> GameSession:
        """Initialize a Syntax Clash match session."""
        session = GameSession(
            id=str(uuid4()),
            user_id=user_id,
            game_mode="syntax_clash",
            challenge_id=challenge_id,
            status=GameStatus.WAITING,
            started_at=datetime.utcnow(),
            time_limit=self.ROUND_TIME_LIMIT * self.MAX_ROUNDS,
            game_data={
                "match_state": MatchState.WAITING,
                "opponent_id": options.get("opponent_id"),
                "players": {
                    user_id: {
                        "username": options.get("username", "Player 1"),
                        "elo": options.get("user_elo", 1000),
                        "rounds_won": 0,
                        "current_submission": None,
                        "submissions": [],
                        "ready": False,
                    }
                },
                "current_round": 0,
                "rounds": [],
                "challenges": options.get("challenges", []),
                "winner_id": None,
                "elo_change": 0,
            }
        )
        
        # Add opponent if provided
        if options.get("opponent_id"):
            session.game_data["players"][options["opponent_id"]] = {
                "username": options.get("opponent_username", "Player 2"),
                "elo": options.get("opponent_elo", 1000),
                "rounds_won": 0,
                "current_submission": None,
                "submissions": [],
                "ready": False,
            }
        
        return session
    
    async def process_action(
        self,
        session: GameSession,
        action: str,
        data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Process player action in Syntax Clash."""
        user_id = data.get("user_id", session.user_id)
        
        if action == "join_match":
            return await self._join_match(session, data)
        elif action == "player_ready":
            return await self._player_ready(session, user_id)
        elif action == "submit_code":
            return await self._submit_code(session, user_id, data)
        elif action == "get_match_state":
            return await self._get_match_state(session, user_id)
        elif action == "forfeit":
            return await self._forfeit(session, user_id)
        elif action == "send_emote":
            return await self._send_emote(session, user_id, data.get("emote", ""))
        else:
            return {"success": False, "error": "Unknown action"}
    
    async def submit_solution(
        self,
        session: GameSession,
        solution: str
    ) -> GameResult:
        """Submit solution for current round."""
        result = await self._submit_code(session, session.user_id, {"code": solution})
        
        # Check if match is complete
        if session.game_data["match_state"] == MatchState.COMPLETED:
            return await self._get_final_result(session)
        
        # Return interim result
        return GameResult(
            session_id=session.id,
            user_id=session.user_id,
            game_mode="syntax_clash",
            challenge_id=session.challenge_id,
            success=result.get("accepted", False),
            status=GameStatus.IN_PROGRESS,
            score=0,
            max_score=100,
            score_percentage=0,
            xp_earned=0,
            bonus_xp=0,
            total_xp=0,
            time_taken=session.time_elapsed,
            attempts=session.attempts,
            hints_used=0,
            breakdown={
                "round": session.game_data["current_round"],
                "submission_accepted": result.get("accepted", False),
            }
        )
    
    async def get_hint(
        self,
        session: GameSession,
        hint_index: int
    ) -> Optional[str]:
        """Hints disabled in PvP mode."""
        return None  # No hints in competitive mode
    
    async def _join_match(
        self,
        session: GameSession,
        data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Player joins the match."""
        opponent_id = data.get("opponent_id")
        
        if opponent_id and opponent_id not in session.game_data["players"]:
            session.game_data["players"][opponent_id] = {
                "username": data.get("opponent_username", "Opponent"),
                "elo": data.get("opponent_elo", 1000),
                "rounds_won": 0,
                "current_submission": None,
                "submissions": [],
                "ready": False,
            }
            session.game_data["opponent_id"] = opponent_id
        
        # Check if both players present
        if len(session.game_data["players"]) >= 2:
            return {
                "success": True,
                "message": "Match ready! Waiting for players to ready up.",
                "match_state": MatchState.WAITING,
            }
        
        return {
            "success": True,
            "message": "Waiting for opponent...",
            "match_state": MatchState.WAITING,
        }
    
    async def _player_ready(
        self,
        session: GameSession,
        user_id: str
    ) -> Dict[str, Any]:
        """Mark player as ready."""
        if user_id not in session.game_data["players"]:
            return {"success": False, "error": "Player not in match"}
        
        session.game_data["players"][user_id]["ready"] = True
        
        # Check if all players ready
        all_ready = all(p["ready"] for p in session.game_data["players"].values())
        
        if all_ready and len(session.game_data["players"]) >= 2:
            # Start countdown
            session.game_data["match_state"] = MatchState.COUNTDOWN
            session.game_data["countdown_start"] = datetime.utcnow().isoformat()
            
            return {
                "success": True,
                "all_ready": True,
                "match_state": MatchState.COUNTDOWN,
                "countdown": self.COUNTDOWN_DURATION,
                "message": "Match starting!",
            }
        
        return {
            "success": True,
            "ready": True,
            "all_ready": False,
            "message": "Waiting for opponent to ready up...",
        }
    
    async def _submit_code(
        self,
        session: GameSession,
        user_id: str,
        data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Submit code for current round."""
        if session.game_data["match_state"] != MatchState.ACTIVE:
            return {"success": False, "error": "Match is not active"}
        
        if user_id not in session.game_data["players"]:
            return {"success": False, "error": "Player not in match"}
        
        code = data.get("code", "")
        session.attempts += 1
        
        # Evaluate submission (simplified)
        evaluation = await self._evaluate_submission(session, code)
        
        player_data = session.game_data["players"][user_id]
        submission = {
            "code": code,
            "submitted_at": datetime.utcnow().isoformat(),
            "round": session.game_data["current_round"],
            "evaluation": evaluation,
        }
        
        player_data["submissions"].append(submission)
        
        if evaluation["accepted"]:
            player_data["current_submission"] = submission
            
            # Check if this wins the round
            round_result = await self._check_round_winner(session)
            
            return {
                "success": True,
                "accepted": True,
                "score": evaluation["score"],
                "time_taken": evaluation["time_taken"],
                "round_complete": round_result.get("round_complete", False),
                "round_winner": round_result.get("winner"),
                "message": "Solution accepted!",
            }
        
        return {
            "success": True,
            "accepted": False,
            "error": evaluation.get("error", "Solution not accepted"),
            "test_results": evaluation.get("test_results", []),
        }
    
    async def _check_round_winner(self, session: GameSession) -> Dict[str, Any]:
        """Check if round has a winner."""
        players = session.game_data["players"]
        
        # Get submissions for current round
        submissions = {}
        for player_id, player_data in players.items():
            if player_data["current_submission"]:
                sub = player_data["current_submission"]
                if sub["round"] == session.game_data["current_round"]:
                    submissions[player_id] = sub
        
        # Both players submitted - determine winner
        if len(submissions) == 2:
            winner_id = await self._determine_round_winner(submissions)
            players[winner_id]["rounds_won"] += 1
            
            round_data = {
                "round": session.game_data["current_round"],
                "winner_id": winner_id,
                "submissions": submissions,
            }
            session.game_data["rounds"].append(round_data)
            
            # Check for match winner
            for player_id, player_data in players.items():
                if player_data["rounds_won"] >= 2:  # Best of 3
                    session.game_data["winner_id"] = player_id
                    session.game_data["match_state"] = MatchState.COMPLETED
                    session.status = GameStatus.COMPLETED
                    session.ended_at = datetime.utcnow()
                    
                    return {
                        "round_complete": True,
                        "winner": winner_id,
                        "match_complete": True,
                        "match_winner": player_id,
                    }
            
            # Start next round
            session.game_data["current_round"] += 1
            for player_data in players.values():
                player_data["current_submission"] = None
            
            return {
                "round_complete": True,
                "winner": winner_id,
                "match_complete": False,
                "next_round": session.game_data["current_round"],
            }
        
        return {"round_complete": False}
    
    async def _determine_round_winner(
        self,
        submissions: Dict[str, Dict[str, Any]]
    ) -> str:
        """Determine round winner based on score and time."""
        scores = {}
        
        for player_id, submission in submissions.items():
            eval_data = submission["evaluation"]
            
            # Combined score: quality * weight + speed * weight
            quality_score = eval_data["score"]
            speed_score = max(0, 100 - eval_data["time_taken"])  # Faster = better
            
            combined = (
                quality_score * self.QUALITY_WEIGHT +
                speed_score * self.SPEED_WEIGHT
            )
            scores[player_id] = combined
        
        # Return player with highest score
        return max(scores, key=scores.get)
    
    async def _evaluate_submission(
        self,
        session: GameSession,
        code: str
    ) -> Dict[str, Any]:
        """Evaluate submitted code."""
        # Simplified evaluation
        # In production, this would run actual tests
        
        start_time = session.started_at
        time_taken = (datetime.utcnow() - start_time).total_seconds()
        
        # Simulate test results
        has_solution = len(code.strip()) > 10
        
        if has_solution:
            return {
                "accepted": True,
                "score": 85 + (15 if len(code) < 200 else 0),  # Bonus for concise code
                "time_taken": time_taken,
                "test_results": [
                    {"test": 1, "passed": True},
                    {"test": 2, "passed": True},
                    {"test": 3, "passed": True},
                ],
            }
        
        return {
            "accepted": False,
            "score": 0,
            "time_taken": time_taken,
            "error": "Solution incomplete",
            "test_results": [
                {"test": 1, "passed": False, "error": "No output"},
            ],
        }
    
    async def _get_match_state(
        self,
        session: GameSession,
        user_id: str
    ) -> Dict[str, Any]:
        """Get current match state."""
        players = session.game_data["players"]
        
        # Build safe player data (no code visible)
        player_info = {}
        for pid, pdata in players.items():
            player_info[pid] = {
                "username": pdata["username"],
                "elo": pdata["elo"],
                "rounds_won": pdata["rounds_won"],
                "has_submitted": pdata["current_submission"] is not None,
                "ready": pdata["ready"],
            }
        
        return {
            "success": True,
            "match_state": session.game_data["match_state"],
            "current_round": session.game_data["current_round"],
            "players": player_info,
            "rounds": len(session.game_data["rounds"]),
            "your_rounds_won": players.get(user_id, {}).get("rounds_won", 0),
            "time_elapsed": session.time_elapsed,
        }
    
    async def _forfeit(
        self,
        session: GameSession,
        user_id: str
    ) -> Dict[str, Any]:
        """Player forfeits the match."""
        if user_id not in session.game_data["players"]:
            return {"success": False, "error": "Player not in match"}
        
        # Other player wins
        players = session.game_data["players"]
        opponent_id = next(
            (pid for pid in players.keys() if pid != user_id),
            None
        )
        
        if opponent_id:
            session.game_data["winner_id"] = opponent_id
        
        session.game_data["match_state"] = MatchState.COMPLETED
        session.status = GameStatus.FAILED
        session.ended_at = datetime.utcnow()
        
        return {
            "success": True,
            "forfeited": True,
            "winner_id": opponent_id,
            "message": "You have forfeited the match.",
        }
    
    async def _send_emote(
        self,
        session: GameSession,
        user_id: str,
        emote: str
    ) -> Dict[str, Any]:
        """Send an emote to opponent."""
        allowed_emotes = ["👋", "👍", "🔥", "😅", "🤔", "⚡", "🎉", "💪"]
        
        if emote not in allowed_emotes:
            return {"success": False, "error": "Invalid emote"}
        
        # In production, this would broadcast via WebSocket
        return {
            "success": True,
            "emote": emote,
            "from_user": user_id,
        }
    
    async def _get_final_result(self, session: GameSession) -> GameResult:
        """Get final match result."""
        winner_id = session.game_data["winner_id"]
        is_winner = winner_id == session.user_id
        
        # Calculate ELO change
        players = session.game_data["players"]
        user_data = players.get(session.user_id, {})
        opponent_id = session.game_data.get("opponent_id")
        opponent_data = players.get(opponent_id, {}) if opponent_id else {}
        
        user_elo = user_data.get("elo", 1000)
        opponent_elo = opponent_data.get("elo", 1000)
        
        # Simple ELO calculation
        k_factor = 32
        expected = 1 / (1 + 10 ** ((opponent_elo - user_elo) / 400))
        actual = 1 if is_winner else 0
        elo_change = int(k_factor * (actual - expected))
        
        session.game_data["elo_change"] = elo_change
        
        # Calculate score
        rounds_won = user_data.get("rounds_won", 0)
        score = rounds_won * 33.33
        
        # Calculate XP
        base_xp = 100 if is_winner else 50  # Participation XP
        bonus_xp = 50 if is_winner else 0   # Win bonus
        
        session.score = score
        
        return GameResult(
            session_id=session.id,
            user_id=session.user_id,
            game_mode="syntax_clash",
            challenge_id=session.challenge_id,
            success=is_winner,
            status=GameStatus.COMPLETED,
            score=score,
            max_score=100,
            score_percentage=score,
            xp_earned=base_xp,
            bonus_xp=bonus_xp,
            total_xp=base_xp + bonus_xp,
            time_taken=session.time_elapsed,
            attempts=session.attempts,
            hints_used=0,
            breakdown={
                "winner": is_winner,
                "rounds_won": rounds_won,
                "rounds_lost": self.MAX_ROUNDS - 1 - rounds_won if is_winner else self.MAX_ROUNDS - rounds_won,
                "elo_change": elo_change,
                "new_elo": user_elo + elo_change,
                "opponent_username": opponent_data.get("username", "Unknown"),
            }
        )
