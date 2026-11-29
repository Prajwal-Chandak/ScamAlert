"""Application configuration using Pydantic Settings."""

import json
from typing import List, Union
from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Central configuration class loading from environment variables or .env file."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore",
    )

    # General App Info
    PROJECT_NAME: str = "ScamAlert API"
    VERSION: str = "1.0.0"
    API_V1_STR: str = "/api/v1"
    ENVIRONMENT: str = "development"
    DEBUG: bool = True

    # Database Configuration (PostgreSQL 16 with pgvector)
    POSTGRES_USER: str = "postgres"
    POSTGRES_PASSWORD: str = "postgres"
    POSTGRES_HOST: str = "localhost"
    POSTGRES_PORT: int = 5432
    POSTGRES_DB: str = "scamalert_db"

    # Default to PostgreSQL, but supports fallback for SQLite in local dev/testing
    DATABASE_URL: str = (
        "postgresql+asyncpg://postgres:postgres@localhost:5432/scamalert_db"
    )
    DATABASE_URL_SYNC: str = (
        "postgresql://postgres:postgres@localhost:5432/scamalert_db"
    )

    # Redis Cache & Queuing
    REDIS_URL: str = "redis://localhost:6379/0"

    # Security & JWT Tokens
    SECRET_KEY: str = "change-this-insecure-secret-key-for-scamalert-local-dev-only-32char"
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7
    PASSWORD_RESET_TOKEN_EXPIRE_MINUTES: int = 15

    # File Upload Restrictions
    MAX_UPLOAD_SIZE_BYTES: int = 5 * 1024 * 1024  # 5 MB
    ALLOWED_IMAGE_TYPES: List[str] = [
        "image/jpeg",
        "image/png",
        "image/webp",
    ]
    UPLOAD_DIR: str = "uploads"

    # External Threat Intelligence APIs
    VIRUSTOTAL_API_KEY: str = ""
    GOOGLE_SAFE_BROWSING_API_KEY: str = ""
    URLHAUS_AUTH_KEY: str = ""
    FIREBASE_CREDENTIALS_PATH: str = ""

    # Configurable Risk Scoring Weights (Phase A.8)
    RISK_WEIGHT_ML: float = 1.0
    RISK_WEIGHT_EXTERNAL_INTEL: float = 1.0
    RISK_WEIGHT_COMMUNITY_HISTORY: float = 1.0
    RISK_WEIGHT_HEURISTICS: float = 1.0

    # Early Warning Surge Detection Thresholds (Phase B.11)
    SURGE_WINDOW_HOURS: int = 24
    SURGE_MIN_REPORTS: int = 3
    SURGE_MIN_UNIQUE_REPORTERS: int = 2
    ALERT_COOLDOWN_MINUTES: int = 60

    # Machine Learning Pipeline Settings
    SENTENCE_TRANSFORMER_MODEL: str = "all-MiniLM-L6-v2"
    SIMILARITY_DUPLICATE_THRESHOLD: float = 0.88
    SIMILARITY_RELATED_THRESHOLD: float = 0.72

    # Demonstration & Evaluation Settings
    ENABLE_DEMO_DATA: bool = False

    # CORS Settings
    CORS_ORIGINS: Union[List[str], str] = [
        "http://localhost:5173",
        "http://localhost:5174",
        "http://localhost:3000",
        "http://127.0.0.1:5173",
        "http://127.0.0.1:5174",
    ]

    @field_validator("CORS_ORIGINS", mode="before")
    @classmethod
    def assemble_cors_origins(cls, v: Union[str, List[str]]) -> List[str]:
        """Parse CORS origins if provided as comma-separated string or JSON string."""
        if isinstance(v, str):
            if v.startswith("[") and v.endswith("]"):
                try:
                    return json.loads(v)
                except json.JSONDecodeError:
                    pass
            return [i.strip() for i in v.split(",") if i.strip()]
        elif isinstance(v, list):
            return v
        return ["http://localhost:5173"]


settings = Settings()
