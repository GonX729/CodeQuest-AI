"""
Seed script for CodeQuest AI (MongoDB)
Run with: python -m scripts.seed_data
"""

import asyncio
from datetime import datetime

from app.core.config import settings
from app.core.mongodb import mongodb
from app.models import (
    Challenge, Badge, User, UserProfile,
    GameMode, Difficulty, ChallengeCategory,
    TestCase, Example,
)
from app.core.security import get_password_hash


# Sample challenges data
CHALLENGES = [
    # Code Maze - Easy
    {
        "title": "First Steps",
        "slug": "first-steps",
        "description": "Navigate through a simple maze using basic movement commands. Learn the fundamentals of algorithmic thinking.",
        "difficulty": Difficulty.EASY,
        "category": ChallengeCategory.LOOPS,
        "game_mode": GameMode.CODE_MAZE,
        "starter_code": {"python": "# Move the robot to the goal\n# Available commands: move_forward(), turn_left(), turn_right()\n\ndef solve():\n    pass"},
        "points": 50,
        "time_limit": 300,
        "tags": ["beginner", "loops", "navigation"],
        "test_cases": [
            TestCase(input="", expected_output="Goal reached!", is_hidden=False),
        ],
        "hints": ["Try using a loop to repeat movements", "The robot starts facing right"],
    },
    # Bug Hunter - Easy
    {
        "title": "Syntax Slip",
        "slug": "syntax-slip",
        "description": "Find and fix the syntax error in this simple Python function.",
        "difficulty": Difficulty.EASY,
        "category": ChallengeCategory.DEBUGGING,
        "game_mode": GameMode.BUG_HUNTER,
        "buggy_code": "def greet(name)\n    return 'Hello, ' + name + '!'\n\nprint(greet('World'))",
        "solution": "def greet(name):\n    return 'Hello, ' + name + '!'\n\nprint(greet('World'))",
        "bug_description": "Missing colon after function definition",
        "points": 40,
        "time_limit": 180,
        "tags": ["beginner", "syntax", "functions"],
        "test_cases": [
            TestCase(input="World", expected_output="Hello, World!", is_hidden=False),
        ],
        "hints": ["Check the function definition syntax", "Python requires a colon after def"],
    },
    # Algo Rush - Medium
    {
        "title": "Two Sum",
        "slug": "two-sum",
        "description": "Given an array of integers and a target, return indices of two numbers that add up to target.",
        "difficulty": Difficulty.MEDIUM,
        "category": ChallengeCategory.ARRAYS,
        "game_mode": GameMode.ALGO_RUSH,
        "starter_code": {"python": "def two_sum(nums, target):\n    # Your solution here\n    pass"},
        "solution": "def two_sum(nums, target):\n    seen = {}\n    for i, num in enumerate(nums):\n        complement = target - num\n        if complement in seen:\n            return [seen[complement], i]\n        seen[num] = i\n    return []",
        "test_cases": [
            TestCase(input='{"nums": [2, 7, 11, 15], "target": 9}', expected_output="[0, 1]", is_hidden=False),
            TestCase(input='{"nums": [3, 2, 4], "target": 6}', expected_output="[1, 2]", is_hidden=False),
            TestCase(input='{"nums": [3, 3], "target": 6}', expected_output="[0, 1]", is_hidden=True),
        ],
        "points": 100,
        "time_limit": 600,
        "tags": ["arrays", "hash-table", "classic"],
        "hints": ["Try using a hash map to store seen values", "Think about what complement means"],
        "examples": [
            Example(
                input="nums = [2, 7, 11, 15], target = 9",
                output="[0, 1]",
                explanation="Because nums[0] + nums[1] == 9, we return [0, 1]"
            ),
        ],
        "constraints": "2 <= nums.length <= 10^4\n-10^9 <= nums[i] <= 10^9\n-10^9 <= target <= 10^9",
    },
    # Syntax Clash - Medium
    {
        "title": "String Reversal Duel",
        "slug": "string-reversal-duel",
        "description": "Reverse a string in the most efficient way. First to submit correct solution wins!",
        "difficulty": Difficulty.MEDIUM,
        "category": ChallengeCategory.STRINGS,
        "game_mode": GameMode.SYNTAX_CLASH,
        "starter_code": {"python": "def reverse_string(s):\n    # Your solution here\n    pass"},
        "solution": "def reverse_string(s):\n    return s[::-1]",
        "points": 150,
        "time_limit": 120,
        "tags": ["strings", "pvp", "speed"],
        "test_cases": [
            TestCase(input="hello", expected_output="olleh", is_hidden=False),
            TestCase(input="Python", expected_output="nohtyP", is_hidden=False),
        ],
    },
    # Build & Run - Hard
    {
        "title": "Todo API",
        "slug": "todo-api",
        "description": "Build a complete REST API for a todo list application with CRUD operations.",
        "difficulty": Difficulty.HARD,
        "category": ChallengeCategory.BACKEND,
        "game_mode": GameMode.BUILD_RUN,
        "starter_code": {"python": "# Build a Todo API\n# Requirements:\n# - GET /todos - List all todos\n# - POST /todos - Create a todo\n# - PUT /todos/<id> - Update a todo\n# - DELETE /todos/<id> - Delete a todo\n\nfrom flask import Flask, jsonify\n\napp = Flask(__name__)\n\n# Your code here"},
        "points": 300,
        "time_limit": 1800,
        "tags": ["api", "rest", "flask", "crud"],
        "test_cases": [
            TestCase(input="GET /todos", expected_output="200 OK", is_hidden=False),
            TestCase(input="POST /todos", expected_output="201 Created", is_hidden=True),
        ],
        "hints": ["Start with the data structure for todos", "Use a list or dictionary to store todos"],
    },
    # AI Duel - Medium
    {
        "title": "FizzBuzz Challenge",
        "slug": "fizzbuzz-challenge",
        "description": "Classic FizzBuzz problem. Can you beat the AI?",
        "difficulty": Difficulty.MEDIUM,
        "category": ChallengeCategory.LOGIC,
        "game_mode": GameMode.AI_DUEL,
        "starter_code": {"python": "def fizzbuzz(n):\n    # Return a list of strings from 1 to n\n    # - 'Fizz' for multiples of 3\n    # - 'Buzz' for multiples of 5\n    # - 'FizzBuzz' for multiples of both\n    # - The number as string otherwise\n    pass"},
        "solution": "def fizzbuzz(n):\n    result = []\n    for i in range(1, n + 1):\n        if i % 15 == 0:\n            result.append('FizzBuzz')\n        elif i % 3 == 0:\n            result.append('Fizz')\n        elif i % 5 == 0:\n            result.append('Buzz')\n        else:\n            result.append(str(i))\n    return result",
        "points": 120,
        "time_limit": 300,
        "tags": ["logic", "loops", "classic", "ai"],
        "test_cases": [
            TestCase(input="15", expected_output='["1","2","Fizz","4","Buzz","Fizz","7","8","Fizz","Buzz","11","Fizz","13","14","FizzBuzz"]', is_hidden=False),
        ],
    },
]

# Sample badges
BADGES = [
    {
        "name": "First Steps",
        "slug": "first-steps",
        "description": "Complete your first challenge",
        "icon": "🎯",
        "category": "milestone",
        "criteria": {"type": "challenges_completed", "count": 1},
        "xp_reward": 50,
    },
    {
        "name": "Bug Squasher",
        "slug": "bug-squasher",
        "description": "Find 10 bugs in Bug Hunter mode",
        "icon": "🐛",
        "category": "game_mode",
        "criteria": {"type": "game_mode_wins", "mode": "bug_hunter", "count": 10},
        "xp_reward": 100,
    },
    {
        "name": "Speed Demon",
        "slug": "speed-demon",
        "description": "Complete a challenge in under 1 minute",
        "icon": "⚡",
        "category": "speed",
        "criteria": {"type": "time_under", "seconds": 60},
        "xp_reward": 75,
    },
    {
        "name": "Perfect Score",
        "slug": "perfect-score",
        "description": "Get a perfect score on 5 challenges",
        "icon": "💯",
        "category": "accuracy",
        "criteria": {"type": "perfect_scores", "count": 5},
        "xp_reward": 150,
    },
    {
        "name": "Streak Master",
        "slug": "streak-master",
        "description": "Maintain a 7-day streak",
        "icon": "🔥",
        "category": "consistency",
        "criteria": {"type": "streak_days", "days": 7},
        "xp_reward": 200,
    },
]


async def seed_challenges():
    """Seed challenges into MongoDB."""
    print("Seeding challenges...")
    
    for challenge_data in CHALLENGES:
        # Check if challenge already exists
        existing = await Challenge.find_one(Challenge.slug == challenge_data["slug"])
        if existing:
            print(f"  Challenge '{challenge_data['title']}' already exists, skipping...")
            continue
        
        challenge = Challenge(**challenge_data)
        await challenge.insert()
        print(f"  Created challenge: {challenge_data['title']}")
    
    print(f"Seeded {len(CHALLENGES)} challenges")


async def seed_badges():
    """Seed badges into MongoDB."""
    print("Seeding badges...")
    
    for badge_data in BADGES:
        # Check if badge already exists
        existing = await Badge.find_one(Badge.slug == badge_data["slug"])
        if existing:
            print(f"  Badge '{badge_data['name']}' already exists, skipping...")
            continue
        
        badge = Badge(**badge_data)
        await badge.insert()
        print(f"  Created badge: {badge_data['name']}")
    
    print(f"Seeded {len(BADGES)} badges")


async def seed_test_user():
    """Create a test user."""
    print("Creating test user...")
    
    # Check if test user already exists
    existing = await User.find_one(User.email == "test@codequest.ai")
    if existing:
        print("  Test user already exists, skipping...")
        return
    
    test_user = User(
        email="test@codequest.ai",
        username="testuser",
        password_hash=get_password_hash("TestPassword123!"),
        is_active=True,
        is_verified=True,
        profile=UserProfile(
            display_name="Test User",
            bio="A test user for development",
            level=1,
            xp=0,
            rating=1000,
        ),
    )
    
    await test_user.insert()
    print("  Created test user: test@codequest.ai / TestPassword123!")


async def main():
    """Main seed function."""
    print("=" * 50)
    print("CodeQuest AI - Database Seeding (MongoDB)")
    print("=" * 50)
    
    # Connect to MongoDB
    await mongodb.connect()
    print("Connected to MongoDB")
    
    try:
        await seed_badges()
        await seed_challenges()
        await seed_test_user()
        
        print("=" * 50)
        print("Seeding complete!")
        print("=" * 50)
    finally:
        await mongodb.disconnect()


if __name__ == "__main__":
    asyncio.run(main())
