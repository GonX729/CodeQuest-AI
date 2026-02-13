"""
CodeQuest AI - Game Modes Package
=================================
All game mode implementations.
"""

from game_engine.modes.code_maze import CodeMazeGame
from game_engine.modes.bug_hunter import BugHunterGame
from game_engine.modes.algo_rush import AlgoRushGame
from game_engine.modes.syntax_clash import SyntaxClashGame
from game_engine.modes.build_run import BuildRunGame
from game_engine.modes.ai_duel import AIDuelGame, AIDifficulty, AIPersonality
from game_engine.modes.code_breaker import CodeBreakerGame
from game_engine.modes.data_quest import DataQuestGame
from game_engine.modes.pattern_master import PatternMasterGame
from game_engine.modes.code_golf import CodeGolfGame
from game_engine.modes.refactor_pro import RefactorProGame
from game_engine.modes.arcade_mode import ArcadeModeGame
from game_engine.modes.team_battle import TeamBattleGame
from game_engine.modes.code_review import CodeReviewGame
from game_engine.modes.code_prediction import CodePredictionGame


# Game mode registry
GAME_MODES = {
    "code_maze": CodeMazeGame,
    "bug_hunter": BugHunterGame,
    "algo_rush": AlgoRushGame,
    "syntax_clash": SyntaxClashGame,
    "build_run": BuildRunGame,
    "ai_duel": AIDuelGame,
    "code_breaker": CodeBreakerGame,
    "data_quest": DataQuestGame,
    "pattern_master": PatternMasterGame,
    "code_golf": CodeGolfGame,
    "refactor_pro": RefactorProGame,
    "arcade_mode": ArcadeModeGame,
    "team_battle": TeamBattleGame,
    "code_review": CodeReviewGame,
    "code_prediction": CodePredictionGame,
}


def get_game_mode(mode_name: str):
    """Get game mode class by name."""
    return GAME_MODES.get(mode_name)


def list_game_modes():
    """List all available game modes with info."""
    return [
        {
            "id": "code_maze",
            "name": "Code Maze",
            "description": "Navigate through puzzles using code",
            "icon": "🧩",
            "difficulty_range": "Easy - Hard",
            "avg_time": "5-15 minutes",
        },
        {
            "id": "bug_hunter",
            "name": "Bug Hunter",
            "description": "Find and fix bugs in broken code",
            "icon": "🐛",
            "difficulty_range": "Easy - Expert",
            "avg_time": "10-20 minutes",
        },
        {
            "id": "algo_rush",
            "name": "Algo Rush",
            "description": "Speed coding algorithm challenges",
            "icon": "⚡",
            "difficulty_range": "Easy - Expert",
            "avg_time": "5-10 minutes",
        },
        {
            "id": "syntax_clash",
            "name": "Syntax Clash",
            "description": "Real-time 1v1 PvP battles",
            "icon": "⚔️",
            "difficulty_range": "Varies by opponent",
            "avg_time": "10-15 minutes",
        },
        {
            "id": "build_run",
            "name": "Build & Run",
            "description": "Complete mini-projects from scratch",
            "icon": "🏗️",
            "difficulty_range": "Medium - Expert",
            "avg_time": "30-60 minutes",
        },
        {
            "id": "ai_duel",
            "name": "AI Duel",
            "description": "Challenge AI opponents",
            "icon": "🤖",
            "difficulty_range": "Novice - Master",
            "avg_time": "10-20 minutes",
        },
        {
            "id": "code_breaker",
            "name": "Code Breaker",
            "description": "Decrypt messages and solve cryptographic puzzles",
            "icon": "🔐",
            "difficulty_range": "Easy - Expert",
            "avg_time": "10-20 minutes",
        },
        {
            "id": "data_quest",
            "name": "Data Quest",
            "description": "Master SQL and data manipulation",
            "icon": "📊",
            "difficulty_range": "Easy - Expert",
            "avg_time": "15-30 minutes",
        },
        {
            "id": "pattern_master",
            "name": "Pattern Master",
            "description": "Craft regex patterns to match and transform text",
            "icon": "🎯",
            "difficulty_range": "Easy - Expert",
            "avg_time": "10-20 minutes",
        },
        {
            "id": "code_golf",
            "name": "Code Golf",
            "description": "Write the shortest code to solve problems",
            "icon": "🏃",
            "difficulty_range": "Medium - Expert",
            "avg_time": "15-30 minutes",
        },
        {
            "id": "refactor_pro",
            "name": "Refactor Pro",
            "description": "Transform messy code into clean solutions",
            "icon": "🔄",
            "difficulty_range": "Medium - Expert",
            "avg_time": "20-40 minutes",
        },
        {
            "id": "arcade_mode",
            "name": "Arcade Mode",
            "description": "Fast-paced mini-games for quick practice",
            "icon": "🎮",
            "difficulty_range": "Easy - Hard",
            "avg_time": "5-10 minutes",
        },
        {
            "id": "team_battle",
            "name": "Team Battle",
            "description": "Join forces with teammates to conquer challenges",
            "icon": "👥",
            "difficulty_range": "Medium - Expert",
            "avg_time": "30-45 minutes",
            "is_multiplayer": True,
        },
        {
            "id": "code_review",
            "name": "Code Review",
            "description": "Spot bugs, security issues, and bad practices",
            "icon": "📝",
            "difficulty_range": "Easy - Expert",
            "avg_time": "15-25 minutes",
        },
        {
            "id": "code_prediction",
            "name": "Code Prediction",
            "description": "Read code and predict its output",
            "icon": "🔮",
            "difficulty_range": "Easy - Hard",
            "avg_time": "10-15 minutes",
        },
    ]


__all__ = [
    "CodeMazeGame",
    "BugHunterGame",
    "AlgoRushGame",
    "SyntaxClashGame",
    "BuildRunGame",
    "AIDuelGame",
    "AIDifficulty",
    "AIPersonality",
    "CodeBreakerGame",
    "DataQuestGame",
    "PatternMasterGame",
    "CodeGolfGame",
    "RefactorProGame",
    "ArcadeModeGame",
    "TeamBattleGame",
    "CodeReviewGame",
    "CodePredictionGame",
    "GAME_MODES",
    "get_game_mode",
    "list_game_modes",
]
