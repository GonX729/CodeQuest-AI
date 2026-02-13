"""
CodeQuest AI - Core Module
===========================
Exports core functionality for the application.
"""

from app.core.config import settings, get_settings
from app.core.mongodb import MongoDB, get_db, init_db, close_db
from app.core.security import (
    verify_password,
    get_password_hash,
    create_access_token,
    create_refresh_token,
    decode_token,
    create_token_pair,
    TokenPayload,
    TokenResponse,
)
from app.core.redis import redis_client, get_redis, RedisClient


__all__ = [
    # Config
    "settings",
    "get_settings",
    # Database (MongoDB)
    "MongoDB",
    "get_db",
    "init_db",
    "close_db",
    # Security
    "verify_password",
    "get_password_hash",
    "create_access_token",
    "create_refresh_token",
    "decode_token",
    "create_token_pair",
    "TokenPayload",
    "TokenResponse",
    # Redis
    "redis_client",
    "get_redis",
    "RedisClient",
]
