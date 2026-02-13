"""
CodeQuest AI - Difficulty Engine
=================================
Adaptive difficulty system based on student performance.
"""

from typing import List, Dict, Any, Optional
from dataclasses import dataclass
from enum import Enum
import math


class DifficultyLevel(str, Enum):
    """Difficulty levels."""
    EASY = "easy"
    MEDIUM = "medium"
    HARD = "hard"
    EXPERT = "expert"


@dataclass
class PerformanceMetrics:
    """Student performance metrics."""
    total_attempts: int
    successful_attempts: int
    average_time: float  # seconds
    average_score: float  # 0-100
    hints_used: int
    recent_streak: int  # consecutive successes
    difficulty_history: List[str]  # recent difficulty levels


@dataclass
class DifficultyRecommendation:
    """Recommended difficulty and reasoning."""
    level: DifficultyLevel
    confidence: float  # 0-1
    reasoning: str
    suggested_topics: List[str]


class DifficultyEngine:
    """
    Adaptive difficulty engine using performance-based adjustment.
    
    Uses a modified Elo-like system combined with recent performance
    to recommend appropriate challenge difficulty.
    """
    
    # Difficulty weights for scoring
    DIFFICULTY_WEIGHTS = {
        DifficultyLevel.EASY: 1.0,
        DifficultyLevel.MEDIUM: 2.0,
        DifficultyLevel.HARD: 3.0,
        DifficultyLevel.EXPERT: 4.0,
    }
    
    # Performance thresholds
    SUCCESS_RATE_THRESHOLDS = {
        "increase": 0.75,  # Increase difficulty if > 75% success
        "decrease": 0.35,  # Decrease difficulty if < 35% success
    }
    
    def __init__(self):
        self.min_samples = 5  # Minimum attempts before adjusting
    
    def calculate_skill_score(
        self,
        metrics: PerformanceMetrics
    ) -> float:
        """
        Calculate overall skill score (0-100).
        
        Combines multiple factors:
        - Success rate
        - Average score
        - Speed
        - Difficulty of completed challenges
        """
        if metrics.total_attempts == 0:
            return 50.0  # Default for new users
        
        # Success rate component (40%)
        success_rate = metrics.successful_attempts / metrics.total_attempts
        success_component = success_rate * 40
        
        # Score component (30%)
        score_component = (metrics.average_score / 100) * 30
        
        # Speed component (15%) - based on typical solve times
        # Assume 5 minutes is average, faster = better
        time_factor = max(0, 1 - (metrics.average_time / 600))  # 10 min max
        speed_component = time_factor * 15
        
        # Difficulty component (15%) - bonus for harder challenges
        if metrics.difficulty_history:
            avg_difficulty = sum(
                self.DIFFICULTY_WEIGHTS.get(DifficultyLevel(d), 1)
                for d in metrics.difficulty_history[-10:]
            ) / min(10, len(metrics.difficulty_history))
            difficulty_component = (avg_difficulty / 4) * 15
        else:
            difficulty_component = 7.5
        
        return success_component + score_component + speed_component + difficulty_component
    
    def recommend_difficulty(
        self,
        metrics: PerformanceMetrics,
        current_level: Optional[DifficultyLevel] = None
    ) -> DifficultyRecommendation:
        """
        Recommend next difficulty level based on performance.
        
        Args:
            metrics: Student's performance metrics
            current_level: Current difficulty level (if known)
            
        Returns:
            DifficultyRecommendation with level and reasoning
        """
        # Not enough data - start with easy
        if metrics.total_attempts < self.min_samples:
            return DifficultyRecommendation(
                level=DifficultyLevel.EASY,
                confidence=0.5,
                reasoning="Starting with easy challenges to assess your level",
                suggested_topics=["basics", "fundamentals"]
            )
        
        # Calculate success rate
        success_rate = metrics.successful_attempts / metrics.total_attempts
        
        # Calculate skill score
        skill_score = self.calculate_skill_score(metrics)
        
        # Determine recommended level based on skill score
        if skill_score >= 85:
            recommended = DifficultyLevel.EXPERT
        elif skill_score >= 65:
            recommended = DifficultyLevel.HARD
        elif skill_score >= 45:
            recommended = DifficultyLevel.MEDIUM
        else:
            recommended = DifficultyLevel.EASY
        
        # Apply streak-based adjustment
        if metrics.recent_streak >= 5:
            # Winning streak - consider increasing
            recommended = self._increase_difficulty(recommended)
        elif metrics.recent_streak <= -3:
            # Losing streak - consider decreasing
            recommended = self._decrease_difficulty(recommended)
        
        # Check hint usage - heavy hint use suggests difficulty too high
        avg_hints = metrics.hints_used / max(1, metrics.total_attempts)
        if avg_hints > 2:
            recommended = self._decrease_difficulty(recommended)
        
        # Calculate confidence
        confidence = self._calculate_confidence(metrics)
        
        # Generate reasoning
        reasoning = self._generate_reasoning(
            recommended, skill_score, success_rate, metrics
        )
        
        # Suggest topics based on performance
        suggested_topics = self._suggest_topics(metrics)
        
        return DifficultyRecommendation(
            level=recommended,
            confidence=confidence,
            reasoning=reasoning,
            suggested_topics=suggested_topics
        )
    
    def _increase_difficulty(self, level: DifficultyLevel) -> DifficultyLevel:
        """Increase difficulty by one level."""
        order = list(DifficultyLevel)
        idx = order.index(level)
        return order[min(idx + 1, len(order) - 1)]
    
    def _decrease_difficulty(self, level: DifficultyLevel) -> DifficultyLevel:
        """Decrease difficulty by one level."""
        order = list(DifficultyLevel)
        idx = order.index(level)
        return order[max(idx - 1, 0)]
    
    def _calculate_confidence(self, metrics: PerformanceMetrics) -> float:
        """Calculate confidence in the recommendation."""
        # More attempts = higher confidence
        attempt_factor = min(1.0, metrics.total_attempts / 20)
        
        # Consistent performance = higher confidence
        if metrics.total_attempts >= 5:
            success_rate = metrics.successful_attempts / metrics.total_attempts
            consistency = 1 - abs(success_rate - 0.5) * 2  # Peak at 50% (balanced)
            consistency_factor = 0.5 + consistency * 0.5
        else:
            consistency_factor = 0.5
        
        return attempt_factor * consistency_factor
    
    def _generate_reasoning(
        self,
        level: DifficultyLevel,
        skill_score: float,
        success_rate: float,
        metrics: PerformanceMetrics
    ) -> str:
        """Generate human-readable reasoning."""
        reasons = []
        
        # Skill-based reasoning
        if skill_score >= 75:
            reasons.append("Your skill level is advanced")
        elif skill_score >= 50:
            reasons.append("Your skill level is intermediate")
        else:
            reasons.append("Building foundational skills")
        
        # Success rate reasoning
        if success_rate >= 0.8:
            reasons.append("high success rate suggests you're ready for more")
        elif success_rate <= 0.4:
            reasons.append("let's build confidence with more practice")
        
        # Streak reasoning
        if metrics.recent_streak >= 3:
            reasons.append("you're on a winning streak!")
        elif metrics.recent_streak <= -3:
            reasons.append("adjusting to help you succeed")
        
        return f"Recommending {level.value} difficulty: {', '.join(reasons)}."
    
    def _suggest_topics(self, metrics: PerformanceMetrics) -> List[str]:
        """Suggest topics based on performance gaps."""
        # TODO: Analyze performance by topic category
        # For now, return generic suggestions
        return ["loops", "conditionals", "functions"]
    
    def adjust_points(
        self,
        base_points: int,
        difficulty: DifficultyLevel,
        time_taken: float,
        time_limit: float,
        hints_used: int = 0
    ) -> Dict[str, int]:
        """
        Calculate final points with adjustments.
        
        Args:
            base_points: Challenge base points
            difficulty: Challenge difficulty
            time_taken: Time taken to solve (seconds)
            time_limit: Challenge time limit (seconds)
            hints_used: Number of hints used
            
        Returns:
            Dict with point breakdown
        """
        # Difficulty multiplier
        diff_multiplier = self.DIFFICULTY_WEIGHTS.get(difficulty, 1.0)
        difficulty_bonus = int(base_points * (diff_multiplier - 1) * 0.5)
        
        # Speed bonus (up to 50% for solving in < 25% of time)
        time_ratio = time_taken / time_limit
        if time_ratio < 0.25:
            speed_bonus = int(base_points * 0.5)
        elif time_ratio < 0.5:
            speed_bonus = int(base_points * 0.25)
        elif time_ratio < 0.75:
            speed_bonus = int(base_points * 0.1)
        else:
            speed_bonus = 0
        
        # Hint penalty
        hint_penalty = hints_used * 10
        
        # Calculate total
        total = base_points + difficulty_bonus + speed_bonus - hint_penalty
        total = max(int(base_points * 0.5), total)  # Minimum 50% of base
        
        return {
            "base_points": base_points,
            "difficulty_bonus": difficulty_bonus,
            "speed_bonus": speed_bonus,
            "hint_penalty": hint_penalty,
            "total_points": total,
        }


class EloRating:
    """
    Elo rating system for PvP matches.
    
    Standard Elo with K-factor adjustments based on games played.
    """
    
    BASE_K = 32
    
    @classmethod
    def expected_score(cls, rating_a: int, rating_b: int) -> float:
        """Calculate expected score for player A vs player B."""
        return 1 / (1 + math.pow(10, (rating_b - rating_a) / 400))
    
    @classmethod
    def calculate_new_ratings(
        cls,
        rating_a: int,
        rating_b: int,
        score_a: float,  # 1 for win, 0.5 for draw, 0 for loss
        games_a: int = 0,
        games_b: int = 0
    ) -> tuple[int, int]:
        """
        Calculate new ratings after a match.
        
        Args:
            rating_a: Player A's current rating
            rating_b: Player B's current rating
            score_a: Player A's score (1=win, 0.5=draw, 0=loss)
            games_a: Number of games player A has played
            games_b: Number of games player B has played
            
        Returns:
            Tuple of (new_rating_a, new_rating_b)
        """
        # Adjust K-factor based on experience
        k_a = cls._get_k_factor(games_a, rating_a)
        k_b = cls._get_k_factor(games_b, rating_b)
        
        # Calculate expected scores
        expected_a = cls.expected_score(rating_a, rating_b)
        expected_b = 1 - expected_a
        
        # Calculate new ratings
        score_b = 1 - score_a
        new_rating_a = round(rating_a + k_a * (score_a - expected_a))
        new_rating_b = round(rating_b + k_b * (score_b - expected_b))
        
        # Enforce minimum rating
        new_rating_a = max(100, new_rating_a)
        new_rating_b = max(100, new_rating_b)
        
        return new_rating_a, new_rating_b
    
    @classmethod
    def _get_k_factor(cls, games_played: int, rating: int) -> int:
        """
        Get K-factor based on experience and rating.
        
        Higher K for newer players (more volatile).
        Lower K for established players (more stable).
        """
        if games_played < 30:
            return 40  # New player, ratings change quickly
        elif rating >= 2400:
            return 16  # Master level, slow changes
        else:
            return cls.BASE_K


# Singleton instances
difficulty_engine = DifficultyEngine()
