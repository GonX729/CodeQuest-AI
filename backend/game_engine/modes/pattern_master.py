"""
CodeQuest AI - Pattern Master Game Mode
========================================
Regex and pattern matching challenges.
"""

from typing import Dict, Any, List, Optional
from uuid import uuid4
from datetime import datetime
import re

from game_engine.base import (
    GameMode, GameSession, GameResult, GameStatus, GameEventType
)


class PatternMasterGame(GameMode):
    """
    Pattern Master - Regex & Pattern Matching
    
    Players craft regular expressions and pattern matching code to
    extract, validate, and transform text. Teaches regex syntax,
    pattern recognition, and text processing.
    
    Game Mechanics:
    - Progressive regex complexity
    - Multiple pattern types
    - Test case validation
    - Efficiency scoring (shorter patterns = bonus)
    - Interactive regex tester
    """
    
    name = "Pattern Master"
    description = "Craft regex patterns to match, extract, and transform text"
    icon = "🎯"
    
    # Pattern categories
    PATTERN_TYPES = {
        "basic": "Basic Matching",
        "groups": "Capture Groups",
        "lookahead": "Lookahead/Lookbehind",
        "quantifiers": "Quantifiers",
        "anchors": "Anchors & Boundaries",
        "classes": "Character Classes",
        "advanced": "Advanced Patterns",
    }
    
    async def initialize_session(
        self,
        user_id: str,
        challenge_id: str,
        **options
    ) -> GameSession:
        """Initialize a Pattern Master game session."""
        pattern_type = options.get("pattern_type", "basic")
        
        session = GameSession(
            id=str(uuid4()),
            user_id=user_id,
            game_mode="pattern_master",
            challenge_id=challenge_id,
            status=GameStatus.IN_PROGRESS,
            started_at=datetime.utcnow(),
            time_limit=options.get("time_limit", 600),
            game_data={
                "pattern_type": pattern_type,
                "test_strings": options.get("test_strings", []),
                "should_match": options.get("should_match", []),
                "should_not_match": options.get("should_not_match", []),
                "extraction_targets": options.get("extraction_targets", []),
                "pattern_attempts": [],
                "best_pattern": None,
                "best_pattern_length": float("inf"),
            }
        )
        
        return session
    
    async def process_action(
        self,
        session: GameSession,
        action: str,
        data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Process player action in Pattern Master."""
        if action == "test_pattern":
            return await self._test_pattern(session, data)
        elif action == "submit_pattern":
            return await self._submit_pattern(session, data)
        elif action == "get_hint":
            return await self._get_hint(session)
        elif action == "explain_pattern":
            return await self._explain_pattern(data)
        else:
            return {"error": f"Unknown action: {action}"}
    
    async def _test_pattern(
        self,
        session: GameSession,
        data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Test a regex pattern against test strings."""
        pattern = data.get("pattern", "")
        test_string = data.get("test_string", "")
        
        try:
            regex = re.compile(pattern)
            matches = regex.findall(test_string)
            full_match = regex.search(test_string)
            
            return {
                "valid": True,
                "matches": matches,
                "full_match": full_match.group() if full_match else None,
                "match_positions": [(m.start(), m.end()) for m in regex.finditer(test_string)],
            }
        except re.error as e:
            return {
                "valid": False,
                "error": str(e),
            }
    
    async def _submit_pattern(
        self,
        session: GameSession,
        data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Submit a pattern for validation."""
        pattern = data.get("pattern", "")
        session.attempts += 1
        
        session.game_data["pattern_attempts"].append({
            "pattern": pattern,
            "timestamp": datetime.utcnow().isoformat(),
        })
        
        try:
            regex = re.compile(pattern)
        except re.error as e:
            return {
                "success": False,
                "error": f"Invalid regex: {e}",
            }
        
        # Validate against all test cases
        should_match = session.game_data["should_match"]
        should_not_match = session.game_data["should_not_match"]
        
        matches_correct = all(regex.search(s) for s in should_match)
        non_matches_correct = all(not regex.search(s) for s in should_not_match)
        
        if matches_correct and non_matches_correct:
            session.status = GameStatus.COMPLETED
            
            # Track best pattern
            if len(pattern) < session.game_data["best_pattern_length"]:
                session.game_data["best_pattern"] = pattern
                session.game_data["best_pattern_length"] = len(pattern)
            
            return {
                "success": True,
                "message": "Pattern matches all test cases!",
                "pattern_length": len(pattern),
                "is_optimal": len(pattern) <= 20,  # Example threshold
            }
        
        # Detailed feedback
        failed_matches = [s for s in should_match if not regex.search(s)]
        false_matches = [s for s in should_not_match if regex.search(s)]
        
        return {
            "success": False,
            "message": "Pattern doesn't match all cases correctly.",
            "failed_to_match": failed_matches[:3],  # Show first 3
            "incorrectly_matched": false_matches[:3],
        }
    
    async def _get_hint(self, session: GameSession) -> Dict[str, Any]:
        """Get a hint for the current pattern challenge."""
        session.hints_used += 1
        
        pattern_type = session.game_data["pattern_type"]
        hints = {
            "basic": "Use . to match any character, * for zero or more",
            "groups": "Use parentheses () to create capture groups",
            "lookahead": "Use (?=...) for lookahead, (?<=...) for lookbehind",
            "quantifiers": "Use {n,m} for specific repetition counts",
            "anchors": "^ matches start, $ matches end, \\b is word boundary",
            "classes": "[a-z] matches lowercase letters, \\d matches digits",
            "advanced": "Combine techniques: groups, lookahead, and backreferences",
        }
        
        return {
            "hint": hints.get(pattern_type, "Study the test cases carefully"),
            "hints_used": session.hints_used,
        }
    
    async def _explain_pattern(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Explain a regex pattern."""
        pattern = data.get("pattern", "")
        
        explanations = []
        
        # Basic pattern explanations
        if "." in pattern:
            explanations.append(". matches any single character")
        if "*" in pattern:
            explanations.append("* matches zero or more of the preceding element")
        if "+" in pattern:
            explanations.append("+ matches one or more of the preceding element")
        if "?" in pattern and "(?:" not in pattern:
            explanations.append("? matches zero or one of the preceding element")
        if "^" in pattern:
            explanations.append("^ anchors to the start of the string")
        if "$" in pattern:
            explanations.append("$ anchors to the end of the string")
        if "\\d" in pattern:
            explanations.append("\\d matches any digit (0-9)")
        if "\\w" in pattern:
            explanations.append("\\w matches word characters (a-z, A-Z, 0-9, _)")
        if "\\s" in pattern:
            explanations.append("\\s matches whitespace")
        
        return {
            "pattern": pattern,
            "explanations": explanations,
        }
    
    async def submit_solution(
        self,
        session: GameSession,
        solution: str
    ) -> GameResult:
        """Submit a regex pattern solution."""
        session.attempts += 1
        
        try:
            regex = re.compile(solution)
        except re.error:
            return await self._build_result(session)
        
        # Validate against test cases
        should_match = session.game_data["should_match"]
        should_not_match = session.game_data["should_not_match"]
        
        matches_correct = all(regex.search(s) for s in should_match)
        non_matches_correct = all(not regex.search(s) for s in should_not_match)
        
        if matches_correct and non_matches_correct:
            session.status = GameStatus.COMPLETED
            if len(solution) < session.game_data["best_pattern_length"]:
                session.game_data["best_pattern"] = solution
                session.game_data["best_pattern_length"] = len(solution)
        
        return await self._build_result(session)
    
    async def get_hint(
        self,
        session: GameSession,
        hint_index: int
    ) -> Optional[str]:
        """Get a hint for the regex challenge."""
        pattern_type = session.game_data["pattern_type"]
        hints_map = {
            "basic": [
                "Use . to match any character, * for zero or more",
                "Try building the pattern piece by piece",
                "Test with simple cases first",
            ],
            "groups": [
                "Use parentheses () to create capture groups",
                "Groups can be referenced with \\1, \\2, etc.",
                "Non-capturing groups use (?:...)",
            ],
            "lookahead": [
                "Use (?=...) for lookahead, (?<=...) for lookbehind",
                "Lookarounds don't consume characters",
                "Negative lookahead is (?!...)",
            ],
        }
        
        hints = hints_map.get(pattern_type, ["Study the test cases carefully"])
        
        if hint_index < len(hints):
            session.hints_used += 1
            return hints[hint_index]
        return None
    
    async def _build_result(self, session: GameSession) -> GameResult:
        """Build the game result."""
        time_taken = session.time_elapsed
        attempts = session.attempts
        hints_used = session.hints_used
        
        # Base score
        if session.status == GameStatus.COMPLETED:
            base_score = 100
        else:
            base_score = 0
        
        # Pattern efficiency bonus (shorter = better)
        pattern_length = session.game_data.get("best_pattern_length", float("inf"))
        if pattern_length < float("inf"):
            efficiency_bonus = max(0, 30 - pattern_length)
        else:
            efficiency_bonus = 0
        
        # Time bonus
        time_bonus = max(0, (session.time_limit - time_taken) / session.time_limit * 15)
        
        # Penalties
        attempt_penalty = max(0, (attempts - 1) * 3)
        hint_penalty = hints_used * 5
        
        final_score = max(0, base_score + efficiency_bonus + time_bonus - attempt_penalty - hint_penalty)
        max_score = 145
        
        # XP calculation
        base_xp = 100 if session.status == GameStatus.COMPLETED else 20
        bonus_xp = int(efficiency_bonus)
        
        return GameResult(
            session_id=session.id,
            user_id=session.user_id,
            game_mode="pattern_master",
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
                "efficiency_bonus": efficiency_bonus,
                "time_bonus": time_bonus,
                "attempt_penalty": attempt_penalty,
                "hint_penalty": hint_penalty,
                "pattern_type": session.game_data["pattern_type"],
                "best_pattern_length": pattern_length if pattern_length < float("inf") else None,
            }
        )
