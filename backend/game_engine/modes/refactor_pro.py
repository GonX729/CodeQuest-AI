"""
CodeQuest AI - Refactor Pro Game Mode
======================================
Improve and refactor existing code.
"""

from typing import Dict, Any, List, Optional
from uuid import uuid4
from datetime import datetime

from game_engine.base import (
    GameMode, GameSession, GameResult, GameStatus, GameEventType
)


class RefactorProGame(GameMode):
    """
    Refactor Pro - Code Improvement Challenges
    
    Players improve existing code by refactoring for readability,
    performance, or maintainability. Teaches best practices, design
    patterns, and clean code principles.
    
    Game Mechanics:
    - Multiple refactoring objectives
    - Code quality metrics
    - Performance benchmarks
    - Before/after comparison
    - AI-powered suggestions
    """
    
    name = "Refactor Pro"
    description = "Transform messy code into clean, efficient solutions"
    icon = "🔄"
    
    # Refactoring categories
    REFACTOR_TYPES = {
        "readability": "Improve Readability",
        "performance": "Optimize Performance",
        "dry": "Remove Duplication (DRY)",
        "solid": "Apply SOLID Principles",
        "patterns": "Apply Design Patterns",
        "security": "Fix Security Issues",
        "modernize": "Modernize Legacy Code",
    }
    
    async def initialize_session(
        self,
        user_id: str,
        challenge_id: str,
        **options
    ) -> GameSession:
        """Initialize a Refactor Pro game session."""
        refactor_type = options.get("refactor_type", "readability")
        
        session = GameSession(
            id=str(uuid4()),
            user_id=user_id,
            game_mode="refactor_pro",
            challenge_id=challenge_id,
            status=GameStatus.IN_PROGRESS,
            started_at=datetime.utcnow(),
            time_limit=options.get("time_limit", 1200),
            game_data={
                "refactor_type": refactor_type,
                "original_code": options.get("original_code", ""),
                "language": options.get("language", "python"),
                "objectives": options.get("objectives", []),
                "test_cases": options.get("test_cases", []),
                "quality_targets": options.get("quality_targets", {}),
                "submissions": [],
                "best_score": 0,
                "issues_found": [],
                "issues_fixed": [],
            }
        )
        
        return session
    
    async def process_action(
        self,
        session: GameSession,
        action: str,
        data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Process player action in Refactor Pro."""
        if action == "submit_refactored":
            return await self._submit_refactored(session, data)
        elif action == "analyze_code":
            return await self._analyze_code(session, data)
        elif action == "get_suggestions":
            return await self._get_suggestions(session)
        elif action == "run_tests":
            return await self._run_tests(session, data)
        elif action == "get_hint":
            return await self._get_hint(session)
        else:
            return {"error": f"Unknown action: {action}"}
    
    async def _submit_refactored(
        self,
        session: GameSession,
        data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Submit refactored code."""
        code = data.get("code", "")
        session.attempts += 1
        
        # Analyze the refactored code
        analysis = await self._analyze_code_quality(code, session.game_data)
        
        # Verify tests still pass
        test_results = await self._verify_functionality(code, session.game_data["test_cases"])
        tests_pass = all(r["passed"] for r in test_results)
        
        submission = {
            "code": code,
            "analysis": analysis,
            "tests_passed": tests_pass,
            "timestamp": datetime.utcnow().isoformat(),
        }
        session.game_data["submissions"].append(submission)
        
        if not tests_pass:
            return {
                "success": False,
                "message": "Refactored code breaks existing functionality!",
                "test_results": test_results,
            }
        
        # Check if objectives are met
        objectives_met = self._check_objectives(analysis, session.game_data["objectives"])
        
        if analysis["overall_score"] > session.game_data["best_score"]:
            session.game_data["best_score"] = analysis["overall_score"]
        
        if objectives_met["all_met"]:
            session.status = GameStatus.COMPLETED
            return {
                "success": True,
                "message": "Excellent refactoring! All objectives met.",
                "analysis": analysis,
                "objectives": objectives_met,
            }
        
        return {
            "success": False,
            "message": "Good progress! Some objectives still need work.",
            "analysis": analysis,
            "objectives": objectives_met,
        }
    
    async def _analyze_code(
        self,
        session: GameSession,
        data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Analyze code without submitting."""
        code = data.get("code", session.game_data["original_code"])
        analysis = await self._analyze_code_quality(code, session.game_data)
        return analysis
    
    async def _analyze_code_quality(
        self,
        code: str,
        game_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Analyze code quality metrics."""
        lines = code.split('\n')
        
        # Basic metrics
        total_lines = len(lines)
        code_lines = len([l for l in lines if l.strip() and not l.strip().startswith('#')])
        comment_lines = len([l for l in lines if l.strip().startswith('#')])
        blank_lines = len([l for l in lines if not l.strip()])
        
        # Complexity indicators
        nested_depth = self._calculate_max_nesting(code)
        long_lines = len([l for l in lines if len(l) > 80])
        long_functions = self._count_long_functions(code)
        
        # Calculate scores
        readability_score = max(0, 100 - (long_lines * 5) - (nested_depth * 10))
        complexity_score = max(0, 100 - (long_functions * 15) - (nested_depth * 10))
        
        overall_score = (readability_score + complexity_score) / 2
        
        return {
            "metrics": {
                "total_lines": total_lines,
                "code_lines": code_lines,
                "comment_lines": comment_lines,
                "blank_lines": blank_lines,
                "max_nesting": nested_depth,
                "long_lines": long_lines,
                "long_functions": long_functions,
            },
            "scores": {
                "readability": readability_score,
                "complexity": complexity_score,
            },
            "overall_score": overall_score,
        }
    
    def _calculate_max_nesting(self, code: str) -> int:
        """Calculate maximum nesting depth."""
        max_depth = 0
        current_depth = 0
        
        for line in code.split('\n'):
            stripped = line.lstrip()
            indent = len(line) - len(stripped)
            depth = indent // 4  # Assuming 4-space indents
            
            if depth > max_depth:
                max_depth = depth
        
        return max_depth
    
    def _count_long_functions(self, code: str, threshold: int = 20) -> int:
        """Count functions longer than threshold."""
        # Simplified detection
        lines = code.split('\n')
        in_function = False
        function_length = 0
        long_count = 0
        
        for line in lines:
            if line.strip().startswith('def ') or line.strip().startswith('async def '):
                if in_function and function_length > threshold:
                    long_count += 1
                in_function = True
                function_length = 0
            elif in_function:
                if line.strip():
                    function_length += 1
        
        if in_function and function_length > threshold:
            long_count += 1
        
        return long_count
    
    def _check_objectives(
        self,
        analysis: Dict[str, Any],
        objectives: List[str]
    ) -> Dict[str, Any]:
        """Check if refactoring objectives are met."""
        results = {}
        
        for obj in objectives:
            if obj == "reduce_lines":
                results[obj] = analysis["metrics"]["code_lines"] < 50
            elif obj == "reduce_nesting":
                results[obj] = analysis["metrics"]["max_nesting"] <= 3
            elif obj == "add_comments":
                results[obj] = analysis["metrics"]["comment_lines"] >= 5
            elif obj == "fix_long_lines":
                results[obj] = analysis["metrics"]["long_lines"] == 0
            elif obj == "split_functions":
                results[obj] = analysis["metrics"]["long_functions"] == 0
            else:
                results[obj] = True  # Unknown objectives pass by default
        
        return {
            "results": results,
            "all_met": all(results.values()) if results else False,
        }
    
    async def _get_suggestions(self, session: GameSession) -> Dict[str, Any]:
        """Get AI-powered refactoring suggestions."""
        session.hints_used += 1
        
        refactor_type = session.game_data["refactor_type"]
        suggestions = {
            "readability": [
                "Use descriptive variable names",
                "Add docstrings to functions",
                "Break long lines at logical points",
            ],
            "performance": [
                "Use list comprehensions instead of loops",
                "Cache repeated calculations",
                "Avoid unnecessary object creation",
            ],
            "dry": [
                "Extract repeated code into functions",
                "Use constants for magic numbers",
                "Create utility functions for common operations",
            ],
            "solid": [
                "Single Responsibility: Each function should do one thing",
                "Open/Closed: Design for extension, not modification",
                "Dependency Inversion: Depend on abstractions",
            ],
        }
        
        return {
            "suggestions": suggestions.get(refactor_type, ["Analyze the code structure carefully"]),
            "hints_used": session.hints_used,
        }
    
    async def _run_tests(
        self,
        session: GameSession,
        data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Run tests against the code."""
        code = data.get("code", "")
        results = await self._verify_functionality(code, session.game_data["test_cases"])
        return {
            "test_results": results,
            "all_passed": all(r["passed"] for r in results),
        }
    
    async def _verify_functionality(
        self,
        code: str,
        test_cases: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """Verify code still works correctly."""
        # Placeholder - real implementation would run tests
        return [{"test_id": i, "passed": True} for i in range(len(test_cases))]
    
    async def _get_hint(self, session: GameSession) -> Dict[str, Any]:
        """Get a refactoring hint."""
        return await self._get_suggestions(session)
    
    async def submit_solution(self, session: GameSession, solution: str) -> GameResult:
        """Submit refactored code solution."""
        session.attempts += 1
        
        # Analyze the submitted refactored code
        analysis = await self._analyze_code(session, {"code": solution})
        objectives_check = await self._check_objectives(session, {"code": solution})
        
        # Calculate quality score
        quality_score = analysis.get("overall_score", 0)
        session.game_data["best_score"] = max(session.game_data.get("best_score", 0), quality_score)
        
        # Check if objectives are met
        if objectives_check.get("all_met", False) and quality_score >= 70:
            session.status = GameStatus.COMPLETED
        
        return self._build_result(session)
    
    async def get_hint(self, session: GameSession, hint_index: int) -> Optional[str]:
        """Get a refactoring hint by index."""
        refactor_type = session.game_data.get("refactor_type", "readability")
        hints = {
            "readability": [
                "Use descriptive variable names that explain their purpose",
                "Add docstrings to functions explaining what they do",
                "Break long lines at logical points for better readability",
            ],
            "performance": [
                "Use list comprehensions instead of explicit loops where possible",
                "Cache repeated calculations in variables",
                "Avoid creating unnecessary intermediate objects",
            ],
            "dry": [
                "Extract repeated code blocks into reusable functions",
                "Use constants for magic numbers and strings",
                "Create utility functions for common operations",
            ],
            "solid": [
                "Single Responsibility: Each function should do one thing well",
                "Open/Closed: Design for extension, not modification",
                "Dependency Inversion: Depend on abstractions, not concretions",
            ],
        }
        
        type_hints = hints.get(refactor_type, hints["readability"])
        if 0 <= hint_index < len(type_hints):
            session.hints_used += 1
            return type_hints[hint_index]
        return None
    
    def _build_result(self, session: GameSession) -> GameResult:
        """Build GameResult from session state."""
        time_taken = session.time_elapsed
        attempts = session.attempts
        hints_used = session.hints_used
        
        best_score = session.game_data.get("best_score", 0)
        
        # Base score from quality improvement
        if session.status == GameStatus.COMPLETED:
            base_score = min(100, best_score)
        else:
            base_score = min(50, best_score * 0.5)
        
        # Time bonus
        time_bonus = max(0, (session.time_limit - time_taken) / session.time_limit * 20)
        
        # Efficiency bonus (fewer attempts)
        efficiency_bonus = max(0, 15 - attempts * 3)
        
        # Penalties
        hint_penalty = hints_used * 5
        
        final_score = max(0, base_score + time_bonus + efficiency_bonus - hint_penalty)
        score_percentage = (final_score / 135) * 100
        
        # XP calculation
        base_xp = 130 if session.status == GameStatus.COMPLETED else 30
        bonus_xp = int(time_bonus + efficiency_bonus)
        total_xp = base_xp + bonus_xp
        
        return GameResult(
            session_id=session.id,
            user_id=session.user_id,
            game_mode="refactor_pro",
            challenge_id=session.challenge_id,
            success=session.status == GameStatus.COMPLETED,
            status=session.status,
            score=final_score,
            max_score=135,
            score_percentage=score_percentage,
            xp_earned=base_xp,
            bonus_xp=bonus_xp,
            total_xp=total_xp,
            time_taken=time_taken,
            attempts=attempts,
            hints_used=hints_used,
            breakdown={
                "base_score": base_score,
                "time_bonus": time_bonus,
                "efficiency_bonus": efficiency_bonus,
                "hint_penalty": hint_penalty,
                "refactor_type": session.game_data.get("refactor_type", "readability"),
                "quality_improvement": best_score,
            }
        )
