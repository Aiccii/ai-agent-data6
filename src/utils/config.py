"""Configuration Management with Pydantic Settings"""

from pydantic_settings import BaseSettings
from pydantic import Field
from typing import Optional
from functools import lru_cache


class Settings(BaseSettings):
    """Application settings with validation"""

    # API Keys
    gemini_api_key: str = Field(default="", alias="GEMINI_API_KEY")
    openai_api_key: Optional[str] = Field(default=None, alias="OPENAI_API_KEY")
    anthropic_api_key: Optional[str] = Field(default=None, alias="ANTHROPIC_API_KEY")

    # Model Config
    model_name: str = Field(default="gemini-2.5-flash", alias="MODEL_NAME")
    temperature: float = Field(default=0.7, ge=0, le=2, alias="TEMPERATURE")
    max_iterations: int = Field(default=5, ge=1, le=20, alias="MAX_ITERATIONS")

    # Infrastructure
    redis_url: str = Field(default="redis://localhost:6379", alias="REDIS_URL")
    database_url: str = Field(default="sqlite:///./agent.db", alias="DATABASE_URL")

    # Database Seeding (like Spring Boot's spring.sql.init.mode)
    # Options: "always", "never", "if-empty" (default)
    seed_database: str = Field(default="if-empty", alias="SEED_DATABASE")

    # Monitoring
    log_level: str = Field(default="INFO", alias="LOG_LEVEL")
    enable_metrics: bool = Field(default=True, alias="ENABLE_METRICS")

    # Rate Limiting
    rate_limit_per_minute: int = Field(default=60, alias="RATE_LIMIT_PER_MINUTE")

    # Costs
    max_cost_per_request: float = Field(default=0.50, alias="MAX_COST_PER_REQUEST")

    # App Config
    app_name: str = Field(default="Meal Planning Agent", alias="APP_NAME")
    app_version: str = Field(default="1.0.0", alias="APP_VERSION")
    debug: bool = Field(default=False, alias="DEBUG")

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False
        extra = "ignore"


@lru_cache()
def get_settings() -> Settings:
    """Get cached settings instance"""
    return Settings()


# Default settings instance
settings = get_settings()
