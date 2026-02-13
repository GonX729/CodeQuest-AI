"""
CodeQuest AI - Models Module
=============================
Exports all MongoDB document models using Beanie ODM.
"""

from app.models.base import BaseDocument, TimestampMixin, SoftDeleteMixin
from app.models.user import (
    User,
    UserProfile,
    UserRole,
    SkillLevel,
    EarnedBadge,
    LearningPreferences,
)
from app.models.challenge import (
    Challenge,
    DailyChallenge,
    GameMode,
    Difficulty,
    ChallengeCategory,
    TestCase,
    Example,
    ChallengeStats,
)
from app.models.submission import (
    Submission,
    SubmissionFeedback,
    SubmissionStatus,
    FeedbackType,
    TestResult,
    PerformanceMetrics,
    XPReward,
)
from app.models.progress import (
    Badge,
    BadgeCriteria,
    UserProgress,
    ProgressStats,
    StreakInfo,
    LearningPath,
    LearningModule,
    UserLearningPath,
    UserLearningPathProgress,
    BadgeRarity,
)
from app.models.match import (
    Match,
    PlayerStats,
    Leaderboard,
    LeaderboardEntry,
    Tournament,
    TournamentRound,
    Prize,
    TournamentParticipant,
    MatchStatus,
    MatchType,
)
from app.models.course import (
    Course,
    Module,
    Lesson,
    Quiz,
    QuizQuestion,
    QuestionType,
    ContentBlock,
    LessonProgress,
    ModuleProgress,
    CourseEnrollment,
    DifficultyLevel,
    ContentStatus,
)
from app.models.gamification import (
    XPEvent,
    XPActionType,
    BadgeDefinition,
    UserBadge,
    Streak,
    Leaderboard as GamificationLeaderboard,
    LeaderboardEntry as GamificationLeaderboardEntry,
    Certificate,
    BadgeRarity as GamificationBadgeRarity,
    BadgeCategory,
    LeaderboardPeriod,
    XPConfig,
)


__all__ = [
    # Base
    "BaseDocument",
    "TimestampMixin",
    "SoftDeleteMixin",
    # User
    "User",
    "UserProfile",
    "UserRole",
    "SkillLevel",
    "EarnedBadge",
    "LearningPreferences",
    # Challenge
    "Challenge",
    "DailyChallenge",
    "GameMode",
    "Difficulty",
    "ChallengeCategory",
    "TestCase",
    "Example",
    "ChallengeStats",
    # Submission
    "Submission",
    "SubmissionFeedback",
    "SubmissionStatus",
    "FeedbackType",
    "TestResult",
    "PerformanceMetrics",
    "XPReward",
    # Progress
    "Badge",
    "BadgeCriteria",
    "UserProgress",
    "ProgressStats",
    "StreakInfo",
    "LearningPath",
    "LearningModule",
    "UserLearningPath",
    "UserLearningPathProgress",
    "BadgeRarity",
    # Match
    "Match",
    "PlayerStats",
    "Leaderboard",
    "LeaderboardEntry",
    "Tournament",
    "TournamentRound",
    "Prize",
    # Course
    "Course",
    "Module",
    "Lesson",
    "Quiz",
    "QuizQuestion",
    "QuestionType",
    "ContentBlock",
    "LessonProgress",
    "ModuleProgress",
    "CourseEnrollment",
    "DifficultyLevel",
    "ContentStatus",
    # Gamification
    "XPEvent",
    "XPActionType",
    "BadgeDefinition",
    "UserBadge",
    "Streak",
    "GamificationLeaderboard",
    "GamificationLeaderboardEntry",
    "Certificate",
    "GamificationBadgeRarity",
    "BadgeCategory",
    "LeaderboardPeriod",
    "XPConfig",
]
