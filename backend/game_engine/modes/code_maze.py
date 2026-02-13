"""
CodeQuest AI - Code Maze Game Mode
===================================
Logic and loops puzzle game mode.
"""

from typing import Dict, Any, List, Optional
from uuid import uuid4
from datetime import datetime

from game_engine.base import (
    GameMode, GameSession, GameResult, GameStatus, GameEventType
)


class CodeMazeGame(GameMode):
    """
    Code Maze - Logic & Loops Puzzles
    
    Players navigate through a virtual maze by writing code that
    controls movement. Teaches loops, conditionals, and logical thinking.
    
    Game Mechanics:
    - Visual maze representation
    - Code-based movement commands
    - Obstacles and collectibles
    - Multiple solutions possible
    - Efficiency scoring
    """
    
    name = "Code Maze"
    description = "Navigate through puzzles using code to control your path"
    icon = "🧩"
    
    # Movement commands
    COMMANDS = {
        "move_forward": "move()",
        "turn_left": "turn_left()",
        "turn_right": "turn_right()",
        "jump": "jump()",
        "collect": "collect()",
    }
    
    async def initialize_session(
        self,
        user_id: str,
        challenge_id: str,
        **options
    ) -> GameSession:
        """Initialize a Code Maze game session."""
        session = GameSession(
            id=str(uuid4()),
            user_id=user_id,
            game_mode="code_maze",
            challenge_id=challenge_id,
            status=GameStatus.IN_PROGRESS,
            started_at=datetime.utcnow(),
            time_limit=options.get("time_limit", 300),
            game_data={
                "maze": options.get("maze", self._generate_sample_maze()),
                "player_position": options.get("start_position", [0, 0]),
                "player_direction": "east",  # north, east, south, west
                "goal_position": options.get("goal_position", [4, 4]),
                "collectibles": options.get("collectibles", []),
                "collected": [],
                "moves_made": 0,
                "optimal_moves": options.get("optimal_moves", 10),
            }
        )
        
        return session
    
    async def process_action(
        self,
        session: GameSession,
        action: str,
        data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Process player action in the maze."""
        if action == "move":
            return await self._process_move(session, data.get("direction", "forward"))
        elif action == "turn":
            return await self._process_turn(session, data.get("direction", "left"))
        elif action == "collect":
            return await self._process_collect(session)
        elif action == "run_code":
            return await self._execute_code(session, data.get("code", ""))
        else:
            return {"success": False, "error": "Unknown action"}
    
    async def submit_solution(
        self,
        session: GameSession,
        solution: str
    ) -> GameResult:
        """Submit and evaluate the maze solution."""
        # Execute the solution code
        result = await self._execute_code(session, solution)
        
        # Check if player reached the goal
        player_pos = session.game_data["player_position"]
        goal_pos = session.game_data["goal_position"]
        reached_goal = player_pos == goal_pos
        
        # Check collectibles
        all_collected = len(session.game_data["collected"]) == len(session.game_data["collectibles"])
        
        # Calculate score
        if reached_goal:
            score = self._calculate_maze_score(session, all_collected)
            session.status = GameStatus.COMPLETED
        else:
            score = 0
            session.status = GameStatus.FAILED
        
        session.score = score
        session.ended_at = datetime.utcnow()
        
        # Calculate XP
        xp_data = self.calculate_xp(session, 100, score)
        
        return GameResult(
            session_id=session.id,
            user_id=session.user_id,
            game_mode="code_maze",
            challenge_id=session.challenge_id,
            success=reached_goal,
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
                "reached_goal": reached_goal,
                "collectibles_found": len(session.game_data["collected"]),
                "total_collectibles": len(session.game_data["collectibles"]),
                "moves_made": session.game_data["moves_made"],
                "optimal_moves": session.game_data["optimal_moves"],
            }
        )
    
    async def get_hint(
        self,
        session: GameSession,
        hint_index: int
    ) -> Optional[str]:
        """Get a hint for the maze."""
        hints = [
            "Try breaking down the path into smaller sections.",
            "Use loops to repeat similar movements.",
            "Check if there are any obstacles blocking your path.",
            f"The optimal solution uses {session.game_data['optimal_moves']} moves.",
        ]
        
        if hint_index < len(hints):
            session.hints_used += 1
            return hints[hint_index]
        return None
    
    async def _process_move(
        self,
        session: GameSession,
        direction: str
    ) -> Dict[str, Any]:
        """Process a move action."""
        # Direction vectors
        directions = {
            "north": (0, -1),
            "east": (1, 0),
            "south": (0, 1),
            "west": (-1, 0),
        }
        
        current_dir = session.game_data["player_direction"]
        dx, dy = directions[current_dir]
        
        # Calculate new position
        x, y = session.game_data["player_position"]
        new_x, new_y = x + dx, y + dy
        
        # Check bounds and obstacles
        maze = session.game_data["maze"]
        if self._is_valid_position(maze, new_x, new_y):
            session.game_data["player_position"] = [new_x, new_y]
            session.game_data["moves_made"] += 1
            return {
                "success": True,
                "position": [new_x, new_y],
                "moves": session.game_data["moves_made"],
            }
        else:
            return {
                "success": False,
                "error": "Cannot move there - wall or out of bounds",
                "position": [x, y],
            }
    
    async def _process_turn(
        self,
        session: GameSession,
        direction: str
    ) -> Dict[str, Any]:
        """Process a turn action."""
        directions = ["north", "east", "south", "west"]
        current = session.game_data["player_direction"]
        idx = directions.index(current)
        
        if direction == "left":
            new_idx = (idx - 1) % 4
        else:  # right
            new_idx = (idx + 1) % 4
        
        session.game_data["player_direction"] = directions[new_idx]
        
        return {
            "success": True,
            "direction": directions[new_idx],
        }
    
    async def _process_collect(self, session: GameSession) -> Dict[str, Any]:
        """Process a collect action."""
        pos = tuple(session.game_data["player_position"])
        collectibles = session.game_data["collectibles"]
        
        if pos in [tuple(c) for c in collectibles]:
            if pos not in [tuple(c) for c in session.game_data["collected"]]:
                session.game_data["collected"].append(list(pos))
                return {
                    "success": True,
                    "collected": True,
                    "total_collected": len(session.game_data["collected"]),
                }
        
        return {"success": False, "collected": False, "error": "Nothing to collect here"}
    
    async def _execute_code(
        self,
        session: GameSession,
        code: str
    ) -> Dict[str, Any]:
        """Execute player's maze navigation code."""
        # Simple command parser for maze navigation
        # In production, this would use sandboxed execution
        
        session.attempts += 1
        
        # Parse and validate commands
        valid_commands = ["move()", "turn_left()", "turn_right()", "collect()"]
        lines = code.strip().split('\n')
        
        results = []
        for line in lines:
            line = line.strip()
            if not line or line.startswith('#'):
                continue
            
            # Handle loops
            if line.startswith('for') or line.startswith('while'):
                # Simplified loop handling
                pass
            elif "move()" in line:
                result = await self._process_move(session, "forward")
                results.append(result)
            elif "turn_left()" in line:
                result = await self._process_turn(session, "left")
                results.append(result)
            elif "turn_right()" in line:
                result = await self._process_turn(session, "right")
                results.append(result)
            elif "collect()" in line:
                result = await self._process_collect(session)
                results.append(result)
        
        return {
            "success": True,
            "steps_executed": len(results),
            "final_position": session.game_data["player_position"],
            "results": results,
        }
    
    def _is_valid_position(
        self,
        maze: List[List[int]],
        x: int,
        y: int
    ) -> bool:
        """Check if position is valid (in bounds and not a wall)."""
        if x < 0 or y < 0:
            return False
        if y >= len(maze) or x >= len(maze[0]):
            return False
        return maze[y][x] != 1  # 1 = wall
    
    def _calculate_maze_score(
        self,
        session: GameSession,
        all_collected: bool
    ) -> float:
        """Calculate maze completion score."""
        base_score = 60.0  # For reaching goal
        
        # Collectibles bonus
        collectibles = session.game_data["collectibles"]
        collected = session.game_data["collected"]
        if collectibles:
            collection_ratio = len(collected) / len(collectibles)
            base_score += collection_ratio * 20
        else:
            base_score += 20
        
        # Efficiency bonus
        moves_made = session.game_data["moves_made"]
        optimal = session.game_data["optimal_moves"]
        if moves_made <= optimal:
            base_score += 20
        elif moves_made <= optimal * 1.5:
            base_score += 10
        
        return min(100, base_score)
    
    def _generate_sample_maze(self) -> List[List[int]]:
        """Generate a sample maze (0=path, 1=wall)."""
        return [
            [0, 0, 1, 0, 0],
            [1, 0, 1, 0, 1],
            [0, 0, 0, 0, 0],
            [0, 1, 1, 1, 0],
            [0, 0, 0, 0, 0],
        ]
