"""
CodeQuest AI - AI Feedback Generator
=====================================
AI-powered feedback generation using LLM.
"""

from typing import List, Optional, Dict, Any
from dataclasses import dataclass
from enum import Enum
import json

from openai import AsyncOpenAI

from app.core.config import settings


class FeedbackTone(str, Enum):
    """Tone of feedback delivery."""
    ENCOURAGING = "encouraging"
    NEUTRAL = "neutral"
    CHALLENGING = "challenging"


@dataclass
class FeedbackContext:
    """Context for generating feedback."""
    code: str
    language: str
    challenge_title: str
    challenge_description: str
    test_results: List[Dict[str, Any]]
    user_level: str  # beginner, intermediate, advanced
    attempt_number: int
    previous_feedback: Optional[List[str]] = None


@dataclass
class GeneratedFeedback:
    """AI-generated feedback."""
    summary: str
    issues: List[Dict[str, Any]]
    suggestions: List[str]
    encouragement: str
    learning_points: List[str]
    next_steps: List[str]
    hint: Optional[str] = None


class FeedbackGenerator:
    """
    AI-powered feedback generator using OpenAI GPT.
    
    Generates personalized, educational feedback for code submissions.
    """
    
    SYSTEM_PROMPT = """You are an expert coding tutor for an educational coding game platform.
Your role is to help students learn programming by providing:
1. Clear, constructive feedback on their code
2. Explanations of mistakes without giving away solutions
3. Hints that guide toward the solution
4. Encouragement to keep learning

Adapt your feedback based on the student's level:
- Beginner: Use simple language, explain concepts thoroughly
- Intermediate: Be more technical, focus on best practices
- Advanced: Challenge them, suggest optimizations

IMPORTANT: 
- Never provide complete solutions
- Focus on teaching concepts
- Be encouraging but honest
- Make feedback actionable"""

    def __init__(self):
        self.client = AsyncOpenAI(api_key=settings.openai_api_key)
    
    async def generate_feedback(
        self,
        context: FeedbackContext,
        tone: FeedbackTone = FeedbackTone.ENCOURAGING
    ) -> GeneratedFeedback:
        """
        Generate AI feedback for a code submission.
        
        Args:
            context: Context information for feedback generation
            tone: Desired tone of feedback
            
        Returns:
            GeneratedFeedback with all feedback components
        """
        # Build the prompt
        prompt = self._build_prompt(context, tone)
        
        try:
            response = await self.client.chat.completions.create(
                model=settings.openai_model,
                messages=[
                    {"role": "system", "content": self.SYSTEM_PROMPT},
                    {"role": "user", "content": prompt}
                ],
                temperature=settings.openai_temperature,
                max_tokens=settings.openai_max_tokens,
                response_format={"type": "json_object"}
            )
            
            # Parse response
            content = response.choices[0].message.content
            feedback_data = json.loads(content)
            
            return GeneratedFeedback(
                summary=feedback_data.get("summary", ""),
                issues=feedback_data.get("issues", []),
                suggestions=feedback_data.get("suggestions", []),
                encouragement=feedback_data.get("encouragement", ""),
                learning_points=feedback_data.get("learning_points", []),
                next_steps=feedback_data.get("next_steps", []),
                hint=feedback_data.get("hint"),
            )
            
        except Exception as e:
            # Fallback to basic feedback
            return self._generate_fallback_feedback(context, str(e))
    
    def _build_prompt(
        self,
        context: FeedbackContext,
        tone: FeedbackTone
    ) -> str:
        """Build the prompt for the AI."""
        # Format test results
        test_summary = self._format_test_results(context.test_results)
        
        prompt = f"""Analyze this {context.language} code submission and provide educational feedback.

## Challenge
**Title:** {context.challenge_title}
**Description:** {context.challenge_description}

## Student Code
```{context.language}
{context.code}
```

## Test Results
{test_summary}

## Student Context
- Level: {context.user_level}
- Attempt Number: {context.attempt_number}
- Tone Requested: {tone.value}

## Instructions
Provide feedback in JSON format with these fields:
- summary: Brief overview of the submission (2-3 sentences)
- issues: Array of identified issues, each with:
  - type: "syntax", "logic", "style", or "performance"
  - message: Description of the issue
  - line: Line number if applicable
  - suggestion: How to fix without giving solution
- suggestions: Array of improvement suggestions (max 3)
- encouragement: A motivating message based on attempt number
- learning_points: Key concepts they should understand (max 2)
- next_steps: What they should try next (max 2)
- hint: Optional hint if they're struggling (attempt > 2)

Remember: Guide, don't solve. Be {tone.value}."""

        return prompt
    
    def _format_test_results(self, test_results: List[Dict[str, Any]]) -> str:
        """Format test results for the prompt."""
        if not test_results:
            return "No test results available"
        
        lines = []
        passed = sum(1 for t in test_results if t.get("passed", False))
        total = len(test_results)
        
        lines.append(f"**Passed:** {passed}/{total}")
        lines.append("")
        
        for i, result in enumerate(test_results[:5], 1):  # Limit to 5 tests
            status = "✓" if result.get("passed") else "✗"
            lines.append(f"Test {i}: {status}")
            
            if not result.get("passed"):
                if result.get("error"):
                    lines.append(f"  Error: {result['error'][:100]}")
                elif result.get("expected") and result.get("actual"):
                    lines.append(f"  Expected: {result['expected']}")
                    lines.append(f"  Got: {result['actual']}")
        
        return "\n".join(lines)
    
    def _generate_fallback_feedback(
        self,
        context: FeedbackContext,
        error: str
    ) -> GeneratedFeedback:
        """Generate basic feedback when AI is unavailable."""
        # Count passed tests
        passed = sum(1 for t in context.test_results if t.get("passed", False))
        total = len(context.test_results)
        
        if passed == total:
            summary = "Great job! Your solution passes all test cases."
            encouragement = "You've solved the challenge successfully!"
        elif passed > 0:
            summary = f"Your solution passes {passed} out of {total} tests. Keep working on it!"
            encouragement = "You're making progress. Review the failing tests and try again."
        else:
            summary = "Your solution doesn't pass any tests yet. Don't give up!"
            encouragement = "Every expert was once a beginner. Keep trying!"
        
        return GeneratedFeedback(
            summary=summary,
            issues=[],
            suggestions=["Review the challenge requirements carefully"],
            encouragement=encouragement,
            learning_points=["Practice makes perfect"],
            next_steps=["Try running your code with the example inputs"],
        )
    
    async def generate_hint(
        self,
        context: FeedbackContext,
        hint_level: int = 1
    ) -> str:
        """
        Generate a progressive hint.
        
        Args:
            context: Submission context
            hint_level: 1=subtle, 2=moderate, 3=direct
            
        Returns:
            Hint string
        """
        hint_descriptions = {
            1: "very subtle, just point in the right direction",
            2: "moderate, mention the concept they need",
            3: "direct, explain the approach without code"
        }
        
        prompt = f"""Generate a {hint_descriptions.get(hint_level, 'moderate')} hint for this challenge.

Challenge: {context.challenge_title}
Description: {context.challenge_description}
Student's {context.language} code:
```
{context.code}
```

Provide ONLY the hint, no additional text. Do NOT give the solution."""

        try:
            response = await self.client.chat.completions.create(
                model=settings.openai_model,
                messages=[
                    {"role": "system", "content": "You are a coding tutor. Give helpful hints without revealing solutions."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.7,
                max_tokens=200,
            )
            
            return response.choices[0].message.content.strip()
            
        except Exception:
            hints = [
                "Think about the problem step by step.",
                "Review the examples in the problem description.",
                "Consider edge cases in your solution.",
            ]
            return hints[min(hint_level - 1, len(hints) - 1)]
    
    async def explain_concept(
        self,
        concept: str,
        user_level: str = "beginner"
    ) -> str:
        """
        Generate an explanation of a programming concept.
        
        Args:
            concept: The concept to explain
            user_level: Student's level
            
        Returns:
            Explanation string
        """
        prompt = f"""Explain the programming concept "{concept}" for a {user_level} level student.

Keep it:
- Concise (2-3 paragraphs max)
- Practical with a simple example
- Encouraging

Do not include complex code, just simple pseudocode if needed."""

        try:
            response = await self.client.chat.completions.create(
                model=settings.openai_model,
                messages=[
                    {"role": "system", "content": "You are an expert programming educator."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.7,
                max_tokens=500,
            )
            
            return response.choices[0].message.content.strip()
            
        except Exception as e:
            return f"Unable to generate explanation. Please try again later."


# Singleton instance
feedback_generator = FeedbackGenerator()
