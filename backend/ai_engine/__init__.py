"""
CodeQuest AI - AI Engine
=========================
Main AI engine module exports.
"""

from ai_engine.analyzer.code_analyzer import (
    CodeAnalyzerFactory,
    PythonAnalyzer,
    AnalysisResult,
    CodeIssue,
    IssueType,
    IssueSeverity,
)
from ai_engine.feedback.feedback_generator import (
    FeedbackGenerator,
    FeedbackContext,
    GeneratedFeedback,
    FeedbackTone,
    feedback_generator,
)
from ai_engine.difficulty.difficulty_engine import (
    DifficultyEngine,
    DifficultyLevel,
    DifficultyRecommendation,
    PerformanceMetrics,
    EloRating,
    difficulty_engine,
)


__all__ = [
    # Analyzer
    "CodeAnalyzerFactory",
    "PythonAnalyzer",
    "AnalysisResult",
    "CodeIssue",
    "IssueType",
    "IssueSeverity",
    # Feedback
    "FeedbackGenerator",
    "FeedbackContext",
    "GeneratedFeedback",
    "FeedbackTone",
    "feedback_generator",
    # Difficulty
    "DifficultyEngine",
    "DifficultyLevel",
    "DifficultyRecommendation",
    "PerformanceMetrics",
    "EloRating",
    "difficulty_engine",
]
