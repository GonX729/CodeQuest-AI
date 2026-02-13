"""
CodeQuest AI - Team Battle Game Mode
=====================================
Collaborative team competitions.
"""

from typing import Dict, Any, List, Optional
from uuid import uuid4
from datetime import datetime

from game_engine.base import (
    GameMode, GameSession, GameResult, GameStatus, GameEventType
)


class TeamBattleGame(GameMode):
    """
    Team Battle - Collaborative Competitions
    
    Teams of players work together to solve challenges. Each team member
    can contribute to different parts of the solution. Teaches teamwork,
    code integration, and collaborative problem-solving.
    
    Game Mechanics:
    - Team-based challenges
    - Role assignments
    - Code merging
    - Team scoring
    - Communication tools
    """
    
    name = "Team Battle"
    description = "Join forces with teammates to conquer coding challenges"
    icon = "👥"
    
    # Team roles
    ROLES = {
        "architect": {
            "name": "Architect",
            "description": "Designs the solution structure",
            "bonus": "Planning time extension",
        },
        "coder": {
            "name": "Coder",
            "description": "Implements the main logic",
            "bonus": "Code completion hints",
        },
        "tester": {
            "name": "Tester",
            "description": "Writes and runs tests",
            "bonus": "Extra test cases revealed",
        },
        "optimizer": {
            "name": "Optimizer",
            "description": "Improves performance",
            "bonus": "Performance metrics",
        },
    }
    
    async def initialize_session(
        self,
        user_id: str,
        challenge_id: str,
        **options
    ) -> GameSession:
        """Initialize a Team Battle game session."""
        team_id = options.get("team_id", str(uuid4()))
        
        session = GameSession(
            id=str(uuid4()),
            user_id=user_id,
            game_mode="team_battle",
            challenge_id=challenge_id,
            status=GameStatus.IN_PROGRESS,
            started_at=datetime.utcnow(),
            time_limit=options.get("time_limit", 1800),  # 30 minutes
            game_data={
                "team_id": team_id,
                "team_name": options.get("team_name", "Team Alpha"),
                "team_members": options.get("team_members", [user_id]),
                "member_roles": options.get("member_roles", {}),
                "challenge_parts": options.get("challenge_parts", []),
                "part_assignments": {},
                "submissions": {},
                "merged_solution": None,
                "team_score": 0,
                "individual_contributions": {},
                "chat_history": [],
            }
        )
        
        return session
    
    async def process_action(
        self,
        session: GameSession,
        action: str,
        data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Process player action in Team Battle."""
        if action == "assign_role":
            return await self._assign_role(session, data)
        elif action == "claim_part":
            return await self._claim_part(session, data)
        elif action == "submit_part":
            return await self._submit_part(session, data)
        elif action == "merge_solutions":
            return await self._merge_solutions(session)
        elif action == "submit_final":
            return await self._submit_final(session, data)
        elif action == "send_message":
            return await self._send_message(session, data)
        elif action == "get_team_status":
            return await self._get_team_status(session)
        else:
            return {"error": f"Unknown action: {action}"}
    
    async def _assign_role(
        self,
        session: GameSession,
        data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Assign a role to a team member."""
        member_id = data.get("member_id", session.user_id)
        role = data.get("role")
        
        if role not in self.ROLES:
            return {"error": f"Invalid role: {role}"}
        
        session.game_data["member_roles"][member_id] = role
        
        return {
            "success": True,
            "member_id": member_id,
            "role": role,
            "role_info": self.ROLES[role],
        }
    
    async def _claim_part(
        self,
        session: GameSession,
        data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Claim a part of the challenge to work on."""
        part_id = data.get("part_id")
        member_id = data.get("member_id", session.user_id)
        
        # Check if part is already claimed
        if part_id in session.game_data["part_assignments"]:
            current_owner = session.game_data["part_assignments"][part_id]
            if current_owner != member_id:
                return {
                    "error": f"Part already claimed by another team member",
                    "claimed_by": current_owner,
                }
        
        session.game_data["part_assignments"][part_id] = member_id
        
        return {
            "success": True,
            "part_id": part_id,
            "assigned_to": member_id,
        }
    
    async def _submit_part(
        self,
        session: GameSession,
        data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Submit a solution for a part of the challenge."""
        part_id = data.get("part_id")
        code = data.get("code", "")
        member_id = data.get("member_id", session.user_id)
        
        # Validate part assignment
        if session.game_data["part_assignments"].get(part_id) != member_id:
            return {"error": "You are not assigned to this part"}
        
        # Store submission
        session.game_data["submissions"][part_id] = {
            "code": code,
            "submitted_by": member_id,
            "timestamp": datetime.utcnow().isoformat(),
        }
        
        # Track contribution
        if member_id not in session.game_data["individual_contributions"]:
            session.game_data["individual_contributions"][member_id] = 0
        session.game_data["individual_contributions"][member_id] += 1
        
        return {
            "success": True,
            "part_id": part_id,
            "parts_completed": len(session.game_data["submissions"]),
            "total_parts": len(session.game_data["challenge_parts"]),
        }
    
    async def _merge_solutions(self, session: GameSession) -> Dict[str, Any]:
        """Merge all part solutions into a complete solution."""
        submissions = session.game_data["submissions"]
        parts = session.game_data["challenge_parts"]
        
        # Check if all parts are submitted
        missing_parts = [p["id"] for p in parts if p["id"] not in submissions]
        
        if missing_parts:
            return {
                "success": False,
                "message": "Not all parts have been submitted",
                "missing_parts": missing_parts,
            }
        
        # Merge code (simplified - real implementation would be more sophisticated)
        merged_code = "\n\n".join([
            f"# Part: {part['id']}\n{submissions[part['id']]['code']}"
            for part in parts
            if part["id"] in submissions
        ])
        
        session.game_data["merged_solution"] = merged_code
        
        return {
            "success": True,
            "merged_code": merged_code,
            "parts_merged": len(submissions),
        }
    
    async def _submit_final(
        self,
        session: GameSession,
        data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Submit the final merged solution."""
        code = data.get("code", session.game_data.get("merged_solution", ""))
        
        if not code:
            return {"error": "No solution to submit"}
        
        # Validate and score the solution
        # (In real implementation, this would run tests)
        score = await self._calculate_team_score(session, code)
        
        session.game_data["team_score"] = score
        session.score = score
        session.status = GameStatus.COMPLETED
        
        return {
            "success": True,
            "team_score": score,
            "message": "Team solution submitted successfully!",
        }
    
    async def _calculate_team_score(
        self,
        session: GameSession,
        code: str
    ) -> float:
        """Calculate the team's score."""
        # Base score for completion
        base_score = 100
        
        # Bonus for teamwork (all members contributed)
        contributions = session.game_data["individual_contributions"]
        team_size = len(session.game_data["team_members"])
        contributors = len(contributions)
        
        teamwork_bonus = 20 * (contributors / team_size) if team_size > 0 else 0
        
        # Time bonus
        time_elapsed = session.time_elapsed
        time_limit = session.time_limit
        time_bonus = max(0, (time_limit - time_elapsed) / time_limit * 30)
        
        return base_score + teamwork_bonus + time_bonus
    
    async def _send_message(
        self,
        session: GameSession,
        data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Send a message to the team chat."""
        message = data.get("message", "")
        member_id = data.get("member_id", session.user_id)
        
        chat_entry = {
            "member_id": member_id,
            "message": message,
            "timestamp": datetime.utcnow().isoformat(),
        }
        
        session.game_data["chat_history"].append(chat_entry)
        
        return {
            "success": True,
            "message_sent": True,
        }
    
    async def _get_team_status(self, session: GameSession) -> Dict[str, Any]:
        """Get current team status."""
        game_data = session.game_data
        
        return {
            "team_name": game_data["team_name"],
            "team_members": game_data["team_members"],
            "member_roles": game_data["member_roles"],
            "parts_completed": len(game_data["submissions"]),
            "total_parts": len(game_data["challenge_parts"]),
            "individual_contributions": game_data["individual_contributions"],
            "time_remaining": session.time_remaining,
        }
    
    async def submit_solution(self, session: GameSession, solution: str) -> GameResult:
        """Submit a team solution part."""
        # Submit as the current user's contribution
        await self._submit_part(session, {
            "part_index": len(session.game_data.get("submissions", [])),
            "code": solution,
        })
        return self._build_result(session)
    
    async def get_hint(self, session: GameSession, hint_index: int) -> Optional[str]:
        """Get a hint for team collaboration."""
        hints = [
            "Divide the problem among team members based on strengths",
            "Communicate frequently about your progress and blockers",
            "Review each other's code before integrating",
            "Focus on your assigned part and trust your teammates",
            "Use consistent coding style for easier integration",
        ]
        
        if 0 <= hint_index < len(hints):
            session.hints_used += 1
            return hints[hint_index]
        return None
    
    def _build_result(self, session: GameSession) -> GameResult:
        """Build GameResult from session state."""
        game_data = session.game_data
        time_taken = session.time_elapsed
        
        team_score = game_data.get("team_score", 0)
        team_size = len(game_data.get("team_members", []))
        contributors = len(game_data.get("individual_contributions", {}))
        
        # Individual XP based on contribution
        individual_contributions = game_data.get("individual_contributions", {}).get(session.user_id, 0)
        total_contributions = sum(game_data.get("individual_contributions", {}).values())
        
        contribution_ratio = individual_contributions / total_contributions if total_contributions > 0 else 0
        score_percentage = (team_score / 150) * 100
        
        # XP calculation
        base_xp = 100 if session.status == GameStatus.COMPLETED else 30
        contribution_xp = int(50 * contribution_ratio)
        teamwork_bonus = 25 if contributors == team_size and team_size > 0 else 0
        total_xp = base_xp + contribution_xp + teamwork_bonus
        
        return GameResult(
            session_id=session.id,
            user_id=session.user_id,
            game_mode="team_battle",
            challenge_id=session.challenge_id,
            success=session.status == GameStatus.COMPLETED,
            status=session.status,
            score=team_score,
            max_score=150,
            score_percentage=score_percentage,
            xp_earned=base_xp + contribution_xp,
            bonus_xp=teamwork_bonus,
            total_xp=total_xp,
            time_taken=time_taken,
            attempts=session.attempts,
            hints_used=session.hints_used,
            breakdown={
                "team_score": team_score,
                "team_name": game_data.get("team_name", ""),
                "team_size": team_size,
                "contributors": contributors,
                "individual_contributions": individual_contributions,
                "contribution_ratio": contribution_ratio,
                "teamwork_bonus": teamwork_bonus,
            }
        )
