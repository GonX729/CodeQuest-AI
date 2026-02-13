"""
CodeQuest AI - Data Quest Game Mode
====================================
SQL and data manipulation challenges.
"""

from typing import Dict, Any, List, Optional
from uuid import uuid4
from datetime import datetime

from game_engine.base import (
    GameMode, GameSession, GameResult, GameStatus, GameEventType
)


class DataQuestGame(GameMode):
    """
    Data Quest - SQL & Data Manipulation
    
    Players write SQL queries and data manipulation code to extract,
    transform, and analyze data. Teaches database concepts, SQL syntax,
    and data analysis skills.
    
    Game Mechanics:
    - Various SQL challenge types
    - Multiple database schemas
    - Query optimization scoring
    - Progressive difficulty
    - Real-world scenarios
    """
    
    name = "Data Quest"
    description = "Master SQL and data manipulation through challenges"
    icon = "📊"
    
    # Query types
    QUERY_TYPES = {
        "select": "SELECT Queries",
        "join": "JOIN Operations",
        "aggregate": "Aggregate Functions",
        "subquery": "Subqueries",
        "window": "Window Functions",
        "cte": "Common Table Expressions",
        "optimize": "Query Optimization",
    }
    
    async def initialize_session(
        self,
        user_id: str,
        challenge_id: str,
        **options
    ) -> GameSession:
        """Initialize a Data Quest game session."""
        query_type = options.get("query_type", "select")
        
        session = GameSession(
            id=str(uuid4()),
            user_id=user_id,
            game_mode="data_quest",
            challenge_id=challenge_id,
            status=GameStatus.IN_PROGRESS,
            started_at=datetime.utcnow(),
            time_limit=options.get("time_limit", 900),
            game_data={
                "query_type": query_type,
                "schema": options.get("schema", {}),
                "tables": options.get("tables", []),
                "sample_data": options.get("sample_data", {}),
                "expected_result": options.get("expected_result", []),
                "expected_columns": options.get("expected_columns", []),
                "query_attempts": [],
                "best_execution_time": None,
                "rows_affected": 0,
            }
        )
        
        return session
    
    async def process_action(
        self,
        session: GameSession,
        action: str,
        data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Process player action in Data Quest."""
        if action == "execute_query":
            return await self._execute_query(session, data)
        elif action == "validate_query":
            return await self._validate_query(session, data)
        elif action == "get_schema":
            return await self._get_schema(session)
        elif action == "get_hint":
            return await self._get_hint(session)
        else:
            return {"error": f"Unknown action: {action}"}
    
    async def _execute_query(
        self,
        session: GameSession,
        data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Execute and validate a SQL query."""
        query = data.get("query", "")
        session.attempts += 1
        
        # Store attempt
        session.game_data["query_attempts"].append({
            "query": query,
            "timestamp": datetime.utcnow().isoformat(),
        })
        
        # Simulate query execution (in real implementation, use sandboxed SQL)
        result = await self._simulate_query(query, session.game_data)
        
        if result.get("matches_expected"):
            session.status = GameStatus.COMPLETED
            return {
                "success": True,
                "message": "Query returned correct results!",
                "result": result.get("data"),
                "execution_time": result.get("execution_time"),
            }
        
        return {
            "success": False,
            "message": "Query result doesn't match expected output.",
            "result": result.get("data"),
            "row_count": result.get("row_count", 0),
        }
    
    async def _simulate_query(
        self,
        query: str,
        game_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Simulate SQL query execution."""
        # This is a placeholder - real implementation would use SQLite or similar
        return {
            "data": [],
            "row_count": 0,
            "execution_time": 0.05,
            "matches_expected": False,
        }
    
    async def _validate_query(
        self,
        session: GameSession,
        data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Validate SQL syntax without executing."""
        query = data.get("query", "")
        
        # Basic SQL syntax validation
        errors = []
        query_upper = query.upper().strip()
        
        if not any(query_upper.startswith(kw) for kw in ["SELECT", "INSERT", "UPDATE", "DELETE", "WITH"]):
            errors.append("Query must start with a valid SQL keyword")
        
        if "SELECT" in query_upper and "FROM" not in query_upper:
            if "*" in query or any(c.isalpha() for c in query.split("SELECT")[1].split()[0] if query.split("SELECT")[1].split()):
                errors.append("SELECT query should include FROM clause")
        
        return {
            "valid": len(errors) == 0,
            "errors": errors,
        }
    
    async def _get_schema(self, session: GameSession) -> Dict[str, Any]:
        """Get the database schema for the challenge."""
        return {
            "schema": session.game_data.get("schema", {}),
            "tables": session.game_data.get("tables", []),
            "sample_data": session.game_data.get("sample_data", {}),
        }
    
    async def _get_hint(self, session: GameSession) -> Dict[str, Any]:
        """Get a hint for the current SQL challenge."""
        session.hints_used += 1
        
        query_type = session.game_data["query_type"]
        hints = {
            "select": "Use SELECT column1, column2 FROM table WHERE condition",
            "join": "Try using INNER JOIN or LEFT JOIN to combine tables",
            "aggregate": "GROUP BY is your friend with COUNT, SUM, AVG",
            "subquery": "You can nest SELECT statements inside parentheses",
            "window": "Window functions use OVER() with PARTITION BY",
            "cte": "Start with WITH cte_name AS (SELECT ...)",
            "optimize": "Check for proper indexing and avoid SELECT *",
        }
        
        return {
            "hint": hints.get(query_type, "Review the SQL syntax for your query type"),
            "hints_used": session.hints_used,
        }
    
    async def submit_solution(
        self,
        session: GameSession,
        solution: str
    ) -> GameResult:
        """Submit a SQL query solution."""
        session.attempts += 1
        
        # Store attempt
        session.game_data["query_attempts"].append({
            "query": solution,
            "timestamp": datetime.utcnow().isoformat(),
        })
        
        # Simulate query execution
        result = await self._simulate_query(solution, session.game_data)
        
        if result.get("matches_expected"):
            session.status = GameStatus.COMPLETED
        
        return await self._build_result(session)
    
    async def get_hint(
        self,
        session: GameSession,
        hint_index: int
    ) -> Optional[str]:
        """Get a hint for the SQL challenge."""
        query_type = session.game_data["query_type"]
        hints_map = {
            "select": [
                "Use SELECT column1, column2 FROM table WHERE condition",
                "You can use WHERE to filter rows",
                "ORDER BY sorts the results",
            ],
            "join": [
                "Try using INNER JOIN or LEFT JOIN to combine tables",
                "Join on matching columns between tables",
                "You can chain multiple JOINs",
            ],
            "aggregate": [
                "GROUP BY is your friend with COUNT, SUM, AVG",
                "HAVING filters grouped results",
                "Don't forget to group by non-aggregated columns",
            ],
            "subquery": [
                "You can nest SELECT statements inside parentheses",
                "Subqueries can go in WHERE, FROM, or SELECT",
                "Use IN or EXISTS with subqueries",
            ],
        }
        
        hints = hints_map.get(query_type, ["Review the SQL syntax carefully"])
        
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
        
        # Efficiency bonus (fewer attempts = better)
        efficiency_bonus = max(0, 20 - (attempts - 1) * 5)
        
        # Time bonus
        time_bonus = max(0, (session.time_limit - time_taken) / session.time_limit * 15)
        
        # Hint penalty
        hint_penalty = hints_used * 5
        
        final_score = max(0, base_score + efficiency_bonus + time_bonus - hint_penalty)
        max_score = 135
        
        # XP calculation
        base_xp = 120 if session.status == GameStatus.COMPLETED else 25
        bonus_xp = int(efficiency_bonus + time_bonus)
        
        return GameResult(
            session_id=session.id,
            user_id=session.user_id,
            game_mode="data_quest",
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
                "hint_penalty": hint_penalty,
                "query_type": session.game_data["query_type"],
                "total_attempts": len(session.game_data["query_attempts"]),
            }
        )
