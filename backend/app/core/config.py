"""
CodeQuest AI - Application Configuration
=========================================
Central configuration management using Pydantic Settings.
All configuration is loaded from environment variables.
"""

from functools import lru_cache
from typing import List, Optional
from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""
    
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore"
    )
    
    # ========================
    # Application Settings
    # ========================
    app_name: str = "CodeQuest AI"
    app_env: str = "development"
    debug: bool = False
    secret_key: str = Field(default="dev-secret-key-change-in-production-32chars")
    
    # ========================
    # Server Settings
    # ========================
    host: str = "0.0.0.0"
    port: int = 8000
    workers: int = 4
    
    # ========================
    # MongoDB Settings
    # ========================
    mongodb_url: str = Field(
        default="mongodb://localhost:27017/codequest",
        description="MongoDB connection URL"
    )
    mongodb_database: str = Field(
        default="codequest",
        description="MongoDB database name"
    )
    mongodb_pool_size: int = Field(
        default=100,
        description="Maximum connection pool size"
    )
    mongodb_min_pool_size: int = Field(
        default=10,
        description="Minimum connection pool size"
    )
    mongodb_max_idle_time_ms: int = Field(
        default=30000,
        description="Maximum idle time for connections in milliseconds"
    )
    
    # ========================
    # Redis Settings (OPTIONAL)
    # ========================
    redis_url: Optional[str] = Field(
        default=None,
        description="Redis connection URL (optional - leave empty to disable caching)"
    )
    redis_cache_ttl: int = 3600
    
    # ========================
    # JWT Authentication
    # ========================
    jwt_secret_key: str = Field(default="jwt-secret-key-change-in-production-32")
    jwt_algorithm: str = "HS256"
    jwt_access_token_expire_minutes: int = 30
    jwt_refresh_token_expire_days: int = 7
    
    # ========================
    # OpenAI / AI Engine
    # ========================
    openai_api_key: str = ""
    openai_model: str = "gpt-4-turbo-preview"
    openai_max_tokens: int = 2000
    openai_temperature: float = 0.7
    
    # ========================
    # Celery Settings (OPTIONAL - requires Redis)
    # ========================
    celery_broker_url: Optional[str] = Field(
        default=None,
        description="Celery broker URL (requires Redis)"
    )
    celery_result_backend: Optional[str] = Field(
        default=None,
        description="Celery result backend URL (requires Redis)"
    )
    
    # ========================
    # CORS Settings
    # ========================
    cors_origins: List[str] = [
        "http://localhost:3000",
        "http://localhost:5173",
        "http://127.0.0.1:3000",
        "http://127.0.0.1:5173",
        "https://*.vercel.app",
    ]
    
    @field_validator("cors_origins", mode="before")
    @classmethod
    def parse_cors_origins(cls, v):
        if isinstance(v, str):
            import json
            try:
                return json.loads(v)
            except json.JSONDecodeError:
                return [origin.strip() for origin in v.split(",")]
        return v
    
    # ========================
    # Rate Limiting
    # ========================
    rate_limit_per_minute: int = 60
    rate_limit_burst: int = 10
    
    # ========================
    # Code Execution
    # ========================
    code_execution_timeout: int = 10
    code_execution_memory_limit: int = 128  # MB
    
    # ========================
    # Monitoring
    # ========================
    sentry_dsn: str = ""
    prometheus_enabled: bool = True
    
    # ========================
    # Email Settings
    # ========================
    smtp_host: str = "smtp.gmail.com"
    smtp_port: int = 587
    smtp_user: str = ""
    smtp_password: str = ""
    email_from: str = "noreply@codequest.ai"
    
    # ========================
    # Storage Settings
    # ========================
    s3_bucket: str = ""
    s3_region: str = "us-east-1"
    aws_access_key_id: str = ""
    aws_secret_access_key: str = ""
    
    @property
    def is_production(self) -> bool:
        """Check if running in production environment."""
        return self.app_env == "production"
    
    @property
    def is_development(self) -> bool:
        """Check if running in development environment."""
        return self.app_env == "development"


@lru_cache()
def get_settings() -> Settings:
    """
    Get cached settings instance.
    
    Uses lru_cache to ensure settings are only loaded once
    and reused throughout the application lifecycle.
    """
    return Settings()


# Global settings instance
settings = get_settings()
