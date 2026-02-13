"""
CodeQuest AI - Bug Hunter Game Mode
====================================
Find and fix bugs in broken code.
"""

from typing import Dict, Any, List, Optional
from uuid import uuid4
from datetime import datetime
import re

from game_engine.base import (
    GameMode, GameSession, GameResult, GameStatus, GameEventType
)


class BugHunterGame(GameMode):
    """
    Bug Hunter - Find & Fix Code
    
    Players are presented with buggy code and must identify
    and fix the bugs. Teaches debugging skills and attention to detail.
    
    Game Mechanics:
    - Multiple bug types (syntax, logic, runtime)
    - Progressive difficulty
    - Hint system for stuck players
    - Partial credit for finding bugs
    """
    
    name = "Bug Hunter"
    description = "Find and fix bugs in broken code to earn points"
    icon = "🐛"
    
    # Bug categories
    BUG_TYPES = {
        "syntax": {
            "name": "Syntax Error",
            "description": "Code that doesn't follow language rules",
            "base_points": 10,
        },
        "logic": {
            "name": "Logic Error",
            "description": "Code runs but produces wrong results",
            "base_points": 25,
        },
        "runtime": {
            "name": "Runtime Error",
            "description": "Code crashes during execution",
            "base_points": 20,
        },
        "off_by_one": {
            "name": "Off-By-One Error",
            "description": "Loop or index is off by one",
            "base_points": 15,
        },
        "edge_case": {
            "name": "Edge Case Bug",
            "description": "Code fails for special inputs",
            "base_points": 30,
        },
    }
    
    async def initialize_session(
        self,
        user_id: str,
        challenge_id: str,
        **options
    ) -> GameSession:
        """Initialize a Bug Hunter game session."""
        buggy_code = options.get("buggy_code", self._get_sample_buggy_code())
        bugs = options.get("bugs", self._get_sample_bugs())
        
        session = GameSession(
            id=str(uuid4()),
            user_id=user_id,
            game_mode="bug_hunter",
            challenge_id=challenge_id,
            status=GameStatus.IN_PROGRESS,
            started_at=datetime.utcnow(),
            time_limit=options.get("time_limit", 600),
            game_data={
                "original_code": buggy_code,
                "current_code": buggy_code,
                "bugs": bugs,
                "found_bugs": [],
                "fixed_bugs": [],
                "expected_output": options.get("expected_output", ""),
                "test_cases": options.get("test_cases", []),
                "difficulty": options.get("difficulty", "medium"),
            }
        )
        
        return session
    
    async def process_action(
        self,
        session: GameSession,
        action: str,
        data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Process player action in Bug Hunter."""
        if action == "identify_bug":
            return await self._identify_bug(session, data)
        elif action == "fix_bug":
            return await self._fix_bug(session, data)
        elif action == "submit_fix":
            return await self._submit_fix(session, data)
        elif action == "run_tests":
            return await self._run_tests(session)
        elif action == "update_code":
            return await self._update_code(session, data.get("code", ""))
        else:
            return {"success": False, "error": "Unknown action"}
    
    async def submit_solution(
        self,
        session: GameSession,
        solution: str
    ) -> GameResult:
        """Submit the final fixed code."""
        session.attempts += 1
        
        # Update the current code
        session.game_data["current_code"] = solution
        
        # Run all test cases
        test_results = await self._run_tests(session)
        all_passed = test_results.get("all_passed", False)
        
        # Calculate score
        score = self._calculate_score(session, all_passed)
        
        if all_passed:
            session.status = GameStatus.COMPLETED
        else:
            session.status = GameStatus.FAILED
        
        session.score = score
        session.ended_at = datetime.utcnow()
        
        # Calculate XP
        xp_data = self.calculate_xp(session, 100, score)
        
        return GameResult(
            session_id=session.id,
            user_id=session.user_id,
            game_mode="bug_hunter",
            challenge_id=session.challenge_id,
            success=all_passed,
            status=session.status,
            score=score,
            max_score=100,
            score_percentage=score,
            xp_earned=xp_data["base_xp"],
            bonus_xp=xp_data["bonus_xp"],
            total_xp=xp_data["total_xp"],
            time_taken=session.time_elapsed,
            attempts=session.attempts,
            hints_used=session.hints_used,
            breakdown={
                "bugs_found": len(session.game_data["found_bugs"]),
                "bugs_fixed": len(session.game_data["fixed_bugs"]),
                "total_bugs": len(session.game_data["bugs"]),
                "tests_passed": test_results.get("passed", 0),
                "total_tests": test_results.get("total", 0),
            }
        )
    
    async def get_hint(
        self,
        session: GameSession,
        hint_index: int
    ) -> Optional[str]:
        """Get a hint for finding bugs."""
        bugs = session.game_data["bugs"]
        found = session.game_data["found_bugs"]
        
        # Find bugs not yet found
        unfound_bugs = [b for b in bugs if b["id"] not in found]
        
        if not unfound_bugs:
            return "You've found all the bugs! Now focus on fixing them."
        
        # Progressive hints
        hints = []
        target_bug = unfound_bugs[0]
        
        hints.append(f"Look for a {target_bug['type']} error.")
        hints.append(f"The bug is around line {target_bug['line']}.")
        hints.append(f"Hint: {target_bug.get('hint', 'Check carefully!')}")
        hints.append(f"The bug is: {target_bug['description']}")
        
        if hint_index < len(hints):
            session.hints_used += 1
            return hints[hint_index]
        return None
    
    async def _identify_bug(
        self,
        session: GameSession,
        data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Player identifies a bug location."""
        line = data.get("line")
        bug_type = data.get("type")
        
        bugs = session.game_data["bugs"]
        found = session.game_data["found_bugs"]
        
        for bug in bugs:
            if bug["id"] in found:
                continue
            
            # Check if player found this bug
            line_match = abs(bug["line"] - line) <= 1
            type_match = bug_type is None or bug["type"] == bug_type
            
            if line_match and type_match:
                found.append(bug["id"])
                return {
                    "success": True,
                    "bug_found": True,
                    "bug_id": bug["id"],
                    "bug_type": bug["type"],
                    "message": f"Found a {bug['type']} bug!",
                    "points": self.BUG_TYPES[bug["type"]]["base_points"],
                }
        
        return {
            "success": True,
            "bug_found": False,
            "message": "No bug found at this location.",
        }
    
    async def _fix_bug(
        self,
        session: GameSession,
        data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Player submits a fix for a specific bug."""
        bug_id = data.get("bug_id")
        fix = data.get("fix", "")
        
        bugs = session.game_data["bugs"]
        fixed = session.game_data["fixed_bugs"]
        
        # Find the bug
        bug = next((b for b in bugs if b["id"] == bug_id), None)
        
        if not bug:
            return {"success": False, "error": "Bug not found"}
        
        if bug_id in fixed:
            return {"success": False, "error": "Bug already fixed"}
        
        # Check if fix is correct
        # In production, this would use actual code execution
        correct_fix = bug.get("fix", "")
        
        if self._check_fix_similarity(fix, correct_fix):
            fixed.append(bug_id)
            return {
                "success": True,
                "fixed": True,
                "message": "Bug fixed correctly!",
                "points": self.BUG_TYPES[bug["type"]]["base_points"] * 2,
            }
        
        return {
            "success": True,
            "fixed": False,
            "message": "Fix is incorrect. Try again!",
        }
    
    async def _submit_fix(
        self,
        session: GameSession,
        data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Submit a code fix."""
        code = data.get("code", "")
        session.game_data["current_code"] = code
        
        return {
            "success": True,
            "message": "Code updated. Run tests to verify.",
        }
    
    async def _run_tests(self, session: GameSession) -> Dict[str, Any]:
        """Run test cases on the current code."""
        test_cases = session.game_data["test_cases"]
        current_code = session.game_data["current_code"]
        
        # Simulate test execution
        # In production, this would use sandboxed execution
        passed = 0
        results = []
        
        for i, test in enumerate(test_cases):
            # Simplified test checking
            test_result = {
                "test_id": i + 1,
                "input": test.get("input", ""),
                "expected": test.get("expected", ""),
                "passed": False,
                "actual": "",
            }
            
            # Check if all bugs are fixed (simplified check)
            all_fixed = len(session.game_data["fixed_bugs"]) == len(session.game_data["bugs"])
            
            if all_fixed:
                test_result["passed"] = True
                test_result["actual"] = test.get("expected", "")
                passed += 1
            else:
                test_result["actual"] = "Error: Bug in code"
            
            results.append(test_result)
        
        return {
            "success": True,
            "passed": passed,
            "total": len(test_cases),
            "all_passed": passed == len(test_cases) if test_cases else False,
            "results": results,
        }
    
    async def _update_code(
        self,
        session: GameSession,
        code: str
    ) -> Dict[str, Any]:
        """Update the working code."""
        session.game_data["current_code"] = code
        return {"success": True, "message": "Code updated"}
    
    def _check_fix_similarity(self, submitted: str, expected: str) -> bool:
        """Check if submitted fix is similar enough to expected."""
        # Normalize whitespace and compare
        def normalize(s):
            return re.sub(r'\s+', ' ', s.strip().lower())
        
        return normalize(submitted) == normalize(expected)
    
    def _calculate_score(
        self,
        session: GameSession,
        all_tests_passed: bool
    ) -> float:
        """Calculate bug hunter score."""
        bugs = session.game_data["bugs"]
        found = session.game_data["found_bugs"]
        fixed = session.game_data["fixed_bugs"]
        
        # Points for finding bugs (30% of score)
        find_points = (len(found) / len(bugs)) * 30 if bugs else 30
        
        # Points for fixing bugs (50% of score)
        fix_points = (len(fixed) / len(bugs)) * 50 if bugs else 50
        
        # Points for passing all tests (20% of score)
        test_points = 20 if all_tests_passed else 0
        
        return find_points + fix_points + test_points
    
    def _get_sample_buggy_code(self) -> str:
        """Get sample buggy code for testing."""
        return '''def calculate_average(numbers):
    total = 0
    for i in range(len(numbers)):
        total += numbers[i]
    return total / len(numbers)

def find_max(numbers):
    max_val = 0
    for num in numbers:
        if num > max_val:
            max = num
    return max_val

def is_palindrome(text):
    text = text.lower()
    reversed_text = text[::-1]
    return text = reversed_text
'''
    
    def _get_sample_bugs(self) -> List[Dict[str, Any]]:
        """Get sample bugs for testing."""
        return [
            {
                "id": "bug1",
                "type": "runtime",
                "line": 5,
                "description": "Division by zero if numbers list is empty",
                "hint": "What happens when len(numbers) is 0?",
                "fix": "if not numbers: return 0",
            },
            {
                "id": "bug2",
                "type": "logic",
                "line": 10,
                "description": "Variable name typo: 'max' instead of 'max_val'",
                "hint": "Check the variable names carefully",
                "fix": "max_val = num",
            },
            {
                "id": "bug3",
                "type": "syntax",
                "line": 16,
                "description": "Assignment (=) instead of comparison (==)",
                "hint": "How do you compare two values in Python?",
                "fix": "return text == reversed_text",
            },
            {
                "id": "bug4",
                "type": "logic",
                "line": 8,
                "description": "max_val initialized to 0, fails for negative numbers",
                "hint": "What if all numbers are negative?",
                "fix": "max_val = numbers[0] if numbers else None",
            },
        ]
