"""
CodeQuest AI - Redis Client
============================
Async Redis client for caching and real-time features.
"""

from typing import Any, Optional
import json
import redis.asyncio as redis
from redis.asyncio import ConnectionPool

from app.core.config import settings


class RedisClient:
    """
    Async Redis client wrapper with common operations.
    
    Provides caching, pub/sub, and rate limiting functionality.
    """
    
    _pool: Optional[ConnectionPool] = None
    _client: Optional[redis.Redis] = None
    
    @classmethod
    async def connect(cls) -> "RedisClient":
        """
        Initialize Redis connection pool.
        
        Returns:
            RedisClient instance
            
        Note:
            If redis_url is not configured, Redis operations will be disabled.
        """
        if not settings.redis_url:
            # Redis is optional - app will work without caching
            return cls()
            
        if cls._pool is None:
            try:
                cls._pool = ConnectionPool.from_url(
                    settings.redis_url,
                    max_connections=20,
                    decode_responses=True
                )
                cls._client = redis.Redis(connection_pool=cls._pool)
                # Test connection
                await cls._client.ping()
            except Exception:
                # If connection fails, disable Redis
                cls._pool = None
                cls._client = None
        return cls()
    
    @classmethod
    async def disconnect(cls) -> None:
        """Close Redis connections."""
        if cls._client:
            await cls._client.close()
        if cls._pool:
            await cls._pool.disconnect()
        cls._pool = None
        cls._client = None
    
    @property
    def client(self) -> redis.Redis:
        """Get the Redis client instance."""
        if self._client is None:
            raise RuntimeError("Redis not connected or not configured.")
        return self._client
    
    @property
    def is_connected(self) -> bool:
        """Check if Redis is connected and available."""
        return self._client is not None
    
    # ========================
    # Basic Operations
    # ========================
    
    async def get(self, key: str) -> Optional[str]:
        """Get a value by key."""
        if not self.is_connected:
            return None
        return await self.client.get(key)
    
    async def set(
        self,
        key: str,
        value: str,
        ttl: Optional[int] = None
    ) -> bool:
        """Set a value with optional TTL."""
        if not self.is_connected:
            return False
        if ttl:
            return await self.client.setex(key, ttl, value)
        return await self.client.set(key, value)
    
    async def delete(self, key: str) -> int:
        """Delete a key."""
        if not self.is_connected:
            return 0
        return await self.client.delete(key)
    
    async def exists(self, key: str) -> bool:
        """Check if a key exists."""
        if not self.is_connected:
            return False
        return await self.client.exists(key) > 0
    
    # ========================
    # JSON Operations
    # ========================
    
    async def get_json(self, key: str) -> Optional[Any]:
        """Get and parse JSON value."""
        value = await self.get(key)
        if value:
            return json.loads(value)
        return None
    
    async def set_json(
        self,
        key: str,
        value: Any,
        ttl: Optional[int] = None
    ) -> bool:
        """Set a JSON value."""
        return await self.set(key, json.dumps(value), ttl)
    
    # ========================
    # Cache Operations
    # ========================
    
    async def cache_get_or_set(
        self,
        key: str,
        factory,
        ttl: int = None
    ) -> Any:
        """
        Get cached value or compute and cache it.
        
        Args:
            key: Cache key
            factory: Async function to compute value if not cached
            ttl: Time-to-live in seconds
            
        Returns:
            Cached or computed value
        """
        ttl = ttl or settings.redis_cache_ttl
        cached = await self.get_json(key)
        
        if cached is not None:
            return cached
        
        value = await factory()
        await self.set_json(key, value, ttl)
        return value
    
    async def invalidate_pattern(self, pattern: str) -> int:
        """
        Invalidate all keys matching a pattern.
        
        Args:
            pattern: Redis key pattern (e.g., "user:*")
            
        Returns:
            Number of keys deleted
        """
        count = 0
        async for key in self.client.scan_iter(match=pattern):
            await self.client.delete(key)
            count += 1
        return count
    
    # ========================
    # Rate Limiting
    # ========================
    
    async def check_rate_limit(
        self,
        key: str,
        limit: int,
        window: int = 60
    ) -> tuple[bool, int]:
        """
        Check if rate limit is exceeded using sliding window.
        
        Args:
            key: Rate limit key (e.g., "ratelimit:user:123")
            limit: Maximum requests allowed
            window: Time window in seconds
            
        Returns:
            Tuple of (is_allowed, remaining_requests)
        """
        current = await self.client.incr(key)
        
        if current == 1:
            await self.client.expire(key, window)
        
        remaining = max(0, limit - current)
        return current <= limit, remaining
    
    # ========================
    # Leaderboard Operations
    # ========================
    
    async def leaderboard_add(
        self,
        leaderboard: str,
        user_id: str,
        score: float
    ) -> None:
        """Add or update user score in leaderboard."""
        await self.client.zadd(leaderboard, {user_id: score})
    
    async def leaderboard_get_rank(
        self,
        leaderboard: str,
        user_id: str
    ) -> Optional[int]:
        """Get user's rank in leaderboard (0-indexed)."""
        rank = await self.client.zrevrank(leaderboard, user_id)
        return rank + 1 if rank is not None else None
    
    async def leaderboard_get_top(
        self,
        leaderboard: str,
        count: int = 10
    ) -> list[tuple[str, float]]:
        """Get top users from leaderboard."""
        return await self.client.zrevrange(
            leaderboard, 0, count - 1, withscores=True
        )
    
    # ========================
    # Pub/Sub Operations
    # ========================
    
    async def publish(self, channel: str, message: Any) -> int:
        """Publish a message to a channel."""
        if not isinstance(message, str):
            message = json.dumps(message)
        return await self.client.publish(channel, message)
    
    def subscribe(self, *channels: str):
        """Subscribe to channels."""
        return self.client.pubsub()


# Global Redis client instance
redis_client = RedisClient()


async def get_redis() -> RedisClient:
    """Dependency to get Redis client."""
    return redis_client
