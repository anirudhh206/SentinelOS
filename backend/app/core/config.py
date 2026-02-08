"""
Application configuration management.
Uses Pydantic Settings for type-safe configuration from environment variables.
"""
from typing import List, Optional
from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """
    Application settings loaded from environment variables.
    
    All settings are type-validated and can have defaults.
    Environment variables take precedence over defaults.
    """
    
    # API Configuration
    API_V1_PREFIX: str = "/api/v1"
    PROJECT_NAME: str = "ClimateOS"
    VERSION: str = "1.0.0"
    DEBUG: bool = False
    ENVIRONMENT: str = "production"
    
    # Server Configuration
    HOST: str = "0.0.0.0"
    PORT: int = 8000
    
    # Database
    DATABASE_URL: str = Field(
        default="sqlite+aiosqlite:///./climateox.db",
        description="Database connection URL"
    )
    
    # Security
    SECRET_KEY: str = Field(
        default="dev-secret-key-change-in-production-min-32-characters-long",
        min_length=32,
        description="Secret key for JWT token generation"
    )
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    # AI Services
    ANTHROPIC_API_KEY: Optional[str] = Field(
        default=None,
        description="Anthropic API key for Claude"
    )
    
    # External APIs
    OPENWEATHER_API_KEY: Optional[str] = None
    GOOGLE_FLOOD_HUB_API_KEY: Optional[str] = None
    
# SMS/Alerts
    FAST2SMS_API_KEY: Optional[str] = Field(
        default=None,
        description="Fast2SMS API key for sending SMS alerts"
    )
    FAST2SMS_SENDER_ID: str = Field(
        default="SentinelOS",
        description="Sender ID for Fast2SMS"
    )
    
    # CORS
    CORS_ORIGINS: List[str] = Field(
        default=["http://localhost:3000", "http://localhost:5173"]
    )
    
    # Logging
    LOG_LEVEL: str = "INFO"
    
    # Rate Limiting
    RATE_LIMIT_PER_MINUTE: int = 60
    
    # Prediction Settings
    RISK_THRESHOLD_ALERT: int = 70
    PREDICTION_CONFIDENCE_MINIMUM: float = 0.5
    
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore"
    )
    
    @field_validator("CORS_ORIGINS", mode="before")
    @classmethod
    def parse_cors_origins(cls, v):
        """Parse CORS origins from string or list."""
        if isinstance(v, str):
            return [origin.strip() for origin in v.split(",")]
        return v
    
    @property
    def is_development(self) -> bool:
        """Check if running in development mode."""
        return self.ENVIRONMENT.lower() in ("development", "dev", "local")
    
    @property
    def is_production(self) -> bool:
        """Check if running in production mode."""
        return self.ENVIRONMENT.lower() in ("production", "prod")


settings = Settings()


__all__ = ["settings", "Settings"]