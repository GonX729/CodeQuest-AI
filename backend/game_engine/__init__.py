"""
CodeQuest AI - Game Engine Package
==================================
Complete game engine with all game modes.
"""

from game_engine.base import (
    GameMode,
    GameSession,
    GameResult,
    GameStatus,
    GameEvent,
    GameEventType,
)
from game_engine.modes import (
    CodeMazeGame,
    BugHunterGame,
    AlgoRushGame,
    SyntaxClashGame,
    BuildRunGame,
    AIDuelGame,
    AIDifficulty,
    AIPersonality,
    CodeBreakerGame,
    DataQuestGame,
    PatternMasterGame,
    CodeGolfGame,
    RefactorProGame,
    ArcadeModeGame,
    TeamBattleGame,
    CodeReviewGame,
    CodePredictionGame,
    GAME_MODES,
    get_game_mode,
    list_game_modes,
)


__all__ = [
    # Base classes
    "GameMode",
    "GameSession",
    "GameResult",
    "GameStatus",
    "GameEvent",
    "GameEventType",
    # Original game modes
    "CodeMazeGame",
    "BugHunterGame",
    "AlgoRushGame",
    "SyntaxClashGame",
    "BuildRunGame",
    "AIDuelGame",
    # AI Duel enums
    "AIDifficulty",
    "AIPersonality",
    # New game modes
    "CodeBreakerGame",
    "DataQuestGame",
    "PatternMasterGame",
    "CodeGolfGame",
    "RefactorProGame",
    "ArcadeModeGame",
    "TeamBattleGame",
    "CodeReviewGame",
    "CodePredictionGame",
    # Registry
    "GAME_MODES",
    "get_game_mode",
    "list_game_modes",
]
