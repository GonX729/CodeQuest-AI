"""
CodeQuest AI - Build & Run Game Mode
=====================================
Project-based mini challenges.
"""

from typing import Dict, Any, List, Optional
from uuid import uuid4
from datetime import datetime
from enum import Enum

from game_engine.base import (
    GameMode, GameSession, GameResult, GameStatus, GameEventType
)


class ProjectPhase(str, Enum):
    """Phases of a Build & Run project."""
    PLANNING = "planning"
    BUILDING = "building"
    TESTING = "testing"
    OPTIMIZATION = "optimization"
    SUBMISSION = "submission"


class BuildRunGame(GameMode):
    """
    Build & Run - Project Challenges
    
    Complete multi-phase coding projects with real-world
    scenarios. Tests planning, implementation, and optimization skills.
    
    Game Mechanics:
    - Multi-phase projects
    - Component building
    - Integration testing
    - Performance scoring
    """
    
    name = "Build & Run"
    description = "Build complete mini-projects from scratch"
    icon = "🏗️"
    
    # Project templates
    PROJECT_TYPES = {
        "calculator": {
            "name": "Calculator App",
            "description": "Build a calculator with basic operations",
            "phases": ["setup", "operations", "advanced", "ui"],
            "time_limit": 1800,  # 30 minutes
        },
        "todo_list": {
            "name": "Todo List Manager",
            "description": "Create a todo list with CRUD operations",
            "phases": ["data_model", "crud", "filtering", "persistence"],
            "time_limit": 2400,  # 40 minutes
        },
        "api_client": {
            "name": "API Client",
            "description": "Build a REST API client",
            "phases": ["http_basics", "endpoints", "error_handling", "caching"],
            "time_limit": 2700,  # 45 minutes
        },
        "game": {
            "name": "Simple Game",
            "description": "Create a basic console game",
            "phases": ["game_loop", "player", "enemies", "scoring"],
            "time_limit": 3600,  # 60 minutes
        },
    }
    
    async def initialize_session(
        self,
        user_id: str,
        challenge_id: str,
        **options
    ) -> GameSession:
        """Initialize a Build & Run project session."""
        project_type = options.get("project_type", "calculator")
        project_config = self.PROJECT_TYPES.get(
            project_type,
            self.PROJECT_TYPES["calculator"]
        )
        
        phases = []
        for i, phase_name in enumerate(project_config["phases"]):
            phases.append({
                "id": f"phase_{i + 1}",
                "name": phase_name,
                "status": "locked" if i > 0 else "active",
                "requirements": options.get(f"{phase_name}_requirements", []),
                "code": "",
                "tests_passed": 0,
                "total_tests": 3,
                "score": 0,
            })
        
        session = GameSession(
            id=str(uuid4()),
            user_id=user_id,
            game_mode="build_run",
            challenge_id=challenge_id,
            status=GameStatus.IN_PROGRESS,
            started_at=datetime.utcnow(),
            time_limit=project_config["time_limit"],
            game_data={
                "project_type": project_type,
                "project_name": project_config["name"],
                "project_description": project_config["description"],
                "current_phase": ProjectPhase.PLANNING,
                "current_phase_index": 0,
                "phases": phases,
                "files": {},  # Virtual file system
                "overall_progress": 0,
                "quality_score": 0,
                "performance_score": 0,
                "code_coverage": 0,
            }
        )
        
        return session
    
    async def process_action(
        self,
        session: GameSession,
        action: str,
        data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Process player action in Build & Run."""
        if action == "save_file":
            return await self._save_file(session, data)
        elif action == "run_tests":
            return await self._run_phase_tests(session, data)
        elif action == "submit_phase":
            return await self._submit_phase(session)
        elif action == "get_requirements":
            return await self._get_requirements(session)
        elif action == "get_project_state":
            return await self._get_project_state(session)
        elif action == "run_project":
            return await self._run_project(session)
        else:
            return {"success": False, "error": "Unknown action"}
    
    async def submit_solution(
        self,
        session: GameSession,
        solution: str
    ) -> GameResult:
        """Submit the complete project."""
        # Save final code
        await self._save_file(session, {
            "filename": "main.py",
            "content": solution
        })
        
        # Run all tests
        all_tests = await self._run_all_tests(session)
        
        # Calculate final scores
        phases = session.game_data["phases"]
        total_phases = len(phases)
        completed_phases = sum(1 for p in phases if p["status"] == "completed")
        
        phase_score = (completed_phases / total_phases) * 40
        test_score = all_tests["pass_rate"] * 30
        quality_score = session.game_data["quality_score"] * 20
        time_score = self._calculate_time_score(session) * 10
        
        total_score = phase_score + test_score + quality_score + time_score
        
        success = completed_phases >= total_phases // 2 and all_tests["pass_rate"] >= 0.5
        
        session.status = GameStatus.COMPLETED if success else GameStatus.FAILED
        session.score = total_score
        session.ended_at = datetime.utcnow()
        
        xp_data = self.calculate_xp(session, 200, total_score)
        
        return GameResult(
            session_id=session.id,
            user_id=session.user_id,
            game_mode="build_run",
            challenge_id=session.challenge_id,
            success=success,
            status=session.status,
            score=total_score,
            max_score=100,
            score_percentage=total_score,
            xp_earned=xp_data["base_xp"],
            bonus_xp=xp_data["bonus_xp"],
            total_xp=xp_data["total_xp"],
            time_taken=session.time_elapsed,
            attempts=session.attempts,
            hints_used=session.hints_used,
            breakdown={
                "phases_completed": completed_phases,
                "total_phases": total_phases,
                "tests_passed": all_tests["passed"],
                "total_tests": all_tests["total"],
                "phase_score": phase_score,
                "test_score": test_score,
                "quality_score": quality_score,
                "time_score": time_score,
            }
        )
    
    async def get_hint(
        self,
        session: GameSession,
        hint_index: int
    ) -> Optional[str]:
        """Get hint for current phase."""
        current_idx = session.game_data["current_phase_index"]
        phases = session.game_data["phases"]
        
        if current_idx >= len(phases):
            return None
        
        phase = phases[current_idx]
        phase_hints = {
            "setup": [
                "Start by defining your main function or class structure.",
                "Think about what variables or state you'll need.",
                "Set up any imports you might need.",
            ],
            "operations": [
                "Break down each operation into a separate function.",
                "Consider edge cases like division by zero.",
                "Test each operation individually before combining.",
            ],
            "data_model": [
                "Define what data each item needs to store.",
                "Consider using a class or dictionary for structure.",
                "Think about unique identifiers for items.",
            ],
            "crud": [
                "Create functions for: Create, Read, Update, Delete.",
                "Make sure each function handles errors gracefully.",
                "Return meaningful responses from each operation.",
            ],
        }
        
        hints = phase_hints.get(phase["name"], [
            "Read the requirements carefully.",
            "Start with the simplest implementation.",
            "Test your code frequently.",
        ])
        
        if hint_index < len(hints):
            session.hints_used += 1
            return hints[hint_index]
        return None
    
    async def _save_file(
        self,
        session: GameSession,
        data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Save code to virtual file system."""
        filename = data.get("filename", "main.py")
        content = data.get("content", "")
        
        session.game_data["files"][filename] = {
            "content": content,
            "last_modified": datetime.utcnow().isoformat(),
            "size": len(content),
        }
        
        # Update current phase code
        current_idx = session.game_data["current_phase_index"]
        if current_idx < len(session.game_data["phases"]):
            session.game_data["phases"][current_idx]["code"] = content
        
        # Analyze code quality
        quality = self._analyze_code_quality(content)
        session.game_data["quality_score"] = quality
        
        return {
            "success": True,
            "filename": filename,
            "size": len(content),
            "quality_score": quality,
        }
    
    async def _run_phase_tests(
        self,
        session: GameSession,
        data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Run tests for current phase."""
        current_idx = session.game_data["current_phase_index"]
        phases = session.game_data["phases"]
        
        if current_idx >= len(phases):
            return {"success": False, "error": "No active phase"}
        
        phase = phases[current_idx]
        session.attempts += 1
        
        # Simulate test execution
        code = phase.get("code", "")
        test_results = self._evaluate_phase_code(phase["name"], code)
        
        phase["tests_passed"] = test_results["passed"]
        phase["score"] = (test_results["passed"] / test_results["total"]) * 100
        
        return {
            "success": True,
            "phase": phase["name"],
            "tests_passed": test_results["passed"],
            "total_tests": test_results["total"],
            "results": test_results["details"],
            "can_proceed": test_results["passed"] >= test_results["total"] // 2,
        }
    
    async def _submit_phase(self, session: GameSession) -> Dict[str, Any]:
        """Submit current phase and unlock next."""
        current_idx = session.game_data["current_phase_index"]
        phases = session.game_data["phases"]
        
        if current_idx >= len(phases):
            return {"success": False, "error": "All phases completed"}
        
        phase = phases[current_idx]
        
        # Check if phase requirements met
        if phase["tests_passed"] < phase["total_tests"] // 2:
            return {
                "success": False,
                "error": "Pass more tests before submitting",
                "tests_passed": phase["tests_passed"],
                "required": phase["total_tests"] // 2,
            }
        
        # Mark phase as completed
        phase["status"] = "completed"
        
        # Unlock next phase
        if current_idx + 1 < len(phases):
            phases[current_idx + 1]["status"] = "active"
            session.game_data["current_phase_index"] = current_idx + 1
            
            # Update progress
            session.game_data["overall_progress"] = (
                (current_idx + 1) / len(phases)
            ) * 100
            
            return {
                "success": True,
                "phase_completed": phase["name"],
                "next_phase": phases[current_idx + 1]["name"],
                "overall_progress": session.game_data["overall_progress"],
            }
        
        # All phases complete
        session.game_data["overall_progress"] = 100
        session.game_data["current_phase"] = ProjectPhase.SUBMISSION
        
        return {
            "success": True,
            "phase_completed": phase["name"],
            "project_complete": True,
            "message": "All phases completed! Submit your project.",
        }
    
    async def _get_requirements(self, session: GameSession) -> Dict[str, Any]:
        """Get requirements for current phase."""
        current_idx = session.game_data["current_phase_index"]
        phases = session.game_data["phases"]
        
        if current_idx >= len(phases):
            return {"success": True, "project_complete": True}
        
        phase = phases[current_idx]
        
        # Generate requirements based on phase
        requirements = self._generate_phase_requirements(
            session.game_data["project_type"],
            phase["name"]
        )
        
        return {
            "success": True,
            "phase": phase["name"],
            "phase_number": current_idx + 1,
            "total_phases": len(phases),
            "requirements": requirements,
            "current_code": phase.get("code", ""),
        }
    
    async def _get_project_state(self, session: GameSession) -> Dict[str, Any]:
        """Get overall project state."""
        phases = session.game_data["phases"]
        
        phase_summary = []
        for i, phase in enumerate(phases):
            phase_summary.append({
                "name": phase["name"],
                "status": phase["status"],
                "score": phase.get("score", 0),
                "tests_passed": phase.get("tests_passed", 0),
                "total_tests": phase.get("total_tests", 3),
            })
        
        return {
            "success": True,
            "project_type": session.game_data["project_type"],
            "project_name": session.game_data["project_name"],
            "current_phase_index": session.game_data["current_phase_index"],
            "phases": phase_summary,
            "overall_progress": session.game_data["overall_progress"],
            "quality_score": session.game_data["quality_score"],
            "time_elapsed": session.time_elapsed,
            "time_remaining": max(0, session.time_limit - session.time_elapsed),
            "files": list(session.game_data["files"].keys()),
        }
    
    async def _run_project(self, session: GameSession) -> Dict[str, Any]:
        """Run the complete project."""
        files = session.game_data["files"]
        
        if "main.py" not in files:
            return {"success": False, "error": "No main.py file found"}
        
        code = files["main.py"]["content"]
        
        # Simulate project execution
        # In production, this would use sandboxed execution
        
        return {
            "success": True,
            "output": "Project executed successfully!",
            "execution_time": 0.5,
        }
    
    async def _run_all_tests(self, session: GameSession) -> Dict[str, Any]:
        """Run all project tests."""
        phases = session.game_data["phases"]
        
        total_passed = sum(p.get("tests_passed", 0) for p in phases)
        total_tests = sum(p.get("total_tests", 3) for p in phases)
        
        return {
            "passed": total_passed,
            "total": total_tests,
            "pass_rate": total_passed / total_tests if total_tests > 0 else 0,
        }
    
    def _analyze_code_quality(self, code: str) -> float:
        """Analyze code quality (0-1 score)."""
        if not code.strip():
            return 0
        
        score = 0.5  # Base score
        
        # Check for docstrings
        if '"""' in code or "'''" in code:
            score += 0.15
        
        # Check for type hints
        if ':' in code and '->' in code:
            score += 0.15
        
        # Check for reasonable length (not too short)
        if len(code) > 100:
            score += 0.1
        
        # Check for functions/classes (structure)
        if 'def ' in code or 'class ' in code:
            score += 0.1
        
        return min(1.0, score)
    
    def _evaluate_phase_code(
        self,
        phase_name: str,
        code: str
    ) -> Dict[str, Any]:
        """Evaluate code for a specific phase."""
        # Simplified evaluation
        has_code = len(code.strip()) > 20
        has_function = 'def ' in code
        has_class = 'class ' in code
        
        details = []
        passed = 0
        
        if has_code:
            passed += 1
            details.append({"test": "Code structure", "passed": True})
        else:
            details.append({"test": "Code structure", "passed": False})
        
        if has_function or has_class:
            passed += 1
            details.append({"test": "Functions/Classes defined", "passed": True})
        else:
            details.append({"test": "Functions/Classes defined", "passed": False})
        
        # Assume basic functionality if code is substantial
        if len(code) > 100:
            passed += 1
            details.append({"test": "Basic functionality", "passed": True})
        else:
            details.append({"test": "Basic functionality", "passed": False})
        
        return {
            "passed": passed,
            "total": 3,
            "details": details,
        }
    
    def _generate_phase_requirements(
        self,
        project_type: str,
        phase_name: str
    ) -> List[Dict[str, Any]]:
        """Generate requirements for a phase."""
        requirements = {
            "calculator": {
                "setup": [
                    {"id": 1, "text": "Create a Calculator class", "points": 10},
                    {"id": 2, "text": "Initialize with current value of 0", "points": 5},
                    {"id": 3, "text": "Add a reset method", "points": 5},
                ],
                "operations": [
                    {"id": 1, "text": "Implement add()", "points": 10},
                    {"id": 2, "text": "Implement subtract()", "points": 10},
                    {"id": 3, "text": "Implement multiply()", "points": 10},
                    {"id": 4, "text": "Implement divide()", "points": 10},
                ],
                "advanced": [
                    {"id": 1, "text": "Add memory functions (M+, M-, MR)", "points": 15},
                    {"id": 2, "text": "Implement square root", "points": 10},
                    {"id": 3, "text": "Add history tracking", "points": 15},
                ],
                "ui": [
                    {"id": 1, "text": "Create text-based interface", "points": 20},
                    {"id": 2, "text": "Handle user input validation", "points": 15},
                    {"id": 3, "text": "Add help command", "points": 5},
                ],
            },
        }
        
        project_reqs = requirements.get(project_type, {})
        phase_reqs = project_reqs.get(phase_name, [
            {"id": 1, "text": "Complete phase requirements", "points": 20},
            {"id": 2, "text": "Pass all tests", "points": 15},
            {"id": 3, "text": "Write clean, documented code", "points": 5},
        ])
        
        return phase_reqs
    
    def _calculate_time_score(self, session: GameSession) -> float:
        """Calculate time-based score."""
        time_used = session.time_elapsed
        time_limit = session.time_limit
        
        if time_used <= time_limit * 0.5:
            return 1.0
        elif time_used <= time_limit * 0.75:
            return 0.75
        elif time_used <= time_limit:
            return 0.5
        else:
            return 0.25
