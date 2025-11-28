# src/utils/config.py
from pydantic import BaseSettings, Field
from typing import Optional


class Settings(BaseSettings):
    """Application settings with validation"""
    # API Keys
    openai_api_key: str = Field(..., env="OPENAI_API_KEY")
    anthropic_api_key: Optional[str] = Field(None, env="ANTHROPIC_API_KEY")
    # Model Config
    model_name: str = Field("gpt-4", env="MODEL_NAME")
    temperature: float = Field(0.7, ge=0, le=2, env="TEMPERATURE")
    max_iterations: int = Field(5, ge=1, le=20, env="MAX_ITERATIONS")
    # Infrastructure
    redis_url: str = Field("redis://localhost:6379", env="REDIS_URL")
    database_url: str = Field(..., env="DATABASE_URL")
    # Monitoring
    log_level: str = Field("INFO", env="LOG_LEVEL")
    enable_metrics: bool = Field(True, env="ENABLE_METRICS")
    # Rate Limiting
    rate_limit_per_minute: int = Field(60, env="RATE_LIMIT_PER_MINUTE")
    # Costs
    max_cost_per_request: float = Field(0.50, env="MAX_COST_PER_REQUEST")


class Config:
    env_file = ".env"
    case_sensitive = False
    # Usage
    settings = Settings()