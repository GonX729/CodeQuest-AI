"""
CodeQuest AI - Code Breaker Game Mode
======================================
Cryptography and puzzle solving challenges.
"""

from typing import Dict, Any, List, Optional
from uuid import uuid4
from datetime import datetime

from game_engine.base import (
    GameMode, GameSession, GameResult, GameStatus, GameEventType
)


class CodeBreakerGame(GameMode):
    """
    Code Breaker - Cryptography & Puzzle Solving
    
    Players decode encrypted messages and solve cryptographic puzzles
    using programming. Teaches algorithms, pattern recognition, and
    logical deduction.
    
    Game Mechanics:
    - Various cipher types (Caesar, Vigenère, etc.)
    - Pattern-based decryption
    - Algorithm implementation
    - Time-based scoring
    - Hint system for stuck players
    """
    
    name = "Code Breaker"
    description = "Decrypt messages and solve cryptographic puzzles"
    icon = "🔐"
    
    # Cipher types
    CIPHER_TYPES = {
        "caesar": "Caesar Cipher",
        "vigenere": "Vigenère Cipher",
        "substitution": "Substitution Cipher",
        "binary": "Binary Encoding",
        "base64": "Base64 Encoding",
        "custom": "Custom Algorithm",
    }
    
    async def initialize_session(
        self,
        user_id: str,
        challenge_id: str,
        **options
    ) -> GameSession:
        """Initialize a Code Breaker game session."""
        cipher_type = options.get("cipher_type", "caesar")
        
        session = GameSession(
            id=str(uuid4()),
            user_id=user_id,
            game_mode="code_breaker",
            challenge_id=challenge_id,
            status=GameStatus.IN_PROGRESS,
            started_at=datetime.utcnow(),
            time_limit=options.get("time_limit", 600),
            game_data={
                "cipher_type": cipher_type,
                "encrypted_message": options.get("encrypted_message", ""),
                "original_message": options.get("original_message", ""),
                "key": options.get("key", None),
                "hints_available": options.get("hints", 3),
                "attempts": 0,
                "max_attempts": options.get("max_attempts", 10),
                "partial_decode": "",
                "discovered_patterns": [],
            }
        )
        
        return session
    
    async def process_action(
        self,
        session: GameSession,
        action: str,
        data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Process player action in Code Breaker."""
        if action == "decode_attempt":
            return await self._handle_decode_attempt(session, data)
        elif action == "analyze_pattern":
            return await self._analyze_pattern(session, data)
        elif action == "get_hint":
            return await self._get_hint(session)
        elif action == "submit_key":
            return await self._submit_key(session, data)
        else:
            return {"error": f"Unknown action: {action}"}
    
    async def _handle_decode_attempt(
        self,
        session: GameSession,
        data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Handle a decoding attempt."""
        session.game_data["attempts"] += 1
        decoded = data.get("decoded_message", "")
        original = session.game_data["original_message"]
        
        # Check similarity
        similarity = self._calculate_similarity(decoded, original)
        
        if similarity >= 0.95:
            session.status = GameStatus.COMPLETED
            return {
                "success": True,
                "message": "Message decoded successfully!",
                "similarity": similarity,
            }
        
        return {
            "success": False,
            "similarity": similarity,
            "attempts_remaining": session.game_data["max_attempts"] - session.game_data["attempts"],
        }
    
    async def _analyze_pattern(
        self,
        session: GameSession,
        data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Analyze patterns in the encrypted message."""
        text = data.get("text", session.game_data["encrypted_message"])
        
        # Frequency analysis
        freq = {}
        for char in text.upper():
            if char.isalpha():
                freq[char] = freq.get(char, 0) + 1
        
        return {
            "frequency_analysis": freq,
            "total_chars": len([c for c in text if c.isalpha()]),
            "unique_chars": len(freq),
        }
    
    async def _get_hint(self, session: GameSession) -> Dict[str, Any]:
        """Get a hint for the current puzzle."""
        if session.game_data["hints_available"] <= 0:
            return {"error": "No hints remaining"}
        
        session.game_data["hints_available"] -= 1
        session.hints_used += 1
        
        cipher_type = session.game_data["cipher_type"]
        hints = {
            "caesar": "Try shifting each letter by a fixed number...",
            "vigenere": "The key repeats throughout the message...",
            "substitution": "Each letter maps to exactly one other letter...",
            "binary": "Each character is represented by 8 bits...",
            "base64": "Look for padding characters at the end (=)...",
        }
        
        return {
            "hint": hints.get(cipher_type, "Analyze the pattern carefully..."),
            "hints_remaining": session.game_data["hints_available"],
        }
    
    async def _submit_key(
        self,
        session: GameSession,
        data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Submit a decryption key."""
        submitted_key = data.get("key", "")
        actual_key = session.game_data.get("key", "")
        
        if submitted_key == actual_key:
            session.status = GameStatus.COMPLETED
            return {"success": True, "message": "Correct key!"}
        
        return {"success": False, "message": "Incorrect key, try again."}
    
    def _calculate_similarity(self, s1: str, s2: str) -> float:
        """Calculate similarity between two strings."""
        if not s1 or not s2:
            return 0.0
        
        s1, s2 = s1.lower(), s2.lower()
        matches = sum(c1 == c2 for c1, c2 in zip(s1, s2))
        return matches / max(len(s1), len(s2))
    
    async def submit_solution(
        self,
        session: GameSession,
        solution: str
    ) -> GameResult:
        """Submit a decryption solution."""
        session.attempts += 1
        original = session.game_data["original_message"]
        similarity = self._calculate_similarity(solution, original)
        
        if similarity >= 0.95:
            session.status = GameStatus.COMPLETED
        else:
            if session.game_data["attempts"] >= session.game_data["max_attempts"]:
                session.status = GameStatus.FAILED
        
        return await self._build_result(session)
    
    async def get_hint(
        self,
        session: GameSession,
        hint_index: int
    ) -> Optional[str]:
        """Get a hint for the cipher puzzle."""
        cipher_type = session.game_data["cipher_type"]
        hints = {
            "caesar": [
                "Try shifting each letter by a fixed number...",
                "The shift amount is consistent throughout.",
                "Common shifts are 3, 13 (ROT13), or 7.",
            ],
            "vigenere": [
                "The key repeats throughout the message...",
                "Find the key length first using frequency analysis.",
                "Each position uses a different Caesar shift.",
            ],
            "substitution": [
                "Each letter maps to exactly one other letter...",
                "Look for common words like 'the', 'and', 'is'.",
                "E, T, A, O are the most common letters.",
            ],
            "binary": [
                "Each character is represented by 8 bits...",
                "Convert binary to decimal, then to ASCII.",
                "Look for patterns in groups of 8.",
            ],
            "base64": [
                "Look for padding characters at the end (=)...",
                "Base64 uses A-Z, a-z, 0-9, +, and /.",
                "Every 4 base64 characters = 3 bytes.",
            ],
        }
        
        cipher_hints = hints.get(cipher_type, ["Analyze the pattern carefully..."])
        
        if hint_index < len(cipher_hints):
            session.hints_used += 1
            return cipher_hints[hint_index]
        return None
    
    async def _build_result(self, session: GameSession) -> GameResult:
        """Build the game result."""
        time_taken = session.time_elapsed
        attempts = session.game_data["attempts"]
        hints_used = session.hints_used
        
        # Base score
        if session.status == GameStatus.COMPLETED:
            base_score = 100
        else:
            base_score = 0
        
        # Time bonus (faster = better)
        time_bonus = max(0, (session.time_limit - time_taken) / session.time_limit * 20)
        
        # Penalty for attempts and hints
        attempt_penalty = min(attempts * 2, 20)
        hint_penalty = hints_used * 5
        
        final_score = max(0, base_score + time_bonus - attempt_penalty - hint_penalty)
        max_score = 120
        
        # XP calculation
        base_xp = 100 if session.status == GameStatus.COMPLETED else 20
        bonus_xp = int(time_bonus)
        
        return GameResult(
            session_id=session.id,
            user_id=session.user_id,
            game_mode="code_breaker",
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
                "time_bonus": time_bonus,
                "attempt_penalty": attempt_penalty,
                "hint_penalty": hint_penalty,
                "cipher_type": session.game_data["cipher_type"],
            }
        )
