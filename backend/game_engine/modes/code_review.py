"""
CodeQuest AI - Code Review Game Mode
=====================================
Find issues in code reviews.
"""

from typing import Dict, Any, List, Optional
from uuid import uuid4
from datetime import datetime

from game_engine.base import (
    GameMode, GameSession, GameResult, GameStatus, GameEventType
)


class CodeReviewGame(GameMode):
    """
    Code Review - Find the Issues
    
    Players review code and identify bugs, security issues, performance
    problems, and style violations. Teaches code review skills, attention
    to detail, and best practices awareness.
    
    Game Mechanics:
    - Multiple issue categories
    - Severity levels
    - Partial credit
    - Time pressure
    - Explanation required
    """
    
    name = "Code Review"
    description = "Review code and spot bugs, security issues, and bad practices"
    icon = "📝"
    
    # Issue categories
    ISSUE_TYPES = {
        "bug": {
            "name": "Bug",
            "description": "Logic or runtime errors",
            "severity_range": [1, 5],
            "points": 20,
        },
        "security": {
            "name": "Security",
            "description": "Security vulnerabilities",
            "severity_range": [3, 5],
            "points": 30,
        },
        "performance": {
            "name": "Performance",
            "description": "Performance issues",
            "severity_range": [1, 4],
            "points": 15,
        },
        "style": {
            "name": "Style",
            "description": "Code style violations",
            "severity_range": [1, 2],
            "points": 5,
        },
        "maintainability": {
            "name": "Maintainability",
            "description": "Hard to maintain code",
            "severity_range": [1, 3],
            "points": 10,
        },
    }
    
    async def initialize_session(
        self,
        user_id: str,
        challenge_id: str,
        **options
    ) -> GameSession:
        """Initialize a Code Review game session."""
        session = GameSession(
            id=str(uuid4()),
            user_id=user_id,
            game_mode="code_review",
            challenge_id=challenge_id,
            status=GameStatus.IN_PROGRESS,
            started_at=datetime.utcnow(),
            time_limit=options.get("time_limit", 900),  # 15 minutes
            game_data={
                "code_to_review": options.get("code", ""),
                "language": options.get("language", "python"),
                "hidden_issues": options.get("issues", []),
                "found_issues": [],
                "false_positives": [],
                "total_issues": len(options.get("issues", [])),
                "max_score": self._calculate_max_score(options.get("issues", [])),
            }
        )
        
        return session
    
    def _calculate_max_score(self, issues: List[Dict[str, Any]]) -> int:
        """Calculate maximum possible score."""
        total = 0
        for issue in issues:
            issue_type = issue.get("type", "bug")
            if issue_type in self.ISSUE_TYPES:
                total += self.ISSUE_TYPES[issue_type]["points"]
        return total if total > 0 else 100
    
    async def process_action(
        self,
        session: GameSession,
        action: str,
        data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Process player action in Code Review."""
        if action == "report_issue":
            return await self._report_issue(session, data)
        elif action == "get_code":
            return await self._get_code(session)
        elif action == "submit_review":
            return await self._submit_review(session)
        elif action == "get_hint":
            return await self._get_hint(session)
        elif action == "get_progress":
            return await self._get_progress(session)
        else:
            return {"error": f"Unknown action: {action}"}
    
    async def _report_issue(
        self,
        session: GameSession,
        data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Report an issue found in the code."""
        line_number = data.get("line")
        issue_type = data.get("type")
        description = data.get("description", "")
        suggested_fix = data.get("suggested_fix", "")
        
        if issue_type not in self.ISSUE_TYPES:
            return {"error": f"Invalid issue type: {issue_type}"}
        
        session.attempts += 1
        
        # Check if this matches a hidden issue
        matched_issue = None
        for issue in session.game_data["hidden_issues"]:
            if issue.get("line") == line_number and issue.get("type") == issue_type:
                # Check if already found
                if issue not in session.game_data["found_issues"]:
                    matched_issue = issue
                    break
        
        if matched_issue:
            session.game_data["found_issues"].append(matched_issue)
            points = self.ISSUE_TYPES[issue_type]["points"]
            
            # Bonus for good explanation
            explanation_bonus = 5 if len(description) > 50 else 0
            fix_bonus = 10 if suggested_fix else 0
            
            total_points = points + explanation_bonus + fix_bonus
            session.score += total_points
            
            return {
                "success": True,
                "message": f"Good catch! Found a {issue_type} issue.",
                "points_earned": total_points,
                "issues_found": len(session.game_data["found_issues"]),
                "issues_remaining": session.game_data["total_issues"] - len(session.game_data["found_issues"]),
            }
        else:
            # False positive
            session.game_data["false_positives"].append({
                "line": line_number,
                "type": issue_type,
                "description": description,
            })
            
            # Penalty for false positives
            session.score = max(0, session.score - 5)
            
            return {
                "success": False,
                "message": "Not quite - this doesn't appear to be an issue.",
                "penalty": -5,
                "false_positives": len(session.game_data["false_positives"]),
            }
    
    async def _get_code(self, session: GameSession) -> Dict[str, Any]:
        """Get the code to review."""
        return {
            "code": session.game_data["code_to_review"],
            "language": session.game_data["language"],
            "lines": len(session.game_data["code_to_review"].split('\n')),
        }
    
    async def _submit_review(self, session: GameSession) -> Dict[str, Any]:
        """Submit the final review."""
        game_data = session.game_data
        
        found = len(game_data["found_issues"])
        total = game_data["total_issues"]
        false_positives = len(game_data["false_positives"])
        
        session.status = GameStatus.COMPLETED
        
        # Calculate accuracy
        if found + false_positives > 0:
            accuracy = found / (found + false_positives)
        else:
            accuracy = 0
        
        # Coverage
        coverage = found / total if total > 0 else 0
        
        return {
            "success": True,
            "message": "Review submitted!",
            "summary": {
                "issues_found": found,
                "total_issues": total,
                "false_positives": false_positives,
                "accuracy": round(accuracy * 100, 1),
                "coverage": round(coverage * 100, 1),
                "final_score": session.score,
            },
        }
    
    async def _get_hint(self, session: GameSession) -> Dict[str, Any]:
        """Get a hint about remaining issues."""
        session.hints_used += 1
        
        # Find an issue not yet found
        found_issues = session.game_data["found_issues"]
        hidden_issues = session.game_data["hidden_issues"]
        
        remaining = [i for i in hidden_issues if i not in found_issues]
        
        if not remaining:
            return {
                "hint": "You've found all the issues!",
                "hints_used": session.hints_used,
            }
        
        # Give a vague hint about one remaining issue
        next_issue = remaining[0]
        
        hints_by_type = {
            "bug": "There's a logic error somewhere in the code...",
            "security": "Check for potential security vulnerabilities...",
            "performance": "Something could be optimized...",
            "style": "There's a style issue to address...",
            "maintainability": "Some code could be more maintainable...",
        }
        
        return {
            "hint": hints_by_type.get(next_issue["type"], "Look more carefully..."),
            "area": f"Around line {next_issue['line'] - 2}-{next_issue['line'] + 2}",
            "hints_used": session.hints_used,
        }
    
    async def _get_progress(self, session: GameSession) -> Dict[str, Any]:
        """Get current review progress."""
        game_data = session.game_data
        
        return {
            "issues_found": len(game_data["found_issues"]),
            "total_issues": game_data["total_issues"],
            "false_positives": len(game_data["false_positives"]),
            "current_score": session.score,
            "max_score": game_data["max_score"],
            "time_remaining": session.time_remaining,
        }
    
    async def submit_solution(self, session: GameSession, solution: str) -> GameResult:
        """Submit a flagged issue in the code."""
        import json
        try:
            issue_data = json.loads(solution)
            await self._flag_issue(session, issue_data)
        except json.JSONDecodeError:
            # Treat as line number
            await self._flag_issue(session, {"line": int(solution), "type": "bug"})
        
        return self._build_result(session)
    
    async def get_hint(self, session: GameSession, hint_index: int) -> Optional[str]:
        """Get a hint about unfound issues."""
        game_data = session.game_data
        issues = game_data.get("issues", [])
        found_lines = {i["line"] for i in game_data.get("found_issues", [])}
        
        # Find unfound issues
        unfound = [i for i in issues if i["line"] not in found_lines]
        
        if not unfound:
            return "You've found all the issues!"
        
        if hint_index >= len(unfound):
            hint_index = 0
        
        next_issue = unfound[hint_index]
        hints_by_type = {
            "bug": "There's a bug that could cause incorrect behavior...",
            "security": "Check for potential security vulnerabilities...",
            "performance": "Something could be optimized...",
            "style": "There's a style issue to address...",
            "maintainability": "Some code could be more maintainable...",
        }
        
        session.hints_used += 1
        return f"{hints_by_type.get(next_issue['type'], 'Look more carefully...')} (Around line {next_issue['line'] - 2}-{next_issue['line'] + 2})"
    
    def _build_result(self, session: GameSession) -> GameResult:
        """Build GameResult from session state."""
        game_data = session.game_data
        time_taken = session.time_elapsed
        
        found = len(game_data.get("found_issues", []))
        total = game_data.get("total_issues", 1)
        false_positives = len(game_data.get("false_positives", []))
        
        # Calculate metrics
        coverage = found / total if total > 0 else 0
        precision = found / (found + false_positives) if (found + false_positives) > 0 else 0
        
        # F1 score for balanced evaluation
        if coverage + precision > 0:
            f1_score = 2 * (precision * coverage) / (precision + coverage)
        else:
            f1_score = 0
        
        # Final score adjustment
        final_score = session.score
        
        # Time bonus
        time_bonus = max(0, (session.time_limit - time_taken) / session.time_limit * 20)
        final_score += time_bonus
        
        # Hint penalty
        hint_penalty = session.hints_used * 10
        final_score = max(0, final_score - hint_penalty)
        
        max_score = game_data.get("max_score", 100) + 20
        score_percentage = (final_score / max_score) * 100 if max_score > 0 else 0
        
        # XP calculation
        base_xp = int(100 * coverage)
        accuracy_bonus = int(50 * precision)
        total_xp = base_xp + accuracy_bonus
        
        return GameResult(
            session_id=session.id,
            user_id=session.user_id,
            game_mode="code_review",
            challenge_id=session.challenge_id,
            success=session.status == GameStatus.COMPLETED and coverage >= 0.7,
            status=session.status,
            score=final_score,
            max_score=max_score,
            score_percentage=score_percentage,
            xp_earned=base_xp,
            bonus_xp=accuracy_bonus,
            total_xp=total_xp,
            time_taken=time_taken,
            attempts=session.attempts,
            hints_used=session.hints_used,
            breakdown={
                "issues_found": found,
                "total_issues": total,
                "false_positives": false_positives,
                "coverage": round(coverage * 100, 1),
                "precision": round(precision * 100, 1),
                "f1_score": round(f1_score * 100, 1),
                "time_bonus": time_bonus,
                "hint_penalty": hint_penalty,
            }
        )
